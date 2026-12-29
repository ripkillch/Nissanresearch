# Session summary — 2017 Nissan Frontier D40 / Titan A61 ECU research

A record of what was researched, what was concluded, what was corrected, and what remains open.
Written at the end of the session; the reports themselves are the deliverables, this is the map.

---

## 1. What was asked, in order

| # | Request | Outcome |
|---|---|---|
| 1 | Sourced technical report on the 2017 Titan VK56VD ECU, mirroring an existing Frontier report's structure | `docs/2017-titan-vk56-ecu.md` |
| 2 | Look at CAN bus and communication protocols for the 2017 Frontier D40 VQ40DE, with specifics and addresses | `docs/2017-frontier-vq40de-can-addresses.md` |
| 3 | CAN bus and protocols for the 2017 Titan VK56VD, as a new document | `docs/2017-titan-vk56-can-protocols.md` |
| 4 | BCM connections on both vehicles | `docs/2017-frontier-d40-bcm-connections.md`, `docs/2017-titan-a61-bcm-connections.md` |
| 5 | Save all `.md` files into a "grok" folder on the desktop | `~/Desktop/grok/` (created; neither it nor `Desktop` existed) |
| 6 | "Use my GitHub" | Pushed to `github.com/ripkillch/Nissanresearch` after auth |
| 7 | More in-depth research now that GitHub was authenticated | GitHub code-search sweep; found the decimal/hex error (§4) |
| 8 | Diff tooling for the user's own SavvyCAN captures | `tools/can_diff/` |
| 9 | Bring up all files and summarise the chat | This document |

---

## 2. Deliverables

### Research documents (`docs/`, 9 files, ~570 KB)

| File | Bytes | Lines | Covers |
|---|---:|---:|---|
| `2017-frontier-vq40de-ecu.md` | 124,092 | 691 | Frontier ECM identity, part numbers, stock binaries, protocols, key pairs |
| `2017-titan-vk56-ecu.md` | 103,934 | 674 | Titan ECM identity, SH72533 silicon, binaries, IVIS, key pairs |
| `2017-frontier-d40-bcm-connections.md` | 80,853 | 640 | Frontier BCM: 3 connectors / 70 terminals, full pinout |
| `2017-titan-a61-bcm-connections.md` | 83,347 | 781 | Titan BCM: 5 connectors / 143 terminals, dongle, config |
| `2017-frontier-vq40de-can-addresses.md` | 49,680 | 434 | Frontier CAN IDs, counters, DBCs, Service 22 DIDs |
| `2017-titan-vk56-can-protocols.md` | 42,645 | 396 | Titan CAN topology, termination, 32 captured DIDs |
| `github-sweep-nissan-rom-and-tooling.md` | 49,480 | 836 | GitHub code sweep: ROMs, checksums, DBCs, captures |
| `xterra-moving-capture-analysis.md` | 15,851 | 286 | Analysis of labelled Xterra moving captures |
| `xterra-b7b5-zero-match-correction.md` | 12,575 | 264 | Method correction on the 0x1F9/0x180 relationship |

### Tooling (`tools/can_diff/`)

`can_diff.py` (65 KB), `README.md`, `tests/test_can_diff.py` — 43 tests passing. Stdlib only.
Normalises SavvyCAN / candump / PCAN / CARBUS / BUSMASTER captures to integer IDs before
comparing, because the reference log is decimal and everything else is hex.

### Working notes (`internal/`, 8 files)

Raw research from subagents, plus two summary documents (`frontier-ecu-summary.md`,
`titan-vk56-summary.md`) and the tool's build report.

### Copies

- **GitHub:** `github.com/ripkillch/Nissanresearch` — 19 files, 12 commits, `main` at `f61d015`
- **Desktop:** `~/Desktop/grok/` — 12 markdown files + `can_diff/`

---

## 3. Principal technical findings

### Frontier D40 VQ40DE

- **ECM:** Hitachi `BEM3B3-300A1` / `NEC022-xxx`; blank `23703-9BM0A`; programmed `23710-9BG0A`–`9BG5C`.
- **Silicon:** Renesas **SH7058, 1 MB**. Three connectors, **128 terminals** (F73/F57/E55).
- **BCM:** 3 connectors, **70 terminals** (M18/M19/M20), behind the lower IP left-hand side.
  **Does not terminate the CAN bus** — its own branch reads 54–66 Ω, so it is mid-bus.
- **Termination:** **ECM and IPDM E/R** are the two ends.
- **No Intelligent Key** on any 2017 US/Canada Frontier — mechanical key plus transponder.
- **No 2017-model-year D40 service manual exists**; the 2016 edition (Rev. Aug 2015) is correct.

### Titan A61 VK56VD

- **ECM:** Hitachi `BED440-300`/`-310`, `NEC027-098` / `NEC033`; blank `23703-EZ32A`→`EZ32B`→`9FT0A`.
- **Silicon:** Renesas **SH72533, 2 MB** user MAT + 32 KB boot MAT + **32 KB data EEPROM**.
  **No HSM, no secure boot** — the RH850 security generation does not apply here.
- **Platform trap:** half-ton and XD are both **A61**; the code does not distinguish them.
  The XD diesel is a **Bosch CM3230** (`23710-EZ40A`), a completely different ECU.
- **CAN:** **one bus, no gateway module.** The gateway belongs to the Cummins diesel.
  Two terminators: **ECM and BCM**, both stated in the FSM.
- **BCM:** 5 connectors, **143 terminals**; one part covers half-ton, XD gas *and* XD diesel —
  the differences are **configuration items, not hardware**. Dongle is **Canada-only**.
- **IVIS:** 4-key limit, dongle unit, **B2195 anti-scanning**, **P1610 lockout after 5 failed starts**.

### Frontier CAN specifics

- **500 kbps, 11-bit.** 31 IDs in the only public capture, all standard frames.
- **The reference log is DECIMAL** — see §4.
- Rolling counters identified with moduli: `0x174` b4 mod 16, `0x176` b6 mod 16, `0x182` b5 mod 32,
  `0x284`/`0x285` b6 mod 256, `0x1A5` **byte-0 high nibble** mod 16.
- **rpm scaling [H]:** `0x1F9` bytes 2-3 big-endian × 0.125, validated across four labelled
  manoeuvre states including an exact-zero case.
- `0x1F9` and `0x180` are **not** a re-framing: two scheduler-adjacent frames sharing a two-byte
  rpm field (2359/2359 frames) plus a mutually-exclusive state code (`(89,16)` never occurs,
  χ² = 198.5, 1 df).

---

## 4. The correction log — the most important section

Nine substantive errors were found and corrected during the session. **Eight of the nine were
errors in *how* something was measured, not in arithmetic.** They are recorded here because the
pattern is more useful than any individual finding.

| # | Error | How it was caught |
|---|---|---|
| 1 | Titan has "three terminators on circuit 1" | The FSM has a step headed "CHECK ECM AND BCM TERMINATION CIRCUIT" |
| 2 | Titan has a CAN gateway | The FSM publishes **two** CAN spec charts; the gateway row exists only in the Cummins chart |
| 3 | Gateway terminates "two separate diesel buses" | The circuit-2 procedure is a **continuity** test expecting "Existed" — only meaningful on one conductor |
| 4 | IPDM E/R is not a NATS participant | The FSM's maintenance warning lists IPDM E/R **and** the combination meter |
| 5 | Frontier CAN IDs read as **hex** from a **decimal** log | `***DEC***` header; 13 of 31 tokens exceed `0x7FF` as hex; a 2015 Frontier DBC matches 18/18 under decimal |
| 6 | `0x1F9` b7 == `0x180` b5 at 94% | b7 is **constant 0**; the "agreement" was the base rate of the other byte's zeros |
| 7 | `(89,16)` "should stay zero on a 2017 truck" | Circular — the rule was derived *from* that log. Also incomputable on the Xterra, which has no `0x180` |
| 8 | `0x284` bytes 0-1 and 2-3 are "the same signal twice" | Drawn from a **parked** capture where both are ~0. On a moving capture: 51/1051 exact, up to 70 counts apart |
| 9 | `0x284` bytes 4-5 are "a different scale" at ratio 0.578 | 0.578 is `0x284`[4-5] ÷ `0x284`[0-1] — an **intra**-message ratio. Cross-message is 0.9673 |

### The recurring failure mode

Three distinct traps account for most of them:

1. **Wrong artefact.** Reading the diesel schematic as the gasoline one; reading a decimal log as hex.
2. **Wrong pair, then a confident sentence.** Comparing the wrong two fields and narrating the result.
   Arithmetic correct both times — uncatchable by re-checking the sum.
3. **Wrong regime.** Drawing identity conclusions from a stationary capture, where the distinction
   you care about is invisible.

### The house style that emerged

- State every comparison as **`A[field] ÷ B[field]` in full**, never "the ratio".
- State the **test and its expected value** before the result — a continuity test asserts "same
  conductor", a resistance test asserts "terminated here".
- **Name the vehicle and the motion state** at the moment of writing.
- Prefer an **empty cell against an expectation** over a ratio; it has one baseline and cannot be
  misquoted.
- Leave withdrawn claims visible with the reasoning, rather than silently deleting them.

---

## 5. What remains open

**Blocked on data only the user can supply:**

1. **Where the four wheel speeds live.** `0x284` carries a near-identical-but-distinct pair plus a
   vehicle-speed correlate at 0.9673 × `0x280`. The pair may be **two wheels of one axle** — a
   capture with a **turn** would settle it.
2. **Absolute scale of the speed fields** — needs a straight run at a known steady speed.
3. **Whether `0x1F9` b6's value set overlaps on a D40.** Xterra values are {86, 126, 79, 0}; it is
   **not a gear index** (86 in both 1st and 2nd at 20 mph).

**Not obtainable from public sources:**

4. **A 2017 Titan ROM.** Verified absent from GitHub with the query set recorded.
5. **A public implementation of the `0x7` / RIPEMD-160 checksum.** `0x7` is a catalogue convention,
   not an algorithm ID; `nissutils` only *detects* RM160 and never computes it.
6. **A 2017 Frontier `9BGxA` binary.** Verified absent from forums and GitHub.
7. **NATS BCM↔ECM CAN frames** for either vehicle — behaviour documented, payloads not.
8. **Physical cavity→terminal maps** for the Titan BCM housings; circuit numbers are solid, cavity
   positions are not. Buzz the connector.

---

## 6. Next step

Record with the MRDIY tester in SavvyCAN, 500 kbps, **while moving**:

- a **straight run at a steady 40–45 mph** (absolute scale)
- a **sustained low-speed turn** (left/right separation)
- optionally a **P→R→N→D selector sweep** (reproduces the `0x1A5` gear map)

Then:

```
python3 tools/can_diff/can_diff.py capture.csv --expect frontier
python3 tools/can_diff/can_diff.py capture.csv --window 0x284:4-5
```

A parked-only capture will not settle items 1–3, for the reason recorded as trap 3 above.
