#!/usr/bin/env python3
"""
Tests for can_diff.py.

Runs two ways, with no third-party dependency required:

    python3 -m pytest tests/test_can_diff.py      # if pytest is installed
    python3 tests/test_can_diff.py                # plain interpreter

The centrepiece is test_decimal_log_versus_hex_export_zero_mismatches: it feeds
the tool the real 2017 Frontier BUSMASTER log (decimal ids) and a synthetic
SavvyCAN hex export of the same identifiers, and asserts the tool reports zero
mismatches in either direction. If the decimal trap is ever reintroduced, that
test fails.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_DIR = os.path.dirname(HERE)
TOOL = os.path.join(TOOL_DIR, "can_diff.py")

if TOOL_DIR not in sys.path:
    sys.path.insert(0, TOOL_DIR)

import can_diff  # noqa: E402


# Real reference files, when this checkout has them.
FRONTIER_LOG = "/tmp/fr.log"
FRONTIER_DBC = "/tmp/fr2015.dbc"
PCAN_TRC = "/tmp/ref/driving-1st-gear-20mph-pcan.trc"
CARBUS_TRC = "/tmp/ref/j_idle-revving.trc"

# The 2017 Frontier log's 31 identifiers, as integers. Written here explicitly
# so the test does not depend on the tool's own table being right.
FRONTIER_ID_INTS = [
    0x002, 0x02A, 0x160, 0x174, 0x176, 0x177, 0x180, 0x182, 0x1A5, 0x1F9,
    0x215, 0x216, 0x245, 0x280, 0x284, 0x285, 0x292, 0x2DE, 0x354, 0x355,
    0x358, 0x35D, 0x385, 0x421, 0x551, 0x560, 0x580, 0x5C5, 0x60D, 0x625,
    0x6E2,
]


def run_tool(*args):
    """Run the CLI and return (returncode, stdout, stderr)."""
    proc = subprocess.run(
        [sys.executable, TOOL] + list(args),
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout, proc.stderr


def run_json(*args):
    code, out, err = run_tool(*args, "--json")
    if code != 0:
        raise AssertionError("tool failed: %s" % err)
    return json.loads(out)


def write_savvycan_hex_export(path, ids, frames_per_id=3):
    """Write a SavvyCAN native (GVRET) CSV export in HEX of the given ids."""
    lines = ["Time Stamp,ID,Extended,Dir,Bus,LEN,D1,D2,D3,D4,D5,D6,D7,D8"]
    stamp = 1000000
    for ident in ids:
        extended = ident > 0x7FF
        for index in range(frames_per_id):
            stamp += 10000
            payload = ["00"] * 8
            payload[0] = "%02X" % (index & 0xFF)
            lines.append(
                "%d,%08X,%s,Rx,0,8,%s,"
                % (stamp, ident, "true" if extended else "false", ",".join(payload))
            )
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


# --------------------------------------------------------------------------
# The regression test that matters most
# --------------------------------------------------------------------------


@unittest.skipUnless(
    os.path.exists(FRONTIER_LOG), "reference log /tmp/fr.log is not present"
)
class DecimalVersusHexTest(unittest.TestCase):
    """The decimal trap.

    The 2017 Frontier BUSMASTER log writes identifiers and payload bytes in
    DECIMAL. Everything else writes hex. If the two are compared without
    normalising to integers, every identifier mismatches and the tool reports
    nonsense while looking healthy.
    """

    def test_reference_log_is_genuinely_decimal(self):
        """Guard the premise: 13 of the 31 id tokens are impossible as 11-bit
        hex, which is what makes the decimal trap real."""
        # Reproduce the doc's count from the file itself rather than trusting
        # the parsed integers: the 13 are the tokens whose four decimal digits,
        # read as hex, exceed 0x7FF (0852 -> 0x852, 1057 -> 0x1057, ...).
        with open(FRONTIER_LOG, "r", encoding="utf-8", errors="replace") as handle:
            lines = [line for line in handle if not line.startswith("***")]
        tokens = sorted({line.split()[3] for line in lines if len(line.split()) >= 6})
        self.assertEqual(len(tokens), 31)
        impossible_as_hex = [token for token in tokens if int(token, 16) > 0x7FF]
        self.assertEqual(
            len(impossible_as_hex),
            13,
            "the decimal-vs-hex trap is 13 of 31 id tokens exceeding 0x7FF when "
            "read as hex",
        )
        self.assertIn("0852", impossible_as_hex)
        # The tokens are all valid decimal, which is the other half of the proof.
        self.assertTrue(all(token.isdigit() for token in tokens))
        # And the file really does say so in its header.
        with open(FRONTIER_LOG, "r", encoding="utf-8", errors="replace") as handle:
            head = [next(handle).strip() for _ in range(10)]
        self.assertIn("***DEC***", head)

    def test_decimal_log_parses_to_expected_integers(self):
        capture = can_diff.load_capture(FRONTIER_LOG)
        self.assertEqual(capture.fmt, "busmaster")
        self.assertEqual(capture.id_base, "dec")
        self.assertEqual(capture.data_base, "dec")
        got = sorted({frame.id for frame in capture.frames})
        self.assertEqual(got, sorted(FRONTIER_ID_INTS))

    def test_decimal_log_versus_hex_export_zero_mismatches(self):
        """The headline assertion: a decimal log and a hex export of the same
        ids must diff clean, in both directions."""
        workdir = tempfile.mkdtemp(prefix="can_diff_hexexport_")
        try:
            hex_export = os.path.join(workdir, "frontier_hex_export.csv")
            write_savvycan_hex_export(hex_export, FRONTIER_ID_INTS)

            # Prove the export really is hex: its own ids must parse back to the
            # same integers, not to the decimal digits.
            hex_capture = can_diff.load_capture(hex_export)
            self.assertEqual(hex_capture.fmt, "savvycan")
            self.assertEqual(
                sorted({frame.id for frame in hex_capture.frames}),
                sorted(FRONTIER_ID_INTS),
            )

            code, out, err = run_tool(FRONTIER_LOG, "--diff", hex_export, "--json")
            self.assertEqual(code, 0, err)
            payload = json.loads(out)
            diff = payload["diff"]
            self.assertIsNotNone(diff)
            self.assertEqual(
                diff["only_left"],
                [],
                "ids present in the decimal log but 'missing' from the hex "
                "export - the decimal/hex normalisation has regressed",
            )
            self.assertEqual(
                diff["only_right"],
                [],
                "ids present in the hex export but 'missing' from the decimal "
                "log - the decimal/hex normalisation has regressed",
            )
            self.assertEqual(len(diff["common"]), 31)
        finally:
            shutil.rmtree(workdir, ignore_errors=True)

    def test_reading_the_decimal_log_as_hex_is_refused(self):
        """A decimal log forced through a hex reader must fail loudly, not
        silently produce 31 wrong identifiers."""
        workdir = tempfile.mkdtemp(prefix="can_diff_hexread_")
        try:
            # Strip the BUSMASTER header so it cannot be recognised, leaving the
            # frame lines to be read as a hex format.
            stripped = os.path.join(workdir, "stripped.log")
            with open(FRONTIER_LOG, "r", encoding="utf-8", errors="replace") as src:
                rows = [line for line in src if not line.startswith("***")]
            with open(stripped, "w", encoding="utf-8") as dst:
                dst.writelines(rows)

            code, out, err = run_tool(
                stripped, "--format", "csv", "--csv-map", "time=0,id=3,data=6"
            )
            self.assertEqual(
                code,
                2,
                "reading a decimal id field as hex must exit non-zero; got %r" % out,
            )
            self.assertIn("error", err.lower())
        finally:
            shutil.rmtree(workdir, ignore_errors=True)

    def test_identifier_above_0x7ff_in_standard_frame_is_an_error(self):
        """A SavvyCAN native row marked standard whose id is 0x852 must be
        refused: that is exactly what a decimal log misread as hex looks like."""
        workdir = tempfile.mkdtemp(prefix="can_diff_badid_")
        try:
            path = os.path.join(workdir, "bad.csv")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("Time Stamp,ID,Extended,Dir,Bus,LEN,D1,D2\n")
                handle.write("1000,00000852,false,Rx,0,2,00,00\n")
            code, out, err = run_tool(path)
            self.assertEqual(code, 2)
            self.assertIn("0x7FF", err)
            self.assertIn("DECIMAL", err)
        finally:
            shutil.rmtree(workdir, ignore_errors=True)


# --------------------------------------------------------------------------
# The real PCAN .trc file
# --------------------------------------------------------------------------


@unittest.skipUnless(
    os.path.exists(PCAN_TRC), "reference .trc is not present"
)
class PcanTrcTest(unittest.TestCase):
    def test_parses_real_trc(self):
        capture = can_diff.load_capture(PCAN_TRC)
        self.assertEqual(capture.fmt, "pcan")
        self.assertEqual(len(capture.frames), 41045)
        self.assertEqual(len({frame.id for frame in capture.frames}), 29)
        # 22.456 s, measured from the file's own millisecond offsets.
        self.assertAlmostEqual(capture.span, 22.456, places=3)
        self.assertEqual(capture.frames[0].t, 0.0)

    def test_standard_ids_are_not_marked_extended(self):
        """PCAN-View pads standard ids to four digits ('0251'); width must not
        be mistaken for an extended identifier."""
        capture = can_diff.load_capture(PCAN_TRC)
        self.assertFalse(any(frame.extended for frame in capture.frames))

    def test_first_and_last_frame_content(self):
        capture = can_diff.load_capture(PCAN_TRC)
        first = capture.frames[0]
        self.assertEqual(first.id, 0x251)
        self.assertEqual(first.data, bytes.fromhex("10000080 00AF1148".replace(" ", "")))
        last = capture.frames[-1]
        self.assertEqual(last.id, 0x2A5)
        self.assertEqual(last.data, bytes([0x00, 0x00, 0x00, 0x20, 0x00, 0x00, 0x00]))

    def test_speed_field_moves_and_matches_the_documented_scaling(self):
        """0x280 bytes 4-5 is the vehicle speed at 0.01 km/h per count. The
        1st-gear capture is labelled 20 mph and the docs measure a p90 of 35.8
        raw, i.e. 22.3 mph. Assert the tool sees that motion."""
        capture = can_diff.load_capture(PCAN_TRC)
        result = can_diff.window_analysis(capture, 0x280, 4, 5, 5.0)
        self.assertTrue(result["present"])
        self.assertTrue(result["moved"], "the speed field must move in a driving capture")
        self.assertGreater(result["max"], 3000)
        as_kmh = result["max"] * 0.01
        self.assertGreater(as_kmh, 30.0)
        self.assertLess(as_kmh, 40.0)

    def test_parses_real_carbus_trc(self):
        """The June-2021 folder's .trc files are CARBUS Analyzer, not PCAN, and
        are CR-only. Its header states the packet count; the parser must agree."""
        if not os.path.exists(CARBUS_TRC):
            self.skipTest("CARBUS reference not present")
        with open(CARBUS_TRC, "rb") as handle:
            raw = handle.read()
        declared = int(raw.split(b"\r")[0].split(b"@")[5])
        capture = can_diff.load_capture(CARBUS_TRC)
        self.assertEqual(capture.fmt, "carbus")
        self.assertEqual(len(capture.frames), declared)
        self.assertEqual(declared, 15524)
        self.assertAlmostEqual(capture.span, 8.487, places=2)

    def test_dbc_expected_set_matches_ten_of_eighteen(self):
        """The 2015 Frontier DBC declares 18 messages; the Xterra capture
        contains 10 of them. That asymmetry is the interesting result, so pin
        it rather than 'fixing' it."""
        if not os.path.exists(FRONTIER_DBC):
            self.skipTest("DBC not present")
        payload = run_json(PCAN_TRC, "--expect", "dbc:" + FRONTIER_DBC)
        result = payload["expect"]["result"]
        self.assertEqual(result["expected_count"], 18)
        self.assertEqual(result["matched"], 10)
        self.assertEqual(len(result["missing"]), 8)
        missing = sorted(item["id"] for item in result["missing"])
        self.assertEqual(missing, sorted([0x160, 0x174, 0x176, 0x177, 0x180, 0x182, 0x421, 0x560]))


# --------------------------------------------------------------------------
# Synthetic round-trip across every supported format
# --------------------------------------------------------------------------


FRAME_SET = [
    # (id, extended, payload)
    (0x002, False, bytes([0xAD, 0xFF, 0x00, 0x07, 0x2A])),
    (0x160, False, bytes([0x2F, 0x03, 0x00, 0x00, 0x00, 0xF0, 0x20])),
    (0x5C5, False, bytes([0x40, 0x02, 0x32, 0xC5, 0x00, 0x0C, 0x00, 0x00])),
    (0x18DAF110, True, bytes([0x05, 0x62, 0xF1, 0x10, 0x00, 0x00, 0x00, 0x00])),
]


class RoundTripTest(unittest.TestCase):
    """Write the same frames in every format, read them back, assert the
    normalised integers and payloads are identical. This is what catches a
    loader that silently reverses a byte, drops a zero, or mixes bases."""

    def setUp(self):
        self.workdir = tempfile.mkdtemp(prefix="can_diff_roundtrip_")

    def tearDown(self):
        shutil.rmtree(self.workdir, ignore_errors=True)

    def path(self, name):
        return os.path.join(self.workdir, name)

    def assert_frames_match(self, capture):
        got = [(frame.id, frame.extended, frame.data) for frame in capture.frames]
        want = [(ident, ext, data) for ident, ext, data in FRAME_SET]
        self.assertEqual(got, want)

    def test_savvycan_native(self):
        path = self.path("native.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("Time Stamp,ID,Extended,Dir,Bus,LEN,D1,D2,D3,D4,D5,D6,D7,D8\n")
            for index, (ident, extended, data) in enumerate(FRAME_SET):
                padded = list(data) + [0] * (8 - len(data))
                handle.write(
                    "%d,%08X,%s,Rx,0,%d,%s,\n"
                    % (
                        1000000 + index * 5000,
                        ident,
                        "true" if extended else "false",
                        len(data),
                        ",".join("%02X" % byte for byte in padded),
                    )
                )
        capture = can_diff.load_capture(path)
        self.assertEqual(capture.fmt, "savvycan")
        self.assert_frames_match(capture)

    def test_savvycan_payload_byte_fd_is_not_a_can_fd_marker(self):
        """0xFD is a legal payload byte. A SavvyCAN FD row puts its 'FD' marker
        in a column after the data, so a byte reading FD must not be mistaken
        for one. This regressed once against a real Xterra payload."""
        path = self.path("fd_byte.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("Time Stamp,ID,Extended,Dir,Bus,LEN,D1,D2,D3,D4,D5,D6,D7,D8\n")
            handle.write("1000,0000029E,false,Rx,0,8,D3,00,00,40,00,FD,03,B3,\n")
        capture = can_diff.load_capture(path)
        self.assertEqual(capture.frames[0].data[5], 0xFD)
        self.assertEqual(capture.frames[0].id, 0x29E)

    def test_savvycan_real_can_fd_row_is_still_refused(self):
        path = self.path("real_fd.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("Time Stamp,ID,Extended,Dir,Bus,LEN,D1,D2,D3,D4,D5,D6,D7,D8\n")
            handle.write("1000,00000160,false,Rx,0,8,01,02,03,04,05,06,07,08,FD,\n")
        code, out, err = run_tool(path)
        self.assertEqual(code, 2)
        self.assertIn("CAN FD", err)

    def test_savvycan_generic(self):
        path = self.path("generic.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("ID,Data Bytes\n")
            for ident, _, data in FRAME_SET:
                handle.write(
                    "%08X,%s \n" % (ident, " ".join("%02X" % byte for byte in data))
                )
        capture = can_diff.load_capture(path)
        self.assertEqual(capture.fmt, "savvycan-generic")
        self.assertFalse(capture.has_timestamps)
        self.assert_frames_match(capture)

    def test_candump(self):
        path = self.path("dump.log")
        with open(path, "w", encoding="utf-8") as handle:
            for index, (ident, extended, data) in enumerate(FRAME_SET):
                id_text = "%08X" % ident if extended else "%03X" % ident
                handle.write(
                    "(%.6f) can0 %s#%s\n"
                    % (1234.5 + index * 0.005, id_text, data.hex().upper())
                )
        capture = can_diff.load_capture(path)
        self.assertEqual(capture.fmt, "candump")
        self.assert_frames_match(capture)

    def test_pcan_trc(self):
        path = self.path("capture.trc")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(";$FILEVERSION=1.1\n;\n")
            handle.write(";---+--   ----+----  --+--  ----+---  +  -+ -- -- -- -- -- -- --\n")
            for index, (ident, _, data) in enumerate(FRAME_SET):
                handle.write(
                    "%6d) %d.0  Rx  %04X  %d  %s \n"
                    % (
                        index + 1,
                        408086169 + index,
                        ident,
                        len(data),
                        " ".join("%02X" % byte for byte in data),
                    )
                )
        capture = can_diff.load_capture(path)
        self.assertEqual(capture.fmt, "pcan")
        self.assert_frames_match(capture)

    def test_carbus_trc(self):
        """The June-2021 Xterra .trc files use CARBUS Analyzer format, not
        PCAN, despite the extension."""
        path = self.path("carbus.trc")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("@ TEXT @ 3 @ 64 @ 0 @ %d @ 100 @ 00:00:00.100 @\n" % len(FRAME_SET))
            for index, (ident, _, data) in enumerate(FRAME_SET):
                handle.write(
                    "0,%06d\t1\t0004\t%03X\t%X\t%s\t00000000\n"
                    % (
                        index * 1000,
                        ident,
                        len(data),
                        " ".join("%02X" % byte for byte in data),
                    )
                )
        capture = can_diff.load_capture(path)
        self.assertEqual(capture.fmt, "carbus")
        got = [(frame.id, frame.data) for frame in capture.frames]
        want = [(ident, data) for ident, _, data in FRAME_SET]
        self.assertEqual(got, want)

    def test_carbus_real_line_endings(self):
        """The real June-2021 Xterra .trc files are CR-only (no LF at all),
        which is why plain readline() based readers trip on them."""
        path = self.path("carbus_cr.trc")
        lines = ["@ TEXT @ 3 @ 64 @ 0 @ %d @ 100 @ 00:00:00.100 @" % len(FRAME_SET)]
        for index, (ident, _, data) in enumerate(FRAME_SET):
            lines.append(
                "0,%06d\t1\t0004\t%03X\t%X\t%s\t00000000"
                % (index * 1000, ident, len(data), " ".join("%02X" % b for b in data))
            )
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write("\r".join(lines) + "\r")
        with open(path, "rb") as handle:
            self.assertNotIn(b"\n", handle.read())
        capture = can_diff.load_capture(path)
        self.assertEqual(capture.fmt, "carbus")
        self.assertEqual(len(capture.frames), len(FRAME_SET))

    def test_busmaster_hex(self):
        path = self.path("bm_hex.log")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("***BUSMASTER Ver 3.2.2***\n***PROTOCOL CAN***\n")
            handle.write("***START DATE AND TIME 2:7:2024 15:22:33:750***\n")
            handle.write("***HEX***\n***SYSTEM MODE***\n")
            handle.write("***<Time><Tx/Rx><Channel><CAN ID><Type><DLC><DataBytes>***\n")
            for index, (ident, extended, data) in enumerate(FRAME_SET):
                handle.write(
                    "15:22:33:%04d Rx 1 %03X %s %d %s \n"
                    % (
                        7520 + index,
                        ident,
                        "x" if extended else "s",
                        len(data),
                        " ".join("%02X" % byte for byte in data),
                    )
                )
        capture = can_diff.load_capture(path)
        self.assertEqual(capture.fmt, "busmaster")
        self.assertEqual(capture.id_base, "hex")
        self.assert_frames_match(capture)

    def test_busmaster_decimal(self):
        """Same frames with decimal ids and decimal payload bytes."""
        path = self.path("bm_dec.log")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("***BUSMASTER Ver 3.2.2***\n***PROTOCOL CAN***\n")
            handle.write("***START DATE AND TIME 2:7:2024 15:22:33:750***\n")
            handle.write("***DEC***\n***SYSTEM MODE***\n")
            handle.write("***<Time><Tx/Rx><Channel><CAN ID><Type><DLC><DataBytes>***\n")
            for index, (ident, extended, data) in enumerate(FRAME_SET):
                handle.write(
                    "15:22:33:%04d Rx 1 %04d %s %d %s \n"
                    % (
                        7520 + index,
                        ident,
                        "x" if extended else "s",
                        len(data),
                        " ".join("%03d" % byte for byte in data),
                    )
                )
        capture = can_diff.load_capture(path)
        self.assertEqual(capture.fmt, "busmaster")
        self.assertEqual(capture.id_base, "dec")
        self.assertEqual(capture.data_base, "dec")
        self.assert_frames_match(capture)

    def test_mapped_csv(self):
        path = self.path("mapped.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("ts,can_id,payload,length\n")
            for index, (ident, _, data) in enumerate(FRAME_SET):
                handle.write(
                    "%.3f,%03X,%s,%d\n"
                    % (
                        index * 0.25,
                        ident,
                        " ".join("%02X" % byte for byte in data),
                        len(data),
                    )
                )
        mapping = can_diff.parse_csv_map("time=0,id=1,data=2,dlc=3,time_unit=s")
        capture = can_diff.load_capture(path, "csv", mapping)
        self.assertEqual(capture.fmt, "csv")
        self.assert_frames_match(capture)

    def test_all_text_formats_agree(self):
        """Every format above must yield the same normalised identifier set."""
        builders = [
            self.test_savvycan_native,
            self.test_candump,
            self.test_pcan_trc,
            self.test_busmaster_hex,
            self.test_busmaster_decimal,
        ]
        seen = []
        for builder in builders:
            builder()
            for name in os.listdir(self.workdir):
                path = os.path.join(self.workdir, name)
                if os.path.isfile(path):
                    capture = can_diff.load_capture(path)
                    seen.append(
                        (capture.fmt, tuple(sorted({frame.id for frame in capture.frames})))
                    )
        expected = tuple(sorted({ident for ident, _, _ in FRAME_SET}))
        for fmt, ids in seen:
            self.assertEqual(ids, expected, "format %s disagrees on the id set" % fmt)


# --------------------------------------------------------------------------
# Refusals: the tool must not guess
# --------------------------------------------------------------------------


class RefusalTest(unittest.TestCase):
    def setUp(self):
        self.workdir = tempfile.mkdtemp(prefix="can_diff_refuse_")

    def tearDown(self):
        shutil.rmtree(self.workdir, ignore_errors=True)

    def test_unknown_format_errors(self):
        path = os.path.join(self.workdir, "mystery.bin")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("hello world\nthis is not a CAN log\n")
        code, out, err = run_tool(path)
        self.assertEqual(code, 2)
        self.assertIn("could not identify the format", err)

    def test_busmaster_without_base_marker_errors(self):
        path = os.path.join(self.workdir, "no_base.log")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("***BUSMASTER Ver 3.2.2***\n")
            handle.write("***<Time><Tx/Rx><Channel><CAN ID><Type><DLC><DataBytes>***\n")
            handle.write("15:22:33:7520 Rx 1 0734 s 8 000 000 000 000 000 000 021 204 \n")
        code, out, err = run_tool(path)
        self.assertEqual(code, 2)
        self.assertIn("neither", err)

    def test_savvycan_decoded_csv_is_refused_with_guidance(self):
        """'Save Decoded Frames CSV' has no payload column. The tool must say so
        instead of pretending it can analyse bytes."""
        path = os.path.join(self.workdir, "decoded.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("Time,ID,Bus,DataLen,RPM\n")
            handle.write("1.000000,0x1F9,0,8,800\n")
        code, out, err = run_tool(path, "--format", "csv", "--csv-map", "time=0,id=1")
        self.assertEqual(code, 2)
        self.assertIn("no data= column", err.replace("NO payload column", "no data= column"))

    def test_csv_map_requires_data_column(self):
        with self.assertRaises(can_diff.CanDiffError) as ctx:
            can_diff.parse_csv_map("time=0,id=1")
        self.assertIn("data=", str(ctx.exception))

    def test_payload_byte_over_255_in_hex_is_an_error(self):
        path = os.path.join(self.workdir, "badbyte.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("Time Stamp,ID,Extended,Dir,Bus,LEN,D1,D2\n")
            handle.write("1000,00000160,false,Rx,0,2,1FF,00\n")
        code, out, err = run_tool(path)
        self.assertEqual(code, 2)
        self.assertIn("outside 0..255", err)

    def test_can_fd_is_refused(self):
        path = os.path.join(self.workdir, "fd.log")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("(1000.000000) can0 123##1AABBCCDDEEFF\n")
        code, out, err = run_tool(path)
        self.assertEqual(code, 2)
        self.assertIn("CAN FD", err)

    def test_bad_window_spec_errors(self):
        path = os.path.join(self.workdir, "simple.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("Time Stamp,ID,Extended,Dir,Bus,LEN,D1,D2\n")
            handle.write("1000,00000160,false,Rx,0,2,00,00\n")
        code, out, err = run_tool(path, "--window", "not-a-spec")
        self.assertEqual(code, 2)
        self.assertIn("--window", err)

    def test_window_byte_beyond_payload_errors(self):
        path = os.path.join(self.workdir, "simple.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("Time Stamp,ID,Extended,Dir,Bus,LEN,D1,D2\n")
            handle.write("1000,00000160,false,Rx,0,2,00,00\n")
        code, out, err = run_tool(path, "--window", "0x160:9")
        self.assertEqual(code, 2)
        self.assertIn("beyond", err)


# --------------------------------------------------------------------------
# Analysis behaviour
# --------------------------------------------------------------------------


class AnalysisTest(unittest.TestCase):
    def setUp(self):
        self.workdir = tempfile.mkdtemp(prefix="can_diff_analysis_")

    def tearDown(self):
        shutil.rmtree(self.workdir, ignore_errors=True)

    def write_capture(self, name, rows):
        path = os.path.join(self.workdir, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("Time Stamp,ID,Extended,Dir,Bus,LEN,D1,D2,D3,D4,D5,D6,D7,D8\n")
            for stamp_us, ident, payload in rows:
                padded = list(payload) + [0] * (8 - len(payload))
                handle.write(
                    "%d,%08X,false,Rx,0,%d,%s,\n"
                    % (
                        stamp_us,
                        ident,
                        len(payload),
                        ",".join("%02X" % byte for byte in padded),
                    )
                )
        return path

    def test_rates_and_counts(self):
        # 101 frames at 10 ms spacing spans 1.0 s, so count/span is 101 Hz.
        # The per-id local rate (intervals / local gap) is the cleaner 100 Hz;
        # both are exposed so the user can see which basis they are reading.
        rows = [(i * 10000, 0x160, [0x10, 0x20]) for i in range(101)]
        path = self.write_capture("rates.csv", rows)
        payload = run_json(path)
        entry = payload["ids"][0]
        self.assertEqual(entry["count"], 101)
        self.assertAlmostEqual(entry["rate_hz"], 101.0, places=1)
        self.assertAlmostEqual(entry["rate_hz_local"], 100.0, places=1)
        self.assertEqual(entry["dlc"], 2)

    def test_window_detects_a_moving_field(self):
        rows = [(i * 10000, 0x280, [0x00, 0x00, 0x00, 0x00, i >> 8, i & 0xFF]) for i in range(101)]
        path = self.write_capture("moving.csv", rows)
        payload = run_json(path, "--window", "0x280:4-5")
        window = payload["windows"][0]
        self.assertTrue(window["moved"])
        self.assertEqual(window["min"], 0)
        self.assertEqual(window["max"], 100)
        self.assertTrue(window["monotonic_nondecreasing"])

    def test_window_reports_a_static_field_as_static(self):
        rows = [(i * 10000, 0x280, [0x00, 0x00, 0x00, 0x00, 0x00, 0x00]) for i in range(101)]
        path = self.write_capture("static.csv", rows)
        payload = run_json(path, "--window", "0x280:4-5")
        window = payload["windows"][0]
        self.assertFalse(window["moved"])
        self.assertEqual(window["distinct"], 1)

    def test_window_on_absent_id_says_so(self):
        rows = [(i * 10000, 0x280, [0x00]) for i in range(5)]
        path = self.write_capture("absent.csv", rows)
        payload = run_json(path, "--window", "0x999:0")
        self.assertFalse(payload["windows"][0]["present"])

    def test_expect_none_is_characterise_only(self):
        rows = [(i * 10000, 0x280, [0x00]) for i in range(5)]
        path = self.write_capture("none.csv", rows)
        payload = run_json(path, "--expect", "none")
        self.assertIsNone(payload["expect"]["result"])

    def test_expect_titan_has_no_expected_set(self):
        rows = [(i * 10000, 0x280, [0x00]) for i in range(5)]
        path = self.write_capture("titan.csv", rows)
        payload = run_json(path, "--expect", "titan")
        self.assertIsNone(payload["expect"]["result"])
        self.assertIn("no reference capture", payload["expect"]["note"])

    def test_extra_and_missing_ids_are_both_reported(self):
        # 0x6FF is a valid 11-bit id that is deliberately not in the Frontier set.
        rows = [(i * 10000, 0x6FF, [0x00]) for i in range(5)]
        path = self.write_capture("gap.csv", rows)
        payload = run_json(path, "--expect", "frontier")
        result = payload["expect"]["result"]
        self.assertEqual([item["id"] for item in result["unexpected"]], [0x6FF])
        self.assertNotIn(0x6FF, [item["id"] for item in result["missing"]])
        self.assertIn(0x160, [item["id"] for item in result["missing"]])
        self.assertEqual(len(result["missing"]), 31)

    def test_diff_detects_an_id_present_in_only_one_capture(self):
        a = self.write_capture("a.csv", [(i * 10000, 0x160, [0x00]) for i in range(5)])
        b = self.write_capture("b.csv", [(i * 10000, 0x161, [0x00]) for i in range(5)])
        payload = run_json(a, "--diff", b)
        self.assertEqual([item["id"] for item in payload["diff"]["only_left"]], [0x160])
        self.assertEqual([item["id"] for item in payload["diff"]["only_right"]], [0x161])

    def test_dbc_ids_are_decimal_by_format_definition(self):
        """'BO_ 352' is 0x160. Reading it as 352 would be the decimal trap in
        the other direction."""
        path = os.path.join(self.workdir, "tiny.dbc")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("VERSION \"t\"\n\nBO_ 352 THROTTLE: 7 ECM\n SG_ T : 0|8@1+ (1,0) [0|255] \"\" XXX\n")
            handle.write("BO_ 644 ABS_1: 8 XXX\n SG_ S : 0|16@1+ (1,0) [0|65535] \"\" XXX\n")
        messages = can_diff.load_dbc(path)
        self.assertEqual(sorted(messages), [0x160, 0x284])
        self.assertEqual(messages[0x160]["signals"], ["T"])

    def test_text_output_renders_without_crashing(self):
        # 0x6FF is not in the Frontier set, so both "extra" and "missing" fire.
        rows = [(i * 10000, 0x6FF, [0x00, 0x01]) for i in range(5)]
        path = self.write_capture("text.csv", rows)
        code, out, err = run_tool(path, "--expect", "frontier", "--window", "0x6FF:1")
        self.assertEqual(code, 0, err)
        self.assertIn("== capture", out)
        self.assertIn("== identifiers", out)
        self.assertIn("EXPECTED BUT ABSENT", out)
        self.assertIn("PRESENT IN CAPTURE BUT NOT IN THE EXPECTED SET", out)
        self.assertIn("== window analysis", out)


class FrontendTableTest(unittest.TestCase):
    """The Frontier expected table must stay in step with the docs."""

    def test_frontier_table_has_31_ids_all_within_11_bits(self):
        """The expected set is the 31 real 11-bit ids, all <= 0x7FF. The '13'
        figure in the docs counts decimal tokens read as hex, not ids."""
        self.assertEqual(len(can_diff.FRONTIER_IDS), 31)
        self.assertTrue(all(ident <= 0x7FF for ident in can_diff.FRONTIER_IDS))

    def test_frontier_table_matches_the_independent_list(self):
        self.assertEqual(sorted(can_diff.FRONTIER_IDS), sorted(FRONTIER_ID_INTS))


if __name__ == "__main__":
    unittest.main(verbosity=2)
