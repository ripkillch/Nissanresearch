---
cursor:
  subagentId: "bc-5434a8e1-a9b4-5b51-878a-ad0623909d9a"
---

# can_diff: CAN capture diff tool — build report

Deliverable: `/cursor/stores/self/tools/can_diff/` (three files, stdlib only).
Nothing under `docs/` or `internal/` was modified.

## What shipped

| File | Lines | Purpose |
|---|---|---|
| `/cursor/stores/self/tools/can_diff/can_diff.py` | 1802 | the tool |
| `/cursor/stores/self/tools/can_diff/README.md` | 428 | method guide |
| `/cursor/stores/self/tools/can_diff/tests/test_can_diff.py` | 764 | 43 tests |

`python3 -m pytest` → 43 passed. Plain `python3 tests/test_can_diff.py` → OK.
Both verified. No third-party imports in the tool.

## The decimal trap — how it is closed

Three layers, not one:

1. **Normalisation.** Every loader converts ids to integers on read. BUSMASTER
   honours `***DEC***`/`***HEX***` for *both* the id field and the payload bytes
   (verified independently: data tokens are 0–255, none begin 8/9, and the
   resulting byte ranges reproduce §4.2's table exactly).
2. **Refusal.** A standard frame whose id exceeds `0x7FF` is a hard error whose
   message names the trap. A BUSMASTER file with neither base marker is a hard
   error — the base is settled *before* any frame is parsed, so the error is
   about ambiguity and not about a downstream byte overflow.
3. **Regression test.** `test_decimal_log_versus_hex_export_zero_mismatches`
   feeds the real `/tmp/fr.log` and a synthetic SavvyCAN hex export of the same
   31 ids through `--diff`, and asserts `only_left == []` and
   `only_right == []` with 31 shared. A companion test asserts that reading the
   decimal log through a hex reader exits non-zero.

## Verified against the real files

- `/tmp/fr.log --expect frontier` → **31/31 matched, 0 missing, 0 extra**. All
  31 per-byte ranges reproduce `docs/2017-frontier-vq40de-can-addresses.md` §4.2
  digit for digit (spot-checked: `0x160` `47-73 3-244 0-255 0-20 0-200 235-255
  32-240`; `0x2DE` `0 0 0 0 0 0 21 204`; `0x280` `2 97-178 0 0 0-2 0-255
  55-102 0`).
- PCAN `.trc` (`driving-1st-gear-20mph-pcan.trc`) → 41,045 frames, 29 ids,
  22.456 s. `--expect dbc:/tmp/fr2015.dbc` → **10 of 18 matched**, the 8 absent
  being the powertrain ids (Xterra's PCM framing differs). `0x280` bytes 4-5
  peaks at 36.31 raw = 22.3 mph, matching the doc's independently derived p90 of
  35.8, and `0x284`/`0x280` bytes 4-5 ratio lands at the documented ~0.967.
- CARBUS `.trc` (`j_idle-revving.trc`) → 15,524 frames, exactly the count in its
  own header, span 8.487 s vs 8.484 stated.

## Two format findings worth keeping

1. **`.trc` is two dialects.** `CAN-Nov-2022/*.trc` are PCAN-View;
   `2011-nissan-CAN-June-2021/*.trc` are **CARBUS Analyzer** (`@ TEXT @ 3 @`
   header, tab-separated) despite the identical extension. The June-2021 files
   are also **CR-only** (zero LF bytes), which defeats naive `readline()` loops.
   Both dialects are supported and both are tested against real files.
2. **PCAN-View zero-pads standard ids to four digits** (`0251`). Treating width
   as the extended-frame discriminator marks every frame extended. Caught by the
   real file, fixed, and pinned by
   `test_standard_ids_are_not_marked_extended`.

Also caught by a real payload during testing: `0xFD` as a *data byte* was being
mistaken for SavvyCAN's CAN-FD marker. The marker is only read in the column
after the data. Regression test added.

## "13 of 31" — worth correcting upstream

The task brief, the README I wrote initially, and the tool's own error message all
said 13 of 31 *ids* exceed `0x7FF`. That is arithmetically impossible: all 31 real
ids are ≤ `0x6E2`. The 13 are the decimal **tokens read as hex** (`0852` → 0x852,
`1057` → 0x1057, `1361`, `1376`, `1408`, `1477`, `1549`, `1573`, `1762`, `0853`,
`0856`, `0861`, `0901`). Verified directly against the file. The tool, README and
tests now state it correctly. `docs/2017-frontier-vq40de-can-addresses.md` §4.2
already words it correctly ("13 of the 31 ID tokens are impossible as 11-bit
hex"), so no doc change is needed — just don't propagate the id reading.

## Formats not supported (stated in the README)

CAN FD, FlexRay, binary GVRET `.gvret`, BLF/MDF/Vector TRACE, ISO-TP multi-frame
reassembly, and DBC `SG_` signal decoding (the DBC is read for the id set, names
and DLC only; `--window` is the substitute for checking a scaling by hand).

## Near-stationary caveat

The README states the Frontier reference log is near-stationary and **6.6 km/h ≈
4.1 mph**, not 6.6 mph — following `docs/xterra-moving-capture-analysis.md` §4.1,
which corrects the earlier unit error. The brief's "6.6 mph" is the superseded
figure.
