---
cursor:
  subagentId: "bc-6b7ee58b-413d-5a59-99b5-45478c1df5bf"
---

# GitHub code-search sweep — 2017 Frontier D40 VQ40DE / 2017 Titan A61 VK56VD

Scope: find real artefacts on GitHub that close the gaps listed in
`docs/2017-frontier-vq40de-ecu.md` §5, `docs/2017-frontier-vq40de-can-addresses.md` §9,
`docs/2017-titan-vk56-ecu.md` §5 and `docs/2017-titan-vk56-can-protocols.md` §8.
Read-only: nothing pushed, created or modified on GitHub. No proprietary calibration file
downloaded or redistributed; only existence, location and size recorded.

Headline: **no 2017 Titan ROM and no Frontier `9BGx`/`9BNx` binary exists anywhere on
GitHub**, and **no public code implements the Titan-era `0x7` checksum class**. Two things
did turn up that change the picture: a **moving CAN capture set for the same engine
family** that the prior research missed, and a **decimal/hex radix error in the existing
2017 Frontier identifier table**.

---

## 1. What I searched

### 1.1 Method

`gh` CLI (account `ripkillch`, scopes `gist, read:org, repo`) against the GitHub REST
search endpoints: `/search/code`, `/search/repositories`, `/search/issues`. Rate limit for
`search/code` is 10 req/min, so queries were paced. Repository trees were pulled in full
via `/repos/{owner}/{repo}/git/trees/{branch}?recursive=1` and filtered locally, which is
how file **sizes** were established without trusting filenames. Individual blob sizes were
then confirmed via `/repos/{owner}/{repo}/contents/{path}`. Release assets were enumerated
via `/repos/{owner}/{repo}/releases`.

### 1.2 Exact code-search queries

Identity tokens (Titan):

```
"7Z2DDALN42"                    0 results
"7Z2DDALN42" in:file            0
"7Z2DDALN42" nissan             0
"7254332"                       61056 (numeric noise)
"7254332" nissan                19
"EZ11D"                         1130 (mostly substring noise)
EZ11D in:path                   11
"EZ11D" nissan                  0
"EZ27A"                         999 (noise)
"S7254332"                      33
"S7254332"                      6  (bare token, earlier pass)
"19FW4E"                        (no relevant hit)
"2Z2DDPMN82"                    (no relevant hit)
```

Identity tokens (Frontier):

```
"9BG0A" OR "9BG2A" OR "9BG5C"   0
"9BG0A"                         2312 (noise)
"9BG0A" nissan                  9 (noise)
"9BG2A"                         750 (noise)
"9BG2A" nissan                  6
"9BG4B"                         996 (1 real: EL19A- catalogue)
"9BN2A" OR "9BN3D" OR "9BN0A"   4
"9BN2A"                         1234 (noise)
"9BN2A" nissan                  16
"9BN3D" nissan                  13
"9BG" "23710"                   9056 (noise)
"23710-9BG"                     0
"23710-EZ1" / -EZ2 / -EZ3       0 / 0 / 0
```

Tooling / checksum:

```
nissanecu                              86
ripemd160 nissan ecu                   46
"RIPEMD" "Nissan" rom                  101
"ck_alt2"                              11584 (noise)
nissan checksum SH72533                2
"checksum" "9BG" nissan                24
"RM160"                                19136 (noise)
"alt2" checksum nissan                 124
nissan "checksum class"                0
"0x7" nissan checksum class romraider  25
"0x7" cks romraider nissan             66
"0x7" "CKS" nissan ecu rom list        9152 (noise)
RomRaider CKS                          5896
```

DBC / CAN:

```
nissan_2017.dbc                        1
"nissan_2017.dbc"                      1
"nissan" "titan" extension:dbc         0
"nissan" "frontier" extension:dbc      0
VK56VD                                 389
VQ40DE                                 297
"Titan" "VK56VD" CAN ids               29
"0x2C1" nissan                         277 (noise)
extension:asc nissan frontier          1
extension:log nissan titan             214 (noise)
"candump" "frontier"                   76
candump nissan titan                   4
```

Silicon / bench:

```
"SH72533" boot                         7
"R5F72533"                             3
BED440                                 10896 (noise)
NEC027                                 118 (noise)
NEC033                                 111 (noise)
nissan "SH72533" "2MB" rom             (no relevant hit)
```

Markdown-only pass (gist-like prose):

```
EZ11D / 9BG2A / 7254332 / 7Z2DDALN42 + filename:*.md   → 0 / 0 / 0 / 0
```

### 1.3 Repository searches

`nissan ecu rom`, `nissan rom dump`, `nissan bin ecu`, `nissan definitions romraider`,
`nissan can log`. New repos surfaced and inspected: `nulz-org/vq`, `kaivyy/kiviTuner`,
`kaivyy/ApexECUVault`, `ihatealladvertising/EL19A-`, `alldogsoffroad/8hp-tcu-open`,
`alldogsoffroad/NissanDBCFilez`, `danbrunski/canary`, `colecrouter/ecu-explorer`,
`firefighter-19/tuneforge`, `ebjerk01/opentune`, `Wal33D/OBD-Droid`, `Mearman/obd`,
`rynbrd/r51-ecu`, `EcuDrugWash/Nissan-ECU-reflashing-tool`, `lowdown1983/m2-oem-database`.

### 1.4 Issue searches

```
"EZ11D" OR "7254332" OR "EZ27A"                      15 (all noise)
"7254332" OR "7Z2DDALN42" OR "9BG2A" in:body         3 (all noise)
"72533" repo:fenugrec/nissutils repo:fenugrec/nisprog 0
"72533" nissan                                       148 (all noise)
"SH72533 boot mode pinout"                           0
"nissan hitachi bench ecu boot"                      2
"BED440 nissan"                                      0
"R5F72533"                                           0
```

---

## 2. Positive findings

### 2.1 A **moving** CAN capture set for the same engine family — the biggest find

**This closes the "no moving capture exists" gap, for the VQ40DE platform, and it was
hiding in a repository the prior research already cites for a different file.**

| Field | Value |
|---|---|
| Repo | `rusefi/rusefi_documentation` |
| Directory | `OEM-Docs/Nissan/2011_Xterra/` |
| Example file | `CAN-Nov-2022/driving-1st-gear-20mph-pcan.trc` |
| Size | 2,600,416 B (verified via API) |
| Blob SHA | `d831b173fcd85321cb374918d0bbee615c10fbaa` |
| Format | PCAN-View v4.3.4.615 `.trc`, hex IDs, `;$FILEVERSION=1.1`, start 2022-11-15 11:28:10 |
| URL | https://github.com/rusefi/rusefi_documentation/blob/master/OEM-Docs/Nissan/2011_Xterra/CAN-Nov-2022/driving-1st-gear-20mph-pcan.trc |

Other files in the same tree (all verified sizes):

- `CAN-Nov-2022/driving-2st-gear-20mph-pcan.trc` — 3,188,416 B
- `CAN-Nov-2022/driving-3st-gear-WOTish-pcan.trc` — 1,212,466 B
- `CAN-Nov-2022/idling-2k-3k-pcan.trc` — 1,927,852 B
- `CAN-Nov-2022/idling-pcan.trc` — 4,584,514 B
- `CAN-Nov-2022/idling-without-maf-pcan.trc` — 2,121,601 B
- `CAN-Nov-2022/ignition-on-engine-off-new-pcan.trc` — 2,598,318 B
- `CAN-Nov-2022/turning-car-on-and-cranking-pcan.trc` — 782,452 B
- `focus-on-TCU/into-d-and-50mph.trc` — 3,451,881 B, blob `b693b165dd70b4549155ceffd7ef639de237b7ef`
- `focus-on-TCU/into-d-and-50-and-stop.trc` — 5,204,903 B
- `focus-on-TCU/into-d-and-50-and-stop-again.trc` — 5,102,919 B
- `focus-on-TCU/not-running-P-R-N-D-P.trc` — 1,163,421 B
- `focus-on-TCU/standing-P-R-P.trc` — 830,946 B
- `focus-on-TCU/tcu-drive-back-forward.trc` — 6,991,460 B
- `2011-nissan-CAN-June-2021/idle-revving.trc` — 1,026,591 B (+ `.txt` sidecar)

**Parsed by me** (`driving-1st-gear-20mph-pcan.trc`): 41,045 frames, **29 unique IDs**, no
transmit frames, no `7Ex` diagnostic traffic. Decoded against the `BO_` layouts:

| ID | Frames | Signal evidence |
|---|---|---|
| `0x1F9` | 2,192 | rpm, bytes 2-3 BE ×0.125 → **644 … 3,078 rpm** |
| `0x280` | 1,122 | vehicle speed, bytes 4-5 BE ×0.01 → **0 … 36.31** (unit below) |
| `0x284` | 1,123 | wheel speed, bytes 0-1 BE ×0.01 → 0 … 34.8 |
| `0x285` | 1,123 | wheel speed, bytes 0-1 BE ×0.01 → 0 … 34.8 |
| `0x551` | 2,192 | coolant, byte 0 −45 → **78 … 81 °C** |
| `0x354` | 561 | 25 Hz body |
| `0x002` | 2,251 | steering, DLC 5 |
| `0x2DE`, `0x385`, `0x580`, `0x5C5`, `0x60D`, `0x625` | — | same rates as the 2017 Frontier set |

**Wheel-vs-vehicle speed ratio, measured:** 977 tight-paired samples give a median
`0x284 / 0x280 = 1.6722` (p10 1.656, p90 1.682). `km/h ÷ mph = 1.6093`. So `0x280` is
miles-based and `0x284` is kilometres-based on this platform — **[H]** for the ratio, **[M]**
for the unit assignment (the 4 % excess over 1.6093 is plausibly a tyre-circumference
constant, not a different unit).

**Mid-drive interleave (rel. to capture start), proving the two move together:**

```
 6008.3 s  0x284  33.92
 6011.1 s  0x280  20.25
 6028.3 s  0x284  34.22
 6031.1 s  0x280  20.38
 6048.4 s  0x284  34.34
 6051.1 s  0x280  20.47
 6068.5 s  0x284  34.46
 6071.2 s  0x280  20.52
```

Confidence: **[H]** that this is a moving capture of a VQ40DE Nissan with live wheel
speeds, vehicle speed, rpm and coolant. **[M]** that it transfers to the 2017 D40 — it is a
2011 Xterra (F-Alpha, VQ40DE, 5-speed AT), one generation earlier. It does **not** give a
2017-specific dataset, but it does give the stationary-vs-moving contrast the Frontier gap
list asked for, on the same engine and the same `0x1F9`/`0x280`/`0x284`/`0x285`/`0x551`
identifier block.

### 2.2 The 2017 Frontier log is **decimal**, and the existing ID table mislabels it as hex

**This is a correction to `docs/2017-frontier-vq40de-can-addresses.md` §4.2, not a new
artefact — but it is the single most consequential thing the sweep turned up, because every
ID in that table is wrong by a factor of "read as hex".**

Three independent lines of evidence:

1. **The file header says so.** Line 6 of
   `2017_Frontier_FWD.log` is `***DEC***`. A BUSMASTER log declares its radix explicitly.
2. **The project's own readme says so.** `OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD_readme.txt`
   (93 B, blob `fc0b14a5f8c1f4a0f3df1fc53a0cb63c540eab8f`):
   > `Park -> D` / `Drive forward 3 ft` / `D->R` / `Drive backward 3 ft` / `R-> Park` /
   > **`Logged in decimal`** / `5 speed AT`
3. **13 of the 31 tokens are not valid 11-bit hex.** `0852`, `1057`, `1361`, `1408`, `1477`,
   `1549`, `1573`, `1762`, `0901`, `1376`, `0853`, `0856`, `0861` all exceed `0x7FF` when
   read as hex. Read as decimal, **all 31 are ≤ 1762 and valid**. **[H]**

**The corrected mapping.** Left column is the token as printed in the file; that token is a
*decimal* CAN ID. Right column is the hex ID to use in any DBC/tooling:

| token | decimal ID | hex ID | rate (Hz) | DLC |
|---|---|---|---|---|
| `0002` | 2 | `0x002` | 100.00 | 5 |
| `0042` | 42 | `0x02A` | 10.02 | 6 |
| `0352` | 352 | `0x160` | 97.64 | 7 |
| `0372` | 372 | `0x174` | 100.04 | 8 |
| `0374` | 374 | `0x176` | 100.04 | 7 |
| `0375` | 375 | `0x177` | 100.04 | 6 |
| `0384` | 384 | `0x180` | 97.64 | 8 |
| `0386` | 386 | `0x182` | 97.64 | 8 |
| `0421` | 421 | `0x1A5` | 99.79 | 5 |
| `0505` | 505 | `0x1F9` | 97.64 | 8 |
| `0533` | 533 | `0x215` | 49.96 | 6 |
| `0534` | 534 | `0x216` | 49.96 | 1 |
| `0581` | 581 | `0x245` | 50.00 | 8 |
| `0640` | 640 | `0x280` | 49.96 | 8 |
| `0644` | 644 | `0x284` | 50.00 | 8 |
| `0645` | 645 | `0x285` | 50.00 | 8 |
| `0658` | 658 | `0x292` | 50.00 | 8 |
| `0734` | 734 | `0x2DE` | 99.96 | 8 |
| `0852` | 852 | `0x354` | 25.00 | 8 |
| `0853` | 853 | `0x355` | 25.00 | 7 |
| `0856` | 856 | `0x358` | 10.06 | 8 |
| `0861` | 861 | `0x35D` | 10.14 | 8 |
| `0901` | 901 | `0x385` | 10.02 | 7 |
| `1057` | 1057 | `0x421` | 17.09 | 3 |
| `1361` | 1361 | `0x551` | 9.77 | 8 |
| `1376` | 1376 | `0x560` | 9.98 | 4 |
| `1408` | 1408 | `0x580` | 9.77 | 8 |
| `1477` | 1477 | `0x5C5` | 10.02 | 8 |
| `1549` | 1549 | `0x60D` | 10.02 | 8 |
| `1573` | 1573 | `0x625` | 9.98 | 6 |
| `1762` | 1762 | `0x6E2` | 9.77 | 8 |

Every DLC and byte-range column in the existing §4.2 table is **correct as printed** — the
report parsed the payloads correctly and only mislabelled the identifiers. **[H]** (I
reproduced all 31 byte-range vectors and all DLCs exactly.)

**Two independent confirmations that the decimal reading is the right one:**

- `alldogsoffroad/8hp-tcu-open`'s reference doc (`docs/reference/nissan-frontier-can.md`)
  labels these messages `0x1F9`, `0x180`, `0x177`, `0x174`, `0x176`, `0x182`, `0x421` — and
  `0x1F9 = 505`, `0x180 = 384`, `0x177 = 375`, `0x174 = 372`, `0x176 = 374`, `0x182 = 386`,
  `0x421 = 1057`. The DLCs it quotes (6 / 8 / 7 / 8 / 8) match the log's `0375` / `0372` /
  `0374` / `0384` / `0386` exactly. **[H]**
- That same doc's gear-selector claim — "`0x421` byte 0: P `0x08`, R `0x10`, N `0x18`,
  D `0x20`, `0x00` between detents" — is reproduced **exactly** by token `1057` in the 2017
  log, including the `0x00` intermediate states. **[H]**

**Bonus: the 2017 log is not fully stationary.** The readme says "Park → D, drive forward
3 ft, D→R, drive backward 3 ft, R→Park", and the data bears that out — there are two
short low-speed rolling windows:

```
rel_s   veh 0x280   W1 0x284   W3 0x285   rpm 0x1F9
  6.3      2.21        3.70       3.70         744
  7.0      3.87        6.64       6.58         984
  8.0      5.68        9.54       9.50         816
  9.0      2.81        4.68       4.72         775
 15.5      5.65        9.54       9.52         816
 16.0      6.31       10.72      10.62         788
```

Gear-selector trace over the whole capture — a clean P→R→N→D→N→R→P cycle:
`8 @0.04 s → 0 → 16 → 0 → 24 → 0 → 32 → (hold 6.9 s) → 0 → 24 → 0 → 16 → 0 → 8 @19.66 s`.
**[H]** That confirms the selector decoding and gives a documented lever-position sweep.

Peak values in the 2017 log: 6.6 units of `0x280`, 11.0 units of `0x284`, 1,222 rpm. So it
is a **creep/park-manoeuvre capture, not a road drive** — the gap-list claim "no moving
capture exists" is *nearly* right: there is motion, but only at walking pace. **[H]**

### 2.3 `alldogsoffroad/NissanDBCFilez` — the only DBC whose ID set matches this vehicle

| Field | Value |
|---|---|
| Repo | `alldogsoffroad/NissanDBCFilez` |
| File | `nissan_frontier_2015_candidate.dbc` |
| Size | 14,993 B (verified via API) |
| URL | https://github.com/alldogsoffroad/NissanDBCFilez/blob/main/nissan_frontier_2015_candidate.dbc |
| Stated basis | `VERSION` string: "derived from opendbc/nissan_xterra_2011.dbc (same F-Alpha platform). Signals marked CANDIDATE need on-vehicle validation." |
| Stated validation | README: a CAN-sniffing project to mate 2nd-gen Frontier/Xterra ECUs to a Ram 1500 8HP70; doc says "measured values from one vehicle", **2015 Frontier VQ40DE + RE5R05A**, Teensy sniffer, ~64 upshifts |

**Tested on:** a 2015 Frontier (per `8hp-tcu-open/docs/reference/nissan-frontier-can.md`),
and its ancestry is `opendbc`'s 2011 Xterra DBC. **Not** tested on a 2017. **[M]**

**Why it matters:** its 18 `BO_` messages are a strict subset of the 2017 log's 31 IDs, and
**all 18 match under the decimal reading** — zero misses, zero false positives. It is the
first DBC I found whose message set is actually this vehicle's. `nissan_2017.dbc` (the one
the existing report correctly rejects) shares only `0x002`/`0x372`/`0x374`/`0x384`/`0x644`/
`0x645` and gets `0x002`'s DLC wrong. **[H]** for the set match; **[M]** for any individual
signal scaling, since the file itself flags 5 signals `CANDIDATE`.

Two signals I could validate against the 2017 log directly: `BO_ 505 ENGINE_1` rpm at bit 23
(bytes 2-3 BE ×0.125) and `BO_ 384 ENGINE_RPM_ALT` rpm at bit 7 (bytes 0-1 BE ×0.125). In
the log these are **byte-identical mirrors on 2,359 of 2,359 frames** (`505[2:4] == 384[0:2]`
exactly), which is what `8hp-tcu-open` describes as "mirror on `0x180`". **[H]**

### 2.4 A 2018 Titan A61 **Service 22 DID set** — the first A61 evidence of any kind

The Titan CAN report's gap §8.7 says: *"Service 22 DIDs are confirmed only on 2009-2011
captures. No 2017 capture exists in the OBDb repository (its 2017 folder contains only
`command_support.yaml`)."* That is **correct for 2017** — I re-verified it (the 2017 folder
still holds exactly one file, 43 lines, zero Service 22 entries). But **2018 now has one**,
and 2018 is the same A61 body with the same VK56VD:

| Field | Value |
|---|---|
| Repo | `OBDb/Nissan-Titan` |
| File | `tests/test_cases/2018/command_support.yaml` |
| Size | 6,441 B, blob `5c5e1b35578117cf4ed504b41d6937b002abb16c` |
| Content | **45 distinct Service 22 DIDs on `7E0`** (82 across all modules, incl. `743`/`744`/`758`/`797`/`79B`/`707`/`723`) |
| Introduced | commit `1cb59d3f56bd5f44d88096d1da188393933a0b90` (2026-12-08, "Update command data for Nissan/Titan (#38)") |
| URL | https://github.com/OBDb/Nissan-Titan/blob/main/tests/test_cases/2018/command_support.yaml |

The DID list on `7E0`:

```
220101 220103 220107 220108 220110
220201 220202 220203 220204 22020D 22020E 22020F 220210
220E01 220E25 220E26 220E27 220E28 220E2E
221101 221102 221103 221106 221109 22110F 221110 221111 221114 221115 221117 22111A 22111F
221123 221125 22112D 22112E 221138 221146 221147 221148 22114E 221151 221152 221156 22115D
221164 221178 22117B 221183 221186
221201 221203 221204 221205 221208 221209 22120C 22120D 22120E 22120F 221210 22121A 22122A 22122B
221234 221236 221246 221255 221261 221262 221266
221302 221304 221305 22130A 22130C 22130E 221318 22131A
224007 224008 22F467
```

This **includes `22 12 01` (rpm)** and `22 11 01` (ECT) — the two DIDs the Titan report
flagged as having a formula but no captured reply (gap §8.8). **[H]** for the support claim;
the individual response fixtures exist for only 3 DIDs:

| DID | Fixture | Size / blob | Captured responses |
|---|---|---|---|
| `22 11 11` | `2018/commands/7E0.7E8.221111.yaml` | 109 B / `435a57e675a4d167e39921835b832308f876878e` | `7E8 04 62 11 11 4B` → fuel temp 25 |
| `22 11 14` | `2018/commands/7E0.7E8.221114\|din=C0.yaml` | 197 B / `38631c3656beca40b2f91dd43015609b464941ac` | `7E8 04 62 11 14 25` → 14.51; `…47` → 27.84 |
| `22 11 1F` | `2018/commands/7E0.7E8.22111F\|din=C0.yaml` | 211 B / `5be8fbf85ea03cbbd55509b6ed469cb5bafba36d` | `7E8 04 62 11 1F 4E` → 28 °C; `…9A` → 104 °C |

`22 11 1F` is labelled `TITAN_VARIABLE_VLV_TIM_OIL_T` — VVEL oil temperature, which is a
VK56VD-specific subsystem and therefore good evidence this really is an A61 VK56VD capture
rather than a carried-over A60 one. **[M]** (the label is the OBDb author's, not OEM).

Caveat on provenance: OBDb's own commit `6f15a99e` (2026-12-09) documents a policy of
excluding a year only with "at least 3 refusing captures from at least 2 people" — so the
`command_support.yaml` sets are corpus-derived from multiple contributors' captures, not a
single bench session. The 2018 file is a **support list**, and the three fixtures are the
only per-DID captured replies. **[M]** that the remaining 42 DIDs were answered rather than
merely attempted.

Also newly present: 2019 has **43** Service 22 DIDs on `7E0` (56 across all modules); 2020
and 2021 carry `743 22 0E01/0E25/0E26/0E27/0E28` (a TCM-side set, `743`→`763`). **[H]**

### 2.5 `fenugrec/nissutils` knows the Titan ECUID and the `S7254332` FID profile

Two separate, real pieces of tooling support.

**(a) An `EZ11D` SID-27 keyset.**

| Field | Value |
|---|---|
| Repo | `fenugrec/nissutils` |
| File | `cli_utils/ecuid_list.c` |
| Size | 9,769 B, blob `87900b86aa5ba5f89a17e47f67f4afcf161431d8` |
| Line | `{"EZ11D", 0xE7D29AFF},` |
| URL | https://github.com/fenugrec/nissutils/blob/master/cli_utils/ecuid_list.c |

Companion file `romdb/keysets.csv` (3,095 B) resolves that key to a row:

```
"E7D29AFF","C5C38441",,"C5C38441 s36k1/2 unsure"
```

So: `s27k = 0xE7D29AFF` (**[M]** — a literal in a public table, not a derived value), and
`s36k1 = s36k2 = 0xC5C38441` with the author's own note **"unsure"** (**[L]**).

Introduction: commit `568970b0d8` ("Add a bunch of keysets", fenugrec, **2020-10-26**). It is
present in every subsequent revision. **[H]**

A third file, `cli_utils/nisrom_keyfinders.c`, names `EZ11D` as an example of a *second*
SID-27 strategy:

> "what seems to be common (**6GE2C, EZ11D**) is to write both halfkeys to consecutive RAM
> locations, with a `MOV.W R0, @(disp, Rn)`"

That is the only public statement I found that the Titan's SID-27 key material is loaded by
a `MOV.W` pair in the ECM firmware — i.e. the key is reachable by static analysis of the
ROM, not only by the `gk` RAM scan. **[M]** (the author's observation, applied to
`EZ11D` by name, but the file gives no test vector for `EZ11D` specifically).

**(b) An `S7254332` FID profile that is 2 MiB and explicitly tentative.**

`cli_utils/nissan_romdefs.c` (blob `2e0c7c38cf79`) contains:

```c
[FID7254332] = { .fti = FID7254332,
        .FIDIC = "S7254332",   /** some tentative values here */
        .ROMsize = 2048*1024U,
        .ktype = NPK_UNK,
        .FIDbase_size = sizeof(struct fid_base1_t),  //not really; no MSTCR fields ?
        .features = ROM_HAS_ALTCKS | ROM_HAS_ALT2CKS | ROM_HAS_IVT2 | ROM_HAS_ECUREC,
        .packs_start = -8, .packs_end = -4, .pECUREC = 0, .pROMend = 4,
        .pIVT2 = 8, .IVT2_expected = 0x70004,
        },
```

What this establishes **[H]**:

- `S7254332` is a recognised FID string, and its **ROM size is 2,097,152 B** — the first
  independent public corroboration of the Titan report's §5.5 size derivation.
- The feature flags assert the ROM carries **alt checksums, alt2 checksums, an IVT2 and an
  ECUREC string** — i.e. the Titan-era image *is* expected to have the `alt2`/ECUREC layout
  that the wiki describes only for SH705x.
- `IVT2_expected = 0x70004` — same value as the two sibling 72533 profiles.

What it does **not** establish:

- `.ktype = NPK_UNK` — **no kernel exists**, so `nisprog` cannot flash this part.
- The comment "not really; no MSTCR fields ?" and "some tentative values here" mean the
  struct offsets were **guessed from the sibling 72533 profiles**, not measured on a Titan
  dump. **[L]**
- `ghidra_helpers/nissan_load.py` has the sibling line **commented out**:
  `#	fidtype("S7254332", "72543", 0x70004),` — the Ghidra loader does not handle it.
- The FID string is `S7254332`; the report's ECUID `EZ11D` is a different field. Nothing in
  the repo ties the two together. **[H]** for the gap.

### 2.6 The 2017 Titan ECM part-number table now exists as machine-readable data

Not a binary, but it closes the "what calibrations shipped" half of the identity question
with a citable, parseable source.

| Field | Value |
|---|---|
| Repo | `ihatealladvertising/EL19A-` |
| File | `EVIDENCE/NISSAN_ROM_FAMILY_INDEX/nissan_external_catalogue_claims.tsv` |
| Size | 716,125 B, 695 rows |
| Source of the Titan rows | [NTB17-053a](https://static.nhtsa.gov/odi/tsbs/2019/MC-10161342-9999.pdf), Table A p.4/10 |
| URL | https://github.com/ihatealladvertising/EL19A-/blob/main/EVIDENCE/NISSAN_ROM_FAMILY_INDEX/nissan_external_catalogue_claims.tsv |

51 rows are Titan. The 2017 A61 VK56VD rows, with 2WD/4WD split preserved:

- **2WD:** `23710-EZ10A…E` (5), `EZ11A…E` (5), `EZ16A…E` (5), `EZ17A…E` (5)
- **4WD:** `23710-EZ13A…E` (5), `EZ14A…E` (5), `EZ19A,C,D,E` (4), `EZ24A…E` (5), and one
  printed **`23710EX19B`** — the repo's own note flags this as *"the printed `EX19B` is
  retained verbatim, not silently corrected to `EZ19B`"*, i.e. a probable typo **in the
  Nissan bulletin itself**
- **2016 XD:** `EZ20B/C`, `EZ21B/C`, `EZ22B/C`, `EZ23B/C`

This is useful because it gives the full `EZ10x`–`EZ24x` envelope the Titan report's §5.15
and §5.2 were reaching for, with an OEM citation rather than a tuning-catalogue one. It
still does **not** resolve §5.1 (BED440-300 vs -310) or §5.2 (NEC027 vs NEC033), and it does
not touch the `EZ27A`/`EZ32x` part numbers from the HP Tuners and parts-catalogue threads.
**[H]** for the table, **[M]** for any single row's fitment.

### 2.7 `nulz-org/vq` — the largest public Nissan ROM corpus, and it has no Titan

| Field | Value |
|---|---|
| Repo | `nulz-org/vq` |
| Size | ~386 MB, 16,887 blobs, `master` |
| Description | "Nissan/Infiniti HR-series ECU toolkit … (VQ25HR, VQ35HR, VQ37VHR)" |
| URL | https://github.com/nulz-org/vq |

It carries **189 committed `.bin` images** under `rom-images/`, one directory per
`23710-` part number, each with an `.md5` and a `README.md`. Size histogram (verified from
the git tree, not filenames):

```
1,572,864 B  × 159   (SH7059, 1.5 MiB)
1,048,576 B  ×  28   (SH7058, 1.0 MiB)
    4,096 B  ×   1
  458,752 B  ×   1
```

**Zero 2,097,152 B images. Zero `EZ*`, `9BG*` or `9BN*` part numbers.** Path grep for
`titan`, `frontier`, `vq40`, `vk56`, `7253332`, `7254332`, `rm160`, `ripemd` returns **0
hits across all 16,887 paths**. **[H]**

Its value is indirect but real: `tools/hitachi_flasher/crypto.py` and the mirrored wiki
(`refs/nissanecu-wiki/*`) are a **local, complete, citable mirror** of the nissanecu
Miraheze wiki, including `Checksums.md`, `Bootmode.md`, `Ecu_hw.md` and `Crcs`. That means
the wiki pages the four reports cite can be re-read even if Miraheze goes down, and they
carry a stated retrieval date (2026-07-15) and CC BY-SA 4.0 licence. **[H]**

### 2.8 `ihatealladvertising/EL19A-` — a large, honest Nissan RE corpus

~723 MB, 6,610 blobs, 58 binary-ish files. It commits **13 one-megabyte ROM images** plus
their `.dat` containers, and it documents its own checksum verification. Relevant assets:

- `237109BE2C.bin` — **1,048,576 B**, blob `b79cf20f40f06ddc46f34f6483b7b29aec6ad406`,
  plus `237109BE2C.dat` at 1,118,483 B. `9BE2C` is a **2012** Frontier VQ40DE code
  (per the repo's own `uprev ecus.txt` cross-reference), **not** a 2017 `9BGx`. **[H]**
- `EVIDENCE/rr roms/9GC4B.bin` — 1,048,576 B, and `19GC4B_stock.zip` — 632,213 B.
  `9GC4B` is a **2015 Titan VK56DE** (A60) code, not the A61. **[M]**
- `EVIDENCE/side project/Nissan_Qashqai_2006_2.0i_140_hp_Hitachi_BEDxxx_MECxxx_OBD_NR.bin`
  — 2,097,152 B. **This is a BEDxxx/MECxxx 2 MiB Hitachi image, but it is a 2006 Qashqai
  2.0i**, not a Titan. Recorded because it is the only 2 MiB *Nissan* image I found on
  GitHub; it is the wrong vehicle. **[H]**
- `EVIDENCE/uprev ecus.txt` (2,784 lines) — a full UpRev ROM catalogue scrape. It has the
  complete **2017 Frontier `9BGx` list**: `9BG2A, 9BG2B, 9BG4B, 9BG5A, 9BG5B, 9BG5C` (AT) and
  `9BG3A, 9BG3B, 9BG3C` (MT). **It has no `EZ*` rows at all** — UpRev's public catalogue does
  not list the 2017 Titan, which is consistent with the Titan report's finding that UpRev
  sells the VK56VD suite separately and per-VIN. **[H]**
- `EVIDENCE/NISSAN_ROM_FAMILY_INDEX/nissan_rom_identifier_links.tsv` (941 rows) — links
  ROM-image IDs to model/year/engine. It has **2017 Frontier `9BG2A`–`9BG5C` rows** pointing
  at `237109BGxx.dat` paths that are **not in the repository**. The catalogue claims the
  files; the repo does not contain them. **[H]** — this is the closest anyone came to
  hosting a `9BGx` file, and it is a dangling reference.

I want to be explicit about that last point, because it is easy to over-read: **the TSV is a
catalogue, not an inventory.** `grep` of the full git tree for `9BG2A`, `9BG5C`, `9BN2A`,
`EZ11D` returns **zero file paths**. **[H]**

---

## 3. Negatives, by target

### 3.1 A 2017 Titan VK56VD stock ROM / binary — **not found**

Searched for, and got nothing:

- `EZ11D` as an ECUID in any file: only `nissutils`' keyset table and a `MOV.W` comment.
  No ROM, no `.bin`, no `.ori`, no `.dat`, no archive member. **[H]**
- `7Z2DDALN42` (HWID): **0 results in code search, 0 in issues, 0 in markdown.** Not
  present anywhere on GitHub. **[H]**
- `7254332` (FID) and `S7254332`: 19 and 33 results respectively, of which **every relevant
  one** is `fenugrec/nissutils`, `emtee40/Subaru-nisutils` (a fork), or `kaivyy/kiviTuner` /
  `nulz-org/vq` repeating the PCMflash module list. No ROM. **[H]**
- `EZ27A` (the HP Tuners `.hpt` filename from the Titan report's source 38): 999 results,
  all coincidental (Subaru `EZ1G…`, `EZ30` etc.). The `.hpt` file itself is not on GitHub.
  **[H]**
- `19FW4E` / `2Z2DDPMN82` (the R-Lab FID string from source 37): no relevant hit. **[H]**
- Files of exactly **2,097,152 bytes** in any Nissan-tagged repo: only the 2006 Qashqai
  image in `EL19A-` (§2.8) and Renault Megane diesel files in the same repo. None is a
  Titan. **[H]**
- Release assets: `nulz-org/vq` publishes only plugin/defs zips (largest 1.6 MB);
  `kaivyy/kiviTuner` publishes only installers; `Pytrex/NissanDefinitions` publishes an XML
  (712 KB) and a RAR (57 KB); `ihatealladvertising/EL19A-` publishes **no releases at all**.
  No ROM in any release asset. **[H]**
- `ihatealladvertising/EL19A-` contains **zero** `23710EZ*`, `23710-9BG*` or `23710-9BN*`
  files, despite its TSVs referencing them. **[H]**

**Conclusion:** the Titan ROM gap (§5.5, §5.9) stays open. Nobody has published one. The
`S7254332` profile in `nissutils` is the only public code that even *expects* the part, and
it was written from the sibling profiles without a dump.

### 3.2 A 2017 Frontier `9BGxA` / `9BNxA` binary — **not found**

- `9BG0A`, `9BG2A`, `9BG5C`, `9BG4B`, `9BN2A`, `9BN3D`, `9BN0A` as quoted strings with a
  Nissan context: **only** `ihatealladvertising/EL19A-`'s `uprev ecus.txt` and its derived
  TSVs, plus coincidental substring noise (Subaru `EZ1G…` blobs, password lists). **[H]**
- `23710-9BG`, `23710-EZ1`, `23710-EZ2`, `23710-EZ3`: **0 results each.** **[H]**
- The nearest real Frontier binary is `237109BE2C.bin` at 1,048,576 B — a **2012** code.
  The `9BE2C` family is a genuine `9Bxx` Frontier VQ40DE, one generation before `9BGx`, and
  its size **corroborates the report's 1 MiB expectation for `9BGx`** (§5.2). **[H]** for
  the size, **[H]** that it is not a 2017.

**Conclusion:** gap §5.6 ("a free, public `9BGxA` binary") stays open. What changed is that
the *existence* of a catalogue claiming those files is now documented (§2.8), and the
1,048,576 B size expectation is now independently confirmed on the same `9B` family.

### 3.3 Nissan checksum tooling and the `0x7` class — **the class is not implemented anywhere public**

This was listed as an unverified gap. It is now a verified negative, with a clear
explanation of *why*.

What exists:

| Implementation | Language | Covers | Source |
|---|---|---|---|
| RomRaider `ChecksumSTD` / `ChecksumALT` / `ChecksumALT2` | Java | `std`, `alt`, `alt2` (32-bit SUM+XOR, plus two SUM16) | https://github.com/RomRaider/RomRaider/tree/master/src/main/java/com/romraider/maps/checksum |
| `nissutils` `checksum_std` / `checksum_alt2` | C | `std`, `alt2` | https://github.com/fenugrec/nissutils/blob/master/cli_utils/nislib.c |
| `colecrouter/ecu-explorer` `NissanStd/Alt`, `NissanAlt2` | TypeScript | port of the RomRaider pair | https://github.com/colecrouter/ecu-explorer/blob/main/packages/core/src/checksum/algorithms.ts |
| `nulz-org/vq` `NissanXmlChecksumProvider` | Python | `std`/`alt`/`alt2` from RomRaider XML, and it **does** handle a 2 MiB image (`img_len in (0x80000, 0x100000, 0x180000, 0x200000)`) | https://github.com/nulz-org/vq/blob/master/tools/nulz_vq_plugin/checksums.py |
| `kaivyy/kiviTuner` `correct_isuzu_transtron_rom_checksum` | Rust | a *different* OEM's SH72533 checksum (Isuzu Transtron), 2 MiB included | https://github.com/kaivyy/kiviTuner/blob/main/crates/kivi-flashing/src/oem_checksum_crypto/asian_oem.rs |

What does **not** exist:

- **No implementation of a checksum "class" numbered `0x7`.** `nissan "checksum class"` → 0
  results. The `0x7` in the RomRaider ROM-list `CKS` column (the Titan row's `0x7`) has no
  counterpart in any public code. The RomRaider `ChecksumFactory` maps a definition's
  `type` attribute to a Java class name (`std`, `alt`, `alt2`, `copy`, `motronicSingle`,
  `motronicDouble`, `E38PCM`, `bytexor`) — there is **no numeric class registry at all**.
  **[H]** The `0x7` is therefore almost certainly a *RomRaider/catalogue convention for
  "which checksum set applies"*, not an algorithm identifier, and I could not find the
  legend that defines it. **[M]**
- **No implementation of the RIPEMD-160 ROM self-test.** `nissutils` only *detects* it:
  ```c
  /* Locate RIPEMD-160 magic numbers */
  if ((u32memstr(rf->buf, rf->siz, 0x67452301) != NULL) &&
      (u32memstr(rf->buf, rf->siz, 0x98BADCFE) != NULL)) {
      rf->has_rm160 = 1;
  }
  ```
  It sets a flag and prints a `RIPEMD160` column. It never computes the digest, never
  locates the stored hash, and never verifies or fixes it. **[H]**
- `nulz-org/vq` **does** ship a complete, correct, unkeyed `ripemd160()` (pure Python, in
  `tools/hitachi_flasher/crypto.py`, "matches low-ROM `0x00000830`"). But it is used for
  **RAM-kernel image framing** (`0xFFFF8500..0xFFFFBD00` trailer), **not** for the ROM
  self-test. It is SH7058/SH7059-only: the module's `KNOWN_ROM_SIZES` tops out at
  `0x180000` (1.5 MiB), and `grep` for `72533`, `0x200000` or `2048` in that file returns
  nothing. **[H]**
- The nissanecu wiki itself still says `## RIPEMD-160` → **"TODO; see 1KA6A ROM"**, and
  `ck_alt2` → **"Limited information due to 'recentness'"**. The mirror in
  `nulz-org/vq/refs/nissanecu-wiki/Checksums.md` preserves that TODO verbatim. **[H]**

**So the `0x7` gap is now a *verified* negative with a mechanism:** the Titan-era class needs
a RIPEMD-160 ROM digest that no public tool computes, and the only public RIPEMD-160 code in
the Nissan ecosystem is aimed at a different purpose on a smaller part. Anyone wanting to
verify a Titan ROM checksum has to write the RIPEMD-160 self-test themselves from the
firmware. **[H]** for the absence, **[M]** for the inference that `0x7` ≡ RIPEMD-160 +
`ck_alt2` + SUM16.

One genuinely useful side-result: `EL19A-` publishes a **worked six-field verification** of
a 1 MiB SH7058 ROM that shows exactly what a complete Nissan checksum set looks like when
all six fields are validated, including the recalculation dependency order:

> `EVIDENCE/EL19A_SIX_FIELD_CHECKSUM_VERIFICATION_V1.md` (15,179 B) —
> ALTCKS ADD `0x20404` / XOR `0x20408` over `[0x2040C,0x224A0)`; LOADER80 ALT2 XOR `0x099DC`
> / ADD `0x099E4` over `[0x08200,0x100000)` skipping `0x08200,0x099DC,0x099E4,0x20000`;
> calibration 16-bit `0x08200` over `[0x08202,0x20000)`; main 16-bit `0x20000` over
> `[0x20002,0x100000)`. Plus a target-side disassembly confirmation (`sub_21574`,
> `loc_215C6`, `sub_21642`).

That is the template a Titan verification would follow — but for a 1 MiB SH7058, not a 2 MiB
SH72533. **[H]** for the document, **[M]** for transferability.

### 3.4 DBC / CAN definition files — the two named ones are not this vehicle

| File | Repo | Verdict |
|---|---|---|
| `nissan_2017.dbc` | `rusefi/opendbc`, `commaai/opendbc` | **X-Trail.** The generator source is `opendbc/dbc/generator/nissan/nissan_x_trail_2017.dbc`, whose `BO_` set is `348, 438, 523, 665, 666, 768, 1055, 1107, 1108, 1273` — **none** of which appear in the 2017 Frontier log. The already-published `nissan_2017.dbc` shares only the common block. Confirms the existing report's rejection. **[H]** |
| `nissan_xterra_2011.dbc` | `commaai/opendbc` (`opendbc/dbc/`, 2,276 B) | **The real ancestor.** `BO_` set `2, 505, 561, 563, 573, 574, 595, 640, 644, 645, 852, 861, 1361, 1408, 1477` — 15 messages, of which **10 appear in the 2017 Frontier log** (`2, 505, 640, 644, 645, 852, 861, 1361, 1408, 1477`). The 5 that do not (`561, 563, 573, 574, 595` — the `ENGINE_2/3/4/7` and `TCU_1` block) are the pre-2012 A60-era engine/TCU IDs that the 2017 truck replaced with `0x160/0x174/0x176/0x177/0x180/0x182/0x1F9`. This is a far better starting point than `nissan_2017.dbc` (which matches 5). **[H]** |
| `nissan_frontier_2015_candidate.dbc` | `alldogsoffroad/NissanDBCFilez` | **The best match.** 18 messages, all 18 in the log. §2.3. **[M]** |
| `NISSAN_CPLAT.dbc.txt`, `NISSAN_EU.dbc.txt` | `rusefi/rusefi_documentation` (`OEM-Docs/Nissan/`) | Present (51,524 B / 28,577 B) but not parsed here; they are EU-platform files, unlikely to help a USDM A61/D40. **[L]** |

Searches for `"nissan" "titan" extension:dbc` and `"nissan" "frontier" extension:dbc`
return **0**. There is **no Titan DBC on GitHub** in any form. **[H]**

`ElDominio/CANBUSlogs` (404 blobs, 29 top-level vehicle folders) — **no Nissan folder at
all**; it holds evox, GT350, Genesis, Subaru, Civic, Camaro, Durango, Ferrari, Mazda3,
Infiniti G35, 350Z. **[H]** `mitchdetailed/CAN_Log_Repository` — 3 blobs, no Nissan. **[H]**

### 3.5 CAN capture logs — nothing for the Titan, and the Frontier one is already known

- **2017 Titan:** no candump, no ASC, no BUSMASTER, no `.trc`, no `.blf`, no `.log`. Searches
  `candump nissan titan`, `extension:log nissan titan`, `"7E0" "7E8" nissan titan log`,
  `"Titan" "VK56VD" CAN ids` all produce either 0 relevant hits or parts-catalogue noise.
  **[H]** Gap §8.1 of the Titan CAN report stays open.
- **2017 Frontier:** the only public raw capture is still
  `rusefi_documentation/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log`
  (2,076,889 B, blob `864ae4d070d163a594d6b0c5992323bb82e3d88e`) — the file the existing
  report already has. It is **not** stationary (§2.2) but it is only a park-manoeuvre. **[H]**
- **Same-family moving captures:** the 2011 Xterra `.trc` set (§2.1) is the real find. **[H]**
- `Wal33D/OBD-Droid` `docs/vehicle-profiles/2017_Nissan_Frontier_VIN000000.md` — a
  2017 Frontier baseline scan, but it is explicitly a **synthetic example**: VIN
  `1N6AD0EV0HN000000` is labelled "invented example, fails the check digit", and the
  calibration ID it reports (`19BG72B`) is not a real 2017 code (the real set is `9BG2A`…
  `9BG5C`). **Do not cite this as a capture.** **[H]** that it is synthetic.

### 3.6 `Nissan-Titan` / `Nissan-Frontier` OBDb repos with **2017** Service 22 — still absent

- `OBDb/Nissan-Titan` 2017: **1 file** (`command_support.yaml`, 43 lines), Mode 01 only,
  **0 Service 22 entries**. Confirmed again. **[H]**
- `OBDb/Nissan-Frontier`: years present are 2005, 2012, 2014, 2016, 2019, 2022–2026.
  **There is no 2017 folder at all.** Service 22 fixtures exist only from 2022 onward
  (`7E0.7E8.221101`, `221103`, `221106`, `221117`, `221209`, …) and on the 2023 `740`→`760`
  TCM pair. **[H]**
- The 2016 Frontier folder is Mode 01 only. **[H]**
- So for the Frontier, the "no 2017 DID sweep" gap (§9.6) **stays open**, and the Titan's
  §8.7 is *partly* closed by the 2018 A61 set (§2.4) — but 2017 specifically is still
  empty.

### 3.7 SH72533 boot-mode / bench-pinout work — nothing

- `"SH72533" boot` → 7 results, of which the only substantive ones are
  `kaivyy/kiviTuner`'s catalogue entries ("EFI S7253332N (Hitachi SH72533/2MB)", "SH72533
  Gen 2 (2014+) Calibration") and `nulz-org/vq`'s copy of the PCMflash module list. All are
  **compatibility tables**, not boot-mode procedures. **[H]**
- `"R5F72533"` → 3 results: the RomRaider unbrick-thread mirror in `nulz-org/vq`, an
  ingestion script, and a Renesas part DB row. No pinout, no pad map, no procedure. **[H]**
- `BED440` → 10,896 results, **all** coincidental (`bank_BE.asm` disassemblies, `fopro`
  files, hashes). **Zero** Nissan. **[H]**
- `NEC027` / `NEC033` → 118 / 111 results, **all** coincidental (Fallout 2 mod files,
  FIPS county tables). **Zero** Nissan. **[H]**
- Issue searches `"BED440 nissan"`, `"R5F72533"`, `"SH72533 boot mode pinout"` → **0 each**.
  `"nissan hitachi bench ecu boot"` → 2, both irrelevant. **[H]**
- `fenugrec/npkern` — the kernel builder. Its platform files are
  `platf_7050.c`, `platf_7055.c`, `pl_flash_7051.c`, `pl_flash_7055_350nm.c`,
  `pl_flash_705x_180nm.c`, and its linker scripts `lkr_7051/7054/7055_7058/subaru_*`. **No
  72533 platform, no 72533 linker script.** **[H]** The kernel gap in `S7254332`'s
  `.ktype = NPK_UNK` is therefore structural, not a missing config.

**Conclusion:** Titan gaps §5.4 (SH72533 package on BED440), §5.17 (BED440 PCB photo / pad
map / bench pinout) and §5.18 (destructive boot on entry) all stay open. The `0x7`-class
finding in §3.3 explains part of why: nobody has a Titan dump to reverse, so nobody has
needed the pinout.

---

## 4. What this closes, and what it does not

### 4.1 Frontier — `docs/2017-frontier-vq40de-ecu.md` §5

| Gap | Status after sweep |
|---|---|
| §5.2 byte size of a `9BGxA` read | **Strengthened, not closed.** `237109BE2C.bin` is a real 1,048,576 B `9Bxx` Frontier VQ40DE image (`EL19A-`, blob `b79cf20f40f06ddc46f34f6483b7b29aec6ad406`). Same family, one generation earlier. **[H]** |
| §5.3 whether `9BGx` uses RIPEMD-160 / `ck_alt2` | **Still open, but better framed.** No public `9BGx` ROM to test. `nissutils` flags `has_rm160` by magic-number presence only; `S7254332`'s profile asserts `ALT2CKS` for the 72533 generation, which is suggestive for the sibling `9BGx`. **[L]** |
| §5.6 a free public `9BGxA` binary | **Still open — verified negative.** 0 files. But a *catalogue* claiming `237109BGxx.dat` exists (`nissan_rom_identifier_links.tsv`), with the files absent. **[H]** |
| §5.5 CAN IDs for NATS BCM↔ECM, and the mapping of the 31 broadcast IDs | **Partly closed.** The radix correction (§2.2) plus the `alldogsoffroad` DBC (§2.3) gives module-level senders for 18 of 31 IDs, with `ECM`/`TCM`/`XXX` attribution and a 2015 vehicle test. NATS exchange still unmapped. **[M]** |

### 4.2 Frontier — `docs/2017-frontier-vq40de-can-addresses.md` §9

| Gap | Status |
|---|---|
| §9.1 no ID→module mapping for the 31 broadcast IDs | **Largely closed for 18 of 31.** `nissan_frontier_2015_candidate.dbc` assigns `ECM` to `0x160/0x180/0x182/0x1F9/0x551/0x580`, `TCM` to `0x174/0x176/0x177/0x1A5`, `XXX` to the rest; corroborated by the `8hp-tcu-open` ROM decode naming `0x174/0x176/0x177` as TCM→ECM. **[M]** |
| §9.3 whether `0x505` is a re-framed `0x384` | **Resolved: partly.** Under the corrected IDs, `0x1F9` bytes 2-3 are **byte-identical** to `0x180` bytes 0-1 on **2,359 of 2,359** frames — an exact mirror of the rpm pair, not a coincidence. A second covarying pair, `0x1F9[6]` (89/90) ↔ `0x180[7]` (16/17), turned out **not** to be an offset but a mutually-exclusive state encoding: `(89,16)` never occurs, and the two agree *less* often than chance (1,295 observed vs 1,414 expected). So `0x1F9` shares the rpm pair as a **value** and a state field as a **rule** — it is not a payload copy. `8hp-tcu-open` independently calls `0x1F9` a "mirror on `0x180`". **[H]** |
| §9.4 `0x644`/`0x645` scalings cannot be verified | **Closed.** Two rolling windows in the 2017 log plus the 2011 Xterra driving capture both give a wheel/vehicle ratio of **1.672** (977 samples, p10 1.656, p90 1.682). `0x284`/`0x285` are km/h-scaled; `0x280` is miles-scaled. **[H]** for the ratio, **[M]** for the unit. |
| §9.5 no moving capture exists | **Closed for the engine family, not for the 2017 model year.** 2011 Xterra `.trc` set, 36 mph, live wheel speeds (§2.1). The 2017 log also has two low-speed rolling windows (§2.2). **[H]** |
| §9.6 no DID sweep for this vehicle | **Still open.** No 2017 Frontier Service 22 data anywhere. **[H]** |
| §9.9 no public 2017 Titan capture to compare the ID block against | **Still open.** No Titan capture exists. But the `0x002/0x174/0x176/0x177/0x180/0x182/0x1F9/0x280/0x284/0x285/0x354/0x385/0x421/0x551/0x580/0x5C5/0x60D/0x625` block is now shown to be **shared with the 2011 Xterra**, i.e. it predates 2017 by six years on the same platform. That makes Titan reuse *more* likely, not less. **[M]** |
| §9.10 whether a D40 has a CAN gateway | **Unchanged.** Nothing found. **[L]** |

### 4.3 Titan — `docs/2017-titan-vk56-ecu.md` §5

| Gap | Status |
|---|---|
| §5.5 byte size of any 2017 Titan dump | **Corroborated, not observed.** `nissutils` `FID7254332.ROMsize = 2048*1024U`, and `kiviTuner`/PCMflash both list "S7253332N (Hitachi SH72533/2MB)". Three independent statements of 2 MiB; still no observed file. **[M]** |
| §5.9 whether `7254332` uses the LOADER/FID/IVT2/ECUREC layout | **Partly answered.** `nissutils` asserts `ROM_HAS_ALTCKS \| ROM_HAS_ALT2CKS \| ROM_HAS_IVT2 \| ROM_HAS_ECUREC` and `IVT2_expected = 0x70004` for `S7254332` — so yes, by that profile's expectation. But the same file says "some tentative values here" and "not really; no MSTCR fields ?". **[L]** |
| §5.8 SID-27 algorithm, scode and keyset for the Titan | **Partly answered.** `EZ11D` → `s27k = 0xE7D29AFF` (literal, **[M]**), `s36k1/2 = 0xC5C38441` (author says "unsure", **[L]**), plus the `MOV.W` halfkey-loading observation. Scode still unknown. |
| §5.14 whether a genuine Nissan DAMOS/A2L exists | **No new evidence.** Nothing on GitHub. **[L]** |
| §5.15 `EZ20x`-`EZ23x` XD-exclusivity | **Unchanged**, but the full `EZ10x`–`EZ24x` table with 2WD/4WD split is now machine-readable (§2.6). **[M]** |
| §5.17 BED440 PCB photo / pad map / bench pinout | **Still open — verified negative.** 0 hits for `BED440` in any Nissan context. **[H]** |
| §5.18 whether SH72533 boot is destructive on entry | **Still open.** No procedure published. `npkern` has no 72533 platform at all. **[H]** |
| §5.1 BED440-300 vs -310; §5.2 NEC027 vs NEC033 | **Still open.** No new source. **[L]** |

### 4.4 Titan — `docs/2017-titan-vk56-can-protocols.md` §8

| Gap | Status |
|---|---|
| §8.1 no public raw 2017 Titan capture | **Still open — verified negative.** **[H]** |
| §8.7 Service 22 only confirmed on 2009-2011 | **Partly closed.** 2018 A61 has **45** DIDs on `7E0` with 3 captured replies, including `22 12 01` (rpm) and `22 11 1F` (VVEL oil temp). 2017 still has none. **[M]** |
| §8.8 `0x1201` rpm formula but no captured reply | **Closed for A61-adjacent.** `22 12 01` is in the 2018 support list; the formula from the Pelican/OBDb set (×12.5) is unchanged but now has an A61 attestation that the DID is answered. **[M]** |
| §8.5 no identifier-to-module mapping | **Still open for the Titan**, but the shared F-Alpha block (§4.2) is now a strong prior. **[M]** |
| §8.6 wake-up message identifier | **Still open.** **[L]** |

---

## 5. The one thing I would chase next

The 2011 Xterra `.trc` set (§2.1) is a **complete, stationary-plus-moving, 29-ID dataset for
the VQ40DE platform with labelled manoeuvres** — `not-running-P-R-N-D-P`, `into-d-and-50mph`,
`driving-3st-gear-WOTish`, `idling-without-maf`, `turning-car-on-and-cranking`. Combined with
the 2017 Frontier log's park-manoeuvre and the `alldogsoffroad` DBC, that is enough to build
and **validate** a Frontier DBC signal-by-signal, which is the thing the Frontier CAN report
says cannot currently be done. The Xterra is a 2011 and the Frontier is a 2017, so it proves
structure and scaling, not 2017-specific behaviour — but it is the first dataset on this
platform where a signal can be checked against a known vehicle state at 36 mph.

The second thing: the `EL19A-` six-field checksum document (§3.3) is a working template for
verifying a Nissan ROM's complete checksum set, including target-side disassembly
confirmation. If a Titan dump ever surfaces, that is the method to apply to it — extended
with a RIPEMD-160 self-test that nobody has written yet.

---

## 6. Repository index (everything inspected, with what it was worth)

| Repo | What it had | Value |
|---|---|---|
| `rusefi/rusefi_documentation` | 2017 Frontier log + readme; **2011 Xterra `.trc` moving set**; `nissan_xterra_2011.dbc` | **Highest.** §2.1, §2.2 |
| `OBDb/Nissan-Titan` | **2018 A61 Service 22 DID set** + 3 fixtures; 2017 Mode-01 only | **High.** §2.4 |
| `alldogsoffroad/8hp-tcu-open` | `nissan-frontier-can.md` (0x177/0x174/0x176 ROM decode, `0x421` gear map, bench plan) | **High.** §2.2, §2.3 |
| `alldogsoffroad/NissanDBCFilez` | `nissan_frontier_2015_candidate.dbc` | **High.** §2.3 |
| `fenugrec/nissutils` | `EZ11D` keyset; `S7254332` FID profile; RIPEMD detection; `checksum_alt2` | **High.** §2.5, §3.3 |
| `ihatealladvertising/EL19A-` | Titan P/N table; 1 MiB `9BE2C`; six-field checksum doc; UpRev catalogue | **Medium-high.** §2.6, §2.8, §3.3 |
| `nulz-org/vq` | 189 ROM images (no Titan); nissanecu wiki mirror; RIPEMD-160 impl; 2 MiB-aware checksum provider | **Medium.** §2.7, §3.3 |
| `kaivyy/kiviTuner` | SH72533 catalogue entries; Isuzu SH72533 checksum | **Low-medium.** §3.3 |
| `kaivyy/ApexECUVault` | 370 historic Nissan bins (16–64 KB), 191 XDFs, no 9BG/EZ | **Low.** |
| `commaai/opendbc` | `nissan_xterra_2011.dbc`, X-Trail 2017 DBC | **Medium** (ancestry). §3.4 |
| `RomRaider/RomRaider` | `ChecksumSTD/ALT/ALT2`, no numeric class registry | **Medium.** §3.3 |
| `Pytrex/NissanDefinitions` | Titan `ZJ05B.xml`, `ZR35B.xml` — both A60 VK56DE | **Low.** |
| `colecrouter/ecu-explorer` | TypeScript port of the RomRaider Nissan checksums | **Low.** |
| `danbrunski/canary` | 2008 Xterra VQ40DE PID probe, ROM map | **Low.** |
| `fenugrec/npkern` / `fenugrec/nisprog` | No SH72533 platform; no 72533 linker script | **Negative value.** §3.7 |
| `ElDominio/CANBUSlogs` | No Nissan folder | **Nil.** |
| `mitchdetailed/CAN_Log_Repository` | 3 blobs, no Nissan | **Nil.** |
| `Wal33D/OBD-Droid` | Synthetic 2017 Frontier profile (fake VIN) | **Nil — do not cite.** §3.5 |
| `Mearman/obd`, `ebjerk01/opentune`, `firefighter-19/tuneforge`, `lowdown1983/m2-oem-database`, `rynbrd/r51-ecu`, `EcuDrugWash/Nissan-ECU-reflashing-tool` | No relevant artefact | **Nil.** |

---

*Read-only sweep. No repository was written to, no PR opened, no calibration file
downloaded or redistributed. Working scratch and query JSON: `/agent/sweep/`.*
