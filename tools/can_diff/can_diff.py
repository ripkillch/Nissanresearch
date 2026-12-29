#!/usr/bin/env python3
"""
can_diff.py - normalise CAN captures from several loggers, then compare them
against a reference identifier set.

The single most important thing this tool does is normalise identifiers to
integers before comparing anything. Reference logs in this project come from
more than one logger, and one of them (BUSMASTER) can write identifiers and
payload bytes in DECIMAL while everything else in the ecosystem writes HEX.
Comparing those two directly produces nonsense: every identifier mismatches
and the result looks plausible.

Python 3 standard library only. No third-party dependencies.

    python3 can_diff.py CAPTURE [--expect frontier|titan|none|dbc:PATH]
                               [--diff OTHER] [--window ID:BYTE] [--json]
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from dataclasses import dataclass, field

__version__ = "1.0.0"


# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------


class CanDiffError(Exception):
    """A condition where guessing would produce wrong numbers."""


# --------------------------------------------------------------------------
# Reference identifier sets
# --------------------------------------------------------------------------

# 2017 Frontier D40 / VQ40DE, measured from the rusEFI BUSMASTER capture.
# Source: docs/2017-frontier-vq40de-can-addresses.md section 4.2 (31 ids).
# The names are the 2015 Frontier DBC's message names, which are its author's
# labels and not Nissan's; the identifier set is the measured part.
FRONTIER_IDS = {
    0x002: "STEERING",
    0x02A: None,
    0x160: "THROTTLE",
    0x174: "TCM_GEAR",
    0x176: "TCM_SPEEDS",
    0x177: "SHIFT_TORQUE_REQ",
    0x180: "ENGINE_RPM_ALT",
    0x182: "ENGINE_TORQUE",
    0x1A5: None,
    0x1F9: "ENGINE_1",
    0x215: None,
    0x216: None,
    0x245: None,
    0x280: "SPEED",
    0x284: "ABS_1",
    0x285: "ABS_2",
    0x292: None,
    0x2DE: None,
    0x354: "SPEED_BRAKE",
    0x355: None,
    0x358: None,
    0x35D: "BCM",
    0x385: None,
    0x421: "GEARBOX",
    0x551: "ENGINE_5",
    0x560: "TCM_STATUS_MUX",
    0x580: "ENGINE_6",
    0x5C5: "MILEAGE",
    0x60D: None,
    0x625: None,
    0x6E2: None,
}

FRONTIER_SOURCE = (
    "docs/2017-frontier-vq40de-can-addresses.md 4.2 "
    "(31 ids measured from the 2017 Frontier BUSMASTER log)"
)

TITAN_NOTE = (
    "no reference capture of a 2017 Titan A61 / VK56VD exists in public, so "
    "there is no expected identifier set to compare against. This run only "
    "characterises the capture: what is on the bus, at what rate, with what "
    "payload ranges. Treat every identifier here as new information."
)

SUPPORTED_FORMATS = (
    "savvycan",
    "savvycan-generic",
    "candump",
    "pcan",
    "carbus",
    "busmaster",
    "csv",
)


# --------------------------------------------------------------------------
# Frame and capture model
# --------------------------------------------------------------------------


@dataclass
class Frame:
    t: float          # seconds, relative to the capture's first frame
    id: int           # integer identifier, the normalised form
    data: bytes
    extended: bool
    tx: bool = False


@dataclass
class Capture:
    path: str
    fmt: str
    frames: list = field(default_factory=list)
    id_base: str = "hex"          # "hex" or "dec": how the file wrote ids
    data_base: str = "hex"        # "hex" or "dec": how the file wrote payload bytes
    has_timestamps: bool = True
    notes: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    span: float = 0.0
    t_first: float = 0.0

    def finish(self) -> "Capture":
        """Sort by time and normalise timestamps to a zero origin."""
        if not self.frames:
            raise CanDiffError(
                "%s: parsed zero frames. Either the file is empty or the format "
                "is wrong; pass --format to name it explicitly." % self.path
            )
        if self.has_timestamps:
            if any(
                self.frames[i].t > self.frames[i + 1].t
                for i in range(len(self.frames) - 1)
            ):
                self.warnings.append(
                    "frames were not in time order in the file; sorted before analysis"
                )
                self.frames.sort(key=lambda f: f.t)
            self.t_first = self.frames[0].t
            for f in self.frames:
                f.t -= self.t_first
            self.span = self.frames[-1].t
        else:
            self.span = 0.0
        return self


def fmt_id(value: int, extended: bool = False) -> str:
    if extended or value > 0xFFF:
        return "0x%08X" % value
    return "0x%03X" % value


def parse_int_token(token: str, base: str, what: str) -> int:
    """Parse a numeric token written in a known base, or fail loudly."""
    text = token.strip()
    if not text:
        raise CanDiffError("empty %s field" % what)
    negative = text.startswith("-")
    if negative:
        text = text[1:]
    lowered = text.lower()
    if lowered.startswith("0x"):
        if base == "dec":
            raise CanDiffError(
                "%s token %r carries a 0x prefix but the file is in DECIMAL mode; "
                "refusing to mix bases" % (what, token)
            )
        text = text[2:]
        radix = 16
    else:
        radix = 16 if base == "hex" else 10
    if radix == 16 and not re.fullmatch(r"[0-9A-Fa-f]+", text):
        raise CanDiffError("%s token %r is not hexadecimal" % (what, token))
    if radix == 10 and not re.fullmatch(r"[0-9]+", text):
        raise CanDiffError(
            "%s token %r is not decimal. If this file is hexadecimal, pass the "
            "matching --format instead of letting it be read as decimal." % (what, token)
        )
    value = int(text, radix)
    return -value if negative else value


def parse_time_token(token: str, what: str) -> float:
    """Parse a timestamp token that may carry a fractional part."""
    text = token.strip()
    if not text:
        raise CanDiffError("empty %s field" % what)
    try:
        return float(text)
    except ValueError:
        raise CanDiffError("%s token %r is not a number" % (what, token))


def validate_id(value: int, extended: bool, where: str, base: str) -> int:
    """Reject identifiers that cannot exist in the width they claim."""
    if value < 0:
        raise CanDiffError("%s: negative identifier %d" % (where, value))
    if not extended and value > 0x7FF:
        hint = ""
        if base == "hex":
            hint = (
                "\n  The identifier was read as HEXADECIMAL. A token above 0x7FF "
                "in a standard frame is the signature of a DECIMAL log: the 2017 "
                "Frontier BUSMASTER reference log writes its ids in decimal "
                "(header line '***DEC***'), and 13 of its 31 id tokens exceed "
                "0x7FF when read as hex. Do not read that file as hex - let the "
                "format auto-detect, or pass --format busmaster."
            )
        raise CanDiffError(
            "%s: identifier %s exceeds 0x7FF but the frame is marked standard.%s"
            % (where, fmt_id(value), hint)
        )
    if extended and value > 0x1FFFFFFF:
        raise CanDiffError(
            "%s: identifier %s exceeds the 29-bit range" % (where, fmt_id(value, True))
        )
    return value


def validate_byte(value: int, where: str, base: str) -> int:
    if value < 0 or value > 0xFF:
        hint = ""
        if base == "hex" and value <= 999:
            hint = (
                " The value fits a DECIMAL byte field, so this file's payload "
                "bytes are probably decimal - see --format busmaster."
            )
        raise CanDiffError(
            "%s: payload byte %d is outside 0..255.%s" % (where, value, hint)
        )
    return value


# --------------------------------------------------------------------------
# Loaders
# --------------------------------------------------------------------------


def _read_lines(path: str) -> list:
    try:
        with open(path, "r", encoding="utf-8", errors="replace", newline="") as handle:
            raw = handle.read()
    except OSError as exc:
        raise CanDiffError("cannot read %s: %s" % (path, exc))
    if raw.startswith("\ufeff"):
        raw = raw[1:]
    return [line.rstrip("\r\n") for line in raw.splitlines()]


def _head(path: str, count: int = 40) -> list:
    lines = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace", newline="") as handle:
            for line in handle:
                line = line.rstrip("\r\n")
                if line.startswith("\ufeff"):
                    line = line[1:]
                lines.append(line)
                if len(lines) >= count:
                    break
    except OSError as exc:
        raise CanDiffError("cannot read %s: %s" % (path, exc))
    return lines


# --- BUSMASTER ------------------------------------------------------------


BUSMASTER_TIME = re.compile(r"^(\d{1,2}):(\d{2}):(\d{2}):(\d{1,6})$")


def _busmaster_time(token: str, where: str) -> float:
    match = BUSMASTER_TIME.match(token)
    if not match:
        raise CanDiffError("%s: bad timestamp %r" % (where, token))
    hours, minutes, seconds, frac = match.groups()
    # BUSMASTER pads the fractional field to 4 digits in frame lines and to 3
    # in the session header; scaling by the actual digit count handles both.
    return (
        int(hours) * 3600.0
        + int(minutes) * 60.0
        + int(seconds)
        + int(frac) / (10.0 ** len(frac))
    )


def load_busmaster(path: str) -> Capture:
    lines = _read_lines(path)
    mode = None
    header_seen = False
    first_frame = None
    for index, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("***"):
            header_seen = True
            upper = stripped.upper()
            if upper == "***DEC***":
                mode = "dec"
            elif upper == "***HEX***":
                mode = "hex"
            continue
        first_frame = index
        break
    if not header_seen:
        raise CanDiffError(
            "%s: no '***' header lines, so this is not a BUSMASTER log" % path
        )
    # Settle the base before touching a single frame. The header's '***DEC***'
    # or '***HEX***' line governs both the identifier and the payload bytes;
    # without it the base of every numeric field is ambiguous and any parse
    # would be a guess.
    if mode is None:
        raise CanDiffError(
            "%s: the BUSMASTER header states neither '***HEX***' nor '***DEC***', "
            "so the base of the identifier and payload fields is ambiguous and "
            "guessing would produce wrong numbers" % path
        )
    notes = []
    frames = []
    for index, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("***"):
            continue
        tokens = stripped.split()
        if len(tokens) < 6:
            raise CanDiffError(
                "%s:%d: BUSMASTER frame line has %d fields, expected at least 6: %r"
                % (path, index, len(tokens), stripped)
            )
        where = "%s:%d" % (path, index)
        t = _busmaster_time(tokens[0], where)
        direction = tokens[1].upper()
        if direction not in ("RX", "TX"):
            raise CanDiffError("%s: unknown direction %r" % (where, tokens[1]))
        id_token = tokens[3]
        type_token = tokens[4].lower()
        if not type_token or type_token[0] not in ("s", "x"):
            raise CanDiffError(
                "%s: frame type field %r is neither 's' (standard) nor 'x' "
                "(extended)" % (where, tokens[4])
            )
        extended = type_token[0] == "x"
        remote = "r" in type_token[1:]
        dlc = parse_int_token(tokens[5], "dec", "DLC")
        if dlc > 8:
            raise CanDiffError("%s: DLC %d exceeds 8" % (where, dlc))
        if remote:
            data = b""
        else:
            payload = tokens[6:6 + dlc]
            if len(payload) != dlc:
                raise CanDiffError(
                    "%s: DLC says %d bytes but only %d are present"
                    % (where, dlc, len(payload))
                )
            data = bytes(
                validate_byte(parse_int_token(tok, mode, "payload byte"), where, mode)
                for tok in payload
            )
        ident = validate_id(
            parse_int_token(id_token, mode, "identifier"), extended, where, mode
        )
        frames.append(Frame(t, ident, data, extended, direction == "TX"))
    if mode == "dec":
        notes.append(
            "identifiers AND payload bytes are DECIMAL in this file "
            "(BUSMASTER '***DEC***' header); both were converted to integers on load"
        )
    else:
        notes.append("identifiers and payload bytes are hexadecimal in this file")
    return Capture(
        path=path,
        fmt="busmaster",
        frames=frames,
        id_base=mode,
        data_base=mode,
        notes=notes,
    ).finish()


# --- SavvyCAN native ("GVRET") CSV ---------------------------------------


def _split_csv_line(line: str) -> list:
    # SavvyCAN never quotes its fields, so a plain split is exact and avoids
    # csv module surprises with trailing empty columns.
    return [token.strip() for token in line.split(",")]


def _looks_like_savvycan_native(header: list) -> bool:
    joined = ",".join(header).lower()
    return (
        "time stamp" in joined
        and "extended" in joined
        and re.search(r"\bd1\b", joined) is not None
    )


def load_savvycan(path: str) -> Capture:
    lines = _read_lines(path)
    if not lines:
        raise CanDiffError("%s: file is empty" % path)
    header = _split_csv_line(lines[0])
    if not _looks_like_savvycan_native(header):
        raise CanDiffError(
            "%s: header %r is not a SavvyCAN native (GVRET) CSV header. Expected "
            "columns including 'Time Stamp', 'Extended' and 'D1'." % (path, lines[0])
        )
    names = [name.lower() for name in header]
    try:
        idx_time = names.index("time stamp")
        idx_id = names.index("id")
        idx_ext = names.index("extended")
        idx_len = names.index("len")
    except ValueError as exc:
        raise CanDiffError("%s: missing a required column: %s" % (path, exc))
    idx_dir = names.index("dir") if "dir" in names else None
    idx_bus = names.index("bus") if "bus" in names else None
    first_data = names.index("d1")
    frames = []
    for index, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        where = "%s:%d" % (path, index)
        tokens = _split_csv_line(line)
        if len(tokens) < first_data + 1:
            raise CanDiffError("%s: too few columns: %r" % (where, line))
        dlc = parse_int_token(tokens[idx_len], "dec", "DLC")
        if dlc > 8:
            raise CanDiffError("%s: DLC %d exceeds 8" % (where, dlc))
        # SavvyCAN appends a marker column immediately AFTER the data columns
        # for CAN FD ("FD") or FlexRay ("FR"). It must be looked for only
        # there: a payload byte can legitimately be 0xFD or 0xFR-looking hex.
        trailing = tokens[first_data + dlc:first_data + dlc + 1]
        for marker in ("FD", "FR"):
            if any(tok.upper() == marker for tok in trailing):
                raise CanDiffError(
                    "%s: this row is marked %s (CAN FD or FlexRay). Only classic "
                    "CAN frames with 0..8 data bytes are supported." % (where, marker)
                )
        payload_tokens = tokens[first_data:first_data + dlc]
        if len(payload_tokens) != dlc:
            raise CanDiffError(
                "%s: DLC says %d bytes but only %d columns are present"
                % (where, dlc, len(payload_tokens))
            )
        data = bytes(
            validate_byte(parse_int_token(tok, "hex", "payload byte"), where, "hex")
            for tok in payload_tokens
        )
        ident = parse_int_token(tokens[idx_id], "hex", "identifier")
        extended_token = tokens[idx_ext].lower()
        if extended_token not in ("true", "false"):
            raise CanDiffError(
                "%s: Extended column is %r, expected true or false"
                % (where, tokens[idx_ext])
            )
        extended = extended_token == "true"
        ident = validate_id(ident, extended, where, "hex")
        tx = False
        if idx_dir is not None and tokens[idx_dir].lower().startswith("t"):
            tx = True
        timestamp = float(parse_int_token(tokens[idx_time], "dec", "timestamp"))
        frames.append(Frame(timestamp / 1e6, ident, data, extended, tx))
    notes = [
        "SavvyCAN native (GVRET) CSV: timestamps are microseconds, identifiers "
        "and payload bytes are hexadecimal"
    ]
    return Capture(
        path=path, fmt="savvycan", frames=frames, id_base="hex", data_base="hex", notes=notes
    ).finish()


# --- SavvyCAN generic "ID,Data Bytes" CSV --------------------------------


def load_savvycan_generic(path: str) -> Capture:
    lines = _read_lines(path)
    frames = []
    data_seen = False
    for index, line in enumerate(lines, 1):
        if not line.strip():
            continue
        where = "%s:%d" % (path, index)
        if index == 1 and "id" in line.lower() and "data" in line.lower():
            continue
        tokens = _split_csv_line(line)
        if len(tokens) < 2:
            raise CanDiffError("%s: expected 'ID,DATA' but got %r" % (where, line))
        ident = parse_int_token(tokens[0], "hex", "identifier")
        byte_tokens = [tok for tok in re.split(r"[\s]+", tokens[1]) if tok]
        if len(byte_tokens) > 8:
            raise CanDiffError("%s: %d data bytes, more than 8" % (where, len(byte_tokens)))
        data = bytes(
            validate_byte(parse_int_token(tok, "hex", "payload byte"), where, "hex")
            for tok in byte_tokens
        )
        extended = ident > 0x7FF
        ident = validate_id(ident, extended, where, "hex")
        frames.append(Frame(float(index), ident, data, extended))
        data_seen = True
    if not data_seen:
        raise CanDiffError("%s: no frame rows found" % path)
    return Capture(
        path=path,
        fmt="savvycan-generic",
        frames=frames,
        id_base="hex",
        data_base="hex",
        has_timestamps=False,
        notes=[
            "SavvyCAN generic ID/Data CSV: hexadecimal identifiers and payload, "
            "and NO timestamps, so rates cannot be computed for this file"
        ],
    ).finish()


# --- candump --------------------------------------------------------------


CANDUMP_LINE = re.compile(
    r"^\(\s*(?P<ts>[0-9]+(?:\.[0-9]+)?)\s*\)\s+(?P<bus>\S+)\s+(?P<body>\S+)\s*$"
)


def load_candump(path: str) -> Capture:
    lines = _read_lines(path)
    frames = []
    for index, line in enumerate(lines, 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        where = "%s:%d" % (path, index)
        match = CANDUMP_LINE.match(line.strip())
        if not match:
            raise CanDiffError(
                "%s: not a candump line, expected '(timestamp) interface ID#DATA': %r"
                % (where, line)
            )
        body = match.group("body")
        if "##" in body:
            raise CanDiffError(
                "%s: '##' marks a CAN FD frame; only classic CAN is supported" % where
            )
        if "#" not in body:
            raise CanDiffError("%s: frame %r has no '#' separator" % (where, body))
        id_part, data_part = body.split("#", 1)
        id_text = id_part
        if id_text.lower().startswith("0x"):
            id_text = id_text[2:]
        extended = len(id_text) > 3 or int(id_text, 16) > 0x7FF
        ident = parse_int_token(id_text, "hex", "identifier")
        ident = validate_id(ident, extended, where, "hex")
        if data_part.upper().startswith("R"):
            data = b""
        else:
            if len(data_part) % 2 != 0:
                raise CanDiffError(
                    "%s: payload %r has an odd number of hex digits" % (where, data_part)
                )
            data = bytes(
                validate_byte(int(data_part[i:i + 2], 16), where, "hex")
                for i in range(0, len(data_part), 2)
            )
        if len(data) > 8:
            raise CanDiffError("%s: %d data bytes, more than 8" % (where, len(data)))
        frames.append(Frame(float(match.group("ts")), ident, data, extended))
    notes = [
        "candump: timestamps in seconds, identifiers and payload hexadecimal"
    ]
    return Capture(
        path=path, fmt="candump", frames=frames, id_base="hex", data_base="hex", notes=notes
    ).finish()


# --- PCAN .trc ------------------------------------------------------------


PCAN_LINE = re.compile(
    r"^\s*\d+\s*\)\s+(?P<ts>[0-9]+(?:\.[0-9]+)?)\s+(?P<dir>Rx|Tx)\s+"
    r"(?P<id>[0-9A-Fa-f]+)\s*(?P<ext>x)?\s+(?P<dlc>\d+)\s*(?P<data>.*)$"
)


def load_pcan(path: str) -> Capture:
    lines = _read_lines(path)
    frames = []
    for index, line in enumerate(lines, 1):
        if not line.strip() or line.lstrip().startswith(";"):
            continue
        where = "%s:%d" % (path, index)
        match = PCAN_LINE.match(line)
        if not match:
            raise CanDiffError(
                "%s: not a PCAN .trc frame line, expected 'N) ms ID Rx DLC bytes': %r"
                % (where, line)
            )
        id_text = match.group("id")
        # PCAN-View writes standard identifiers zero-padded to 4 hex digits
        # ("0251") and 29-bit identifiers to 8 ("18DAF110"), so width is the
        # discriminator; an explicit 'x' marker wins when present.
        extended = (
            match.group("ext") is not None
            or len(id_text) > 4
            or int(id_text, 16) > 0x7FF
        )
        ident = validate_id(
            parse_int_token(id_text, "hex", "identifier"), extended, where, "hex"
        )
        dlc = int(match.group("dlc"))
        if dlc > 8:
            raise CanDiffError("%s: DLC %d exceeds 8" % (where, dlc))
        byte_tokens = match.group("data").split()
        if len(byte_tokens) != dlc:
            raise CanDiffError(
                "%s: DLC says %d bytes but %d are present"
                % (where, dlc, len(byte_tokens))
            )
        data = bytes(
            validate_byte(parse_int_token(tok, "hex", "payload byte"), where, "hex")
            for tok in byte_tokens
        )
        # PCAN writes the time offset in milliseconds.
        frames.append(
            Frame(
                float(match.group("ts")) / 1000.0,
                ident,
                data,
                extended,
                match.group("dir") == "Tx",
            )
        )
    notes = ["PCAN .trc: timestamps in milliseconds, identifiers and payload hexadecimal"]
    return Capture(
        path=path, fmt="pcan", frames=frames, id_base="hex", data_base="hex", notes=notes
    ).finish()


# --- CARBUS Analyzer .trc -------------------------------------------------


CARBUS_HEADER = re.compile(r"^@\s*TEXT\s*@\s*(?P<version>\d+)\s*@", re.IGNORECASE)


def load_carbus(path: str) -> Capture:
    lines = _read_lines(path)
    if not lines:
        raise CanDiffError("%s: file is empty" % path)
    match = CARBUS_HEADER.match(lines[0].strip())
    if not match:
        raise CanDiffError(
            "%s: first line %r is not a CARBUS Analyzer '@ TEXT @ <version> @' header"
            % (path, lines[0])
        )
    version = int(match.group("version"))
    if version not in (2, 3):
        raise CanDiffError(
            "%s: CARBUS version %d is not handled (only 2 and 3 are)"
            % (path, version)
        )
    frames = []
    minute_count = 0
    previous = 0.0
    for index, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        where = "%s:%d" % (path, index)
        tokens = line.split()
        if len(tokens) < 5:
            raise CanDiffError("%s: too few fields in %r" % (where, line))
        clock = tokens[0].split(",")
        if len(clock) != 2:
            raise CanDiffError(
                "%s: timestamp %r is not 'seconds,fraction'" % (where, tokens[0])
            )
        whole = int(clock[0])
        frac = int(clock[1])
        if version == 2:
            stamp = whole + frac / 1000.0
        else:
            stamp = whole + frac / 1000000.0
        stamp += minute_count * 60.0
        # The seconds field wraps every minute; a large backwards jump is a wrap.
        if stamp + 0.010 < previous:
            minute_count += 1
            stamp += 60.0
        previous = stamp
        id_text = tokens[3]
        ident = parse_int_token(id_text, "hex", "identifier")
        extended = len(id_text) > 3 or ident > 0x7FF
        ident = validate_id(ident, extended, where, "hex")
        dlc = parse_int_token(tokens[4], "hex", "DLC")
        if dlc > 8:
            raise CanDiffError("%s: DLC %d exceeds 8" % (where, dlc))
        byte_tokens = tokens[5:5 + dlc]
        if len(byte_tokens) != dlc:
            raise CanDiffError(
                "%s: DLC says %d bytes but %d are present" % (where, dlc, len(byte_tokens))
            )
        data = bytes(
            validate_byte(parse_int_token(tok, "hex", "payload byte"), where, "hex")
            for tok in byte_tokens
        )
        frames.append(Frame(stamp, ident, data, extended))
    notes = [
        "CARBUS Analyzer .trc version %d: timestamps in seconds, identifiers and "
        "payload hexadecimal, seconds field wraps every minute" % version
    ]
    return Capture(
        path=path, fmt="carbus", frames=frames, id_base="hex", data_base="hex", notes=notes
    ).finish()


# --- generic CSV with an explicit column map ------------------------------


@dataclass
class CsvMap:
    time: int | None = None
    id: int = 0
    data: int | None = None
    dlc: int | None = None
    extended: int | None = None
    id_base: str = "hex"
    data_base: str = "hex"
    data_sep: str | None = None
    time_unit: str = "s"
    header: bool | None = None


def parse_csv_map(spec: str) -> CsvMap:
    """Parse --csv-map time=0,id=1,data=2,dlc=3[,ext=4] plus modifiers."""
    mapping = CsvMap()
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "=" not in chunk:
            raise CanDiffError(
                "--csv-map chunk %r is not key=value (keys: time, id, data, dlc, "
                "ext, id_base, data_base, data_sep, time_unit, header)" % chunk
            )
        key, value = chunk.split("=", 1)
        key = key.strip().lower()
        value = value.strip()
        if key in ("time", "id", "data", "dlc", "ext"):
            try:
                column = int(value)
            except ValueError:
                raise CanDiffError(
                    "--csv-map %s=%r must be a 0-based column index or a header name"
                    % (key, value)
                )
            if column < 0:
                raise CanDiffError("--csv-map %s column cannot be negative" % key)
            if key == "time":
                mapping.time = column
            elif key == "id":
                mapping.id = column
            elif key == "data":
                mapping.data = column
            elif key == "dlc":
                mapping.dlc = column
            else:
                mapping.extended = column
        elif key == "id_base":
            if value not in ("hex", "dec"):
                raise CanDiffError("--csv-map id_base must be hex or dec")
            mapping.id_base = value
        elif key == "data_base":
            if value not in ("hex", "dec"):
                raise CanDiffError("--csv-map data_base must be hex or dec")
            mapping.data_base = value
        elif key == "data_sep":
            mapping.data_sep = value
        elif key == "time_unit":
            if value not in ("s", "ms", "us"):
                raise CanDiffError("--csv-map time_unit must be s, ms or us")
            mapping.time_unit = value
        elif key == "header":
            mapping.header = value.lower() in ("1", "true", "yes", "on")
        else:
            raise CanDiffError("--csv-map does not know the key %r" % key)
    if mapping.data is None:
        raise CanDiffError(
            "--csv-map needs a data= column. Without a payload column the tool can "
            "only see identifiers and cannot do byte analysis. SavvyCAN's "
            "'Save Decoded Frames CSV' has NO payload column - use "
            "'Save Frames' with the 'GVRET Logs (*.csv)' filter instead."
        )
    return mapping


def load_csv(path: str, mapping: CsvMap) -> Capture:
    lines = _read_lines(path)
    if not lines:
        raise CanDiffError("%s: file is empty" % path)
    columns = None
    start = 0
    header = mapping.header
    first = _split_csv_line(lines[0])
    if header is None:
        # A header row is the only case where the id column is not numeric.
        try:
            parse_int_token(first[mapping.id], mapping.id_base, "identifier")
            header = False
        except (CanDiffError, IndexError):
            header = True
    if header:
        columns = [name.lower() for name in first]
        start = 1

    def resolve(index, name):
        if index is None:
            return None
        if index < len(first) and not header:
            return index
        if index < len(columns):
            return index
        raise CanDiffError(
            "%s: column %d for %s does not exist (row has %d columns)"
            % (path, index, name, len(first))
        )

    idx_time = resolve(mapping.time, "time")
    idx_id = resolve(mapping.id, "id")
    idx_data = resolve(mapping.data, "data")
    idx_dlc = resolve(mapping.dlc, "dlc")
    idx_ext = resolve(mapping.extended, "ext")
    unit = {"s": 1.0, "ms": 1e-3, "us": 1e-6}[mapping.time_unit]
    frames = []
    for index, line in enumerate(lines[start:], start + 1):
        if not line.strip():
            continue
        where = "%s:%d" % (path, index)
        tokens = _split_csv_line(line)
        if len(tokens) <= max(idx_id, idx_data):
            raise CanDiffError("%s: too few columns: %r" % (where, line))
        ident = parse_int_token(tokens[idx_id], mapping.id_base, "identifier")
        raw = tokens[idx_data]
        if mapping.data_sep:
            byte_tokens = [tok for tok in raw.split(mapping.data_sep) if tok]
        else:
            byte_tokens = [tok for tok in re.split(r"[\s]+", raw) if tok]
            if len(byte_tokens) == 1 and len(byte_tokens[0]) > 2:
                # A single unseparated run like "2000141E" is still unambiguous.
                blob = byte_tokens[0]
                if len(blob) % 2:
                    raise CanDiffError(
                        "%s: payload %r has an odd number of digits" % (where, blob)
                    )
                byte_tokens = [blob[i:i + 2] for i in range(0, len(blob), 2)]
        data = bytes(
            validate_byte(
                parse_int_token(tok, mapping.data_base, "payload byte"),
                where,
                mapping.data_base,
            )
            for tok in byte_tokens
        )
        if idx_dlc is not None:
            declared = parse_int_token(tokens[idx_dlc], "dec", "DLC")
            if declared != len(data):
                raise CanDiffError(
                    "%s: DLC column says %d but the data column holds %d bytes"
                    % (where, declared, len(data))
                )
        if len(data) > 8:
            raise CanDiffError("%s: %d data bytes, more than 8" % (where, len(data)))
        if idx_ext is not None:
            flag = tokens[idx_ext].strip().lower()
            if flag not in ("true", "false", "1", "0"):
                raise CanDiffError("%s: ext column %r is not a boolean" % (where, flag))
            extended = flag in ("true", "1")
        else:
            extended = ident > 0x7FF
        ident = validate_id(ident, extended, where, mapping.id_base)
        if idx_time is None:
            stamp = float(index)
            has_time = False
        else:
            stamp = parse_time_token(tokens[idx_time], "timestamp") * unit
            has_time = True
        frames.append(Frame(stamp, ident, data, extended))
    capture = Capture(
        path=path,
        fmt="csv",
        frames=frames,
        id_base=mapping.id_base,
        data_base=mapping.data_base,
        has_timestamps=idx_time is not None,
        notes=[
            "mapped CSV: id column %d (%s), data column %d (%s), time column %s"
            % (
                idx_id,
                mapping.id_base,
                idx_data,
                mapping.data_base,
                "none" if idx_time is None else str(idx_time),
            )
        ],
    )
    return capture.finish()


# --------------------------------------------------------------------------
# Format detection
# --------------------------------------------------------------------------


def detect_format(path: str) -> list:
    """Return every format whose signature matches, most specific first."""
    head = _head(path, 60)
    candidates = []

    busmaster = False
    for line in head:
        upper = line.strip().upper()
        if upper.startswith("***BUSMASTER") or upper.startswith("***<TIME>"):
            busmaster = True
            break
    if busmaster:
        candidates.append("busmaster")

    if head and CARBUS_HEADER.match(head[0].strip()):
        candidates.append("carbus")

    pcan = False
    if head and head[0].lstrip().startswith(";"):
        for line in head:
            if PCAN_LINE.match(line):
                pcan = True
                break
    if pcan:
        candidates.append("pcan")

    for line in head:
        if not line.strip():
            continue
        if _looks_like_savvycan_native(_split_csv_line(line)):
            candidates.append("savvycan")
        break

    for line in head:
        if not line.strip():
            continue
        lowered = line.lower()
        if lowered.startswith("id,") and "data" in lowered:
            candidates.append("savvycan-generic")
        break

    for line in head:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if CANDUMP_LINE.match(line.strip()) and "#" in line:
            candidates.append("candump")
        break

    # "savvycan-generic" and "csv" share a shape; the generic reader is the
    # specific one, so drop the alias when both would fire.
    seen = []
    for name in candidates:
        if name not in seen:
            seen.append(name)
    return seen


def load_capture(path: str, fmt: str = "auto", mapping: CsvMap | None = None) -> Capture:
    if not os.path.exists(path):
        raise CanDiffError("no such file: %s" % path)
    if fmt == "auto":
        found = detect_format(path)
        if not found:
            raise CanDiffError(
                "%s: could not identify the format. Supported formats: %s. Pass "
                "--format to name it, or --format csv --csv-map to describe the "
                "columns yourself."
                % (path, ", ".join(SUPPORTED_FORMATS))
            )
        if len(found) > 1:
            raise CanDiffError(
                "%s: matches more than one format (%s). Refusing to guess. Pass "
                "--format with the one you know is right."
                % (path, ", ".join(found))
            )
        fmt = found[0]
    if fmt == "csv":
        if mapping is None:
            raise CanDiffError(
                "--format csv needs --csv-map to name the id/data/time columns"
            )
        return load_csv(path, mapping)
    if fmt == "busmaster":
        return load_busmaster(path)
    if fmt == "savvycan":
        return load_savvycan(path)
    if fmt == "savvycan-generic":
        return load_savvycan_generic(path)
    if fmt == "candump":
        return load_candump(path)
    if fmt == "pcan":
        return load_pcan(path)
    if fmt == "carbus":
        return load_carbus(path)
    raise CanDiffError("unknown format %r" % fmt)


# --------------------------------------------------------------------------
# DBC parsing (expected identifier set)
# --------------------------------------------------------------------------


DBC_BO = re.compile(r"^BO_\s+(?P<id>\d+)\s+(?P<name>\w+)\s*:\s*(?P<dlc>\d+)\s*(?P<tx>\S*)")
DBC_SG = re.compile(r"^\s*SG_\s+(?P<name>\w+)")


def load_dbc(path: str) -> dict:
    """Return {id: {"name":..., "dlc":..., "signals": [...]}}.

    DBC 'BO_' identifiers are DECIMAL by definition of the format, with bit 31
    set for 29-bit identifiers. They are converted to integers here so that a
    'BO_ 352' is 0x160 and not 352 decimal read as hex.
    """
    if not os.path.exists(path):
        raise CanDiffError("no such DBC file: %s" % path)
    messages = {}
    current = None
    for line in _read_lines(path):
        match = DBC_BO.match(line)
        if match:
            raw = int(match.group("id"))
            extended = bool(raw & 0x80000000)
            ident = raw & 0x1FFFFFFF if extended else raw
            current = {
                "name": match.group("name"),
                "dlc": int(match.group("dlc")),
                "signals": [],
                "extended": extended,
            }
            messages[ident] = current
            continue
        if current is not None:
            sig = DBC_SG.match(line)
            if sig:
                current["signals"].append(sig.group("name"))
    if not messages:
        raise CanDiffError("%s: no 'BO_' message definitions found" % path)
    return messages


# --------------------------------------------------------------------------
# Summaries
# --------------------------------------------------------------------------


def summarise(capture: Capture) -> list:
    grouped = {}
    for frame in capture.frames:
        grouped.setdefault(frame.id, []).append(frame)
    rows = []
    for ident in sorted(grouped):
        frames = grouped[ident]
        count = len(frames)
        dlc_values = sorted({len(f.data) for f in frames})
        max_dlc = max(dlc_values)
        distinct = len({f.data for f in frames})
        byte_stats = []
        for index in range(max_dlc):
            values = [f.data[index] for f in frames if len(f.data) > index]
            if not values:
                continue
            byte_stats.append(
                {
                    "index": index,
                    "min": min(values),
                    "max": max(values),
                    "distinct": len(set(values)),
                    "changed": min(values) != max(values),
                }
            )
        rate = None
        rate_local = None
        if capture.has_timestamps and capture.span > 0:
            rate = count / capture.span
        if capture.has_timestamps and count > 1:
            gap = frames[-1].t - frames[0].t
            if gap > 0:
                rate_local = (count - 1) / gap
        rows.append(
            {
                "id": ident,
                "hex": fmt_id(ident, frames[0].extended),
                "extended": frames[0].extended,
                "count": count,
                "rate_hz": rate,
                "rate_hz_local": rate_local,
                "dlc": max_dlc,
                "dlc_values": dlc_values,
                "distinct_payloads": distinct,
                "tx_count": sum(1 for f in frames if f.tx),
                "bytes": byte_stats,
            }
        )
    return rows


def byte_range_text(stat: dict) -> str:
    if stat["min"] == stat["max"]:
        return str(stat["min"])
    return "%d-%d" % (stat["min"], stat["max"])


# --------------------------------------------------------------------------
# Window analysis
# --------------------------------------------------------------------------


WINDOW_SPEC = re.compile(
    r"^(?P<id>0[xX][0-9A-Fa-f]+|\d+):(?P<lo>\d+)(?:-(?P<hi>\d+))?$"
)


def parse_window_spec(spec: str):
    match = WINDOW_SPEC.match(spec.strip())
    if not match:
        raise CanDiffError(
            "--window %r is not ID:BYTE or ID:BYTE1-BYTE2, for example 0x284:5 or "
            "0x284:4-5. An id written with 0x is hexadecimal, otherwise it is "
            "decimal - the resolved id is echoed in the output." % spec
        )
    raw = match.group("id")
    ident = int(raw, 16) if raw.lower().startswith("0x") else int(raw, 10)
    lo = int(match.group("lo"))
    hi = int(match.group("hi")) if match.group("hi") else lo
    if hi < lo:
        raise CanDiffError("--window %r: byte range %d-%d is reversed" % (spec, lo, hi))
    if hi > 7:
        raise CanDiffError("--window %r: byte %d is beyond a classic CAN payload" % (spec, hi))
    return ident, lo, hi


def window_analysis(capture: Capture, ident: int, lo: int, hi: int, window_sec: float) -> dict:
    frames = [f for f in capture.frames if f.id == ident]
    width = hi - lo + 1
    result = {
        "id": ident,
        "hex": fmt_id(ident),
        "byte_from": lo,
        "byte_to": hi,
        "width_bytes": width,
        "window_sec": window_sec,
        "present": bool(frames),
    }
    if not frames:
        return result
    samples = [
        (f.t, int.from_bytes(f.data[lo:hi + 1], "big"))
        for f in frames
        if len(f.data) > hi
    ]
    if not samples:
        result["note"] = (
            "no frame of this id carries %d bytes, so bytes %d-%d do not exist here"
            % (hi + 1, lo, hi)
        )
        return result
    values = [value for _, value in samples]
    deltas = [values[i + 1] - values[i] for i in range(len(values) - 1)]
    reversals = sum(
        1
        for i in range(len(deltas) - 1)
        if deltas[i] != 0 and deltas[i + 1] != 0 and (deltas[i] > 0) != (deltas[i + 1] > 0)
    )
    result.update(
        {
            "count": len(samples),
            "min": min(values),
            "max": max(values),
            "first": values[0],
            "last": values[-1],
            "distinct": len(set(values)),
            "delta": max(values) - min(values),
            "moved": min(values) != max(values),
            "reversals": reversals,
            "monotonic_nondecreasing": all(d >= 0 for d in deltas),
            "monotonic_nonincreasing": all(d <= 0 for d in deltas),
        }
    )
    windows = []
    if capture.has_timestamps and window_sec > 0:
        span = max(capture.span, 1e-9)
        count_windows = max(1, int(math.ceil(span / window_sec)))
        for index in range(count_windows):
            start = index * window_sec
            end = start + window_sec
            chunk = [v for t, v in samples if start <= t < end]
            if not chunk:
                windows.append(
                    {
                        "index": index + 1,
                        "t_start": start,
                        "n": 0,
                        "min": None,
                        "max": None,
                        "mean": None,
                        "first": None,
                        "last": None,
                    }
                )
                continue
            windows.append(
                {
                    "index": index + 1,
                    "t_start": start,
                    "n": len(chunk),
                    "min": min(chunk),
                    "max": max(chunk),
                    "mean": sum(chunk) / len(chunk),
                    "first": chunk[0],
                    "last": chunk[-1],
                    "changed": min(chunk) != max(chunk),
                }
            )
    result["windows"] = windows
    return result


# --------------------------------------------------------------------------
# Expected sets and comparison
# --------------------------------------------------------------------------


def resolve_expectation(spec: str):
    """Return (label, ids dict or None, source, note)."""
    if spec is None or spec == "none":
        return ("none", None, "no expected set requested", "characterise only")
    if spec == "frontier":
        return ("frontier", dict(FRONTIER_IDS), FRONTIER_SOURCE, "")
    if spec == "titan":
        return ("titan", None, "2017 Titan A61 / VK56VD", TITAN_NOTE)
    if spec.startswith("dbc:"):
        path = spec[4:]
        messages = load_dbc(path)
        ids = {ident: message["name"] for ident, message in messages.items()}
        return (
            "dbc",
            ids,
            path,
            "DBC 'BO_' identifiers are decimal by the definition of the DBC "
            "format; they were converted to integers before comparison",
        )
    raise CanDiffError(
        "--expect %r is not one of frontier, titan, none, or dbc:<path>" % spec
    )


def compare_expected(rows: list, expected: dict, dbc: dict | None = None) -> dict:
    present = {row["id"]: row for row in rows}
    expected_ids = set(expected)
    capture_ids = set(present)
    missing = sorted(expected_ids - capture_ids)
    unexpected = sorted(capture_ids - expected_ids)
    matched = sorted(expected_ids & capture_ids)
    detail = []
    for ident in sorted(expected_ids | capture_ids):
        row = present.get(ident)
        name = expected.get(ident)
        entry = {
            "id": ident,
            "hex": fmt_id(ident),
            "expected": ident in expected_ids,
            "present": row is not None,
            "name": name,
        }
        if row is not None:
            entry.update(
                {
                    "count": row["count"],
                    "rate_hz": row["rate_hz"],
                    "dlc": row["dlc"],
                    "distinct_payloads": row["distinct_payloads"],
                    "bytes": row["bytes"],
                }
            )
        if dbc and ident in dbc:
            entry["dbc_dlc"] = dbc[ident]["dlc"]
            entry["signals"] = dbc[ident]["signals"]
            if row is not None and row["dlc"] != dbc[ident]["dlc"]:
                entry["dlc_mismatch"] = True
        detail.append(entry)
    return {
        "expected_count": len(expected_ids),
        "matched": len(matched),
        "missing": [{"id": i, "hex": fmt_id(i), "name": expected.get(i)} for i in missing],
        "unexpected": [{"id": i, "hex": fmt_id(i)} for i in unexpected],
        "detail": detail,
    }


def compare_captures(left: Capture, left_rows: list, right: Capture, right_rows: list) -> dict:
    left_map = {row["id"]: row for row in left_rows}
    right_map = {row["id"]: row for row in right_rows}
    only_left = sorted(set(left_map) - set(right_map))
    only_right = sorted(set(right_map) - set(left_map))
    common = sorted(set(left_map) & set(right_map))
    entries = []
    for ident in common:
        a = left_map[ident]
        b = right_map[ident]
        byte_diff = []
        for index in range(max(len(a["bytes"]), len(b["bytes"]))):
            sa = a["bytes"][index] if index < len(a["bytes"]) else None
            sb = b["bytes"][index] if index < len(b["bytes"]) else None
            if sa is None or sb is None:
                byte_diff.append(
                    {
                        "index": index,
                        "note": "byte exists in only one capture",
                    }
                )
                continue
            if sa["min"] != sb["min"] or sa["max"] != sb["max"]:
                byte_diff.append(
                    {
                        "index": index,
                        "left": [sa["min"], sa["max"]],
                        "right": [sb["min"], sb["max"]],
                    }
                )
        entries.append(
            {
                "id": ident,
                "hex": fmt_id(ident),
                "left_count": a["count"],
                "right_count": b["count"],
                "left_rate_hz": a["rate_hz"],
                "right_rate_hz": b["rate_hz"],
                "left_dlc": a["dlc"],
                "right_dlc": b["dlc"],
                "dlc_mismatch": a["dlc"] != b["dlc"],
                "left_distinct_payloads": a["distinct_payloads"],
                "right_distinct_payloads": b["distinct_payloads"],
                "byte_differences": byte_diff,
            }
        )
    return {
        "left": {
            "path": left.path,
            "format": left.fmt,
            "frames": len(left.frames),
            "ids": len(left_map),
            "span_s": left.span,
        },
        "right": {
            "path": right.path,
            "format": right.fmt,
            "frames": len(right.frames),
            "ids": len(right_map),
            "span_s": right.span,
        },
        "only_left": [{"id": i, "hex": fmt_id(i)} for i in only_left],
        "only_right": [{"id": i, "hex": fmt_id(i)} for i in only_right],
        "common": entries,
    }


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------


def _table(headers, rows, aligns=None) -> str:
    if not rows:
        return "  (nothing)\n"
    aligns = aligns or ["<"] * len(headers)
    widths = [len(h) for h in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(str(cell)))
    out = []
    out.append(
        "  "
        + "  ".join(
            ("{:" + aligns[i] + str(widths[i]) + "}").format(headers[i])
            for i in range(len(headers))
        )
    )
    out.append("  " + "  ".join("-" * widths[i] for i in range(len(headers))))
    for row in rows:
        out.append(
            "  "
            + "  ".join(
                ("{:" + aligns[i] + str(widths[i]) + "}").format(str(cell))
                for i, cell in enumerate(row)
            )
        )
    return "\n".join(out) + "\n"


def render_capture_header(capture: Capture) -> str:
    out = []
    out.append("== capture  %s" % capture.path)
    out.append(
        "   format   %s   id base %s   data base %s"
        % (capture.fmt, capture.id_base.upper(), capture.data_base.upper())
    )
    if capture.has_timestamps:
        out.append(
            "   frames   %d   ids %d   span %.3f s   rate %.1f frames/s"
            % (
                len(capture.frames),
                len({f.id for f in capture.frames}),
                capture.span,
                len(capture.frames) / capture.span if capture.span > 0 else 0.0,
            )
        )
    else:
        out.append(
            "   frames   %d   ids %d   span n/a (no timestamps in this format)"
            % (len(capture.frames), len({f.id for f in capture.frames}))
        )
    for note in capture.notes:
        out.append("   note     %s" % note)
    for warning in capture.warnings:
        out.append("   WARNING  %s" % warning)
    return "\n".join(out) + "\n"


def render_ids(rows: list, expected: dict | None, dbc: dict | None = None) -> str:
    headers = ["ID", "dec", "DLC", "frames", "Hz", "distinct", "byte min-max per index", "mark", "name"]
    table = []
    for row in rows:
        ranges = " ".join(byte_range_text(stat) for stat in row["bytes"])
        mark = ""
        if expected is not None:
            mark = "ok" if row["id"] in expected else "extra"
        name = ""
        if expected is not None and row["id"] in expected:
            name = expected[row["id"]] or ""
        if dbc and row["id"] in dbc:
            name = dbc[row["id"]]["name"]
        rate = "%.2f" % row["rate_hz"] if row["rate_hz"] is not None else "-"
        table.append(
            [
                row["hex"],
                str(row["id"]),
                str(row["dlc"]),
                str(row["count"]),
                rate,
                str(row["distinct_payloads"]),
                ranges,
                mark,
                name,
            ]
        )
    return _table(headers, table, ["<", ">", ">", ">", ">", ">", "<", "<", "<"])


def render_expectation(spec: str, label: str, source: str, note: str, result: dict | None, dbc: dict | None) -> str:
    out = []
    out.append("== expected set  %s" % spec)
    out.append("   source   %s" % source)
    if note:
        for line in note.split(". "):
            if line.strip():
                out.append("   note     %s" % line.strip().rstrip("."))
    if result is None:
        return "\n".join(out) + "\n"
    out.append(
        "   matched  %d of %d expected ids   missing %d   extra-in-capture %d"
        % (
            result["matched"],
            result["expected_count"],
            len(result["missing"]),
            len(result["unexpected"]),
        )
    )
    if result["missing"]:
        out.append("")
        out.append("   EXPECTED BUT ABSENT FROM CAPTURE")
        rows = []
        for item in result["missing"]:
            rows.append([item["hex"], str(item["id"]), item["name"] or ""])
        out.append(_table(["ID", "dec", "name"], rows, ["<", ">", "<"]).rstrip("\n"))
    if result["unexpected"]:
        out.append("")
        out.append("   PRESENT IN CAPTURE BUT NOT IN THE EXPECTED SET")
        present = {row["id"]: row for row in result["detail"] if row["present"]}
        rows = []
        for item in result["unexpected"]:
            row = present[item["id"]]
            rate = "%.2f" % row["rate_hz"] if row["rate_hz"] is not None else "-"
            rows.append([item["hex"], str(item["id"]), str(row["dlc"]), str(row["count"]), rate])
        out.append(_table(["ID", "dec", "DLC", "frames", "Hz"], rows, ["<", ">", ">", ">", ">"]).rstrip("\n"))
    mismatches = [entry for entry in result["detail"] if entry.get("dlc_mismatch")]
    if mismatches:
        out.append("")
        out.append("   DLC DISAGREES WITH THE DBC")
        rows = [
            [entry["hex"], str(entry["dlc"]), str(entry["dbc_dlc"])] for entry in mismatches
        ]
        out.append(_table(["ID", "capture DLC", "dbc DLC"], rows, ["<", ">", ">"]).rstrip("\n"))
    return "\n".join(out) + "\n"


def render_windows(windows: list) -> str:
    out = []
    for window in windows:
        out.append("== window analysis  id %s  bytes %d-%d (%d byte%s, big-endian)"
                   % (
                       window["hex"],
                       window["byte_from"],
                       window["byte_to"],
                       window["width_bytes"],
                       "" if window["width_bytes"] == 1 else "s",
                   ))
        if not window["present"]:
            out.append("   this id does not appear in the capture at all")
            out.append("")
            continue
        if "note" in window:
            out.append("   %s" % window["note"])
            out.append("")
            continue
        out.append(
            "   %d samples   range %d..%d   first %d   last %d   %d distinct"
            % (
                window["count"],
                window["min"],
                window["max"],
                window["first"],
                window["last"],
                window["distinct"],
            )
        )
        verdict = "MOVED" if window["moved"] else "did not change"
        out.append(
            "   %s   delta %d   reversals %d   %s"
            % (
                verdict,
                window["delta"],
                window["reversals"],
                "monotonic"
                if window["monotonic_nondecreasing"] or window["monotonic_nonincreasing"]
                else "not monotonic",
            )
        )
        if not window["moved"]:
            out.append(
                "   A field that never changes in a moving capture cannot confirm a "
                "scaling. If this is the field you wanted to validate, the capture "
                "did not exercise it."
            )
        if window["windows"]:
            rows = []
            for chunk in window["windows"]:
                if chunk["n"] == 0:
                    rows.append(
                        [chunk["index"], "%.3f" % chunk["t_start"], 0, "-", "-", "-", "-", "-"]
                    )
                else:
                    rows.append(
                        [
                            chunk["index"],
                            "%.3f" % chunk["t_start"],
                            chunk["n"],
                            chunk["min"],
                            chunk["max"],
                            "%.1f" % chunk["mean"],
                            chunk["first"],
                            chunk["last"],
                        ]
                    )
            out.append(
                _table(
                    ["win", "t_start", "n", "min", "max", "mean", "first", "last"],
                    rows,
                    [">", ">", ">", ">", ">", ">", ">", ">"],
                ).rstrip("\n")
            )
        out.append("")
    return "\n".join(out) + "\n"


def render_diff(diff: dict) -> str:
    out = []
    out.append("== diff  A=%s (%s, %d frames, %d ids, %.3f s)"
               % (
                   diff["left"]["path"],
                   diff["left"]["format"],
                   diff["left"]["frames"],
                   diff["left"]["ids"],
                   diff["left"]["span_s"],
               ))
    out.append("        B=%s (%s, %d frames, %d ids, %.3f s)"
               % (
                   diff["right"]["path"],
                   diff["right"]["format"],
                   diff["right"]["frames"],
                   diff["right"]["ids"],
                   diff["right"]["span_s"],
               ))
    out.append(
        "   shared ids %d   only in A %d   only in B %d"
        % (len(diff["common"]), len(diff["only_left"]), len(diff["only_right"]))
    )
    if diff["only_left"]:
        out.append("")
        out.append("   ONLY IN A (absent from B)")
        rows = [[item["hex"], str(item["id"])] for item in diff["only_left"]]
        out.append(_table(["ID", "dec"], rows, ["<", ">"]).rstrip("\n"))
    if diff["only_right"]:
        out.append("")
        out.append("   ONLY IN B (absent from A)")
        rows = [[item["hex"], str(item["id"])] for item in diff["only_right"]]
        out.append(_table(["ID", "dec"], rows, ["<", ">"]).rstrip("\n"))
    if diff["common"]:
        out.append("")
        out.append("   SHARED IDS")
        rows = []
        for entry in diff["common"]:
            a_rate = "%.2f" % entry["left_rate_hz"] if entry["left_rate_hz"] is not None else "-"
            b_rate = "%.2f" % entry["right_rate_hz"] if entry["right_rate_hz"] is not None else "-"
            flag = ""
            if entry["dlc_mismatch"]:
                flag = "DLC %d/%d" % (entry["left_dlc"], entry["right_dlc"])
            elif entry["byte_differences"]:
                flag = "bytes differ"
            rows.append(
                [
                    entry["hex"],
                    str(entry["left_count"]),
                    str(entry["right_count"]),
                    a_rate,
                    b_rate,
                    "%d/%d" % (entry["left_dlc"], entry["right_dlc"]),
                    flag,
                ]
            )
        out.append(
            _table(
                ["ID", "A frames", "B frames", "A Hz", "B Hz", "DLC A/B", "note"],
                rows,
                ["<", ">", ">", ">", ">", ">", "<"],
            ).rstrip("\n")
        )
    out.append("")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="can_diff.py",
        description=(
            "Normalise a CAN capture from SavvyCAN, candump, PCAN, CARBUS or "
            "BUSMASTER to integer identifiers, then characterise it and compare it "
            "against a reference identifier set."
        ),
        epilog=(
            "Identifiers are always normalised to integers before any comparison, "
            "because the 2017 Frontier BUSMASTER reference log writes its ids in "
            "decimal while SavvyCAN, candump, PCAN and DBC files write hex."
        ),
    )
    parser.add_argument("capture", help="capture file to analyse")
    parser.add_argument(
        "--format",
        default="auto",
        choices=("auto",) + SUPPORTED_FORMATS,
        help="file format; default auto-detects and refuses to guess if ambiguous",
    )
    parser.add_argument(
        "--csv-map",
        default=None,
        help=(
            "column map for --format csv, e.g. "
            "time=0,id=1,data=2,dlc=3,id_base=hex,data_base=hex,time_unit=s"
        ),
    )
    parser.add_argument(
        "--expect",
        default="none",
        help="frontier | titan | none | dbc:<path>",
    )
    parser.add_argument("--diff", default=None, metavar="OTHER", help="second capture to compare against")
    parser.add_argument(
        "--window",
        action="append",
        default=[],
        metavar="ID:BYTE[-BYTE]",
        help="moving-window analysis of one id and byte, repeatable (e.g. 0x284:5)",
    )
    parser.add_argument(
        "--window-sec",
        type=float,
        default=2.0,
        help="moving-window length in seconds (default 2.0)",
    )
    parser.add_argument("--json", action="store_true", help="emit JSON instead of tables")
    parser.add_argument("--quiet", action="store_true", help="suppress the per-id table")
    parser.add_argument("--version", action="version", version="can_diff.py " + __version__)
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        mapping = parse_csv_map(args.csv_map) if args.csv_map else None
        if args.window_sec <= 0:
            raise CanDiffError("--window-sec must be positive")
        windows_specs = [parse_window_spec(spec) for spec in args.window]

        capture = load_capture(args.capture, args.format, mapping)
        rows = summarise(capture)

        label, expected, source, note = resolve_expectation(args.expect)
        dbc = None
        if args.expect.startswith("dbc:"):
            dbc = load_dbc(args.expect[4:])
        result = compare_expected(rows, expected, dbc) if expected is not None else None

        windows = [
            window_analysis(capture, ident, lo, hi, args.window_sec)
            for ident, lo, hi in windows_specs
        ]

        diff = None
        if args.diff:
            other = load_capture(args.diff, "auto", mapping)
            other_rows = summarise(other)
            diff = compare_captures(capture, rows, other, other_rows)

        if args.json:
            payload = {
                "tool": "can_diff.py",
                "version": __version__,
                "capture": {
                    "path": capture.path,
                    "format": capture.fmt,
                    "id_base": capture.id_base,
                    "data_base": capture.data_base,
                    "frames": len(capture.frames),
                    "ids": len(rows),
                    "span_s": capture.span,
                    "has_timestamps": capture.has_timestamps,
                    "notes": capture.notes,
                    "warnings": capture.warnings,
                },
                "expect": {
                    "spec": args.expect,
                    "label": label,
                    "source": source,
                    "note": note,
                    "result": result,
                },
                "ids": rows,
                "windows": windows,
                "diff": diff,
            }
            json.dump(payload, sys.stdout, indent=2, sort_keys=False)
            sys.stdout.write("\n")
            return 0

        out = []
        out.append(render_capture_header(capture))
        if not args.quiet:
            out.append("== identifiers")
            out.append(render_ids(rows, expected, dbc))
        out.append(render_expectation(args.expect, label, source, note, result, dbc))
        if windows:
            out.append(render_windows(windows))
        if diff:
            out.append(render_diff(diff))
        sys.stdout.write("\n".join(out))
        return 0
    except CanDiffError as exc:
        sys.stderr.write("can_diff: error: %s\n" % exc)
        return 2
    except BrokenPipeError:
        return 0


if __name__ == "__main__":
    sys.exit(main())
