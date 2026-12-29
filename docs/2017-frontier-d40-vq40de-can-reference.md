# 2017 Nissan Frontier D40 / VQ40DE — Complete CAN Bus and Diagnostic Reference

**Scope.** Everything about how the controller area network works on a 2017 Nissan Frontier D40 with the 4.0 L VQ40DE V6, US/Canada market, and the specific identifiers, byte layouts and diagnostic addresses you need to work with it. This is a **standalone document**: a reader who opens only this file should get the whole picture. It absorbs and supersedes the earlier `2017-frontier-vq40de-can-addresses.md` companion.

It does not cover the ECM's internal architecture, part numbers or stock binaries — those are in `2017-frontier-vq40de-ecu.md` — nor the BCM's terminal-level wiring, which is in `2017-frontier-d40-bcm-connections.md`. Where this document needs those, it cross-references rather than repeats.

**How to read confidence.** Every substantive claim is tagged **[H]** high, **[M]** medium, **[L]** low. "Unverified" means no public source was found and nothing was guessed. Where a claim was revised after being published, the revision is left visible rather than silently rewritten — see §10.

**The one thing to read before anything else.** A 2017 Frontier's OBD port is a **direct tap on the powertrain bus** with nothing in between. If you see no traffic there, the fault is almost certainly the DLC branch line, which fails silently — not a gateway block. §1.5 explains why, and it is the single most common wasted afternoon on this vehicle.

---

## 1. How the bus works

### 1.1 Topology

**One flat bus. Every module is a branch off a single twisted pair.** **[H]**

The 2016 FSM describes the network as a main line with branch lines and splices, with the DLC spliced onto the same bus as the ECM — there is no second segment, no sub-bus and no gateway between the diagnostic connector and the powertrain modules. The only public capture of this vehicle (36,649 frames, §9) is consistent with that: a single flat address space with no repeating or translated identifiers.

**Whether a D40 has a CAN gateway at all is unverified.** The 2017 Titan does have one, but only on the **Cummins diesel** variant — the gasoline Titan has none. The D40 FSM does not describe a gateway module, its DTC index contains no gateway codes, and the capture shows no evidence of translation. My reading is **no gateway**, but since a negative of this kind cannot be proven from absence, it is recorded as **[M]** rather than **[H]**.

### 1.2 Module membership

From the FSM's CAN communication signal chart, the modules on the bus are:

**ECM · BCM · TCM · IPDM E/R · ABS actuator and electric unit · combination meter (M&A) · steering angle sensor (STRG) · 4WD/transfer control unit · A/C auto amp or front air control (HVAC) · AV control unit · air bag diagnosis sensor unit · differential lock control unit · data link connector.**

**[H]** — [2016 Frontier FSM LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf), "CAN Communication Signal Chart". Which of these are actually fitted varies by trim and equipment; the differential lock unit and AV unit in particular are option-dependent.

### 1.3 Termination — and the inversion that catches people out

**Two terminators, in the ECM and the IPDM E/R. Those are the only two.** **[H]**

The FSM states it twice, in words, and the second statement is unambiguous about the count:

> "Termination circuit … (Resistance of approx. 120 Ω) … **These are the only control units wired with both ends of CAN communication system.**" — LAN-5

> "**ECM and IPDM E/R have a termination circuit.** Check other units first." — LAN-90

| Measurement (connector disconnected) | Terminals | Spec | What it means |
|---|---|---|---|
| **ECM**, VQ except Mexico | **114 (CAN-H) / 113 (CAN-L)** | **108 – 132 Ω** | this unit **is** a terminator |
| **ECM**, VQ for Mexico | 94 / 86 | 108 – 132 Ω | this unit **is** a terminator |
| **IPDM E/R** | **39 / 40** | **108 – 132 Ω** | this unit **is** a terminator |
| **BCM** | M18 **39 / 40** | **54 – 66 Ω** | this unit is **not** — it sees the other two in parallel |
| **DLC** | M22 **6 / 14** | **54 – 66 Ω** | sees both terminators, i.e. the normal "measure the bus at the port" test |
| TCM | F9 3 / 8 | 54 – 66 Ω | not a terminator |
| Transfer control unit | M152 1 / 2 | 54 – 66 Ω | not a terminator |
| Differential lock control unit | M70 5 / 4 | 54 – 66 Ω | not a terminator |
| AV control unit | M96/M107 8 / 17 | 54 – 66 Ω | not a terminator |
| Front air control | M56/M59 37 / 36 | 54 – 66 Ω | not a terminator |

**[H]** for every row — read from the FSM's branch-line procedures (LAN-76 through LAN-90).

#### The rule, stated plainly

With a unit's connector **pulled**, you are measuring through the harness to whatever else is still connected:

- **108 – 132 Ω** means you are looking at **one** 120 Ω resistor → **this unit is a terminator**.
- **54 – 66 Ω** means you are looking at **two** 120 Ω resistors in parallel (120 ∥ 120 ≈ 60) → **this unit is not a terminator**, it is mid-bus.

#### The inversion

**This is the part that misleads people, so it is worth stating as a rule rather than a table:**

> **Measuring ~120 Ω across a mid-bus module's own CAN pins is a FAULT, not a healthy reading.** It means one of the two real terminators has been lost, so you are now seeing only the survivor.

The intuition most people carry — "120 Ω is the correct CAN resistance, so 120 Ω must be good" — is exactly backwards when you are probing a module's own branch. On the DLC, 60 Ω is healthy. On the BCM's own connector, 60 Ω is healthy and 120 Ω means a broken bus.

**A concrete trap:** the BCM's CAN pair is on **M18 pins 39 and 40**, which are *different terminals* from the ECM's 113/114 and the IPDM's 39/40 — the same numbers, different connectors. Probing "pin 39 and 40" on the wrong module gives a meaningless answer. Always name the connector with the terminal.

### 1.4 The Mexico exception — a real pinout fork

The FSM gives **two different ECM CAN pin pairs depending on destination**:

| Variant | CAN-H | CAN-L | Confidence |
|---|---|---|---|
| **VQ engine, except Mexico** | ECM **114** | ECM **113** | **[H]** (FSM LAN-89) |
| **VQ engine, for Mexico** | ECM **94** | ECM **86** | **[H]** (FSM LAN-89) |

**Those Mexico numbers are the classic 121-pin layout** — the rusEFI 121-pin page documents CAN-L on 86 and CAN-H on 94 for every 2004-2015 Nissan V6/V8 **[H]** ([rusEFI 121-pin variations](https://wiki.rusefi.com/Nissan-121-variations/)). So the FSM is telling you that the **Mexican-market VQ40DE kept the older 121-pin single-connector ECM** while the US/Canada truck moved to the 128-terminal three-connector unit.

**Practical consequence:** if you are handed a Frontier ECM and its CAN pins are 86/94, you have the older 121-pin unit and none of the three-connector pinout applies. If they are 113/114, you have the 2016-2017 US unit. **[H]** for the pin pairs; **[M]** for the "Mexico = 121-pin" identification, which is the only reading consistent with both documents but which neither states outright.

### 1.5 DLC and ECU-side pinout

**At the diagnostic connector (J1962, "M22" in the FSM):**

| Pin | Function | Confidence |
|---|---|---|
| **6** | **CAN-H** | **[H]** |
| **14** | **CAN-L** | **[H]** |
| 4 / 5 | chassis / signal ground | **[H]** |
| 7 | K-line (see §6) | **[H]** |
| 15 | L-line (not used here) | **[H]** |
| 16 | battery + | **[H]** |
| 12 / 13 | **unused on this vehicle** — Racelogic labels these "Nissan CAN I", a separate pair some Nissans use | **[H]** |

**At the ECM** (from the Mitchell transcription and the FSM E55 end view, which agree):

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

**Source:** [rusefi 2017 Frontier VQ40DE ECM pinout](https://github.com/rusefi/rusefi_documentation/blob/master/OEM-Docs/Nissan/2017-Nissan-Frontier-VQ40DE-ECM-pinout.md), transcribed from Mitchell diagrams 561664-561668, corroborated by the FSM E55 end view.

#### The silent-failure trap

> "When data link connector branch line is open, transmission and reception of CAN communication signals are not affected. Therefore, **no symptoms occur.**" — FSM LAN, "Symptom When Error Occurs"

**An open DLC branch produces a silent diagnostic port on a perfectly healthy vehicle.** **[H]** No DTCs, no drivability change, no warning lamp — the bus keeps working because every module is still connected to the main line; only your access point is dead.

So if you plug in and see nothing at 500 kbps:

1. Check the DLC branch line for continuity and for the 54-66 Ω reading across pins 6/14.
2. Check ignition state — the ECM is not necessarily awake with the key off.
3. Check that your interface is actually in listen mode at 500 kbps, not 250 kbps. **A wrong bitrate shows as error frames, not silence** **[H]** ([SocketCAN walkthrough](https://fabiobaltieri.com/2013/07/23/hacking-into-a-vehicle-can-bus-toyothack-and-socketcan/)).

Do **not** conclude a gateway is blocking you. On this vehicle there is nothing between the DLC and the ECM.

### 1.6 Bit rate, identifier width and framing

| Property | Value | Confidence |
|---|---|---|
| Bit rate | **500 kbps** | **[H]** — three independent sources: the capture header (`***CHANNEL 1 - Canary1 - 500000 bps***`), Racelogic's D40 database ("The CAN bus must be configured at a baud rate of 500k"), and the FSM's ISO 15765-4 statement |
| Identifier width | **11-bit standard only** | **[H]** — 36,649 frames in the capture, **zero** extended frames |
| Frame format | **Classic CAN 2.0A**, 0-8 data bytes | **[H]** — every frame in the capture has DLC 1-8; no CAN FD, no FlexRay |
| Addressing style | **normal 11-bit**, not normal-fixed 29-bit (`18DA…`) | **[H]** — zero extended frames, and every published parameter for this vehicle is filed as `7E0 → 7E8` |
| Bus loading | 1,516.9 frames/s observed | **[H]** — measured |

**A note on DLC.** Frame lengths vary from **1 to 8 bytes** in this capture, and that is normal for Nissan — the DLC is part of the message definition, not a fixed 8. A tool that assumes 8 bytes everywhere will mis-parse `0x0216` (1 byte), `0x0421` (3 bytes), `0x0560` (4 bytes) and `0x0002` (5 bytes).

### 1.7 ISO 15765-4 diagnostic layering

The legislated diagnostic stack is:

| Layer | What it is | On this vehicle |
|---|---|---|
| **Physical** | 500 kbps differential CAN on pins 6/14 | **[H]** |
| **Data link** | Classic CAN 2.0A, 11-bit identifiers | **[H]** |
| **Network** | **ISO 15765-2** (ISO-TP): single-frame, first-frame, consecutive-frame, flow-control PCI bytes | **[H]** for the standard; **not observed** in the capture because no tester was present |
| **Transport/addressing** | Physical `7E0`/`7E8`, functional `7DF` | **[H]** §5 |
| **Application** | **ISO 15765-4 / SAE J1979** for legislated OBD; Nissan's "Diag on CAN" service set for enhanced | **[H]** — the 2010 D40 EC section states "ISO15765-4 is used as the protocol" |

**The PCI byte is the thing you actually see.** Every ISO-TP frame begins with it:

| PCI byte | Meaning |
|---|---|
| `0x0n` | **Single frame**, n payload bytes follow. A 4-byte payload → `0x04` |
| `0x1nnn` | **First frame**, 12-bit total length |
| `0x2n` | **Consecutive frame**, sequence number n |
| `0x3n` | **Flow control** |

So a single-frame Service 22 reply `7E8 04 62 11 03 99` reads as: 4 payload bytes, positive response to service `0x22`, DID `0x1103`, value `0x99`. §5.1 works this through in full.

**Enhanced diagnostics on this generation are UDS-*shaped* but not strict ISO 14229.** **[M]** — the tool vendors file this ECU generation under "Gen1 CAN" rather than under their UDS modules, and the service set is KWP-style SIDs carried over CAN rather than a full UDS implementation. Practical difference: expect `22` read-by-identifier and the ISO 14230 SID tree of §6.3, not `0x10`/`0x27`-in-UDS-form session management.

---

## 2. The modules, and the addresses each owns

### 2.1 What each module transmits

The FSM publishes a transmitter/receiver matrix. It gives signal **names**, not CAN identifiers — the mapping from name to ID is only partly known (§2.3).

**From the ECM (T = transmit, R = receive):**

| Signal | ECM | BCM | TCM | 4WD | HVAC | AV | STRG | DIFF | M&A | ABS | IPDM-E |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Accelerator pedal position | T | | R | | | | | | | R | |
| **Engine speed** | T | R | R | R | R | R | | | R | R | |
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

**From the TCM (T):** A/T fluid temperature, A/T position indicator lamp, O/D OFF indicator, 4WD shift switch, output shaft revolution.

**From the combination meter / M&A (T):** vehicle speed, fuel level sensor, fuel level low warning, distance to empty, fuel filler warning reset, seat belt buckle switch, overdrive control switch, 1st position switch.

**From STRG (T):** steering angle sensor signal.
**From ABS (T):** vehicle speed, stop lamp switch.

**[H]** — [2016 Frontier FSM LAN](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf), "CAN Communication Signal Chart".

**Two readings of this table that matter:**

1. **`Engine speed` is the most widely consumed signal on the bus** — the ECM transmits it and BCM, TCM, 4WD, HVAC, AV, M&A and ABS all receive it. If you are hunting the RPM frame in a capture, it is the one every module depends on, which argues for a high-rate broadcast rather than a per-consumer message. That is consistent with the rpm field being in `0x0180` and `0x01F9` at ~97.6 Hz (§4.1). **[M]**
2. **`Vehicle speed` is transmitted by ABS *and* re-transmitted by the combination meter**, per the M&A row. So there are plausibly **two** speed-carrying messages — one raw from ABS, one republished by the cluster. That would explain why `0x0284` carries three near-collinear speed fields (§4.4). **[L]** — an inference from the matrix, not a decoded result.

### 2.2 Diagnostic addresses, per module

Nissan uses the standard ISO 15765-4 OBD pairing for the emission-relevant modules, and a different offset for body modules:

| Module | Request | Response | Confidence |
|---|---|---|---|
| **Engine ECM** | **`0x7E0`** | **`0x7E8`** | **[H]** — every published parameter for this vehicle is filed `7E0 → 7E8`, and the capture has no `7Ex` traffic because no tester was attached |
| **TCM** | `0x7E1` | `0x7E9` | **[M]** — the ISO 15765-4 default; not confirmed by a capture on this vehicle |
| Functional (broadcast) | **`0x7DF`** | — | **[H]** |
| Turn signal (2022 Frontier) | `0x707` | `0x727` | **[M]** — OBDb fixture |
| Yaw rate / radar / **steering angle** (2022 Frontier) | `0x723` | `0x735` | **[M]** — OBDb fixture |
| **Odometer / tyre pressures** (2022 Frontier) | `0x743` | `0x763` | **[M]** — OBDb fixture |
| A/C status / ambient temp / ECT (2022 Frontier) | `0x744` | `0x764` | **[M]** — OBDb fixture |

**The body-module offsets are not uniform**, which is worth knowing before you assume a pattern:

- `7E0 → 7E8` is **+0x08** (the ISO 15765-4 default)
- `707 → 727`, `743 → 763`, `744 → 764` are all **+0x20**
- `723 → 735` is **+0x12**

**[M]** for all of the body-module rows — they come from OBDb's captured test fixtures for a **2022** Frontier, not a 2017, and the `723 → 735` offset breaks the pattern the others follow, so it is worth re-deriving from your own vehicle rather than assuming. **[H]** that the fixtures exist and say what they say ([OBDb/Nissan-Frontier](https://github.com/OBDb/Nissan-Frontier)).

**A worked example of a body-module reply** (steering angle, `22 11 10` to `0x723`):

```
response: 735 05 62 01 10 FF D1
          │   │  │  │  │  └──┴─ signed 16-bit 0xFFD1 = -47 → -4.7°
          │   │  │  └──┴──────── DID echo 0x0110
          │   │  └───────────── 0x62 = positive response to service 0x22
          │   └──────────────── 0x05 = PCI, 5 payload bytes
          └──────────────────── response ID 0x735
```

**[H]** — a recorded test case, not a reconstruction.

### 2.3 Identifier to module: what is actually known

**No ID-to-module mapping is confirmed for any of the 31 broadcast identifiers.** **[H]** for the negative.

The FSM gives signal names; the capture gives identifiers; nothing public joins the two. The DBC names in §3.3 are their author's labels, derived from a 2015 Frontier, and while the *ID set* matches this vehicle exactly, the *names* are inference.

**What can be said with reasonable confidence**, by combining rate, structure and the DBC labels:

| ID | Plausible owner | Basis | Confidence |
|---|---|---|---|
| `0x0180`, `0x01F9`, `0x0182`, `0x0160`, `0x0551`, `0x0580` | **ECM** | DBC names `ENGINE_*` and `THROTTLE`; rpm confirmed in `0x0180`/`0x01F9`; the DBC assigns these to `ECM` as transmitter | **[M]** |
| `0x0174`, `0x0176`, `0x0177`, `0x0560` | **TCM** | DBC names `TCM_*` and assigns transmitter `TCM` | **[M]** |
| `0x0284`, `0x0285` | **ABS** | DBC names `ABS_1`/`ABS_2`; speed fields behave like wheel speeds | **[M]** |
| `0x0002` | **steering angle sensor** | DBC name `STEERING`; 5 bytes at 100 Hz; byte 4 rolls | **[M]** |
| `0x035D` | **BCM** | DBC name `BCM` | **[M]** |
| `0x0421` | **TCM or gearbox** | DBC name `GEARBOX`; carries a P/R/N/D selector code | **[M]** |
| `0x0280` | **ABS or combination meter** | DBC name `SPEED`; carries km/h; the meter republishes vehicle speed per §2.1 | **[L]** |
| `0x02DE`, `0x0215`, `0x0216`, `0x0245`, `0x0292`, `0x02A`, `0x0354`, `0x0355`, `0x0358`, `0x0385`, `0x05C5`, `0x060D`, `0x0625`, `0x06E2` | **unassigned** | — | **unverified** |

The high-rate IDs (100 Hz) are the control-loop messages; the 10 Hz tail is body and status. That much is a safe structural generalisation. **[M]**

---

## 3. The full identifier table

### 3.1 Capture provenance

- **File:** `2017_Frontier_FWD.log`, published by the rusEFI project **[H]** ([raw](https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log))
- **Logger:** BUSMASTER 3.2.2, channel "Canary1", **500000 bps**, session start 2 July 2024 15:22:33.750 **[H]**
- **Shape:** **36,649 frames over 24.16 s**, **31 unique identifiers**, all standard 11-bit, **zero extended frames, zero transmit frames** — a listen-only broadcast capture, not a diagnostic session **[H]**
- **Encoding: DECIMAL.** The header carries `***DEC***` on line 6. See §3.2.

**This is the only public raw CAN capture of a 2017 Frontier that exists.** **[H]** for the negative — checked rusefi's OEM-Docs, opendbc, ElDominio/CANBUSlogs and mitchdetailed's log repo.

### 3.2 The decimal encoding — read this before using the table

**The BUSMASTER log writes identifiers *and* payload bytes in decimal.** SavvyCAN, candump, PCAN `.trc` and DBC files all write hex. **Comparing them without normalising mismatches every identifier.**

Three independent proofs that decimal is correct:

1. The header line `***DEC***`.
2. **13 of the 31 ID tokens are impossible as 11-bit hex** (`0852`, `1057`, `1361`, `1477`, `1762`, … all exceed `0x7FF`) while **all 31 are valid decimal**. This is a property of the *tokens*, not of the identifiers — the identifiers themselves are all ≤ `0x6E2`.
3. `alldogsoffroad/NissanDBCFilez`'s `nissan_frontier_2015_candidate.dbc` declares exactly **18 messages**, and all 18 appear in this log under decimal reading with **zero misses and zero false positives**.

Independent second confirmation: `alldogsoffroad/8hp-tcu-open` labels this platform's IDs `0x1F9`/`0x180`/`0x177`/`0x174`/`0x176`/`0x182` with matching DLCs, and its `0x421` gear map (P = `0x08` … D = `0x20`) is reproduced exactly by decimal token `1057`.

> **CORRECTION on record.** An earlier published version of this table read the tokens as hex and therefore mislabelled **every** identifier. Rates, DLCs, distinct-payload counts and byte ranges were all correct and are unchanged. The tooling in `tools/can_diff/` now normalises both sides and has a regression test for exactly this.

### 3.3 The table

**All 31 identifiers, measured from the capture.** Rate is frames/second over 24.16 s. "Distinct" is the count of unique payloads — a low number means the frame is largely static here and probably carries a status flag rather than a measurement.

| Hex | Dec | Rate (Hz) | DLC | Distinct | Byte ranges (min-max per index) | Counter | Label |
|---|---:|---:|---:|---:|---|---|---|
| `0x0002` | 2 | **100.00** | 5 | 709 | `173-245, 255, 0-7, 7, 0-255` | byte 4, **not monotonic** | `STEERING` |
| `0x002A` | 42 | 10.02 | 6 | 4 | `0,0,0,0,0, 0-12` | — | — |
| `0x0160` | 352 | 97.64 | 7 | 721 | `47-73, 3-244, 0-255, 0-20, 0-200, 235-255, 32-240` | — | `THROTTLE` |
| `0x0174` | 372 | **100.04** | 8 | 48 | `255, 231, 28, 17-170, 0-15, 0, 0, 0` | byte 4, **mod 16** | `TCM_GEAR` |
| `0x0176` | 374 | **100.04** | 7 | 1780 | `0, 0-155, 0-3, 0-255, 0, 0, 0-15` | byte 6, **mod 16** | `TCM_SPEEDS` |
| `0x0177` | 375 | 100.04 | 6 | 3 | `0, 0-16, 0, 0-1, 0, 120` | — | `SHIFT_TORQUE_REQ` |
| `0x0180` | 384 | 97.64 | 8 | 2106 | `17-38, 0-255, 50-64, 2-244, 1-255, 0-30, 48-255, 16-17` | byte 6, **mod 256** | `ENGINE_RPM_ALT` |
| `0x0182` | 386 | 97.64 | 8 | 502 | `255, 0, 0, 0, 0-24, 16-31, 0-64, 0-255` | byte 5, **mod 32** | `ENGINE_TORQUE` |
| `0x01A5` | 421 | 99.79 | 5 | 16 | `15-255, 254, 0, 34, 0` | **byte 0 high nibble, mod 16** | — |
| `0x01F9` | 505 | 97.64 | 8 | 187 | `232, 0, 17-38, 0-255, 0, 0, 89-90, 0` | — (see §4.2) | `ENGINE_1` |
| `0x0215` | 533 | 49.96 | 6 | **1** | `255, 252, 255, 0, 255, 255` | — | constant |
| `0x0216` | 534 | 49.96 | **1** | **1** | `64` | — | constant heartbeat |
| `0x0245` | 581 | **50.00** | 8 | 4 | `255, 224, 0, 24, 0, 0, 255, 224-227` | byte 7, slow | — |
| `0x0280` | 640 | 49.96 | 8 | 378 | `2, 97-178, 0, 0, 0-2, 0-255, 55-102, 0` | — | `SPEED` (**km/h**) |
| `0x0284` | 644 | **50.00** | 8 | 702 | `0-4, 0-254, 0-4, 0-254, 0-2, 0-255, 0-255, 0-255` | byte 6, **mod 256** | `ABS_1` |
| `0x0285` | 645 | **50.00** | 8 | 719 | `0-4, 0-254, 0-4, 0-254, 0, 0, 0-255, 0-255` | byte 6, **mod 256** | `ABS_2` |
| `0x0292` | 658 | **50.00** | 8 | 1118 | `118-133, 7-248, 0-255, 127-143, 15-255, 160, 0-21, 0` | — | — |
| `0x02DE` | 734 | **99.96** | 8 | **1** | `0,0,0,0,0,0, 21, 204` | — | constant `…15 CC` |
| `0x0354` | 852 | 25.00 | 8 | 220 | `0-2, 0-255, 0, 0, 0, 0-24, 4-20, 0` | — | `SPEED_BRAKE` |
| `0x0355` | 853 | 25.00 | 7 | 148 | `0-2, 0-253, 0, 0, 0, 0, 96` | — | — |
| `0x0358` | 856 | 10.06 | 8 | **1** | `1, 64, 0, 0, 2, 0, 0, 0` | — | constant |
| `0x035D` | 861 | 10.14 | 8 | 2 | `193, 3, 0, 0, 0-16, 0, 0, 0` | — | `BCM` |
| `0x0385` | 901 | 10.02 | 7 | **1** | `132, 0, 0, 0, 0, 0, 0` | — | constant |
| `0x0421` | 1057 | 17.09 | 3 | 5 | `0-32, 0, 0` | — | `GEARBOX` |
| `0x0551` | 1361 | 9.77 | 8 | 213 | `124, 0-255, 0, 128, 0, 2, 128, 255` | — | `ENGINE_5` |
| `0x0560` | 1376 | 9.98 | 4 | 24 | `81-82, 16-67, 0-82, 0` | — | `TCM_STATUS_MUX` |
| `0x0580` | 1408 | 9.77 | 8 | 117 | `0-2, 0-255, 64, 0-6, 0, 48, 0, 25` | — | `ENGINE_6` |
| `0x05C5` | 1477 | 10.02 | 8 | **1** | `64, 2, 50, 197, 0, 12, 0, 0` | — | `MILEAGE` |
| `0x060D` | 1549 | 10.02 | 8 | **1** | `0, 6, 0, 0, 0, 0, 32, 0` | — | constant |
| `0x0625` | 1573 | 9.98 | 6 | **1** | `50, 128, 255, 29, 0, 0` | — | constant |
| `0x06E2` | 1762 | 9.77 | 8 | 130 | `0, 0, 60-63, 0-15, 0-234, 132-172, 0, 0` | — | — |

**Confidence:** the **rates, DLCs, distinct counts, byte ranges and counter positions are all [H]** — direct measurements from the published log. The **labels are [M]** — they come from a DBC built on a 2015 Frontier (§3.4), so they name the message plausibly but are not Nissan's own terminology.

### 3.4 Rolling counters — the practically important column

Seven identifiers carry a counter, and **the moduli are not all the same**. This matters for any replay, injection or gateway-emulation work: a receiver that validates the counter will reject a frame that skips a value.

| ID | Location | Modulus | Note |
|---|---|---|---|
| `0x0174` | byte 4 | **16** | bytes 0-2 fixed at `FF E7 1C` here |
| `0x0176` | byte 6 | **16** | byte 3 carries the live value |
| `0x0182` | byte 5 | **32** | only ever 16-31 in this capture — it wrapped mid-window |
| `0x0284` | byte 6 | **256** | increments by exactly 1 across the whole capture |
| `0x0285` | byte 6 | **256** | same |
| `0x0180` | byte 6 | **256** | plus byte 7 appears to be a separate slow counter (16-17) |
| `0x01A5` | **byte 0, high nibble** | **16** | low nibble always `0xF`, so byte 0 = `(n<<4) \| 0x0F` |

**[H]** for all of these. **[M]** for the claim that receivers *validate* them — that is how Nissan end-to-end protection normally works, but nobody has published the check for this vehicle.

**`0x01A5` is the case worth internalising.** Byte 0 walks `0x1F, 0x2F, 0x3F, 0x4F, 0x5F, 0x6F, 0x7F, 0x8F, 0x9F, 0xAF …` at 100 Hz — a counter in the **high nibble** with the low nibble pinned. If you were looking for a checksum you would waste a long time on that byte.

### 3.5 DBCs — the one that fits, and the one that doesn't

#### The 2015 Frontier DBC fits this vehicle exactly

`alldogsoffroad/NissanDBCFilez` ships `nissan_frontier_2015_candidate.dbc`. **Its 18 messages match this capture with zero misses and zero false positives.** **[H]**

It was tested on a **2015** Frontier, not a 2017 — so the ID set is right for the platform and the signal names are its author's, not Nissan's **[M]** for any individual name. Its ancestor `opendbc/nissan_xterra_2011.dbc` matches 10 of 15.

Its 18 names, which are the best available labels: `STEERING` (2), `THROTTLE` (352), `TCM_GEAR` (372), `TCM_SPEEDS` (374), `SHIFT_TORQUE_REQ` (375), `ENGINE_RPM_ALT` (384), `ENGINE_TORQUE` (386), `ENGINE_1` (505), `SPEED` (640), `ABS_1` (644), `ABS_2` (645), `SPEED_BRAKE` (852), `BCM` (861), `GEARBOX` (1057), `ENGINE_5` (1361), `TCM_STATUS_MUX` (1376), `ENGINE_6` (1408), `MILEAGE` (1477).

**Two of its scalings are known wrong — do not quote them without this caveat:**

1. **`BO_ 640 SPEED` is labelled `"mph"` but the value is km/h.** Testing both readings against labelled manoeuvres: the 1st-gear Xterra run's p90 is 35.8 → **22.3 mph as km/h** (consistent with a run labelled 20 mph) versus an impossible 35.8 mph. `into-d-and-50mph` gives 88.6 → **55.1 mph as km/h** versus 93.8. **[H]** — the label is wrong, the factor is right.
2. **The four-wheel reading on `0x0284` is unsupported.** See §4.4.

#### The 2017 X-Trail DBC does not fit

`nissan_2017.dbc` was added to opendbc in July 2019, commit message **"Tested on a Nissan X-Trail 2017"** **[H]**. Its identifiers overlap, but its definitions do not decode this vehicle:

| ID | DBC message | Result here |
|---|---|---|
| `0x0284` | `Speed_1` — `Speed_FR` bit 7 ×0.0118, `Speed_FL` bit 23, `Speed_Vehicle` bit 39 ×0.0245 | structure plausible, scaling unconfirmable; **bytes 6-7 undefined**, and that is where the mod-256 counter sits **[M]** |
| `0x0002` | `SteeringWheel` — angle bit 0 signed ×−0.1 | **does not decode** — this vehicle's `0x0002` is **5 bytes**, not 8; the DBC yields a constant −844.9° on a parked truck **[H]** |
| `0x0180` | `Maybe_PowerInfo` | DBC's timer is 4-bit at bit 48; this vehicle has an 8-bit counter at byte 6 **[L]** |
| `0x0174` | `Maybe_Gear_Selector`, `Counter` bit 32, 4-bit | **matches** — byte 4 is a mod-16 counter **[H]** |
| `0x0176` | `Maybe_Motor_RPM_or_Speed` | matches in spirit; counter is at byte 6, not bit 48/51 **[M]** |
| `0x0300`, `0x01CB`, `0x01CC`, `0x029A`, `0x0353` | `STEER_TORQUE`, `Maybe_RegenBraking`, `Maybe_Brake_Related`, `WheelspeedFront`, `SPEED_RELATED` | **none appear** in this 31-ID set **[H]** |

**Use the 2015 Frontier DBC, not the 2017 X-Trail one.** The X-Trail file is worth keeping only as a cross-check on counter bit layouts, and its author's `Maybe_` prefixes are an honest warning.

**Do not cite `Wal33D/OBD-Droid`'s "2017 Frontier" profile.** It is synthetic — a fake VIN and a calibration identifier (`19BG72B`) that does not exist; the real 2017 set is `9BG2A`–`9BG5C`. **[H]** that it is synthetic.

### 3.6 What is *not* in the capture

- **No `0x7E0`/`0x7E8`/`0x7DF`.** Listen-only, no tester present. **[H]**
- **No diagnostic session, no Service 22 reply, no ISO-TP multi-frame.** **[H]**
- **No 29-bit frames.** **[H]**
- **No identifier above `0x06E2`.** The set is concentrated below `0x0385` with a thin tail of body IDs. **[H]**

---

## 4. Payload detail

### 4.1 rpm — scaling is [H]

**`0x01F9` bytes 2-3, big-endian, × 0.125 = rpm.** **[H]**

Validated against four labelled Xterra manoeuvres on the same engine family:

| Capture | Expected | Observed |
|---|---|---|
| `idling-2k-3k` | idle to ~3,000 | median **2,872**, range 1,400-3,028 ✓ |
| `driving-3st-gear-WOTish` | high | max **5,728** ✓ |
| `turning-car-on-and-cranking` | cranking | min **0**, max **1,516** ✓ |
| `ignition-on-engine-off` | zero | **exactly 0 everywhere** ✓ |

Gear-ratio sanity check also passes: rpm/speed = 84.7 → 53.5 → 51.5 for 1st/2nd/3rd.

**Because `0x01F9` bytes 2-3 are byte-identical to `0x0180` bytes 0-1 (§4.2), the `0x0180` rpm field inherits this scaling.** **[H]**

### 4.2 `0x01F9` and `0x0180` — one shared value, one shared rule

An earlier reading called `0x01F9` a re-framed copy of `0x0180`. **It is not.** Both are 8-byte, ~97.6 Hz, and transmit **0.6 ms apart** — adjacent slots in one scheduler, not the same message twice.

Frame-by-frame over 2,359 aligned pairs:

| Relation | Match |
|---|---|
| `0x01F9` byte 2 == `0x0180` byte 0 | **2359 / 2359 (100%)** |
| `0x01F9` byte 3 == `0x0180` byte 1 | **2359 / 2359 (100%)** |
| every other byte pair | **0%** |

A whole-payload shift search beats chance only at k = −2 (49.0% vs 11.9% at k = 0), confirming a **shared two-byte field** rather than a re-published message.

**So one element is shared as a *value*: the rpm pair.** `0x0180` is the richer frame — rpm in bytes 0-1 plus three fixed fields. `0x01F9` carries the same rpm pair at bytes 2-3 for a second consumer.

**A second element is shared as a *rule*, not a value.** `0x01F9` byte 6 takes only {89, 90}; `0x0180` byte 7 takes only {16, 17}. Joint counts:

| `0x01F9` b6 | `0x0180` b7 | frames |
|---|---|---|
| 89 | 17 | 484 |
| 90 | 16 | 580 |
| 90 | 17 | 1295 |
| **89** | **16** | **0** |

**`(89,16)` never occurs — observed 0 against 119.0 expected under independence. Full 2×2 χ² = 198.5 on 1 df.** `b6=89 ⟹ b7=17` and `b7=16 ⟹ b6=90` both hold with zero violations. Because they agree *less* often than chance, this is definitively **not** a value copy: both bytes index the same shift/torque state machine, one suppressing the other's low code. **[H]** for the exclusion rule; **[M]** for the mechanism.

> **CORRECTION on record.** An earlier version claimed `0x01F9` byte 7 == `0x0180` byte 5 at 94%. **That row is withdrawn.** `0x01F9` byte 7 is **constant 0** on all 2,359 frames and `0x0180` byte 5 is 0 on 2,217 of them — the "agreement" was simply the base rate of the other byte's zeros. A constant-zero byte compared against a mostly-zero byte always agrees at that rate. The pair is untestable.

### 4.3 `0x01F9` byte 6 — the mode byte, and what it is not

**Byte 6 is constant within every capture, with a different constant in each:**

| Capture | b6 |
|---|---|
| 1st gear, 20 mph | **86** (2192/2192 frames) |
| 2nd gear, 20 mph | **86** (2687/2687 frames) |
| 3rd gear, WOT-ish | **126** |
| into-D, 50 mph | **79** |
| idling | **0** |
| cranking | **0** |
| ignition on, engine off | **0** |

**[H]** for the per-capture constancy and the cross-capture spread. That is the signature of a **slow mode/state value** sampled over a short window, not a per-frame flag — which is why the Frontier log, containing a P→R→N→D sweep and two rolling episodes, sees two values where each single-manoeuvre Xterra capture sees one. **[M]** for "mode byte".

**It is not a gear index**, and that eliminates the obvious candidate cheaply: **86 appears in both 1st and 2nd gear at 20 mph** — same value, different gear. Whatever it encodes is a mode that 1st and 2nd share at low speed but 3rd-at-WOT does not. **[H]**

### 4.4 `0x0284` — three near-collinear fields, and where the wheels are *not*

`0x0284` is the frame the wheel-speed question lives in, and the answer is not the obvious one.

**Measured on a moving capture** (1st-gear Xterra run, 1,123 frames, values to 6,086):

| Field | Behaviour |
|---|---|
| **bytes 0-1 vs bytes 2-3** | correlated at **r = 0.99993**, median ratio **0.9996** — but **exactly equal in only 51 of 1,051** frames where the value exceeds 50, diverging by **up to 70 counts**. A lag sweep from −6 to +6 frames finds **no delay that reconciles them** (best exact-match 10.4% at lag 0) |
| **bytes 4-5 vs `0x0280` bytes 4-5** | median ratio **0.9673**, stable to **±0.0004** across four moving captures and three thresholds. Raw ranges are the same magnitude (`0x0284` 102-3512 vs `0x0280` 213-3631) |

**[H]** for the correlations and ratios.

**So: two near-identical but *distinct* measurements, plus one vehicle-speed correlate about 3% below the reported speed.** The 3% is what you would expect from vehicle speed versus an ABS-derived speed with slightly different rolling assumptions. **[M]** for that interpretation.

**What this refutes, and what it does not settle:**

- **"The same signal twice" is dead** — 51/1,051 exact matches and no reconciling lag.
- **"A filtered or delayed copy" is dead too** — there is no lag that makes them agree.
- **The DBC's four-wheel assignment is unsupported.** Its own scalings would give a wheel:vehicle ratio of 1.000 or 1.609; the measured values are 0.9996 and 0.9673, neither of which is either.
- **Where the four wheel speeds actually live remains open.** The near-identical pair suggests they may be **two wheels of one axle** rather than one wheel twice — a capture with a **turn** in it would settle that.

> **CORRECTION on record, twice over.** An earlier version said bytes 0-1 and 2-3 were "the same signal twice" at ratio exactly 1.0000 — drawn from the **parked** 2017 log where both fields are near zero. A later version then said bytes 4-5 were "a genuinely different scale" at ratio 0.578 — **that was a mis-pairing**: 0.578 is `0x0284` bytes 4-5 ÷ `0x0284` bytes **0-1**, a ratio *inside one message*. The cross-message figure is 0.9673.

**The trap this gap earned:** a stationary capture cannot distinguish "same signal" from "two similar signals". Both errors above came from reasoning about a moving vehicle using a parked capture.

### 4.5 The `0x0002` byte-4 anomaly

`0x0002` is 5 bytes at 100 Hz. Its byte 4 cycles 0-255 but **out of order** — `…246, 231, 24, 9, 58, 43, 92, 77, 126, 111, 144…`. **[H]** that it behaves this way.

That is neither a counter nor an obvious checksum. It looks like a pseudo-random or rolling value, possibly part of an anti-replay scheme. **[L]** — flagged as an anomaly, **unverified**.

### 4.6 `0x0421` — the gear selector

3 bytes, 17 Hz, only **5 distinct payloads** in the whole capture. The DBC names it `GEARBOX`, and `8hp-tcu-open` independently documents the code map: **P = `0x08` … D = `0x20`**. **[M]** — two independent sources agree, but neither is Nissan.

This is the easiest frame to validate against your own recording, because a deliberate P→R→N→D sweep produces an unmistakable five-value trace. **[H]** that the capture contains such a trace.

---

## 5. Diagnostic addressing

### 5.1 How to construct a request

A single-frame ISO-TP request over CAN is three things: the **request ID**, the **PCI byte**, then the service and parameters.

```
To read battery voltage from the ECM:

  ID   : 0x7E0          (physical request to the engine ECM)
  data : 03 22 11 03
         │  │  │  └──┴── DID 0x1103
         │  └──┴───────── service 0x22, ReadDataByIdentifier
         └──────────────── PCI: 3 payload bytes follow

Reply arrives on 0x7E8:
  04 62 11 03 99
  │  │  │  │  └──── value 0x99 = 153 → 12.24 V (× 0.08)
  │  │  └──┴─────── DID echo
  │  └────────────── 0x62 = 0x22 + 0x40, positive response
  └───────────────── PCI: 4 payload bytes
```

**[H]** — the reply frame is a recorded test case, not a reconstruction.

**The `0x40` offset is the rule to remember:** every positive response service ID is the request ID **plus `0x40`**. `0x22` → `0x62`, `0x01` → `0x41`, `0x09` → `0x49`, `0x03` → `0x43`.

**A functional (broadcast) request goes to `0x7DF`** and every module that supports the service replies on its own response ID. Use this to discover which modules are present — send `3E 00` (TesterPresent) to `0x7DF` and see who answers. **[M]** for the discovery technique; **[H]** for the addressing.

### 5.2 Service 01 — current data

Standard SAE J1979 Mode 01. Supported PIDs on a 2017 Frontier's ECM (`7E0`):

`01` (readiness + MIL + DTC count) · `03` (fuel system status) · `04` (calculated load) · `05` (coolant temp) · `06`/`07` (short-term fuel trim) · `08`/`09` (long-term fuel trim) · `0C` (**rpm**) · `0D` (**vehicle speed**) · `0E` (timing advance) · `0F` (intake air temp) · `10` (**MAF**) · `11` (throttle position) · `13` (O2 sensor locations) · `15` (O2 sensor 2) · `1C` (OBD standard) · `1F` (run time) · `21` (distance with MIL) · `24` (wideband O2 lambda) · `2E` (EVAP purge) · `2F` (fuel level) · `30` (warm-ups) · `31` (distance since cleared) · `32` (EVAP vapour pressure) · `33` (barometric pressure) · `3C`/`3D` (catalyst temperature) · `41` (readiness this cycle) · `42` (control module voltage) · `43` (absolute load) · `44` (commanded equivalence ratio) · `45` (relative throttle) · `46` (ambient air temp) · `47` (absolute throttle B) · `49`/`4A` (accelerator pedal D/E) · `4C` (commanded throttle) · `4D` (time with MIL) · `51` (fuel type).

**[H]** — [OBDb/Nissan-Frontier 2022 command support](https://github.com/OBDb/Nissan-Frontier), which lists these as supported on `7E0`. **Caveat:** that list is for a **2022** Frontier. The 2016 folder is Mode 01 only and there is **no 2017 folder at all** in that repository, so 2017-specific PID support is **[M]** by transfer.

**The four worth knowing by heart** for a quick sanity check on any Nissan of this era:

| Request | Returns | Decode |
|---|---|---|
| `01 0C` | rpm | `((A<<8) \| B) / 4` |
| `01 0D` | vehicle speed | `A` km/h |
| `01 05` | coolant temp | `A − 40` °C |
| `01 10` | MAF | `((A<<8) \| B) / 100` g/s |

**[H]** — SAE J1979 definitions, not vehicle-specific.

### 5.3 Service 02 — freeze frame

`02 <PID> <frame#>` returns the same encoding as Mode 01 but from the stored freeze frame. Frame `00` is the most recent. **[H]** for the standard.

**Not confirmed on this vehicle** — no public capture exists. **[M]**

### 5.4 Service 03 and 09 — DTCs and vehicle information

- **`03`** — request stored emission-related DTCs. Reply is `43` followed by 2-byte DTCs. **[H]** for the standard.
- **`09`** with sub-functions: `02` returns the **VIN** (17 ASCII chars, multi-frame), `04` the **calibration ID**, `06` the **CVN**, `0A` the ECU name. **[H]** for the standard.

**Service 09 is the fastest way to identify an unknown ECU over OBD** — `09 02` gives you the VIN, and `09 04` gives the calibration identifier that maps to the ECUID family (`9BG…` on a 2017, per `2017-frontier-vq40de-ecu.md` §1.1). **[M]** for the ECUID mapping being readable this way on this specific vehicle; **unverified** whether Nissan exposes it in `09 04` or only via Service 22.

### 5.5 Service 22 — the enhanced DID set

Nissan's enhanced diagnostics use `22` ReadDataByIdentifier with manufacturer DIDs, over `7E0`/`7E8`. **[H]** for the addressing; **[M]** for "not strict ISO 14229".

| DID | Request | Parameter | Decode | Confidence |
|---|---|---|---|---|
| `0x1101` | `22 11 01` | Engine coolant temperature | `val − 50` °C | **[H]** |
| `0x1103` | `22 11 03` | **ECM supply voltage** | `val × 0.08` V | **[H]** — confirmed on this vehicle, and named independently as a known-good probe |
| `0x1117` | `22 11 17` | Calculated load | `val × 100/255` % | **[H]** |
| `0x111F` | `22 11 1F` | Engine oil temperature | `val − 50` °C | **[H]** |
| `0x1201` | `22 12 01` | Engine speed | 16-bit, `val × 12.5` rpm | **[H]** |
| `0x114E` | `22 11 4E` | A/F ratio, bank 1 sensor 1 | — | **[M]** |
| `0x130A`, `0x130C` | `22 13 0A`/`0C` | 16-bit values (RPM/MAF family) | — | **[M]** |
| `0x112D`, `0x112E` | `22 11 2D`/`2E` | 8-bit values | — | **[M]** |
| `0x122B` | `22 12 2B` | Cruise-control status | 16-bit | **[M]** — OBDb fixture, 2022 Frontier |

**Sources:** [Pelican Frontier parameters](https://pelican.clutch.engineering/cars/nissan/frontier/parameters) and [Pelican Service 22 index](https://pelican.clutch.engineering/cars/nissan-infiniti/parameters) for the DIDs and formulas; [RomRaider t=18098](https://www.romraider.com/forum/viewtopic.php?f=65&start=30&t=18098) for `22 11 03` as a known-good probe.

**The honest caveat:** Pelican's dataset marks several of these **"Tester needed for 2004 to 2008, 2013 to 2017, 2022 to 2023"** — meaning **the 2017 model year is specifically flagged as unconfirmed** for those. **[H]** Rely on the ones with a real decoded reply (`0x1101`, `0x1103`, `0x1201`); treat the rest as **[M]**.

#### Negative response codes

| Reply | Meaning | What it tells you |
|---|---|---|
| `7F 22 31` | requestOutOfRange | DID does not exist, or not supported in this session |
| `7F 22 33` | securityAccessDenied | DID exists but needs security access first |
| `7F 22 22` | conditionsNotCorrect | e.g. engine must be running |
| `7F 22 78` | responsePending | ECU still working; wait |

**[H]** for the meanings. **A `7F 22 33` is diagnostic gold** — it proves the DID exists and is protected, which is different information from `31`. If you are mapping an unknown ECU, log which DIDs return `33`.

#### Reading is not gated; writing is

On this ECU family, **Mode 23 (ReadMemoryByAddress) needs no security access** for ROM reads; only Nissan's manufacturer-specific **Mode 35** does. From the person who wrote a working reader: *"there is no area of the ROM that requires security access to read… The only read method that requires security access is Nissan's manufacturer specific mode 35."* **[H]** ([RomRaider t=18098 p.2](https://www.romraider.com/forum/viewtopic.php?f=65&start=30&t=18098)).

**That is a materially different situation from writing**, which needs SID 27 — covered in `2017-frontier-vq40de-ecu.md` §4.1.

---

## 6. The legacy path: K-line

### 6.1 What it is and where it lives

The D40 still has a **K-line at ECM terminal E55 pin 104** (wire PPL). **[H]** It is a genuine physical connection, not a vestige in the documentation.

| Property | Value | Confidence |
|---|---|---|
| Physical layer | ISO 9141-2 / **ISO 14230-4 (KWP2000)** single-wire | **[H]** |
| Bit rate | **10,400 bps** | **[H]** |
| Connector pin | J1962 **pin 7** (L-line on pin 15, unused here) | **[H]** |
| Init | **ISO 14230 fast init** | **[H]** |
| Addressing | tester **`0xFC`** → destination **`0x10`**, physical | **[H]** |
| ECM terminal | **E55 pin 104** | **[H]** |

**[H]** — [K-Line / ISO 9141 OEM Bus & ECU Addressing Reference](https://testerpresent.com.au/DiagInfo/K-Line%20-%20ISO%209141%20OEM%20Bus%20%26%20ECU%20Addressing%20Reference.pdf); [2016 Frontier FSM LAN](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf).

### 6.2 When it is still reachable

**This is the honest answer: probably never on a 2017 US truck, and I could not prove either way.** **[M]**

The FSM's own table lists `DDL2 K-LINE` as a harness "used for trouble diagnosis" alongside `Diag on CAN`, so the *documentation* keeps the path alive:

```
| Name        | Harness     | Description                                                              |
| DDL1        | Tx Rx       | It is used for trouble diagnosis. (CAN-H and CAN-L are used for controlling) |
| DDL2        | K-LINE      | It is used for trouble diagnosis. (CAN-H and CAN-L are used for controlling) |
| Diag on CAN | CAN-H CAN-L | It is used for trouble diagnosis and control.                             |
```

**[H]** for the table. But the parenthetical on the DDL1/DDL2 rows — "CAN-H and CAN-L are used for controlling" — is Nissan saying those lines are **diagnostic-only** channels alongside a CAN bus doing the actual control work.

**What is unverified:** whether the ECM actually *answers* on K-line in a 2017 US build, or whether pin 104 is populated-but-inert. No public source states it, and no capture of K-line traffic exists.

**Where it is genuinely useful:** as a **recovery path**. If a CAN-side flash leaves the ECM unable to boot, the ISO 14230 rescue loader and the K-line are the fallback — the nissanecu wiki documents that a ROM missing its `NHU 0xF8` signature "boots a minimal ISO 14230 rescue loader" **[M]**. So the K-line's practical value is when CAN has failed, not as an alternative when it hasn't.

### 6.3 The ISO 14230 service set

The same SID tree runs over K-line and, on later units, over CAN. Documented on the SH705x family:

`09` ReadVIN · `11` ResetECU · `12` ReadFreezeFrame · `14` ClearDTC · `17` ReadDTC · `1A` ReadECUId · `20` StopDiagnosticSession · `21` RDBLI · `22` RDBCI · **`27` SecurityAccess** · `30` IOControlLocalId · `31` StartRoutine · `32` StopRoutine · `33` RequestRoutineResults · **`34` RequestDownload** · **`36` TransferData** · **`37` RequestTransferExit** · `3B` WriteDataByLocalId · `3E` TesterPresent · `81` StartCommunication · `82` StopCommunication · `A3` ReadDTCTime · `AC` RequestDynamicallyDefinedLocalId.

Manufacturer-specific: `A0`, `A3`, `A4` (ReadByte), **`BF` RAM jump** (`BF 00` check / `BF 01` jump).

Sub-function detail: `27 01` RequestSeed → ECU returns a 32-bit seed; `27 02` + 4-byte key. `34 80` RequestDownload prepares a transfer. `36` carries `BLOCKNO_H BLOCKNO_L` + up to `0x20` bytes. `37` returns **`7F 37 91`** if the checksum is bad. `1A` has manufacturer IDOPTs `80/81/82/83` (ISO 14230 reserves `0x80`-`0xFF` for manufacturer use).

**[H]** for the SH705x family ([nissanecu C2_14230](https://nissanecu.miraheze.org/wiki/C2_14230)); **[M]** for applicability to a 2017 CAN unit — the wiki itself flags this as a TODO.

---

## 7. NATS and immobilizer traffic on the bus

### 7.1 The architecture

**BCM-centric, with the key↔vehicle link over RF and the BCM↔ECM link over CAN.** **[H]**

- **Key → BCM:** RF, via the **NATS antenna amplifier** around the key cylinder. Not a bus.
- **BCM → ECM:** **CAN.** The FSM states it directly: *"The communication between ECM and BCM uses the CAN communication system."*
- **Sequence:** key present → BCM verifies key ID → ignition ON → **BCM performs ID verification with the ECM** → if OK, ECM permits start.
- **Failure:** `P1611` / `B2192` **"ID DISCORD, IMMU-ECM"** is set and the engine will not start.

**[H]** — [2016 Frontier FSM SEC section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/SEC.pdf).

**The CAN identifiers and payloads of that handshake are not published.** **Unverified.** The FSM describes the behaviour and the DTCs, not the frames. Nothing in the 31-ID capture belongs to NATS, because the capture was taken with the vehicle running.

### 7.2 The six parts that require registration

**This is the fact most often missed, and it contradicts the natural assumption that NATS is a BCM↔ECM affair.** Nissan's own maintenance warning:

> *"It is necessary to perform NATS ID registration when replacing any of the following part. If it's not (or fail to do so), the electrical system may not operate properly.*
> *• BCM  • ECM  • **IPDM E/R**  • Ignition key  • NATS antenna amp.  • **Combination meter**"*

**[H]** — [2016 Frontier FSM SEC](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/SEC.pdf), "MAINTENANCE INFORMATION".

**IPDM E/R and the combination meter are NATS participants.** Neither is predicted by the wiring, and an earlier version of the ECM report called IPDM "a power/relay participant, not an immobilizer participant" — **that was wrong and has been corrected.** What each of them actually contributes to the handshake is **unverified**.

### 7.3 Key limit and destructive registration

**Five keys maximum.** **[H]** Registration is **destructive**: it erases all existing IDs and re-registers everything presented in that session. So adding a sixth key is impossible, and adding a second key requires presenting *every* existing key or the absent ones stop working.

### 7.4 The diagnostic tell

**The security indicator's blink rate is the single most useful immobilizer symptom.** **[H]**

- **Blinking every ~2.4 s** with the key out → system armed and healthy.
- **Solid on at ignition ON** → NATS fault. Nissan's field rule: *"If a vehicle will not start and the Dash Security Lamp is ON solid, it is possible that the ignition keys were not properly registered into the vehicle's BCM."*

---

## 8. CAN-related DTCs

| DTC | CONSULT term | Condition | What it implicates |
|---|---|---|---|
| **U1000** | CAN COMM CIRCUIT | ECM not transmitting/receiving **OBD-related** CAN for **≥ 2 s** | ECM side of the emission bus |
| **U1001** | CAN COMM CIRCUIT | a **non-ECM** unit not transmitting/receiving for **≥ 2 s** | any other module |
| **U1002** | SYSTEM COMM | a unit not transmitting/receiving for **≤ 2 s** | transient — see below |
| **U1010** | CONTROL UNIT (CAN) | CAN controller failed its **initial diagnosis** | replace the unit that reported it |
| **P0607** | (ECM twin of U1010) | same condition, ECM flavour | replace the ECM |
| **U0101** | LOST COMM (TCM) | ECM not receiving TCM's OBD-related signal ≥ 2 s | TCM or its wiring |
| **U0140** | LOST COMM (BCM) | ECM not receiving BCM's OBD-related signal ≥ 2 s | BCM or its wiring |
| **U0164** | LOST COMM (HVAC) | ECM not receiving front air control / meter-and-A/C-amp signal ≥ 2 s | HVAC module |

**[H]** — [2016 Frontier FSM LAN](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf), "Condition of Error Detection" and "Self-Diagnosis"; [2010 Frontier FSM EC](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2010%20Frontier%20D40%20Service%20Manual%20USDM%20(SM0E-1D40U0)/EC.pdf) for the lost-communication rows.

### 8.1 The 2-second threshold is the number to remember

A brief disturbance — a connector wiggle, low battery during crank, a module waking — sets **`U1002`** but not `U1000`/`U1001`. That distinction separates a real fault from a nuisance code. **[H]** for the thresholds; **[M]** for the heuristic.

### 8.2 `U1010`/`P0607` mean the silicon is unhappy

Nissan's remedy is **replacement, not repair** — these mean the CAN controller failed its power-on self-test. **[H]**

**Practical use:** if you see `U1010` on a unit you just bench-flashed, the flash almost certainly did not complete correctly. That is a much better signal than a generic no-comms symptom.

### 8.3 Legitimate causes of a CAN DTC on a healthy bus

The FSM lists four, and they are worth knowing before chasing a phantom:

1. Removing/installing a CAN unit with the ignition ON.
2. A blown fuse.
3. Low voltage (discharged battery at key-on).
4. **"Error may be detected if reprogramming is not completed normally."**

**[H]** That fourth one is the reason a botched flash can present as a wiring fault.

---

## 9. Evidence and method

### 9.1 The captures used

| Capture | Vehicle | Motion | Used for |
|---|---|---|---|
| `2017_Frontier_FWD.log` | **2017 Frontier D40** | near-stationary (reaches ~6.6 km/h) | the 31-ID table, counters, byte ranges |
| `driving-1st-gear-20mph-pcan.trc` | 2011 Xterra | **moving** | rpm scaling, `0x0284` field structure, speed ratios |
| `driving-2st-gear-20mph-pcan.trc` | 2011 Xterra | **moving** | the b6 "not a gear index" elimination |
| `driving-3st-gear-WOTish-pcan.trc` | 2011 Xterra | **moving** | rpm max, b6 = 126 |
| `into-d-and-50mph` | 2011 Xterra | **moving** | km/h unit determination, speed ratio stability |
| `idling`, `cranking`, `ignition-on-engine-off` | 2011 Xterra | stationary | rpm zero-case, b6 = 0 |

**[H]** for provenance — all are published in `rusefi/rusefi_documentation` under `OEM-Docs/Nissan/`. The Frontier log is in `2017-frontier/`; the Xterra files are in `2011_Xterra/CAN-Nov-2022/` (ten labelled moving captures) and `2011_Xterra/2011-nissan-CAN-June-2021/` (six stationary).

### 9.2 The limits of each

**The Frontier log is near-stationary.** Its readme documents a Park→D→R→Park sequence with ~3 ft moves and two rolling windows reaching **6.6 km/h ≈ 4.1 mph**. So there *is* motion, at walking pace, plus a clean P→R→N→D→N→R→P selector trace — but not enough to move a 16-bit wheel-speed field far. **[H]**

**The Xterra files are a different vehicle that shares only 17 identifiers with this one, all body/housekeeping.**

Comparing the two ID sets:

- **Shared (17):** `0x0002 0x01F9 0x0215 0x0216 0x0280 0x0284 0x0285 0x02DE 0x0354 0x0358 0x035D 0x0385 0x0551 0x0580 0x05C5 0x060D 0x0625`
- **Xterra-only:** `0x0231 0x0233 0x023D 0x023E 0x0251 0x0253 0x02A5 0x02D1 0x06F7` and others
- **Frontier-only:** `0x0160 0x0174 0x0176 0x0177 0x0180 0x0182 0x01A5` and others

**The entire engine and transmission set was re-addressed between 2011 and 2017.** **[H]** A search for any Xterra identifier re-publishing `0x01F9`'s rpm bytes found only 3 coincidental matches in `0x0002`, across 8,800-15,300 comparisons per ID.

**So the Xterra data firmly validates the shared body signals and the rpm field, and cannot validate `0x0160`-`0x01A5` at all** — which is exactly the set the engine work depends on.

**The Frontier log is decimal.** §3.2.

### 9.3 The standing warning

> **A stationary capture cannot distinguish "same signal" from "two similar signals."**

This is not a general caution; it is the specific trap that produced and then killed two published claims in this document (§4.4). When two fields are both near zero, they are trivially "identical". The distinction only appears under load.

**Corollary:** do not draw identity conclusions from a capture taken at idle. If you want to know whether two fields are the same quantity, you need them to *move* — and ideally to move differently.

### 9.4 Method notes earned the hard way

Three failure modes account for every error in this document's history:

1. **Wrong artefact** — reading a diesel schematic as gasoline; reading a decimal log as hex.
2. **Wrong pair, then a confident sentence** — comparing the wrong two fields and narrating the result. The arithmetic is correct both times, so re-checking the sum cannot catch it.
3. **Wrong regime** — identity conclusions from a stationary capture.

**Practices that prevent them:**

- Write every comparison as **`A[field] ÷ B[field]`** in full, never "the ratio".
- State the **test and its expected value** before the result. A continuity test asserts "same conductor"; a resistance test asserts "terminated here".
- **Name the vehicle and the motion state** when writing a claim.
- Prefer an **empty cell against an expectation** over a ratio — one baseline, cannot be misquoted.
- **Check the artefact, not a summary of it.** A directory listing that looks empty may be a file still being written.

---

## 10. What is still open

Each gap has a specific recording that would close it. **A parked-only capture will not close gaps 1-3**, for the reason in §9.3.

| # | Gap | What would close it |
|---|---|---|
| 1 | **Where the four wheel speeds live.** `0x0284` carries a near-identical-but-distinct pair plus a vehicle-speed correlate at 0.9673 × `0x0280`. The pair may be **two wheels of one axle**. | A **sustained turn at low speed** — left/right diverge under yaw, which separates the pair. |
| 2 | **Absolute scale of the speed fields.** 0.9673 is a *ratio*; the absolute factor is unconfirmed. | A **straight run at a steady known speed** (40-45 mph), anchoring `0x0284`[4-5] against `0x0280`[4-5]. |
| 3 | **Whether `0x01F9` b6's value set overlaps on a D40.** Xterra values are {86, 126, 79, 0}; it is **not a gear index**. | A capture with **gear changes and a known selector position**. |
| 4 | **No ID→module mapping** for any of the 31 broadcast identifiers. | Correlating a capture against known module disconnections, or a bus with one module isolated. |
| 5 | **The `0x0002` byte-4 sequence** — cycles 0-255 non-monotonically. | Nothing obvious; would need a protocol-level source. |
| 6 | **No `9BGxA` stock binary exists publicly.** Verified absent from forums and GitHub. | Reading your own unit. |
| 7 | **No 2017 DID sweep.** The `0x11xx`/`0x13xx` map is assembled from a third-party dataset with "tester needed" flags for 2017. | A DID sweep of a 2017 truck — `22 xx xx` across the range, logging `62` vs `7F 22 31` vs `7F 22 33`. |
| 8 | **Whether the K-line on E55-104 is functional** on a 2017 US build. | Probing pin 104 at 10,400 bps with fast init. |
| 9 | **NATS BCM↔ECM CAN frames.** Behaviour documented, payloads not. | A capture during key-on with NATS active. |
| 10 | **Whether a D40 has a CAN gateway at all.** Leaning no, but unprovable from absence. | The FSM's CAN specification chart, or a physical inspection. |
| 11 | **What IPDM E/R and the combination meter contribute to NATS**, given both require registration. | Out of scope for a bus capture; would need Nissan documentation. |

### The two recordings that close the most

If you are going to record once, record these:

1. **A straight run at a steady 40-45 mph**, held for at least 10 seconds. Closes gap 2, and gives the anchor for gap 1.
2. **A sustained low-speed turn**, held for several seconds in each direction. Closes gap 1.

Optionally a **P→R→N→D selector sweep** at standstill reproduces the `0x0421` gear map and exercises gap 3.

**Record while moving.** Both errors in §4.4 came from a parked capture.

---

## 11. Sources

**OEM documentation**
1. [2016 Frontier D40 FSM — LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf) — the DDL1/DDL2/Diag-on-CAN table; "ECM and IPDM E/R have a termination circuit" (LAN-90) and "these are the only control units wired with both ends" (LAN-5); the full branch-line resistance tables; the 2-second DTC threshold; U1000/U1001/U1002/U1010 definitions; the open-DLC-branch behaviour; the CAN communication signal chart.
2. [2016 Frontier D40 FSM — SEC section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/SEC.pdf) — NATS architecture, "communication between ECM and BCM uses the CAN communication system", the six-part registration list, the 5-key limit, destructive registration, the 2.4 s indicator blink, P1611/B2192.
3. [2016 Frontier D40 FSM — BCS section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/BCS.pdf) — the BCM's CAN terminals (M18 39/40) and its 54-66 Ω branch reading.
4. [2010 Frontier D40 FSM — EC section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2010%20Frontier%20D40%20Service%20Manual%20USDM%20(SM0E-1D40U0)/EC.pdf) — "ISO15765-4 is used as the protocol"; U0101/U0140/U0164.

**Captures**
5. [rusefi — 2017 Frontier CAN log](https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log) — **the primary capture.** 500000 bps, 36,649 frames, 24.16 s, 31 IDs, all 11-bit, **decimal encoding**. Every rate, DLC, byte range and counter in §3.3-§3.4 is measured from this file.
6. [rusefi — 2011 Xterra captures](https://github.com/rusefi/rusefi_documentation/tree/master/OEM-Docs/Nissan/2011_Xterra) — `CAN-Nov-2022/` holds ten labelled PCAN moving captures; `2011-nissan-CAN-June-2021/` six stationary. Source of the rpm scaling, the `0x0284` field analysis and the b6 elimination.

**Pinout and vehicle data**
7. [rusefi — 2017 Frontier VQ40DE ECM pinout](https://github.com/rusefi/rusefi_documentation/blob/master/OEM-Docs/Nissan/2017-Nissan-Frontier-VQ40DE-ECM-pinout.md) — the 128-terminal F73/F57/E55 layout; CAN-H 114, CAN-L 113, K-LINE 104, IGNSW 109, BATT F73-26, grounds. Transcribed from Mitchell 561664-561668.
8. [rusEFI wiki — Nissan 121-pin variations](https://wiki.rusefi.com/Nissan-121-variations/) — CAN-L 86 / CAN-H 94 / K-line 85 on the older generation, which is what the FSM's Mexico pin pair corresponds to.
9. [Racelogic — Nissan Frontier (D40) 2004-2021 CAN database](https://www.racelogic.co.uk/_downloads/vbox/Vehicles/Other/Docs/Nissan-Frontier%20(D40)%202004-2021.pdf) — pins 6/14; "must be configured at a baud rate of 500k"; the available signal list.
10. [Racelogic — OBDII port pinout arrangement](https://racelogic.support/motorsport/kb/obdii-port-pinout-arrangement/) — the J1962 map including the separate "Nissan CAN I" pins 12/13 this vehicle does not use.

**DBCs**
11. [alldogsoffroad/NissanDBCFilez](https://github.com/alldogsoffroad/NissanDBCFilez) — `nissan_frontier_2015_candidate.dbc`, 18 messages, **all 18 matching this capture** with zero misses and zero false positives. The best available label set. Its `"mph"` unit and four-wheel assignment are both known wrong (§3.5).
12. [alldogsoffroad/8hp-tcu-open](https://github.com/alldogsoffroad/8hp-tcu-open) — independent confirmation of the decimal reading and of the `0x421` gear map (P = `0x08` … D = `0x20`).
13. [rusefi/opendbc — nissan_2017.dbc, commit e1955ba](https://gitea.interbiznw.com/rusefi/opendbc/commit/e1955ba06e3308dbbfb4bcda78d0e6495bc9ff7e.diff) and [revision a1aa3b7](https://gitea.interbiznw.com/rusefi/opendbc/commit/a1aa3b78f7ae9405fcb42fa8f94aa3dae8acb987.diff) — the X-Trail DBC, "tested on a Nissan X-Trail 2017", and its own corrected bit positions. Contrast case: does **not** decode this vehicle.

**Diagnostics**
14. [ISO 15765-4:2005 §6.3](https://testerpresent.com.au/DiagInfo/ISO%2015765-4%202005E.pdf) — the 11-bit-vs-29-bit requirement and the addressing table.
15. [Cross-Manufacturer Scan Tool Implementation Reference](https://testerpresent.com.au/DiagInfo/Scan_Tool_Cross_Manufacturer_Implementation_Reference.pdf) — `7DF`/`7E0`/`7E8` 11-bit table; Nissan buses at 500 kbps; UDS-like enhanced services.
16. [K-Line / ISO 9141 OEM Bus & ECU Addressing Reference](https://testerpresent.com.au/DiagInfo/K-Line%20-%20ISO%209141%20OEM%20Bus%20%26%20ECU%20Addressing%20Reference.pdf) — Consult-I/II/III generations, 10,400 bps, pins 7/15, `0xFC`→`0x10`.
17. [Pelican — Nissan Frontier parameters](https://pelican.clutch.engineering/cars/nissan/frontier/parameters) — `7E0 → 7E8`; the Service 22 DIDs and formulas; the "tester needed for … 2013 to 2017" flags.
18. [Pelican — Nissan/Infiniti Service 22 index](https://pelican.clutch.engineering/cars/nissan-infiniti/parameters) — `0x1201` ×12.5 rpm, `0x1101` −50 °C, `0x1117` ×100/255 %, `0x111F` −50 °C.
19. [OBDb/Nissan-Frontier](https://github.com/OBDb/Nissan-Frontier) — captured Service 22 fixtures and the supported-PID list; the body-module request/response pairs in §2.2. **No 2017 folder exists**; the 2022 set is the nearest evidence.
20. [DBC Utility — UDS DID scanning](https://dbcutility.com/blog/uds-did-scanning-oem-data/) — the `7F 22 31/33/22/78` meanings and the 11-bit diagnostic range.

**Reverse engineering**
21. [nissanecu.miraheze.org — C2_14230](https://nissanecu.miraheze.org/wiki/C2_14230) — the full SID tree, `27`/`34`/`36`/`37` sub-functions, `7F 37 91`, `BF` RAM jump.
22. [RomRaider — Nissan CAN Logging, t=18098](https://www.romraider.com/forum/viewtopic.php?f=65&start=30&t=18098) — `22 11 03` as a known-good probe; "Mode 23 needs no security access"; only Mode 35 does.
23. [nissanecu.miraheze.org — Firmware RE](https://nissanecu.miraheze.org/wiki/Firmware_re) — the ISO 14230 rescue loader behaviour when the `NHU 0xF8` signature is absent.

**Capture practice**
24. [fabiobaltieri — SocketCAN walkthrough](https://fabiobaltieri.com/2013/07/23/hacking-into-a-vehicle-can-bus-toyothack-and-socketcan/) — `listen-only on`, `bitrate 500000`, why a wrong bitrate shows as error frames rather than silence.

**Tooling in this repository**
25. `tools/can_diff/` — normalises SavvyCAN, candump, PCAN, CARBUS and BUSMASTER captures to integer identifiers before comparing, with a regression test for the decimal/hex problem in §3.2.
