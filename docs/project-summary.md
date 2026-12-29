# Project summary — 2017 Nissan Frontier D40 and Titan A61 ECU research

A reference to the body of work in this repository: what it covers, what it establishes, how to read
it, and what is still unknown. Written to remain accurate as work continues — it states what is true
now rather than how the work arrived here.

---

## 1. What this Project covers

Two 2017 Nissan vehicles, their engine control modules, their body control modules, and the CAN
networks and diagnostic protocols around them. US/Canada market unless stated otherwise.

### The two vehicles

**Nissan Frontier D40, VQ40DE 4.0 L V6.** The D40 platform, sold outside North America as the
**Navara D40** (and as the Frontier in the US and Canada, plus other names in some markets). Any
search for D40 material must include "Navara D40" or it will miss most of the world's documentation.
The 2017 US truck carries a Hitachi ECM on a Renesas SH7058, three connectors with 128 terminals,
and a conventional 11-bit CAN bus.

**Nissan Titan A61, VK56VD 5.6 L direct-injection V8.** The second-generation Titan. Two body
variants on separate chassis — the half-ton Titan and the Titan XD — sharing a cab, a badge and a
model code. The gasoline engine is a Hitachi ECM on a Renesas SH72533 with 2 MB of flash, five-plus
connectors, and a single CAN bus with no gateway.

### The market-alias trap

**Half-ton Titan and Titan XD are both model code A61.** The code does not distinguish them. Nissan's
own service bulletins write "2017 Titan (A61) 2017 Titan XD (A61)" on a single line. The trucks
share no chassis components — Nissan's phrasing is that "even the lug nuts are different" — and
their calibrations are separate part-number families.

**The Titan XD was also sold with a Cummins 5.0 L diesel whose electronics come from a different
supplier entirely:** a **Bosch CM3230**, Nissan part `23710-EZ40A` (new) / `2371M-EZ40A-RE` (reman).
That is not a Hitachi unit, does not share the gasoline ECM's silicon, and does not share its CAN
topology — the diesel has a CAN gateway and two body sub-buses, the gasoline truck has neither.

Every claim about a Titan in this repository is therefore labelled **[HT]** (half-ton), **[XD]**
(Titan XD), or **[BOTH]** (applies to the gasoline VK56VD in either body). Where a source does not
say which, the claim is downgraded to [M] or [L].

---

## 2. What is established, by area

Confidence tags are as used throughout: **[H]** stated in a primary source that was read directly;
**[M]** inferred from consistent primary material or from a parts catalogue; **[L]** pattern-matching
or single weak source; **unverified** means no source was found and nothing was guessed.

### 2.1 Frontier ECM identity and silicon — **[H]**

- Manufacturer **Hitachi** (Renesas silicon). Case marking `BEM3B3-300A1`, family marking `NEC022-xxx`.
- Blank assembly `23703-9BM0A` (production 2016-09 to 2017-08); programmed units `23710-9BG0A`
  through `23710-9BG5C`, with ECUIDs `9BG0A`-`9BG5C` and a separate MT set.
- **Renesas SH7058, 1 MB** flash. **Three connectors, 128 terminals**: F73 (1-48), F57 (49-96),
  E55 (97-128). Not the 121-pin single-connector unit of the 2005-2012 trucks.
- The 128-terminal layout and the 121-pin layout are both documented, and the FSM distinguishes them
  by market: **Mexican-market VQ40DE trucks kept the 121-pin ECM** (CAN on 94/86), while US/Canada
  moved to 128 terminals (CAN on 113/114).

### 2.2 Titan ECM identity and silicon — **[H]** for the die, **[M]** for some case markings

- Manufacturer **Hitachi** (Renesas silicon). Case markings `BED440-300 A1` and `BED440-310 A1`;
  family markings `NEC027-098` and `NEC033` are both claimed for this engine and the difference
  between them is **unverified**.
- Blank assembly `23703-EZ32A` → `23703-EZ32B` → `23703-9FT0A`. Programmed `23710-EZ01x`-`EZ39x`,
  `23710-9FTxx`. Programming-data identifiers (which carry the ECUID) `23701-EZxx` / `23701-9FTxx`.
- **Renesas SH72533, 2,097,152 B** user flash plus a 32 KB boot MAT and a **separate 32 KB data
  EEPROM** — a feature the SH7058 does not have, and one that a "full flash read" may not include.
- **No HSM, no secure boot, no read-out fuse.** The RH850-with-ICU-S security generation does not
  apply here. Protection is mode-pin and register based.

### 2.3 The binary situation — a well-documented negative

- **No 2017 Frontier `9BGxA` binary is publicly obtainable.** Verified absent from RomRaider,
  ECUForum, PCMHacking, Digital Kaos, NefMoto, MHH Auto, r/CarHacking and GitHub. Paid shops list
  adjacent calibrations (`9BN2A`, generic "Frontier 4.0") but not `9BGxA` by name. **[H]**
- **No 2017 Titan ROM is publicly obtainable.** Verified absent from GitHub with the query set
  recorded: zero hits for the HWID `7Z2DDALN42`; `EZ11D` appears only as a keyset-table row; the
  only 2,097,152-byte Nissan image on GitHub is a 2006 Qashqai. **[H]**
- **The `0x7` checksum class is a catalogue convention, not an algorithm identifier.** RomRaider's
  `ChecksumFactory` keys on a type *string* and has no numeric registry. No public code computes the
  RIPEMD-160 ROM self-test that this class requires — `nissutils` only *detects* it (magic constants
  `0x67452301`/`0x98BADCFE` → a `has_rm160` flag) and never computes it. **This cannot be done with
  public tooling, which is a stronger and more useful statement than "unknown".** **[H]**
- A Titan row *does* exist in RomRaider's stock-ROM list — ECUID `EZ11D`, HWID `7Z2DDALN42`, FID
  `7254332`, checksum class `0x7` — but its ROM attachment is behind a login. **[H]** for the
  metadata, not the file.

### 2.4 The protocol picture — **[H]** for Frontier, **[M]** for Titan specifics

**Frontier:**
- **500 kbps, 11-bit standard, classic CAN 2.0A**, DLC 1-8. **[H]**
- **One flat bus**, no gateway. **[H]** for the topology; whether a D40 has a gateway at all is
  **[M]** — leaning no, but unprovable from absence.
- **Two terminators: the ECM and the IPDM E/R.** The BCM does **not** terminate. **[H]**, stated in
  words in the FSM.
- Diagnostic layering is ISO 15765-4 over ISO 15765-2 (ISO-TP). Physical `7E0`/`7E8`, functional
  `7DF`. Enhanced services are UDS-shaped but not strict ISO 14229. **[H]** / **[M]**
- A **K-line remains at ECM terminal E55 pin 104** (10,400 bps, ISO 14230 fast init, tester `0xFC`
  → destination `0x10`). Whether it is functional on a 2017 US build is **unverified**; its
  practical value is as a recovery path when CAN has failed. **[H]** for the wiring, **[M]** for use.

**Titan:**
- **One CAN bus, no gateway module.** The gateway belongs to the Cummins diesel. **[H]** — the FSM
  publishes two CAN specification charts, and the `CAN gateway` row exists only in the diesel chart.
- **Two terminators: the ECM and the BCM.** **[H]**, stated in a step headed "CHECK ECM AND BCM
  TERMINATION CIRCUIT".
- The ECM has a **second CAN pair on E16 pins 137/138** running to the **VVEL control module** — a
  private link, not a second vehicle bus. **[H]**
- 500 kbps / 11-bit are **[M] for the Titan specifically**: its FSM never states either in text and
  no Titan capture exists. They are [H] only for the platform.

### 2.5 The key-pair picture — mixed, and honestly so

- **SID 27 seed/key is publicly documented for the SH705x K-line family** — two algorithms, a
  ROM-resident 32-bit scode, a published test vector. **[H]** for the family, **unverified** for any
  specific 2017 calibration.
- **Nissan's own J2534 software loads the scode out of the `.dat` calibration file** rather than
  deriving it. That makes a purchased calibration file itself the key material. **[H]**
- **A public keyset exists for the Titan ECUID `EZ11D`** — `s27k = 0xE7D29AFF` at **[M]**, but the
  SID 36 pair only at **[L]** because the author's own note on it says "unsure". A public key the
  person who wrote it does not trust is a lead, not an answer.
- **NATS/IVIS is BCM-centric** with the key↔vehicle link over RF and the BCM↔ECM link over CAN.
  **[H]** The **CAN frames of that handshake are not published** — **unverified** for both vehicles.
- **Six parts require NATS registration on replacement** on the Frontier: BCM, ECM, **IPDM E/R**,
  ignition key, NATS antenna amp, **combination meter**. **[H]** IPDM and the meter are NATS
  participants despite the wiring not predicting it; what each contributes is **unverified**.
- Frontier: 5 keys maximum, destructive registration. Titan: 4 keys, a **Canada-only dongle unit**,
  a documented **anti-scanning** DTC (`B2195`), and a **lockout after five failed start attempts**
  (`P1610`).

### 2.6 BCM connections

**Frontier — [H]:**
- **Three connectors, 70 terminals**, continuously numbered: M18 40-way (1-40), M19 15-way (41-55),
  M20 15-way (56-70). Behind the lower instrument panel, left-hand side.
- **CAN-H = M18 pin 39 (blue), CAN-L = M18 pin 40 (pink).** Note these are different terminals from
  the ECM's 113/114 and the IPDM's 39/40 — same numbers, different connectors.
- **Does not terminate the bus** — its own branch reads 54-66 Ω.
- **No Intelligent Key on any 2017 US/Canada Frontier.** Mechanical key plus transponder on all trims.

**Titan — [H]:**
- **Five connectors, 143 terminals**: M18 1-40, M19 41-80, M20 81-104, M80 105-128, M81 129-143.
- **CAN-H = M19 pin 60 (blue), CAN-L = M19 pin 59 (pink).** **Does** terminate — 108-132 Ω.
- **One BCM part covers half-ton, XD gasoline *and* XD diesel.** The differences are **configuration
  items, not hardware**, so an XD BCM physically drops into a half-ton and then misbehaves.
- The dongle is **M27** (4-way), not M19; M19 is the BCM.

### 2.7 CAN topology and termination — the inversion worth knowing

**The resistance reading tells you whether the module you are probing is a terminator:**

- **108-132 Ω** on a module's own disconnected branch → **it is a terminator** (you see one 120 Ω).
- **54-66 Ω** → **it is not** (you see the other two in parallel).

**The inversion:** measuring ~120 Ω across a *mid-bus* module's CAN pins is a **fault**, not a healthy
reading — it means one real terminator has been lost. The intuition that "120 Ω is correct CAN
resistance" is backwards when probing a module's own branch. On the DLC, 60 Ω is healthy.

### 2.8 The identifier work — Frontier only

**31 confirmed identifiers**, all 11-bit, from the single public 2017 Frontier capture. Every rate,
DLC, byte range and counter position in the reference document is a direct measurement. **[H]**

- **Seven frames carry rolling counters**, with different moduli: `0x0174` b4 mod 16, `0x0176` b6
  mod 16, `0x0182` b5 mod 32, `0x0284`/`0x0285` b6 mod 256, `0x0180` b6 mod 256, and `0x01A5`
  **byte-0 high nibble** mod 16 with the low nibble pinned at `0xF`.
- **rpm scaling is [H]:** `0x01F9` bytes 2-3 big-endian × 0.125, validated against four labelled
  manoeuvre states including an exact-zero case.
- **`0x01F9` and `0x0180` are not a re-framing.** They share a two-byte rpm field as a *value*
  (2,359/2,359 frames) and a state field as a *rule* — `(89,16)` never occurs, χ² = 198.5 on 1 df.
- **No identifier-to-module mapping is confirmed for any of the 31.** **[H]** for the negative.
- **No Titan identifier table exists at all.** No public Titan capture has been found.

---

## 3. Conventions every document follows

**Confidence tags.** Every substantive claim carries **[H]**, **[M]** or **[L]**. The tag is not
decoration — a reader should be able to skip every [L] and lose nothing load-bearing.

**Platform labelling.** Titan claims carry **[HT]**, **[XD]** or **[BOTH]**. Unlabelled Titan claims
do not exist in this repository, because the two trucks share a model code and almost nothing else.

**Mark unverified rather than guess.** Where no source exists, the documents say "unverified" and
stop. Part numbers, terminal numbers and algorithms are stated only where a source states them.
A well-documented "nobody has published this" is treated as a finding, not an omission — several of
the most useful results in this Project are negatives.

**Write comparisons in full.** Every ratio or correlation is written as **`A[field] ÷ B[field]`**,
never as "the ratio". This is not stylistic: two published errors in this Project came from
comparing the wrong two things and then narrating the result, with correct arithmetic throughout.
Writing the operands down makes the error visible at the moment of writing.

**Leave withdrawn claims visible.** Where a claim was revised, the revision is recorded in place with
its reasoning, rather than the text being quietly rewritten. A reader who remembers an earlier version
should be able to find out why it changed. The documents contain explicit correction notes for this
reason.

**State the test, not just the result.** A measurement is reported with the test that produced it and
its expected value — a continuity test asserts "same conductor", a resistance test asserts
"terminated here". The type of test is often the decisive evidence.

---

## 4. Three recurring measurement traps

Every substantive error in this Project's history falls into one of these. They are stated as guidance
because they will recur.

### 4.1 Wrong artefact

**Reading a document that describes something other than what you think it describes.**

*Example:* the Titan's CAN topology was published twice from the **diesel** network schematic. The
tell — visible only by checking which engine a diagram is drawn for — is that the FSM publishes two
CAN specification charts, and the gateway row exists only in the Cummins one.

*Prevention:* confirm the subject of a source before extracting from it. Engine, market, model year,
and motion state are the four that have mattered here.

### 4.2 Wrong pair

**Comparing the wrong two things, then narrating the result confidently.** The arithmetic is correct
both times, so re-checking the sum cannot catch it.

*Example:* a published claim that two fields differed by "a genuinely different scale" at ratio
0.578 — which was actually `0x0284`[4-5] ÷ `0x0284`[0-1], a ratio *inside one message*, not against
`0x280` at all. The correct cross-message figure was 0.9673.

*Prevention:* write the comparison as `A[field] ÷ B[field]` in full. The inversion is obvious at the
moment of writing and invisible afterwards.

### 4.3 Wrong regime

**Drawing a conclusion from data taken in conditions where the distinction you care about is
invisible.**

*Example:* two claims that `0x0284`'s byte pairs were "the same signal twice" were drawn from a
**parked** capture, where both fields are near zero and therefore trivially identical. On a moving
capture they are near-collinear (r = 0.99993) but exactly equal in only 51 of 1,051 frames.

*Prevention:* **a stationary capture cannot distinguish "same signal" from "two similar signals".**
If the question is whether two fields are the same quantity, they must be made to move.

---

## 5. The evidence base and its limits

### 5.1 The captures

| Capture | Vehicle | Motion | What it supports |
|---|---|---|---|
| `2017_Frontier_FWD.log` | **2017 Frontier D40** | near-stationary, reaches ~6.6 km/h | the 31-identifier table, counters, byte ranges |
| Ten labelled `.trc` files, `CAN-Nov-2022/` | 2011 Xterra | **moving** | rpm scaling, `0x0284` structure, speed ratios |
| Six `.trc` files, `2011-nissan-CAN-June-2021/` | 2011 Xterra | stationary | zero-cases, idle behaviour |

### 5.2 The limits, stated plainly

**The Frontier log is near-stationary.** It contains a Park→D→R→Park sequence with ~3 ft moves and
two rolling windows reaching **6.6 km/h ≈ 4.1 mph**, plus a clean P→R→N→D→N→R→P selector trace. That
is enough to validate the rpm field and the gear map, and **not enough to move a 16-bit wheel-speed
field far.**

**The Xterra captures are a different vehicle that shares only 17 identifiers with the 2017 Frontier,
all body and housekeeping.** The entire engine and transmission set was re-addressed between 2011 and
2017: the Xterra's `0x0231`/`0x0233`/`0x023D`/`0x023E`/`0x0251`/`0x0253`/`0x02A5`/`0x02D1`/`0x06F7`
do not appear on the 2017 truck, which has `0x0160`/`0x0174`/`0x0176`/`0x0177`/`0x0180`/`0x0182`/
`0x01A5` instead. **The Xterra data cannot validate the 2017 engine set at all** — only the shared
body signals and the rpm field.

**The Frontier log is decimal.** Its header carries `***DEC***`; identifiers and payload bytes are
written in decimal while every other format in this ecosystem is hex. Reading it as hex mislabels
every identifier. Three independent proofs and a regression test in the tooling guard against this.

**There is no Titan capture of any kind.** Every Titan identifier claim in this repository is
therefore absent, not merely uncertain. No Titan broadcast identifier has ever been observed.

**No service manual exists for the 2017 Frontier.** The 2016 edition (Revision August 2015) is the
last published for the platform and is the correct document for a 2017 truck.

---

## 6. What remains genuinely open

Each item names the specific recording or lookup that would close it.

| # | Open item | What closes it |
|---|---|---|
| 1 | **Where the four wheel speeds live.** `0x0284` carries a near-identical-but-distinct pair plus a vehicle-speed correlate at 0.9673 × `0x0280`; the pair may be two wheels of one axle. | A **sustained low-speed turn** — left/right diverge under yaw. |
| 2 | **Absolute scale of the speed fields.** 0.9673 is a ratio; the absolute factor is unconfirmed. | A **straight run at a steady 40-45 mph**, anchoring `0x0284`[4-5] against `0x280`[4-5]. |
| 3 | **Whether `0x01F9` b6's value set overlaps on a D40.** Xterra values are {86, 126, 79, 0}; it is not a gear index (86 in both 1st and 2nd at 20 mph). | A capture with **gear changes and a known selector position**. |
| 4 | **No identifier-to-module mapping** for any of the 31 Frontier broadcast identifiers. | A capture with modules disconnected one at a time, or FSM CAN-system type sheets. |
| 5 | **The `0x0002` byte-4 sequence** — cycles 0-255 at 100 Hz non-monotonically. | A protocol-level source; nothing obvious from captures alone. |
| 6 | **No `9BGxA` Frontier binary** and **no Titan ROM** publicly available. | Reading your own unit. |
| 7 | **No 2017 DID sweep.** The Service 22 map carries "tester needed" flags for 2017. | A `22 xx xx` sweep of a 2017 truck, logging `62` vs `7F 22 31` vs `7F 22 33`. |
| 8 | **Whether the Frontier K-line on E55-104 is functional** on a 2017 US build. | Probing pin 104 at 10,400 bps with ISO 14230 fast init. |
| 9 | **NATS BCM↔ECM CAN frames**, both vehicles. Behaviour documented, payloads not. | A capture during key-on with NATS active. |
| 10 | **Whether a D40 has a CAN gateway at all.** Leaning no; unprovable from absence. | The FSM CAN specification chart, or physical inspection. |
| 11 | **No Titan CAN capture exists.** | Any listen-only capture from a 2017 Titan gasoline truck. |
| 12 | **What IPDM E/R and the combination meter contribute to NATS**, given both require registration. | Nissan documentation; not answerable from a bus capture. |
| 13 | **Whether `BED440-300` and `BED440-310` are different hardware revisions**, and whether `NEC027` or `NEC033` is correct. | A board photograph or a Nissan parts index. |
| 14 | **The SH72533 package on a BED440 board** (pin count, QFP vs BGA). | A board photograph. |

**The two recordings that close the most** are a steady straight run at 40-45 mph (closes 2, anchors 1)
and a sustained low-speed turn (closes 1). Both must be recorded **while moving** — see §4.3.

---

## 7. Tooling

**`tools/can_diff/`** — a stdlib-only Python tool, 43 tests. It normalises a CAN capture from
SavvyCAN (native and generic CSV), candump, PCAN `.trc`, CARBUS `.trc` or the BUSMASTER log to integer
identifiers, then characterises it and diffs it against a reference identifier set.

It exists because of §5.2: the reference Frontier log is decimal while everything else is hex, so a
naive comparison mismatches every identifier and reports nonsense. The tool normalises on load,
hard-errors on a standard frame with id > `0x7FF`, refuses to parse a BUSMASTER file with no base
marker, and carries a regression test that feeds the real decimal log plus a synthetic hex export of
the same identifiers and asserts zero mismatches.

Also supports moving-window byte analysis (`--window 0x284:4-5`), which is the mode that answers the
wheel-speed questions, and `--json` for machine use.

Two `.trc` pitfalls it handles: the extension covers **two dialects** (PCAN-View and CARBUS Analyzer,
the latter CR-only), and **PCAN zero-pads standard identifiers to four digits**, so identifier width
must not be used as the extended-frame discriminator.

---

## 8. Document index

| Document | What it is for |
|---|---|
| `docs/2017-frontier-vq40de-ecu.md` | Frontier ECM: part numbers, Hitachi markings, SH7058 silicon, flash and memory map, checksum layout, stock-binary situation, reflash protocol, SID 27 key pairs, NATS architecture. |
| `docs/2017-frontier-d40-vq40de-can-reference.md` | **The standalone CAN reference for the Frontier.** Topology, termination and the diagnostic inversion, the 31-identifier table with counters, payload detail, diagnostic addressing and Service 22, the K-line path, NATS on the bus, CAN DTCs, evidence limits, open items. |
| `docs/2017-frontier-d40-bcm-connections.md` | Frontier BCM as a node: 70-terminal pinout with wire colours, CAN terminals, power and ground, NATS attachment, configuration, BCM DTCs. |
| `docs/2017-titan-vk56-ecu.md` | Titan ECM: part numbers, the A61 half-ton/XD split, BED440 markings, SH72533 silicon and its data EEPROM, the checksum situation, IVIS/NATS with the dongle and anti-scanning, key pairs. |
| `docs/2017-titan-vk56-can-protocols.md` | Titan CAN: one bus and no gateway, termination, the second CAN pair to the VVEL module, OBD addressing, the captured Service 22 DID set, CAN DTCs. |
| `docs/2017-titan-a61-bcm-connections.md` | Titan BCM as a node: 143-terminal pinout, one part across all variants, the Canada-only dongle, configuration, BCM DTCs. |
| `docs/github-sweep-nissan-rom-and-tooling.md` | The GitHub code-search sweep: what was searched, what was found, what is verifiably absent, with the query set recorded. |
| `docs/xterra-moving-capture-analysis.md` | Analysis of the labelled Xterra moving captures: rpm scaling, the `0x01F9`/`0x0180` relationship, `0x0284` field structure, and the limits of cross-vehicle inference. |
| `docs/xterra-b7b5-zero-match-correction.md` | A method correction: the `0x1F9`/`0x180` state-field relationship, the empty-cell and χ² formulation, and why a base-rate artefact is not a correlation. |
| `docs/chat-summary.md` | The session log: what was asked, in what order, and what was corrected along the way. Not a substitute for this document. |
| `docs/project-summary.md` | **This document.** |
| `internal/` | Working research from subagents, and the per-vehicle summary sheets. |
| `tools/can_diff/` | The capture-normalising and diffing tool. |

### Reading order for someone new

1. This document.
2. The CAN reference for whichever vehicle you have — `2017-frontier-d40-vq40de-can-reference.md` or
   `2017-titan-vk56-can-protocols.md`.
3. The ECU document for that vehicle.
4. The BCM document, if you are working on body or immobilizer problems.

---

## 9. Legal and safety framing

This is reverse-engineering and repair documentation. Nothing in it is an instruction for defeating an
immobilizer or for taking a vehicle that is not yours. Where a procedure touches security material,
the legitimate access path is named and physical-access requirements are flagged.

The legitimate paths, in order of preference: read your own vehicle with an owned tool; buy the
calibration from Nissan TechInfo and flash with CONSULT-III plus R2R or NERS; buy a vendor stock file
that carries a licence and a return-to-stock; buy a shop stock file only to repair or clone a module
you own.

In the US, reflashing an emissions-certified ECM is regulated under the Clean Air Act (42 U.S.C.
§7522); "off-road use only" language does not change that for a registered road vehicle. §1201 of the
DMCA is the relevant anti-circumvention statute and §117 the interoperability carve-out. None of this
is legal advice.
