# Recording CAN on a 2017 Nissan with SavvyCAN, and diffing it against the reference sets

This directory holds one script and its tests. The script takes a CAN capture
from a Macchina/MRDIY tester running SavvyCAN, normalises it, and tells you which
identifiers you have that the reference data does not — and which the reference
data has that you did not see.

It is Python 3 standard library only. There is nothing to install.

```
can_diff/
├── can_diff.py           the tool
├── README.md             this file
└── tests/
    └── test_can_diff.py  43 tests, pytest or plain python3
```

---

## 1. The one thing that will silently ruin your comparison

**The 2017 Frontier reference log is written in DECIMAL. Your SavvyCAN export is
written in HEX.**

The reference log is a BUSMASTER capture, and its header carries the line
`***DEC***`. That line governs both the identifier field and the payload bytes.
Its identifiers are written as four-digit decimal, so a line reading `0852` is
identifier **2130** (`0x852`), not identifier `0x852` read as 2130 decimal — and
critically not `0x0852` read as hex, which is 2130 but as an *11-bit* value that
does not exist. **13 of the log's 31 identifier tokens exceed `0x7FF` when read
as hex**, which is the giveaway: no standard CAN frame can have such an id.

If you put a SavvyCAN hex export next to that log and compare the strings, every
single identifier mismatches. The tool would then report "31 expected ids missing,
31 unexpected ids present" and look like it had found something interesting.

`can_diff.py` normalises every identifier to an integer on load, so this cannot
happen. The loaders also refuse rather than guess:

- A standard frame whose id exceeds `0x7FF` is an **error**, with a message that
  names the decimal/hex trap.
- A BUSMASTER file whose header says neither `***HEX***` nor `***DEC***` is an
  **error**, because the base of every field would be ambiguous.
- A payload byte above 255 in a hex file is an **error**, with a hint that the
  file's bytes may be decimal.

There is a test that pins this down
(`test_decimal_log_versus_hex_export_zero_mismatches`): it feeds the tool the
real decimal log and a synthetic hex export of the same 31 identifiers, and
asserts **zero** ids are reported as missing in either direction.

---

## 2. Recording in SavvyCAN

### Bitrate: 500 kbps

Nissan's 2017 light-duty CAN is 500 kbps. The reference Frontier capture's own
header confirms it: `***CHANNEL 1 - Canary1 - 500000 bps***`.

**A wrong bitrate does not look like silence.** This is the trap that wastes an
afternoon. If you set 250 kbps on a 500 kbps bus you will see a wall of *error
frames* — SavvyCAN's bus status goes red, the error counters climb, and you may
still see occasional garbage frames. It looks like a wiring fault, a termination
fault, or a dead module. It is none of those; it is the wrong bitrate.

So: **if you see error frames rather than a clean stream, check the bitrate
first**, before you check anything else. Correct behaviour at 500 kbps is a
steady stream of frames and a clean bus status.

### Listen-only

Record in **listen-only** mode. You are observing a live vehicle bus that carries
the ABS, steering-angle and airbag units. A tester that transmits can, at worst,
inject a frame that a module acts on, and at best adds its own frames to your
capture and to the vehicle's own DTC counters.

- In SavvyCAN, connect to the Macchina/MRDIY interface and **do not enable any
  transmit or "send frame" function** during the capture.
- The reference Frontier log is itself a pure listen-only capture: **zero Tx
  frames, zero `0x7Ex` traffic**, which is also how we know no tester was
  present during it. Your capture should look the same — `Tx 0` in the summary
  the tool prints.
- Note the difference between "the bus is quiet" and "I am not connected". A
  capture with 0 frames and no error frames usually means the interface is not
  on the bus, not that the truck is asleep.

### What to record

The reference Frontier log is **near-stationary**: its fastest movement is a
Park→D→R→Park shuffle with ~3 ft moves, reaching **6.6 km/h ≈ 4.1 mph**. (An
earlier version of the research said 6.6 mph; that was a unit error, since
corrected.) That is enough to see the gear selector and the counters, and it is
**not enough to validate a wheel-speed scaling**, because the speed field barely
leaves zero.

The Xterra `.trc` files in the rusEFI repository *are* genuinely moving — the
1st-gear capture peaks at 36.31 raw in `0x280` bytes 4-5, i.e. 22.3 mph at the
documented 0.01 km/h per count. That is why they are the ones that settle
scalings.

So record two things if you can:

1. **A stationary capture** (ignition on, engine off; then idling). This gives you
   the constant frames, the wake-up behaviour, and a clean counter trace.
2. **A moving capture**, at a steady speed you can write down (say 25 mph in
   3rd gear), with a few seconds of stationary before and after. Note the speed,
   the gear and the rpm on paper. Without a label the moving data cannot
   validate a scaling — that is exactly the mistake the Xterra analysis had to
   correct.

---

## 3. Which export format to use, and why

SavvyCAN has several save paths and **only some of them keep the payload**.

| SavvyCAN menu item | What you get | Use it? |
|---|---|---|
| **Save Frames…** → `GVRET Logs (*.csv)` | `Time Stamp,ID,Extended,Dir,Bus,LEN,D1..D8`; timestamps in **microseconds**, id and bytes in **hex** | **Yes — this is the one.** |
| **Save Frames…** → `Generic ID/Data CSV (*.csv)` | `ID,Data Bytes` only, **no timestamps at all** | Only as a fallback; the tool cannot compute rates from it |
| **Save Frames…** → `Candump/Kayak (*.log)` | `(ts) vcan0 ID#DATA` | Yes, equivalent to the above in content |
| **Save Decoded Frames CSV** | One column per *decoded signal*, **no payload column at all** | **No.** It needs a DBC loaded, and it discards the raw bytes |
| **Save Decoded Frames** (text) | `Time: … ID: … Data Bytes: …` human-readable text | No |

**Use `Save Frames…` and pick the `GVRET Logs (*.csv)` filter.** The tool calls
this format `savvycan`. It keeps the raw payload, which is what every byte-level
analysis needs.

Do not use "Save Decoded Frames CSV" for this work. It writes one column per
signal from a loaded DBC, so the raw bytes are gone and the columns depend on
which DBC you happened to have open. If you point the tool at such a file it will
refuse and tell you why.

### If your export does not match any of these

Some SavvyCAN versions and some third-party tools write a slightly different CSV.
Rather than guess, describe the columns yourself:

```bash
python3 can_diff.py mycapture.csv --format csv \
    --csv-map time=0,id=1,data=2,dlc=3,id_base=hex,data_base=hex,time_unit=s
```

`--csv-map` keys: `time`, `id`, `data`, `dlc`, `ext` (0-based column indexes),
plus `id_base=hex|dec`, `data_base=hex|dec`, `data_sep=<char>`,
`time_unit=s|ms|us`, `header=1|0`.

`data=` is **mandatory**. Without a payload column the tool can only see
identifiers, and saying so is more useful than quietly producing half an
analysis.

---

## 4. The commands

### Characterise a capture against the Frontier reference set

```bash
python3 can_diff.py mycapture.csv --expect frontier
```

### Compare your capture against the DBC's message set, with signal names

```bash
python3 can_diff.py mycapture.csv --expect dbc:/tmp/fr2015.dbc
```

### Titan: characterise only, no expected set

There is **no reference capture of a 2017 Titan A61 / VK56VD in public**. So for
a Titan there is nothing to diff against, and the tool says so instead of
pretending:

```bash
python3 can_diff.py titan_capture.csv --expect titan
```

This still gives you the full identifier table, rates, DLCs, payload ranges and
window analysis. Every identifier it prints is new information.

### Diff two of your own captures

```bash
python3 can_diff.py titan_today.csv --diff titan_last_week.csv
```

### Check whether a wheel-speed field actually moved

```bash
python3 can_diff.py mycapture.csv --window 0x284:4-5 --window-sec 5
```

`--window ID:BYTE` (or `ID:BYTE1-BYTE2`, big-endian) is repeatable. An id written
with a `0x` prefix is hexadecimal; a bare number is decimal, and the resolved id
is echoed in the output so you can check it.

### Machine-readable output

```bash
python3 can_diff.py mycapture.csv --expect frontier --json > result.json
```

### On the two reference files

```bash
# the decimal BUSMASTER log: 31/31 expected ids matched
python3 can_diff.py /tmp/fr.log --expect frontier

# a moving Xterra PCAN capture against the 2015 Frontier DBC: 10 of 18
python3 can_diff.py /tmp/ref/driving-1st-gear-20mph-pcan.trc --expect dbc:/tmp/fr2015.dbc
```

To fetch the `.trc` reference used by the tests:

```bash
mkdir -p /tmp/ref && curl -sSL -o /tmp/ref/driving-1st-gear-20mph-pcan.trc \
  https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2011_Xterra/CAN-Nov-2022/driving-1st-gear-20mph-pcan.trc
```

---

## 5. How to read the output

### The capture header

```
== capture  mycapture.csv
   format   savvycan   id base HEX   data base HEX
   frames   41045   ids 29   span 22.456 s   rate 1827.8 frames/s
   note     SavvyCAN native (GVRET) CSV: timestamps are microseconds, ...
```

`id base` and `data base` are printed **on purpose**. They are how you confirm
the tool read your file the way you expected. A `DEC` here on a hex export, or
the reverse, is the decimal trap and the numbers below it are worthless.

### The identifier table

```
  ID      dec  DLC  frames      Hz  distinct  byte min-max per index        mark  name
  -----  ----  ---  ------  ------  --------  ----------------------------  ----  ----------------
  0x160   352    7    2359   97.64       721  47-73 3-244 0-255 0-20 ...    ok    THROTTLE
```

- **ID / dec** — the identifier as hex and as an integer. These are the same
  number; the pair is there so you can cross-check against any source.
- **DLC** — data length in bytes, taken as the maximum seen for that id.
- **frames** — how many frames of that id are in the capture.
- **Hz** — frames ÷ capture span. This is the honest whole-capture rate; it is
  slightly high for an id that only appears for part of the window.
- **distinct** — how many *different* payloads that id produced. **A low number
  is the single most useful diagnostic here.** `distinct 1` means the frame
  never changed: it carries a status flag, a constant, or a heartbeat, and there
  is no measurement in it to scale. `0x2DE` in the Frontier log is `distinct 1`
  across 2,415 frames.
- **byte min-max per index** — the observed range of each byte, space-separated
  by index. `0-255` means the byte is fully live (or is a counter); a single
  number means that byte was constant.
- **mark** — `ok` (in the expected set) or `extra` (not).
- **name** — the DBC or built-in name, when there is one. **These names are the
  DBC author's labels, not Nissan's.** The identifier set is measured; the names
  are a convenience.

### The expected-set block

```
   matched  31 of 31 expected ids   missing 0   extra-in-capture 0
```

Then two lists, and **both are the interesting result**:

- **EXPECTED BUT ABSENT FROM CAPTURE** — a module did not speak. Either the
  module is not fitted, it is asleep, it is on a different bus, or your capture
  was too short for its rate. On a Titan against the Frontier set this list will
  be large and that is expected, not a fault.
- **PRESENT IN CAPTURE BUT NOT IN THE EXPECTED SET** — traffic the reference data
  does not know about. On a 2017 Titan this is the entire point: it is the new
  information you are collecting.

### The window analysis

```
== window analysis  id 0x280  bytes 4-5 (2 bytes, big-endian)
   1122 samples   range 0..3631   first 0   last 519   658 distinct
   MOVED   delta 3631   reversals 289   not monotonic
```

This is what tells you whether a field you want to scale **actually moved**.

- **MOVED / did not change** — whether the value left its starting point at all.
- **delta** — max − min.
- **reversals** — how many times the value changed direction. A wheel speed
  rises and falls, so it reverses constantly. A counter only ever increases, so
  `reversals 0` plus a steady `delta` is the signature of a counter, not a
  measurement. This is how you tell `0x284` byte 6 (a mod-256 counter) from
  `0x284` bytes 4-5 (road speed).
- **monotonic** — true if the value never changed direction.
- The per-window table gives min/max/mean per `--window-sec` slice, so you can
  line a window up against the moment you noted a speed on paper.

If a field reports **did not change**, the tool prints a warning that the capture
did not exercise it. **A static field cannot confirm a scaling** — that is the
whole reason the 2017 Frontier reference log cannot validate wheel-speed
scalings, and why the moving Xterra captures exist.

### The diff block

```
== diff  A=mycapture.csv (savvycan, 41045 frames, 29 ids, 22.456 s)
        B=other.trc (pcan, 41045 frames, 29 ids, 22.456 s)
   shared ids 29   only in A 0   only in B 0
```

Then **ONLY IN A**, **ONLY IN B**, and a **SHARED IDS** table with per-id frame
counts, rates, DLC on each side, and a `note` column flagging `bytes differ` or a
DLC mismatch. Note that the two sides may be in *different formats* — that is
supported and is how you check a SavvyCAN export against a PCAN reference.

---

## 6. Supported formats

Auto-detected, and overridable with `--format`:

| `--format` | What it is | Notes |
|---|---|---|
| `savvycan` | SavvyCAN native / "GVRET" CSV | The one to use. Microsecond timestamps, hex |
| `savvycan-generic` | SavvyCAN `ID,Data Bytes` CSV | No timestamps, so no rates |
| `candump` | `(ts) can0 ID#DATA` | Also what SavvyCAN writes for "Candump/Kayak" |
| `pcan` | PCAN-View `.trc` | Millisecond offsets; standard ids are zero-padded to 4 digits |
| `carbus` | CARBUS Analyzer `.trc` | **Also uses the `.trc` extension.** Seconds wrap every minute |
| `busmaster` | BUSMASTER `.log` | Honours `***DEC***` / `***HEX***` for ids *and* bytes |
| `csv` | anything else | Requires `--csv-map` |

**The two `.trc` dialects are the trap here.** The rusEFI Xterra folder contains
both. `CAN-Nov-2022/*.trc` are PCAN-View (`;$FILEVERSION` header, `N) ms ID Rx
DLC bytes`). `2011-nissan-CAN-June-2021/*.trc` are CARBUS Analyzer (`@ TEXT @ 3 @
64 @ ...` header, tab-separated, `ss,ffffff ch 0004 ID DLC bytes`). They share an
extension and nothing else. The tool detects which is which from the first line
and will not guess if a file looks like neither.

Auto-detection **refuses to choose** when a file matches more than one format.
Pass `--format` and it will use exactly what you named.

### What is not supported

- **CAN FD** and **FlexRay** frames. Both are rejected explicitly rather than
  truncated to 8 bytes.
- **Binary GVRET / `.gvret`** files. SavvyCAN's binary log is not parsed; export
  to CSV instead.
- **`BLF`, `MDF`, `TRACE` (Vector)** and the other binary loggers SavvyCAN can
  read. Export to one of the text formats above.
- **J1939 / 29-bit multi-packet reassembly.** 29-bit frames parse fine as single
  frames, but ISO-TP multi-frame payloads are not reassembled.
- **DBC signal decoding.** The tool reads `BO_` lines for the expected id set and
  signal *names*, and reads DLCs to flag a mismatch. It does not evaluate
  `SG_` bit layouts — the window analysis is what you use to check a scaling by
  hand.

---

## 7. Running the tests

Both of these work; neither needs anything beyond the standard library, and the
plain `python3` path is the fallback when pytest is not installed:

```bash
python3 -m pytest tests/test_can_diff.py     # 43 tests
python3 tests/test_can_diff.py               # same, via unittest
```

The `.trc` and decimal-log tests **skip themselves** if the reference files are
not present, so the suite passes on a clean checkout. Fetch them first to run
everything:

```bash
curl -sSL -o /tmp/fr.log \
  https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log
mkdir -p /tmp/ref && curl -sSL -o /tmp/ref/driving-1st-gear-20mph-pcan.trc \
  https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2011_Xterra/CAN-Nov-2022/driving-1st-gear-20mph-pcan.trc
```

The suite covers:

- **the decimal/hex regression** — the decimal log against a synthetic hex export
  of the same ids, asserting zero mismatches both ways, plus a test that reading
  the decimal log as hex is *refused* rather than silently wrong;
- **the real PCAN `.trc`** — 41,045 frames, 29 ids, 22.456 s span, standard ids
  not marked extended, and the documented `0x280` speed scaling (peak 36.31 raw
  ≈ 22.3 mph);
- **the real CARBUS `.trc`** — the other dialect behind the same extension,
  CR-only line endings, and the frame count checked against the file's own
  header (15,524);
- **a synthetic round-trip through every format** — the same four frames written
  as SavvyCAN native, SavvyCAN generic, candump, PCAN, CARBUS, BUSMASTER hex and
  BUSMASTER decimal, all read back to identical integers and payloads;
- **refusals** — unknown format, BUSMASTER with no base marker, CAN FD, a decoded
  CSV with no payload column, an id above `0x7FF` in a standard frame, a payload
  byte above 255, a bad `--window` spec;
- **analysis behaviour** — rates, a moving field versus a static one, an absent
  id, Titan's no-expected-set mode, and both directions of the expected-set diff.

---

## 8. Sources for the reference data

- **Frontier identifier set**: `docs/2017-frontier-vq40de-can-addresses.md` §4.2,
  31 ids measured from the rusEFI `2017_Frontier_FWD.log` (BUSMASTER 3.2.2,
  500000 bps, 36,649 frames over 24.16 s, all standard 11-bit, zero Tx).
- **2015 Frontier DBC**: `nissan_frontier_2015_candidate.dbc` from
  `alldogsoffroad/NissanDBCFilez`, 18 messages, tested on a 2015 Frontier. Its 18
  messages match the 2017 log's decimal ids with zero misses and zero false
  positives — which is the second independent confirmation that the log is
  decimal.
- **Xterra moving captures**: `rusefi/rusefi_documentation`, `OEM-Docs/Nissan/
  2011_Xterra/CAN-Nov-2022/` (ten labelled PCAN `.trc`) and
  `2011-nissan-CAN-June-2021/` (six stationary CARBUS `.trc`).
- **Titan**: `docs/2017-titan-vk56-can-protocols.md`. **No raw CAN capture of a
  2017 Titan exists in public** — no identifier list, no bitrate confirmation, no
  counter map. 500 kbps and 11-bit are inferred from the same-generation
  Frontier, and the tool's `--expect titan` mode is characterise-only for exactly
  that reason.

Formats were taken from SavvyCAN's own source (`framefileio.cpp`,
`utility.h`) rather than from memory, because the `.trc` extension covering two
different dialects is not documented anywhere obvious.
