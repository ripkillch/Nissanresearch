# 2017 Nissan Frontier D40 / VQ40DE — CAN Bus and Diagnostic Protocol Reference

**Scope.** A focused companion to `2017-frontier-vq40de-ecu.md`, covering only the communication layer: the physical bus, the diagnostic generations, the confirmed CAN identifiers and their observed behaviour, OBD addressing, the Service 22 DID set, and the CAN-related DTCs. Where the main report says "500 kbps, 11-bit, 7E0/7E8" and moves on, this document shows the evidence and gives the addresses.

**How to read confidence.** **[H]** high, **[M]** medium, **[L]** low. "Unverified" means no public source and no guess.

**What is new here versus the main report.** The main report asserted the CAN basics from the FSM and a 31-ID capture. This document (a) parses that capture frame by frame, (b) gives a complete ID table with observed rates, DLCs and byte ranges, (c) identifies the rolling counters and their moduli — which is the thing you need before you can replay or inject any of these frames, (d) reconciles the capture against the one public 2017-Nissan DBC and states exactly where that DBC does not fit, and (e) lists the CAN DTC set with the units each one implicates.

---

## 1. Physical layer

### 1.1 Bus parameters

| Property | Value | Confidence |
|---|---|---|
| Bit rate | **500 kbps** | **[H]** — three independent sources: the capture file header (`***CHANNEL 1 - Canary1 - 500000 bps***`), Racelogic's D40 database ("The CAN bus must be configured at a baud rate of 500k"), and the FSM's ISO 15765-4 statement |
| Identifier width | **11-bit standard only** | **[H]** — 36,649 frames in the capture, **zero** extended frames |
| Physical pins at the DLC | **CAN-H = J1962 pin 6, CAN-L = pin 14** | **[H]** (Racelogic D40 PDF; ISO 15765-4) |
| Protocol | **ISO 15765-4 / SAE J1979** for legislated diagnostics; Nissan's "Diag on CAN" for enhanced | **[H]** — the 2010 D40 EC section states "ISO15765-4 is used as the protocol" |
| Termination | **two** resistors, in the **ECM** and the **IPDM E/R** | **[H]** — FSM LAN-89: "ECM and IPDM E/R have a termination circuit" |
| Termination resistance, ECM side | **108-132 Ω** measured across **ECM terminals 114 (CAN-H) and 113 (CAN-L)**, connectors disconnected | **[H]** — FSM LAN-89 |
| Termination resistance, IPDM side | **108-132 Ω** measured across **IPDM E/R terminals 39 and 40** | **[H]** — FSM LAN-89 |

**Sources:** [2016 Frontier D40 FSM LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf); [Racelogic Nissan Frontier (D40) 2004-2021 CAN database](https://www.racelogic.co.uk/_downloads/vbox/Vehicles/Other/Docs/Nissan-Frontier%20(D40)%202004-2021.pdf); [rusefi 2017 Frontier CAN log](https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log); [2010 Frontier D40 FSM EC section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2010%20Frontier%20D40%20Service%20Manual%20USDM%20(SM0E-1D40U0)/EC.pdf).

### 1.2 The Mexico exception — and why it matters for pinouts

The FSM gives **two different ECM CAN pin pairs depending on destination**:

| Variant | CAN-H | CAN-L | Confidence |
|---|---|---|---|
| **VQ engine models except for Mexico** | ECM **114** | ECM **113** | **[H]** (FSM LAN-89) |
| **VQ engine models for Mexico** | ECM **94** | ECM **86** | **[H]** (FSM LAN-89) |

**Those Mexico numbers (94/86) are the classic 121-pin layout**, which is what the rusEFI 121-pin page documents for every 2004-2015 Nissan V6/V8 ("CAN is on 86 (low) and 94 (high), K-line diagnostics on 85") **[H]** ([rusEFI 121-pin variations](https://wiki.rusefi.com/Nissan-121-variations/)). So the FSM is quietly telling you that **the Mexican-market VQ40DE Frontier kept the old 121-pin ECM** while the US/Canada truck moved to the 128-terminal three-connector unit.

**Practical consequence:** if you are handed a Frontier ECM and the CAN pins are 86/94, you have the older 121-pin unit and the 128-terminal pinout in the main report does not apply. If they are 113/114, you have the 2016-2017 US unit. **[H]** for the pin pairs, **[M]** for the "Mexico = 121-pin" identification (it is the only reading consistent with both documents, but neither states it outright).

### 1.3 ECU-side terminals for the 2017 US truck

From the Mitchell transcription and the FSM E55 end view, agreeing:

| Function | Terminal | Wire | Confidence |
|---|---|---|---|
| **CAN-H** | **E55 pin 114** | BLU | **[H]** |
| **CAN-L** | **E55 pin 113** | PNK | **[H]** |
| **K-LINE** | **E55 pin 104** | PPL | **[H]** |
| Ignition switch input | E55 pin 109 | WHT/RED | **[H]** |
| Battery + (hot at all times) | F73 pin 26 | RED/BLK | **[H]** |
| ECM relay output | F57 pin 49 | GRY | **[H]** |
| ECM relay coil drive | F73 pin 31 | BRN | **[H]** |
| Grounds | F73 12, F73 16, E55 123, 124, 127, 128 | BRN/PPL/GRY/BLK/BRN | **[H]** |

**Source:** [rusefi 2017 Frontier VQ40DE ECM pinout](https://github.com/rusefi/rusefi_documentation/blob/master/OEM-Docs/Nissan/2017-Nissan-Frontier-VQ40DE-ECM-pinout.md), transcribed from Mitchell diagrams 561664-561668; corroborated by the FSM E55 connector end view.

**Note the K-line is still physically present on pin 104** even though the truck is a CAN vehicle. **[H]** That is normal for this generation — the FSM's DDL table keeps a DDL2/K-LINE row alongside Diag-on-CAN **[H]** — but I found no evidence that anything on a 2017 US truck actually uses it for diagnostics. Treat it as a vestigial fallback, not a working path. **[M]**

---

## 2. The diagnostic generations

| Generation | Harness | Speed | Used on a 2017 D40? | Confidence |
|---|---|---|---|---|
| **Consult-I / DDL1** | `Tx Rx` pair | 9600 baud, 153.6 kHz clock (legacy) | **No.** The FSM's DDL1 row is a Tx/Rx pair "for trouble diagnosis" with CAN carrying control — a different thing from the 1989-2000 14-pin DDL1 | **[H]** for the FSM row, **[H]** that the legacy bus is absent |
| **Consult-II / DDL2** | `K-LINE` | 10,400 bps KWP2000 | **Physically present** (E55-104) but the FSM describes it as diagnosis-only with CAN doing control. No evidence of live use | **[H]** for presence, **[M]** for "not used" |
| **Consult-III plus / Diag on CAN** | `CAN-H CAN-L` | **500 kbps, 11-bit** | **Yes — this is the path** | **[H]** |

The FSM's own table, verbatim:

```
| Name        | Harness     | Description                                                              |
| DDL1        | Tx Rx       | It is used for trouble diagnosis. (CAN-H and CAN-L are used for controlling) |
| DDL2        | K-LINE      | It is used for trouble diagnosis. (CAN-H and CAN-L are used for controlling) |
| Diag on CAN | CAN-H CAN-L | It is used for trouble diagnosis and control.                             |
```

**[H]** — [2016 Frontier FSM LAN, "DIAG ON CAN : System Description"](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf). The parenthetical "CAN-H and CAN-L are used for controlling" on the DDL1 and DDL2 rows is Nissan's way of saying those lines are *diagnostic-only* channels that coexist with a CAN bus that does the actual control work.

---

## 3. OBD addressing

| Item | Value | Confidence |
|---|---|---|
| Physical request, engine ECM | **`0x7E0`** | **[H]** |
| Physical response, engine ECM | **`0x7E8`** | **[H]** |
| Functional (broadcast) request | **`0x7DF`** | **[H]** |
| Physical request, TCM | `0x7E1` → response `0x7E9` | **[M]** — the standard ISO 15765-4 pairing; not confirmed on this vehicle by a capture |
| Addressing format | **normal 11-bit**, not normal-fixed 29-bit (`18DA…`) | **[H]** — zero extended frames in the capture, and every Pelican parameter is filed as `7E0 → 7E8` |

**Sources:** ISO 15765-4:2005 §6.3.1.2 for the 11-bit-vs-29-bit requirement ([copy](https://testerpresent.com.au/DiagInfo/ISO%2015765-4%202005E.pdf)); [Cross-Manufacturer Scan Tool Implementation Reference §7.2, §14.6](https://testerpresent.com.au/DiagInfo/Scan_Tool_Cross_Manufacturer_Implementation_Reference.pdf) for the Nissan `7DF`/`7E0`/`7E8` table; [Pelican Frontier parameter list](https://pelican.clutch.engineering/cars/nissan/frontier/parameters) for `Module 7E0 → 7E8 Engine` on this exact vehicle.

---

## 4. The confirmed 11-bit identifier set

### 4.1 Capture provenance and method

- **File:** `2017_Frontier_FWD.log`, published by the rusEFI project in its OEM-Docs folder **[H]** ([raw file](https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log)).
- **Logger:** BUSMASTER 3.2.2, channel "Canary1", **500000 bps**, session start 2 July 2024 15:22:33.750 **[H]** (file header).
- **Size and shape:** **36,649 frames over 24.16 s**, **31 unique identifiers**, **all standard 11-bit**, **zero extended frames**, **zero transmit frames** — a pure listen-only broadcast capture, not a diagnostic session **[H]** (parsed for this document).
- **Direction:** all `Rx`. There is no `7Ex` traffic anywhere in the file, which confirms no tester was present **[H]**.

**This is the only public raw CAN capture of a 2017 Frontier that I could find.** **[H]** for the negative — I checked the rusefi OEM-Docs Nissan folder, opendbc, ElDominio/CANBUSlogs and mitchdetailed's log repo.

### 4.2 Complete identifier table

Rates are frames per second over the 24.16 s window. "Distinct vectors" is the count of unique 8-byte payloads observed — a low number means the frame is largely static in this capture, which is a strong hint it carries a status flag rather than a measurement.

| Hex ID | Dec | Rate (Hz) | DLC | Distinct | Byte range (min-max per byte) | Signal name (2015 DBC) |
|---|---|---|---|---|---|---|
| `0x0174` | 372 | **100.04** | 8 | **48** | `255, 231, 28, 17-170, 0-15, 0, 0, 0` | **TCM_GEAR** — byte4 is a 4-bit counter; bytes 0-2 fixed |
| `0x0176` | 374 | **100.04** | 7 | 1780 | `0, 0-155, 0-3, 0-255, 0, 0, 0-15` | **TCM_SPEEDS** — byte6 4-bit counter; byte3 is live |
| `0x0177` | 375 | 100.04 | 6 | **3** | `0, 0-16, 0, 0-1, 0, 120` | **SHIFT_TORQUE_REQ** — near-static here |
| `0x0002` | 2 | **100.00** | 5 | 709 | `173-245, 255, 0-7, 7, 0-255` | **STEERING** — byte4 is a rolling value |
| `0x02DE` | 734 | **99.96** | 8 | **1** | `0,0,0,0,0,0, 21, 204` | constant `00 00 00 00 00 00 15 CC` |
| `0x01A5` | 421 | 99.79 | 5 | **16** | `15-255, 254, 0, 34, 0` | byte0 **high nibble** mod-16 counter, low nibble `0xF` |
| `0x0160` | 352 | 97.64 | 7 | 721 | `47-73, 3-244, 0-255, 0-20, 0-200, 235-255, 32-240` | **THROTTLE** — byte5 near-constant 235-255 |
| `0x0180` | 384 | 97.64 | 8 | 2106 | `17-38, 0-255, 50-64, 2-244, 1-255, 0-30, 48-255, 16-17` | **ENGINE_RPM_ALT** — byte6 byte counter |
| `0x0182` | 386 | 97.64 | 8 | 502 | `255, 0, 0, 0, 0-24, 16-31, 0-64, 0-255` | **ENGINE_TORQUE** — byte5 is a **5-bit counter (mod 32)** |
| `0x01F9` | 505 | 97.64 | 8 | 187 | `232, 0, 17-38, 0-255, 0, 0, 89-90, 0` | **ENGINE_1** — mirrors `0x0180` bytes 0 and 3 |
| `0x0245` | 581 | **50.00** | 8 | **4** | `255, 224, 0, 24, 0, 0, 255, 224-227` | near-static, slow counter byte7 |
| `0x0284` | 644 | **50.00** | 8 | 702 | `0-4, 0-254, 0-4, 0-254, 0-2, 0-255, 0-255, 0-255` | **ABS_1** — byte6 mod-256 counter; bytes 0-3 four 16-bit |
| `0x0285` | 645 | **50.00** | 8 | 719 | `0-4, 0-254, 0-4, 0-254, 0, 0, 0-255, 0-255` | **ABS_2** — byte6 mod-256 counter |
| `0x0292` | 658 | **50.00** | 8 | 1118 | `118-133, 7-248, 0-255, 127-143, 15-255, 160, 0-21, 0` | dense multi-signal; byte5 constant `0xA0` |
| `0x0215` | 533 | 49.96 | 6 | **1** | `255, 252, 255, 0, 255, 255` | **constant** |
| `0x0216` | 534 | 49.96 | **1** | **1** | `64` | single-byte constant heartbeat |
| `0x0280` | 640 | 49.96 | 8 | 378 | `2, 97-178, 0, 0, 0-2, 0-255, 55-102, 0` | **SPEED** — byte1 and byte5 live |
| `0x0355` | 853 | 25.00 | 7 | 148 | `0-2, 0-253, 0, 0, 0, 0, 96` | byte6 constant `0x60` |
| `0x0354` | 852 | 25.00 | 8 | 220 | `0-2, 0-255, 0, 0, 0, 0-24, 4-20, 0` | **SPEED_BRAKE** |
| `0x0421` | 1057 | 17.09 | 3 | **5** | `0-32, 0, 0` | **GEARBOX** — P/D/R selector |
| `0x035D` | 861 | 10.14 | 8 | **2** | `193, 3, 0, 0, 0-16, 0, 0, 0` | **BCM** |
| `0x0358` | 856 | 10.06 | 8 | **1** | `1, 64, 0, 0, 2, 0, 0, 0` | **constant** |
| `0x05C5` | 1477 | 10.02 | 8 | **1** | `64, 2, 50, 197, 0, 12, 0, 0` | **MILEAGE** — constant `40 02 32 C5 00 0C 00 00` |
| `0x002A` | 42 | 10.02 | 6 | **4** | `0,0,0,0,0, 0-12` | near-static, slow byte5 |
| `0x060D` | 1549 | 10.02 | 8 | **1** | `0, 6, 0, 0, 0, 0, 32, 0` | **constant** |
| `0x0385` | 901 | 10.02 | 7 | **1** | `132, 0, 0, 0, 0, 0, 0` | **constant** |
| `0x0560` | 1376 | 9.98 | 4 | 24 | `81-82, 16-67, 0-82, 0` | **TCM_STATUS_MUX** |
| `0x0625` | 1573 | 9.98 | 6 | **1** | `50, 128, 255, 29, 0, 0` | **constant** `32 80 FF 1D 00 00` |
| `0x0551` | 1361 | 9.77 | 8 | 213 | `124, 0-255, 0, 128, 0, 2, 128, 255` | **ENGINE_5** |
| `0x06E2` | 1762 | 9.77 | 8 | 130 | `0, 0, 60-63, 0-15, 0-234, 132-172, 0, 0` | two live signals |
| `0x0580` | 1408 | 9.77 | 8 | 117 | `0-2, 0-255, 64, 0-6, 0, 48, 0, 25` | **ENGINE_6** |

**All figures in this table are [H]** — direct measurements from the published log.

> **CORRECTION — the ID column in earlier versions of this table was wrong.** The BUSMASTER log is written in **decimal**, not hex: its header carries `***DEC***` on line 6, and **13 of the 31 ID tokens are impossible as 11-bit hex** (`0852`, `1057`, `1361`, `1477`, `1762`, … all exceed `0x7FF`) while **all 31 are valid decimal**. Earlier versions of this table read those tokens as hex and therefore mislabelled **every** identifier. Rates, DLCs, distinct-payload counts and byte ranges were all correct and are unchanged. Independent confirmation that decimal is right: `alldogsoffroad/NissanDBCFilez` `nissan_frontier_2015_candidate.dbc` declares exactly **18 messages**, and all 18 appear in this log under decimal reading with **zero misses and zero false positives**.

### 4.3 What the counters tell you (the practically important part)

Five frames carry a rolling counter, and the moduli are not all the same. **This matters for any replay, injection, or gateway-emulation work**, because a receiver that validates the counter will reject a replayed frame that skips a value. **[H]** for the counter positions and moduli; **[M]** for the claim that receivers validate them (that is how Nissan E2E protection normally works, but nobody has published the check for this vehicle).

| ID | Counter location | Modulus | Note |
|---|---|---|---|
| `0x0174` | byte 4 | **16** | bytes 0-2 are fixed `FF E7 1C` in this capture |
| `0x0176` | byte 6 | **16** | byte 3 carries the live value |
| `0x0182` | byte 5 | **32** | ranges 16-31 only in this capture, i.e. it wrapped mid-window |
| `0x0284` | byte 6 | **256** | increments by exactly 1 across the whole capture |
| `0x0285` | byte 6 | **256** | same |
| `0x01A5` | **byte 0, high nibble** | **16** | low nibble is always `0xF`, so byte0 = `(n<<4) \| 0x0F` |
| `0x0180` | byte 6 | **256** | plus byte 7 appears to be a separate slow counter (16-17) |
| `0x0245` | byte 7 | — | slow (224→227 over 24 s), not a per-frame counter |
| `0x0002` | byte 4 | **256** | but the sequence is **not monotonic** — see §4.4 |

The `0x01A5` case is the neatest illustration that Nissan packs counters into nibbles: byte 0 walks `0x1F, 0x2F, 0x3F, 0x4F, 0x5F, 0x6F, 0x7F, 0x8F, 0x9F, 0xAF …` at 100 Hz. **[H]** If you were looking for a checksum, you would waste a long time on that byte.

### 4.4 Where the public DBC fits — and where it does not

### 4.4 DBCs — and the one that actually fits

**The important find: `alldogsoffroad/NissanDBCFilez` ships `nissan_frontier_2015_candidate.dbc`, and its 18 messages match this capture exactly.** **[H]**

- **18 declared messages, all 18 present in the 2017 log under decimal reading — zero misses, zero false positives.** **[H]** (verified by parsing the DBC's `BO_` lines against the log's decimal IDs).
- **Tested on a 2015 Frontier**, not a 2017 — so the ID set is right for the platform, and the signal *names* are its author's, not Nissan's. **[M]** for any individual name.
- Its ancestor `opendbc/nissan_xterra_2011.dbc` matches 10 of 15. **[M]**

Its message names, which are now the best available labels for this vehicle:

| Hex | Dec | DBC name |
|---|---|---|
| `0x0002` | 2 | `STEERING` |
| `0x0160` | 352 | `THROTTLE` |
| `0x0174` | 372 | `TCM_GEAR` |
| `0x0176` | 374 | `TCM_SPEEDS` |
| `0x0177` | 375 | `SHIFT_TORQUE_REQ` |
| `0x0180` | 384 | `ENGINE_RPM_ALT` |
| `0x0182` | 386 | `ENGINE_TORQUE` |
| `0x01F9` | 505 | `ENGINE_1` |
| `0x0280` | 640 | `SPEED` |
| `0x0284` | 644 | `ABS_1` |
| `0x0285` | 645 | `ABS_2` |
| `0x0354` | 852 | `SPEED_BRAKE` |
| `0x035D` | 861 | `BCM` |
| `0x0421` | 1057 | `GEARBOX` |
| `0x0551` | 1361 | `ENGINE_5` |
| `0x0560` | 1376 | `TCM_STATUS_MUX` |
| `0x0580` | 1408 | `ENGINE_6` |
| `0x05C5` | 1477 | `MILEAGE` |

**[H]** for the IDs and the mapping; **[M]** for the names.

**Two of this DBC's scalings are now known wrong — do not quote them without this caveat.** Both were caught by testing against the labelled Xterra moving captures:

1. **`BO_ 640 SPEED` is labelled `"mph"` but the value is km/h.** Testing both readings against manoeuvre labels: the 1st-gear capture's p90 is 35.8 → **22.3 mph as km/h** (consistent with a run labelled 20 mph) versus an impossible 35.8 mph; `into-d-and-50mph` gives p90 88.6 → **55.1 mph as km/h** versus 93.8 mph. **[H]** — the label is wrong, the factor is right.
2. **The four-wheel reading on `0x0284` is unsupported.** The DBC's own scalings would give a wheel:vehicle ratio of 1.000 or 1.609. The measured wheel-ish fields sit at **0.9996** (bytes 0-1 vs 2-3) and the vehicle-speed correlate at **0.9673** (bytes 4-5 vs `0x280`) — neither is 1.000 or 1.609, and neither pair is two independent wheels. **[H]** that the DBC's assignment is wrong; **unverified** what the fields actually are.

**What `0x0284`'s fields actually look like, measured on a moving capture.** On the 1st-gear Xterra run (1,123 frames, values up to 6,086):

| Field | Behaviour |
|---|---|
| bytes 0-1 vs bytes 2-3 | **correlated at r = 0.99993**, median ratio **0.9996**, but **exactly equal in only 51 of 1,051** frames where the value exceeds 50, and diverging by up to 70 counts. Near-identical, not identical. |
| bytes 4-5 vs **`0x280` bytes 4-5** | **median ratio 0.9673**, stable to ±0.0004 across four moving captures and three thresholds. Raw ranges are the same magnitude (`0x284` 102-3512 vs `0x280` 213-3631) — a **~3% offset, not a different scale**. |

**So the honest statement is: two near-identical but distinct fields, plus one vehicle-speed correlate about 3% below the reported speed.** That 3% is what you would expect from vehicle speed versus an ABS-derived speed with slightly different rolling assumptions. **[H]** for the ratios; **[M]** for the interpretation.

*(An earlier version of this row said bytes 4-5 were "a genuinely different scale" at ratio 0.578. **That was a mis-pairing:** 0.578 is `0x284` bytes 4-5 divided by `0x284` bytes **0-1**, i.e. a ratio *within* one message, not against `0x280`. The correct cross-message figure is 0.9673.)*

In the parked 2017 Frontier log bytes 0-1 and 2-3 read identical because both are near zero there — **which is the trap**: a stationary capture cannot distinguish "same signal" from "two similar signals", and the earlier "identical, ratio 1.0000" reading was drawn from that. **[H]** for the correlations and ratios above; **unverified** whether these are per-wheel speeds, filtered copies, or something else. **Where the four wheel speeds live remains an open question** — and the near-identical-but-distinct pair suggests they may be **two wheels of one axle** rather than one wheel twice, which a D40 capture with a turn in it would settle.

**A second, independent confirmation of the decimal reading** comes from `alldogsoffroad/8hp-tcu-open`, which labels this platform's IDs `0x1F9`/`0x180`/`0x177`/`0x174`/`0x176`/`0x182` with matching DLCs, and whose `0x421` gear map (P = `0x08` … D = `0x20`) is reproduced exactly by decimal token `1057` in this capture. **[H]** Two unrelated projects, same numbers.

#### The 2017 X-Trail DBC, for contrast

`nissan_2017.dbc` was added to opendbc in July 2019 with the commit message **"Tested on a Nissan X-Trail 2017"** **[H]** ([commit e1955ba](https://gitea.interbiznw.com/rusefi/opendbc/commit/e1955ba06e3308dbbfb4bcda78d0e6495bc9ff7e.diff)). Its IDs overlap this vehicle's, but its definitions do not decode it:

| Hex | DBC message | Does it decode here? |
|---|---|---|
| `0x0284` | `Speed_1` — `Speed_FR` bit 7 ×0.0118, `Speed_FL` bit 23, `Speed_Vehicle` bit 39 ×0.0245 | **Structure plausible, scaling unconfirmable** — the capture is near-stationary so bytes 0-3 read ~0. **Bytes 6-7 are undefined by the DBC** and that is exactly where the mod-256 counter sits. **[M]** |
| `0x0285` | `WheelspeedRear` — `RR` bit 7 ×0.00555, `RL` bit 23 | Same: structure matches, values unverifiable. **Byte 6 counter undefined.** **[M]** |
| `0x0002` | `SteeringWheel` — angle bit 0 signed ×−0.1, `Steering_RateChange` bit 23, `Always_07` bit 31 | **Does not decode.** This vehicle's `0x0002` is **5 bytes**, not 8, and byte 4 is a non-monotonic rolling value. The DBC yields a constant −844.9° on a parked truck. **[H]** that it fails |
| `0x0180` | `Maybe_PowerInfo` | **Unverified** — the DBC's "timer at bit 48" is 4-bit; this vehicle has an 8-bit counter at byte 6. **[L]** |
| `0x0174` | `Maybe_Gear_Selector` — `Counter` bit 32, 4-bit | **Matches** — byte 4 is a mod-16 counter at 100 Hz. **[H]** |
| `0x0176` | `Maybe_Motor_RPM_or_Speed` | **Matches in spirit** — mod-16 counter, but at **byte 6**, not bit 48/51. **[M]** |
| `0x0300`, `0x01CB`, `0x01CC`, `0x029A`, `0x0353` | `STEER_TORQUE`, `Maybe_RegenBraking`, `Maybe_Brake_Related`, `WheelspeedFront`, `SPEED_RELATED` | **None appear** in this 31-ID set. **[H]** |

**Conclusion:** use the **2015 Frontier** DBC, not the 2017 X-Trail one. The X-Trail file is worth keeping only as a cross-check on the counter bit-layouts, and its author's "Maybe_" prefixes are an honest warning.

**Also: do not cite `Wal33D/OBD-Droid`'s "2017 Frontier" profile.** It is synthetic — fake VIN, and a calibration identifier (`19BG72B`) that does not exist. **[H]**

### 4.5 What is *not* in the capture

- **No `0x7E0`/`0x7E8`/`0x7DF`.** The capture is listen-only with no tester present. **[H]**
- **No diagnostic session, no Service 22 response, no ISO-TP multi-frame.** **[H]**
- **No 29-bit frames.** **[H]**
- **No IDs above `0x06E2` (decimal 1762).** The highest observed is `0x06E2`; the set is concentrated below `0x0385` with a thin tail of body IDs up to `0x06E2`. **[H]**

**So the capture confirms the physical layer and gives a starting ID map, and it confirms nothing about which module sends what.** Any ID→module assignment remains **unverified**.

### 4.6 A structural observation worth flagging

Three pairs of IDs look like they carry the same underlying signals in two different framings:

- `0x0180` byte 0 = `17-38`, byte 3 = `2-244`; **`0x01F9` byte 2 = `17-38`, byte 3 = `0-255`** — the same two values, offset by two byte positions.
- `0x0180` byte 7 = `16-17`; `0x01F9` byte 6 = `89-90`; both advance slowly.
- `0x0354` byte 6 = `4-20` and `0x0355` byte 6 = `96` (constant).

**RESOLVED — it is a two-byte overlap, not a re-framing.** The Xterra moving captures settled this. `0x01F9` and `0x0180` are both 8-byte, ~97.6 Hz, and transmit **0.6 ms apart** — adjacent slots in one scheduler, not the same frame twice. Frame-by-frame in the 2017 Frontier log:

| Relation | Match |
|---|---|
| `0x01F9` byte 2 == `0x0180` byte 0 | **2359 / 2359 (100%)** |
| `0x01F9` byte 3 == `0x0180` byte 1 | **2359 / 2359 (100%)** |
| every other byte pair | 0% |
| `0x01F9` byte 6 ↔ `0x0180` byte 7 | **`(89,16)` occurs 0 times vs 119.0 expected; χ² = 198.5 (1 df)** — not a copy; see below |

*(A row claiming `0x01F9` byte 7 == `0x0180` byte 5 at 94% appeared in an earlier version and is withdrawn. `0x01F9` byte 7 is **constant 0** on all 2,359 frames; `0x0180` byte 5 is 0 on 2,217 of them. The "agreement" is just the base rate of the other byte's zeros, so the pair is untestable.)*

**The one other covarying pair is a rule, not a value.** `0x01F9` byte 6 takes only 89/90 and `0x0180` byte 7 takes only 16/17. Joint counts: `(89,17)`=484, `(90,16)`=580, `(90,17)`=1295 — and **`(89,16)` occurs 0 times against 119.0 expected under independence.** Full 2×2 **χ² = 198.5 on 1 df**. `b6=89 ⟹ b7=17` and `b7=16 ⟹ b6=90` both hold with zero violations. So this is definitively not the same value: both bytes index the same shift/torque state machine, one suppressing the other's low code. **[H]** for the exclusion rule; **[M]** for the mechanism.

**What this does and does not predict.** The rule above was derived **from this log**, so it is a consistency check on the 2017 capture, not a prediction about it. It also cannot be computed on the Xterra at all: **that vehicle does not emit `0x180`** — verified directly, 29 IDs in the 1st-gear capture and `0x180` is not among them — so there is no `0x180` byte 7 to pair against.

**The only prediction that survives is the cross-vehicle one, and it is narrow:**

> On any vehicle that emits **both** `0x1F9` and `0x180` (2015+ Frontier, 2017 D40), the combination `(0x1F9` b6 = 89, `0x180` b7 = 16)` should not occur.

That is testable on a D40 and is not a restatement, because it is a claim about a *second* vehicle. But be honest about the limit: a clean result only shows the rule holds on two vehicles of one platform. The interesting question — whether b6 and b7 encode the same state machine — needs a capture with **gear changes and a known selector position**, not just an empty cell.

**And what the Xterra does show is a better finding.** `0x1F9` byte 6 is **constant within every capture, with a different constant in each**: 1st gear `86` (2192/2192 frames, verified here), 2nd gear `86` (2687/2687, verified here), 3rd WOTish `126`, into-D-50mph `79`, idling `0`, cranking `0`, ignition-off `0`. **[H]** for the per-capture constancy and cross-capture spread. That is the signature of a **slow mode/state value** sampled over a short window, not a per-frame flag — which is why the Frontier log, containing a P→R→N→D sweep and two rolling episodes, sees two values where each single-manoeuvre Xterra capture sees one. **[M]** for "mode byte".

**It is not a gear index, and that rules out the obvious candidate cheaply.** `86` appears in **both 1st and 2nd gear at 20 mph** — same value, different gear. So whatever b6 encodes is a mode that 1st and 2nd share at low speed but 3rd-at-WOT (`126`) does not. **[H]**

**[H]** — verified directly on the log. A whole-payload shift search beats chance only at k=−2 (49.0% vs 11.9% at k=0), so this is a **shared two-byte field**, not a re-published message.

**What that means:** `0x0180` is the richer frame (rpm in bytes 0-1 plus three fixed fields); `0x01F9` carries the same rpm pair at bytes 2-3 for a second consumer, plus a state code that obeys a shared exclusion rule. So the earlier **[L]** reading — "a subset published twice" — was the right conclusion reached by the wrong method. It is now **[H]**.

The same caution applies to `0x0002` byte 4, which cycles `0..255` at 100 Hz but **out of order** (…246, 231, 24, 9, 58, 43, 92, 77, 126, 111, 144…). That is not a counter and not a checksum in any obvious sense; it looks like a **pseudo-random or rolling value**, possibly part of an anti-replay scheme. **[L]** — flagged as an anomaly, not explained.

---

## 5. Enhanced diagnostics: the Service 22 DID set

Nissan's enhanced diagnostics on this generation are UDS-shaped but not strict ISO 14229: `22` ReadDataByIdentifier with manufacturer DIDs, over `7E0`/`7E8`. **[H]** for the addressing; **[M]** for "not strict ISO 14229" (the tool vendors file this generation under "Gen1 CAN", not under their UDS modules).

| DID | Request | Parameter | Decode | Confidence |
|---|---|---|---|---|
| `0x1101` | `22 11 01` | Engine coolant temperature | `val − 50` °C | **[H]** |
| `0x1117` | `22 11 17` | Calculated load | `val × 100/255` % | **[H]** |
| `0x111F` | `22 11 1F` | Engine oil temperature | `val − 50` °C | **[H]** |
| `0x1201` | `22 12 01` | Engine speed | 16-bit, `val × 12.5` rpm | **[H]** |
| `0x1103` | `22 11 03` | Battery voltage (engine module) | — | **[H]** — confirmed on this vehicle by Pelican, and independently named in the RomRaider CAN-logging thread as a known-good probe ("Try sending a request for `22 11 03`, that'll give you battery voltage back") |
| `0x114E` | `22 11 4E` | A/F ratio, bank 1 sensor 1 | — | **[M]** |
| `0x130A`, `0x130C` | `22 13 0A`, `22 13 0C` | 16-bit values (0x130C in the RPM/MAF family) | — | **[M]** |
| `0x112D`, `0x112E` | `22 11 2D`, `22 11 2E` | 8-bit values | — | **[M]** |

**Sources:** [Pelican Frontier parameters](https://pelican.clutch.engineering/cars/nissan/frontier/parameters) and [Pelican Nissan/Infiniti Service 22 index](https://pelican.clutch.engineering/cars/nissan-infiniti/parameters) for the DIDs and formulas; [RomRaider Nissan CAN Logging t=18098](https://www.romraider.com/forum/viewtopic.php?f=65&start=30&t=18098) for `22 11 03` as a known-good probe.

**Honest caveat on the DID list:** Pelican's own dataset marks several of these **"Tester needed for 2004 to 2008, 2013 to 2017, 2022 to 2023"** — meaning **the 2017 model year is specifically flagged as unconfirmed** for those DIDs. **[H]** The ones I would rely on for a 2017 are the ones with a real decoded reply recorded (`0x1201`, `0x1101`, `0x1103`); the rest are **[M]**.

**Negative response codes are the useful diagnostic here.** A `7F 22 31` means the DID does not exist or is not supported in the active session; `7F 22 33` means it exists but needs security access; `7F 22 22` means a condition (like engine running) is not met. **[H]** for the NRC meanings ([DBC Utility UDS DID scanning](https://dbcutility.com/blog/uds-did-scanning-oem-data/)); **[M]** for which ones a Frontier actually returns, since nobody has published a DID sweep for this vehicle.

**And the security picture for reads:** on SH7058/SH7059, **Mode 23 needs no security access** for ROM reads; only Nissan's manufacturer-specific **Mode 35** does. dschultz, who wrote a working reader: "there is no area of the ROM that requires security access to read… The only read method that requires security access is Nissan's manufacturer specific mode 35." **[H]** ([RomRaider t=18098 p.2](https://www.romraider.com/forum/viewtopic.php?f=65&start=30&t=18098)). That is a materially different situation from the write path, which does need SID 27 (main report §4.1).

---

## 6. CAN-related DTCs, and which units each implicates

| DTC | CONSULT term | Condition | Confidence |
|---|---|---|---|
| **U1000** | CAN COMM CIRCUIT | "When ECM is not transmitting or receiving CAN communication signal of OBD (emission-related diagnosis) for **2 seconds or more**" | **[H]** |
| **U1001** | CAN COMM CIRCUIT | "When a control unit (except for ECM) is not transmitting or receiving CAN communication signal for **2 seconds or more**" | **[H]** |
| **U1002** | SYSTEM COMM | "When a control unit is not transmitting or receiving CAN communication signal for **2 seconds or less**" | **[H]** |
| **U1010** | CONTROL UNIT (CAN) | "When an error is detected during the **initial diagnosis** for CAN controller of each control unit" → replace the unit that reported it | **[H]** |
| **P0607** | (ECM-side twin of U1010) | same condition, ECM flavour → "Replace the control unit indicating U1010 **or P0607**" | **[H]** |
| **U0101** | LOST COMM (TCM) | ECM not receiving TCM's OBD-related signal for ≥2 s | **[H]** |
| **U0140** | LOST COMM (BCM) | ECM not receiving BCM's OBD-related signal for ≥2 s | **[H]** |
| **U0164** | LOST COMM (HVAC) | ECM not receiving front air control / unified meter and A/C amp signal for ≥2 s | **[H]** |

**Sources:** [2016 Frontier FSM LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf), "Condition of Error Detection" and "Self-Diagnosis"; [2010 Frontier FSM EC section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2010%20Frontier%20D40%20Service%20Manual%20USDM%20(SM0E-1D40U0)/EC.pdf) for the U0101/U0140/U0164 rows.

**The two-second threshold is the single most useful number in this table.** It means a brief bus disturbance — a connector wiggle, a low battery during crank, a module waking up — will set `U1002` but not `U1000`/`U1001`. That distinction is how you separate a real fault from a nuisance code. **[H]** for the thresholds, **[M]** for that diagnostic heuristic.

**`U1010`/`P0607` are the "the silicon is unhappy" codes**, and Nissan's remedy is replacement, not repair — they mean the CAN controller failed its power-on self-test. **[H]** If you see `U1010` on a unit you just bench-flashed, that is a strong signal the flash did not complete correctly.

---

## 7. Who transmits what: the FSM signal chart

The D40 FSM publishes a transmitter/receiver matrix (LAN-53 onward) which is the closest thing to an authoritative ID→function map that exists in public, even though it gives signal *names* rather than CAN IDs.

**From the ECM (T) — received by others (R):**

| Signal | ECM | BCM | TCM | 4WD | HVAC | AV | STRG | DIFF | M&A | ABS | IPDM-E |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Accelerator pedal position | T | | R | | | | | | | R | |
| Engine speed | T | R | R | R | R | R | | | R | R | |
| Engine coolant temperature | T | | R | | | | | R | R | | |
| Engine status | T | R | R | | | | | | | | |
| Closed throttle position | T | | R | | | | | | | | |
| ASCD operation / SET lamp / CRUISE lamp / OD cancel | T | | R | | | | | R | | | |
| Battery voltage | T | | R | | | | | | | | |
| Cooling fan speed request | T | | | | | | | | | | R |
| A/C compressor request | T | | | | | | | | | | R |
| Malfunction indicator lamp | T | | | | | | | R | | | |
| Wide open throttle position | T | | R | | | | | | | | |
| Fuel consumption monitor | T | | R | | | | | R | | | |
| Fuel filler cap warning display | T | | | | | | | R | | | |
| Power generation command value | T | | | | | | | | | | R |
| A/T self-diagnosis, input speed, output shaft revolution | R | | T | | | | | | | | |

**From the BCM (T):** door switch, turn indicator, front fog light request, high beam request, horn chirp, day-time running light request, front wiper request, low beam request, position light request, rear window defogger switch, sleep/wake-up, theft warning horn request, ignition switch, stop lamp switch.

**From the TCM (T):** A/T fluid temperature, A/T position indicator lamp, O/D OFF indicator, 4WD shift switch (via 4WD), output shaft revolution.

**From the combination meter / M&A (T):** vehicle speed, fuel level sensor, fuel level low warning, distance to empty, fuel filler warning reset, seat belt buckle switch, overdrive control switch, 1st position switch.

**From STRG (T):** steering angle sensor signal. **From ABS (T):** vehicle speed, stop lamp switch.

**Source:** [2016 Frontier FSM LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf), "CAN Communication Signal Chart". **[H]** for the matrix as printed.

**Two useful readings of this table:**

1. **`Engine speed` is the most widely consumed signal on the bus** — ECM transmits it and BCM, TCM, 4WD, HVAC, AV, M&A and ABS all receive it. If you are looking for the RPM frame in a capture, it is the one that *every* module would care about, which is consistent with it being on a high-rate broadcast ID rather than a per-consumer one. **[M]**
2. **`Vehicle speed` is transmitted by ABS and received by everything, including the meter.** On the Frontier the combination meter re-transmits a vehicle-speed signal of its own (see the M&A row), so there may be **two** speed frames on the bus — one raw from ABS and one re-published by the cluster. That is a plausible explanation for the `0x0284`/`0x0285` pair (front and rear wheel speeds) plus a separate vehicle-speed value inside `0x0284` byte 4-5. **[L]** — an inference, not a decoded result.

---

## 8. Bench and capture practice for this vehicle

- **A listen-only tap at the DLC works** — the DLC is on the powertrain bus, and the published capture was taken that way at 500 kbps. **[H]**
- **Use listen-only mode** when capturing: `ip link set can0 type can bitrate 500000 listen-only on`. A misconfigured bitrate produces error frames that other nodes can notice. **[H]** ([fabiobaltieri.com SocketCAN walkthrough](https://fabiobaltieri.com/2013/07/23/hacking-into-a-vehicle-can-bus-toyothack-and-socketcan/))
- **If you are recording to settle the wheel-speed questions, two manoeuvres are needed, not one.** A **turn** separates the near-identical pair (left/right diverge under yaw) but tells you nothing about absolute scale or which field is which side. A **straight run at a steady known speed** gives you the scale — and `0x0284` bytes 4-5 at 0.9673 × `0x0280` is the natural anchor, since it is stable to ±0.0004 across four captures. **[M]** — the design of the test, not a measured result.
- **Record at speed, not just at idle.** A parked capture cannot distinguish "same signal" from "two similar signals" — that specific trap produced and then killed two published claims in this document (§4.4).
- **If you see nothing at the DLC**, check the DLC branch line before suspecting the bus. The FSM is explicit that "when data link connector branch line is open, transmission and reception of CAN communication signals are not affected. Therefore, no symptoms occur" — i.e. **an open DLC branch produces a silent port with a perfectly healthy vehicle**. **[H]** (FSM LAN, "Symptom When Error Occurs")
- **Bench harness for the ECM:** +12 V to F73-26, switched +12 V to E55-109, ground to E55-123/124 and F73-12/16, CAN-H to E55-114, CAN-L to E55-113. **[M]** — synthesis of the pinout, not a vendor diagram.
- **Expect the ECM to be quiet on the bench until something wakes it.** The ECM relay is driven by the ECM itself (F73-31 → IPDM E/R), so a bare ECM with no IPDM will not self-power the way you might expect. **[M]**

---

## 9. Explicit gaps

1. **No ID→module mapping is confirmed for any of the 31 broadcast IDs.** The FSM gives signal names and the capture gives IDs; nothing publicly joins the two.
2. **The `0x0002` byte-4 sequence is unexplained.** It cycles 0-255 at 100 Hz but not monotonically. Not a counter, not an obvious checksum.
3. **Whether `0x01F9` is a re-framed `0x0180` — RESOLVED: it is not.** They are two scheduler-adjacent frames sharing a two-byte rpm field (bytes 2-3 ≡ bytes 0-1, 100% of 2359 frames), not one message re-published. See §4.6. **[H]**
4. **Where the four wheel speeds actually live.** `0x0284` carries a **near-identical-but-distinct** pair (bytes 0-1 and 2-3: r=0.99993, but 51/1051 exact matches, up to 70 counts apart, no reconciling lag) plus a vehicle-speed correlate at bytes 4-5 (**0.9673 × `0x0280`**, stable to ±0.0004 across four captures — a ~3% offset, not a different scale). The DBC's `Speed_FR`/`Speed_FL`/`RR`/`RL` assignment is unsupported. The near-identical pair **may be two wheels of one axle** rather than one wheel twice — a capture with a **turn** in it would settle that. **[H]** for the refutation; **unverified** for where the wheels are.

   **A warning this gap earned the hard way:** the earlier "bytes 0-1 and 2-3 are identical, ratio exactly 1.0000" reading came from the **parked** 2017 log, where both fields are near zero. On a moving capture they are near-identical but *not* equal. **A stationary capture cannot distinguish "same signal" from "two similar signals"** — do not draw identity conclusions from one.
5. **No moving capture of a 2017 D40 exists**, but **labelled moving captures of the same engine family do** — `rusefi/rusefi_documentation`, `OEM-Docs/Nissan/2011_Xterra/CAN-Nov-2022/`, about ten PCAN `.trc` files with manoeuvre names (`driving-1st-gear-20mph-pcan.trc`, `driving-3st-gear-WOTish-pcan.trc`, `turning-car-on-and-cranking-pcan.trc`, `idling-without-maf-pcan.trc`, …). Verified: the directory listing, and `driving-1st-gear-20mph-pcan.trc` is exactly 2,600,416 B.

   **But they cannot validate this truck's engine set — the addresses changed.** Comparing the two ID sets: they share **17 IDs, all housekeeping/body** (`0x0002 0x01F9 0x0215 0x0216 0x0280 0x0284 0x0285 0x02DE 0x0354 0x0358 0x035D 0x0385 0x0551 0x0580 0x05C5 0x060D 0x0625`). **The entire engine and transmission set was re-addressed between 2011 and 2017**: the Xterra's `0x0231/0x0233/0x023D/0x023E/0x0251/0x0253/0x02A5/0x02D1/0x06F7` do not appear on the 2017 truck, which has `0x0160/0x0174/0x0176/0x0177/0x0180/0x0182/0x01A5` instead. **[H]** A search for any Xterra ID re-publishing `0x01F9`'s rpm bytes found only 3 coincidental matches in `0x0002` across 8,800-15,300 comparisons per ID.

   **So: the Xterra data firmly validates the shared body signals and the rpm field, and cannot validate `0x0160`-`0x01A5` at all.** That is exactly the set the engine work depends on. Only a capture from a 2017 D40 can close it.

   **What the Xterra data *did* establish, firmly:** the **rpm scaling is [H]** — `0x01F9` bytes 2-3, big-endian ×0.125, checked across four labelled states: `idling-2k-3k` → median 2,872 (range 1,400-3,028 ✓), `driving-3st-gear-WOTish` → max 5,728 ✓, `cranking` → min 0 / max 1,516 ✓, `ignition-on-engine-off` → **exactly 0 everywhere** ✓. Because bytes 2-3 of `0x01F9` are byte-identical to bytes 0-1 of `0x0180`, **the `0x0180` rpm field inherits that scaling.** Gear-ratio sanity check also passes (rpm/speed 84.7 → 53.5 → 51.5 for 1st/2nd/3rd). **[H]**
6. **The 2017 Frontier capture is not fully stationary either.** Its readme documents a Park→D→R→Park sequence with ~3 ft moves, two rolling windows, and a clean P→R→N→D→N→R→P selector trace. So "stationary" was too strong: there is motion at walking pace, and a usable gear-selector trace. **[H]** *(Units corrected: `0x0280` is **km/h**, not mph — see §4.4 — so those windows reach **6.6 km/h ≈ 4.1 mph**, not 6.6 mph.)*
6. **No DID sweep has been published for this vehicle**, so the `0x11xx`/`0x13xx` DID map is assembled from a third-party dataset with explicit "tester needed" flags for 2017.
7. **No confirmed TCM request/response pair** (`0x7E1`/`0x7E9` is the ISO default, unverified here).
8. **No evidence the K-line on E55-104 is functional** on a 2017 US truck.
9. **No public CAN capture of a 2017 Titan** to compare the ID block against, despite the strong suggestion that Nissan reused `0x0002`/`0x0174`/`0x0176`/`0x0180`/`0x0284`/`0x0285` across 2017 platforms.
10. **The gateway question is unresolved for the D40.** The 2017 Titan has a documented CAN gateway module; the D40 FSM does not describe one, and the capture shows a flat single-bus topology. Whether a D40 has any gateway at all is **unverified**.

---

## 10. Sources

1. [2016 Frontier D40 FSM — LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf) — the DDL1/DDL2/Diag-on-CAN table, the 2-second DTC threshold, the U1000/U1001/U1002/U1010 definitions, the ECM 113/114 and Mexico 94/86 termination pairs, the IPDM 39/40 pair, the "ECM and IPDM E/R have a termination circuit" note, the open-DLC-branch behaviour, and the full CAN communication signal chart.
2. [2010 Frontier D40 FSM — EC section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2010%20Frontier%20D40%20Service%20Manual%20USDM%20(SM0E-1D40U0)/EC.pdf) — "ISO15765-4 is used as the protocol"; the U0101/U0140/U0164 lost-communication DTCs.
3. [rusefi — 2017 Frontier VQ40DE ECM pinout](https://github.com/rusefi/rusefi_documentation/blob/master/OEM-Docs/Nissan/2017-Nissan-Frontier-VQ40DE-ECM-pinout.md) — the 128-terminal F73/F57/E55 layout; CAN-H 114, CAN-L 113, K-LINE 104, IGNSW 109, BATT F73-26, grounds.
4. [rusefi — 2017 Frontier CAN log](https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log) — **the capture itself.** 500000 bps header, 36,649 frames, 24.16 s, 31 IDs, all 11-bit. Every rate, DLC, byte range and counter in §4.2-§4.3 is measured from this file.
5. [rusEFI wiki — Nissan 121-pin variations](https://wiki.rusefi.com/Nissan-121-variations/) — CAN-L 86 / CAN-H 94 / K-line 85 on the 121-pin generation, which is what the FSM's "Mexico" pin pair corresponds to.
6. [Racelogic — Nissan Frontier (D40) 2004-2021 CAN database](https://www.racelogic.co.uk/_downloads/vbox/Vehicles/Other/Docs/Nissan-Frontier%20(D40)%202004-2021.pdf) — "CAN High on pin 6 and CAN low on pin 14"; "The CAN bus must be configured at a baud rate of 500k"; the available signal list (accelerator pedal, brake, engine speed, gear, steering angle, four wheel speeds).
7. [rusefi/opendbc — nissan_2017.dbc, commit e1955ba](https://gitea.interbiznw.com/rusefi/opendbc/commit/e1955ba06e3308dbbfb4bcda78d0e6495bc9ff7e.diff) — the `Speed_1`/`WheelspeedRear`/`SteeringWheel`/`Maybe_*` definitions and their bit layouts; commit message "Tested on a Nissan X-Trail 2017".
8. [rusefi/opendbc — commit a1aa3b7](https://gitea.interbiznw.com/rusefi/opendbc/commit/a1aa3b78f7ae9405fcb42fa8f94aa3dae8acb987.diff) — the corrected `SteeringWheel`/`STEER_TORQUE` layouts and the added `Counter` fields, evidence that the DBC's own bit positions were revised once already.
9. [ISO 15765-4:2005 §6.3](https://testerpresent.com.au/DiagInfo/ISO%2015765-4%202005E.pdf) — the 11-bit-vs-29-bit requirement and the addressing table.
10. [Cross-Manufacturer Scan Tool Implementation Reference](https://testerpresent.com.au/DiagInfo/Scan_Tool_Cross_Manufacturer_Implementation_Reference.pdf) — the `7DF`/`7E0`/`7E8` 11-bit table; Nissan buses at 500 kbps; UDS-like enhanced services on this generation.
11. [K-Line / ISO 9141 OEM Bus & ECU Addressing Reference](https://testerpresent.com.au/DiagInfo/K-Line%20-%20ISO%209141%20OEM%20Bus%20%26%20ECU%20Addressing%20Reference.pdf) — Consult-I/II/III generations, 10,400 bps, pins 7/15.
12. [Pelican — Nissan Frontier parameters](https://pelican.clutch.engineering/cars/nissan/frontier/parameters) — `Module 7E0 → 7E8 Engine`; `22 11 03` battery voltage; `22 11 2D`/`2E`/`13 0A`; the "Tester needed for … 2013 to 2017" flags.
13. [Pelican — Nissan/Infiniti Service 22 index](https://pelican.clutch.engineering/cars/nissan-infiniti/parameters) — the DID formulas: `0x1201` ×12.5 rpm, `0x1101` −50 °C, `0x1117` ×100/255 %, `0x111F` −50 °C.
14. [RomRaider — Nissan CAN Logging, t=18098](https://www.romraider.com/forum/viewtopic.php?f=65&start=30&t=18098) — `22 11 03` as a known-good probe; "Mode 23 needs no security access on 7058/7059"; "the only read method that requires security access is mode 35".
15. [DBC Utility — UDS DID scanning](https://dbcutility.com/blog/uds-did-scanning-oem-data/) — the `7F 22 31/33/22/78` negative-response meanings and the 11-bit diagnostic ID range.
16. [fabiobaltieri — SocketCAN capture walkthrough](https://fabiobaltieri.com/2013/07/23/hacking-into-a-vehicle-can-bus-toyothack-and-socketcan/) — `listen-only on`, `bitrate 500000`, why a wrong bitrate shows as error frames.
17. [Racelogic — OBDII port pinout arrangement](https://racelogic.support/motorsport/kb/obdii-port-pinout-arrangement/) — the J1962 pin map including the separate "Nissan CAN I" pins 12/13 that this vehicle does not use.
18. [alldogsoffroad/NissanDBCFilez](https://github.com/alldogsoffroad/NissanDBCFilez) — `nissan_frontier_2015_candidate.dbc`, 18 messages, **all 18 matching this capture under decimal reading** with zero misses and zero false positives. Tested on a 2015 Frontier. The best available label set for this vehicle's IDs.
19. [alldogsoffroad/8hp-tcu-open](https://github.com/alldogsoffroad/8hp-tcu-open) — independent confirmation of the decimal ID reading: labels `0x1F9`/`0x180`/`0x177`/`0x174`/`0x176`/`0x182` with matching DLCs, and its `0x421` gear map (P = `0x08` … D = `0x20`) is reproduced exactly by decimal token `1057`.
20. [rusefi/rusefi_documentation — 2011 Xterra captures](https://github.com/rusefi/rusefi_documentation/tree/master/OEM-Docs/Nissan/2011_Xterra) — `CAN-Nov-2022/` holds ~10 labelled PCAN `.trc` moving captures (`driving-1st-gear-20mph`, `driving-3st-gear-WOTish`, `turning-car-on-and-cranking`, `idling-without-maf`, …); `2011-nissan-CAN-June-2021/` holds six stationary ones. Verified `driving-1st-gear-20mph-pcan.trc` is exactly 2,600,416 B. Same engine and platform, **2011 Xterra not 2017 Frontier** — the only public moving dataset for this ECU family.
