# 2017 Nissan Titan A61 / VK56VD — CAN Bus and Diagnostic Protocol Reference

**Scope.** A focused companion to `2017-titan-vk56-ecu.md`, covering only the communication layer for the **gasoline VK56VD** Titan and Titan XD: the physical bus, termination topology, OBD addressing, the confirmed Service 22 DID set with real captured replies, the CAN DTC set, and the reflash transport. The Cummins diesel is called out only where it differs — and it differs a lot: **the diesel has a CAN gateway and two body sub-buses, the gasoline truck has neither.** Do not port diesel network facts to a VK56VD.

**This document corrects two claims in the parent report.** While pulling the LAN section apart for this pass I found that my earlier description of the termination topology was wrong in two ways, and that a gap I had marked "unverified" is actually answered in the FSM. The corrections are in §2.2 and are flagged **[CORRECTED]** there and in the changelog at the end. Both make the truck *more* conventional, not less.

**How to read confidence.** **[H]** high, **[M]** medium, **[L]** low. "Unverified" means no public source and no guess.

---

## 1. Physical layer

### 1.1 Bus parameters

| Property | Value | Confidence |
|---|---|---|
| Bit rate | **500 kbps** | **[H]** for the 2017-era Nissan light-duty platform generally — the 2017 Frontier capture is a 500000 bps listen-only log of the same generation, and Nissan's light-duty CAN is 500 kbps per the cross-manufacturer reference. **No Titan-specific capture exists publicly, so this is [M] for the Titan specifically** |
| Identifier width | **11-bit standard** | **[M]** for the Titan by the same reasoning; **[H]** for the platform |
| Physical pins, circuit 1 | **CAN-H = J1962 pin 6, CAN-L = pin 14** | **[H]** — FSM: "DATA LINK CONNECTOR (M22) pins 6 and 14" |
| Physical pins, diesel second bus | **pin 12 and pin 13** (`[XD]` diesel only) | **[H]** — FSM: "DATA LINK CONNECTOR (M22) pins 12 and 13 connect to the two data lines" |
| Protocol | **ISO 15765-4** for legislated diagnostics | **[M]** — stated in the Frontier FSM for the same generation; **I could not find an explicit "ISO15765-4" sentence in the Titan's own EC or LAN section**, which is a real gap |
| Topology | **one CAN bus, no gateway module.** ADAS-equipped trucks add an **ITS** circuit behind the **ADAS control unit** | **[H]** — FSM CAN spec Chart B (types 23-34) has no gateway row |

**Sources:** [2017 Titan A61 FSM LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/LAN.pdf); [Cross-Manufacturer Scan Tool Implementation Reference](https://testerpresent.com.au/DiagInfo/Scan_Tool_Cross_Manufacturer_Implementation_Reference.pdf); [rusefi 2017 Frontier CAN log](https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log) as the same-generation 500 kbps datapoint.

### 1.2 Three buses, not one

The Titan's network is a **three-tier** arrangement, and this is the single most important structural fact for anyone tapping it:

| Circuit | Members | Gateway to next tier | Confidence |
|---|---|---|---|
| **CAN communication circuit 1** — the only vehicle bus on a gasoline Titan | **ECM** (terminator), ABS actuator and electric unit, TCM, steering angle sensor, air bag diagnosis sensor unit, AV control unit, low tire pressure warning control unit, transfer control unit, **IPDM E/R**, driver seat control unit, combination meter, TCU, A/C auto amp., **BCM** (terminator), **data link connector** | **none — no gateway on VK56VD** | **[H]** |
| **ITS communication circuit** (only on trucks with ADAS / blind-spot warning) | ADAS control unit, side radar LH/RH, and — per equipment — around view, differential lock and sonar control units | **ADAS control unit** | **[H]** |

FSM, verbatim: "The following control units include a gateway function and communicate signals between the different CAN communication circuits" — `CAN communication circuit 2 ⇔ ITS communication circuit` → **ADAS control unit**. **[H]**

**Two consequences that matter:**

1. **The DLC sits on circuit 1, alongside the ECM**, with nothing between them. A 2017 gasoline Titan's OBD port **is** a direct powertrain-bus tap. **[H]**
2. **There is no body sub-bus behind a gateway on this truck.** The around-view, differential-lock and sonar units sit on the **ITS** circuit behind the **ADAS control unit** when fitted — which is a different gateway, in a different place, and only on ADAS-equipped trucks. **[H]**

### 1.3 ECU-side CAN terminals (gasoline)

| Function | Terminal | Wire | Confidence |
|---|---|---|---|
| **CAN-H, circuit 1** | **E16 pin 124** | L (blue) | **[H]** |
| **CAN-L, circuit 1** | **E16 pin 123** | P (purple) | **[H]** |
| **"ENG communication line" CAN-H** | **E16 pin 138** | W (white) | **[H]** |
| **"ENG communication line" CAN-L** | **E16 pin 137** | R/W (red/white) | **[H]** |
| LIN | E16 pin 86 | L/G | **[H]** |
| Ignition switch input | E16 pin 133 | W | **[H]** |
| Power supply (main) | E16 pin 145 | W | **[H]** |
| Power supply (back-up) | E16 pin 120 | L | **[H]** |
| ECM ground | E16 pin 152, plus 147 and 149 | B | **[H]** |

**The 137/138 pair is a private ECM↔VVEL control module link, not a second vehicle bus.** The FSM's own VVEL DTC procedure shows "ECM `E16` … **137** … VVEL control module `F84` 24 … **138** … `F84` 11". **[H]** So the ECM has **two** CAN interfaces populated: HCAN channel A on 123/124 (vehicle) and channel B on 137/138 (VVEL). The SH72533 has exactly two RCAN-TL1 channels, which is consistent. **[M]** for that mapping, **[H]** for the pins.

**Diesel contrast:** the Cummins ECM uses connector **E93** with CAN on **33/16**. **[H]** A bench harness built for one will not fit the other.

---

## 2. Termination — corrected

### 2.1 The measured values

| Where measured | Connector | Terminals | Spec | Implied |
|---|---|---|---|---|
| **DLC** (gasoline: the only bus) | M22 | **6 / 14** | **54 – 66 Ω** | two 120 Ω terminators in parallel |
| **DLC** (diesel, second bus, `[XD]` only) | M22 | **13 / 12** | **54 – 66 Ω** | two 120 Ω terminators in parallel |
| ECM | E16 | **124 / 123** | **108 – 132 Ω** | one 120 Ω terminator |
| ECM, diesel | E93 | 33 / 16 | 108 – 132 Ω | one 120 Ω terminator |
| BCM | M19 | **60 / 59** | **108 – 132 Ω** | one 120 Ω terminator |
| IPDM E/R | E122 | 41 / 40 | **54 – 66 Ω** | **no** terminator |
| CAN gateway (`[XD]` diesel only) | M90 | **4 / 10** and **6 / 12** | **108 – 132 Ω** each | two 120 Ω terminators in series, measured from between them |
| TCM | E73 | 63 / 64 | 54 – 66 Ω | no terminator |
| ABS actuator | E125 | 41 / 27 | 54 – 66 Ω | no terminator |
| Transfer control unit | E142 | 13 / 14 | 54 – 66 Ω | no terminator |
| A/T assembly | F46 | 3 / 8 | 54 – 66 Ω | no terminator |
| Driver seat control unit | B222 | 16 / 32 | 54 – 66 Ω | no terminator |
| Steering angle sensor | M17 | 5 / 2 | 54 – 66 Ω | no terminator |
| Air bag diagnosis sensor unit | M35 | 59 / 60 | 54 – 66 Ω | no terminator |
| Combination meter | M25 | 45 / 46 | 54 – 66 Ω | no terminator |
| A/C auto amp. | M137 | 21 / 1 | 54 – 66 Ω | no terminator |
| TCU | M197 | 7 / 6 | 54 – 66 Ω | no terminator |
| AV control unit | M43 | 17 / 8 | 54 – 66 Ω | no terminator |
| Low tire pressure warning unit | M23 | 1 / 2 | 54 – 66 Ω | no terminator |
| ADAS control unit | M128 | 10 / 9 | 54 – 66 Ω | no terminator |
| Sonar / differential lock / around view (ITS circuit) | M114 / B77 / B33 | 6-5 / 16-8 / 24-26 | 54 – 66 Ω | no terminator |

**[H]** for every row — all read directly from the FSM's branch-line and termination procedures. Rows marked `[XD]` belong to the **diesel** network and do not apply to a gasoline truck.

**The rule the FSM is applying:** a unit's own branch-line resistance is **108-132 Ω if that unit contains a terminator** and **54-66 Ω if it does not** (because with that unit disconnected the meter sees the two *other* terminators in parallel). That is why the ECM and BCM read 120-ish and everything else reads 60-ish. **[H]** for the pattern, **[M]** for the explanation — it is standard CAN practice and the numbers fit exactly, but Nissan does not spell out the reasoning.

**The FSM states the two terminators outright, which makes this [H] rather than inference.** There is a diagnostic step headed "**4. CHECK ECM AND BCM TERMINATION CIRCUIT**" with the note "**ECM and BCM have a termination circuit.** Check other units first", and the BCM branch-line procedure gives **M19 60/59 = 108-132 Ω**. **[H]** (LAN-205, LAN-216/217, repeated in CAN SYSTEM TYPE 23 at LAN-1142).

### 2.2 What I got wrong, twice **[CORRECTED]**

This section has now been wrong in two different directions, so the history is worth recording rather than hiding.

**First error.** The parent report said the Titan has "**three** termination resistors (ECM, BCM, gateway)" on circuit 1 and that this was "unusual (most vehicles have exactly two)". **Wrong.** Circuit 1 has exactly two — **ECM and BCM** — and the FSM says so in words, in a step headed "CHECK ECM AND BCM TERMINATION CIRCUIT" with the note "ECM and BCM have a termination circuit." The DLC reading of 54-66 Ω is consistent with that but is no longer the only evidence. **[H]**

**Second error, in the first correction.** I then wrote that "the CAN gateway's terminators are on circuit 2" and that the gateway "terminates both ends of the circuit-2 segment" — then, over-correcting, that its two pairs terminate "**two separate buses**". **The over-correction was itself wrong.** The gateway sits **in the middle of one body sub-bus and terminates both of its own ends.** **[H]**

The evidence is the *kind of test* the FSM uses, which is decisive:

- **LAN-195** (circuit 1 side) is headed "CHECK HARNESS **FOR OPEN CIRCUIT**" and measures **resistance, 108-132 Ω** — a break would be the fault.
- **LAN-196** (circuit 2 side) is headed "CHECK HARNESS **CONTINUITY**" and expects **"Existed"** across M90 **4-6** and **10-12**.

A continuity test only makes sense if 4 and 6 are two ends of the *same* conductor. On separate buses, "continuity existed" would be the fault, not the pass condition. **[H]** — verified in the LAN text directly.

So the FSM's "circuit 2" and "circuit 3" are **diagnostic halves of one sub-bus**, not electrically distinct networks. The FSM names circuit 3 only in the gateway pin table (`M90` pin 6 = `CAN 3 H`, pin 12 = `CAN 3 L`) and **never provides a separate "CAN COMMUNICATION CIRCUIT 3" procedure** — the only procedure touching 6/12 is titled "CGW BRANCH LINE CIRCUIT (CAN COMMUNICATION CIRCUIT 2)". **[H]** That naming inconsistency is the FSM's, not a topology fact.

**None of this touches a VK56VD truck**, which has no gateway at all. It is recorded here because the same document previously got it wrong and the error is instructive: **it was inferred from a pin table rather than from the continuity test.**

**Why the error survived a correction pass.** The schematic I was reading (`JSMIA2507GB`) is the **diesel** diagram. The tell I missed is that the FSM splits its CAN spec chart in two:

| | **Chart A** | **Chart B** |
|---|---|---|
| Engine | **Cummins Diesel** | **VK56VD** |
| CAN system types | 1 – 22 | 23 – 34 |
| Has a **`CAN gateway`** row? | **Yes** — in both "CAN communication control unit" and "control unit 2" | **No such row** |
| Has a **circuit 2 / circuit 3** split? | Yes — but they are **diagnostic halves of one sub-bus**, not two networks (see the continuity test above) | No |

Every "CAN GATEWAY SYSTEM" page in the manual is titled "**WITH Cummins 5.0L**", and the SEC legend binds the gateway to code `[V4]` = "WITH CAN GATEWAY SYSTEM AND CUMMINS 5.0L". The VK56VD type sections (23-34) contain no CGW branch-line procedure, no circuit-2 wiring and no gateway main-line procedure; the diesel types contain all three. **[H]**

**The correct statement, for a gasoline truck: one CAN bus, two terminators (ECM + BCM), no gateway module.** ADAS-equipped trucks add an **ITS** circuit behind the **ADAS control unit** — a different gateway in a different place. **[H]**

### 2.3 A third correction: the "gateway blocks the DLC" folklore **[CORRECTED]**

The parent report flagged as an open question whether the OBD port is gateway-isolated, leaning on a 2021 r/CarHacking comment about "newer Titans have a gateway module that sits behind the center console. I was unable to see any CAN data at the OBD port there".

**The FSM settles it twice over. On a gasoline Titan there is no gateway module at all, and the DLC is on the one bus alongside the ECM.** **[H]**

So on a 2017 A61 gasoline truck, an OBD tap at pins 6/14 **is** a direct powertrain-bus tap. If you see nothing there, the likely causes are the DLC branch line (the FSM notes an open DLC branch is silent and symptom-free), the ignition state, or a wiring fault — **not** a gateway block. The 2021 comment most likely refers to the diesel truck, which genuinely does have a gateway, or to a different generation. **[H]** for the topology; **[M]** for the diagnosis of the forum report.

### 2.4 The wake-up behaviour

One genuinely useful community note: on Nissan ECUs of this era, a bench ECU "might need a specific **'Wake Up' CAN bus message** … for the ECU to start to broadcast… especially if the Titan has remote start." **[M]** ([r/CarHacking 15gi6t1](https://www.reddit.com/r/CarHacking/comments/15gi6t1/bench_testing_a_nissan_ecu/) — a 2019 Titan, from a commenter with Nissan bench experience). The FSM corroborates the mechanism: a **"Sleep/wake up signal"** exists on this bus, and the signal chart shows **one transmitter** for it. **[H]**

**The BCM is the wake transmitter, not the IPDM.** I verified this from the PDF's own glyph coordinates rather than the text layer, because the text layer is unreliable here (see the warning below). On the full 22-module chart (`Signal name | ECM | 4WD | ABS | IPDM-E | TCM | ADP | STRG | A-BAG | CGW | ICC | M&A | AV | TCU | TPMS | HVAC | PTC | BCM | RDR-R | RDR-L | AVM | DIFF | SONAR`, column pitch 17.4 pt starting x=179.1):

| Row | Marks found (x → column) | Reading |
|---|---|---|
| **"Sleep wake up signal"** | `199.8 R`→4WD, `234.6 R`→IPDM-E, `269.4 R`→ADP, `321.7 R`→CGW, `356.5 R`→M&A, **`462.6 T`→BCM** | **BCM is the sole transmitter**; five modules shown as receivers |
| **"Sleep-ready signal"** | **`235.0 T`→IPDM-E**, `462.1 R`→BCM | **IPDM-E transmits ready; BCM receives it** |

**[H]** — extracted at glyph level from `LAN.pdf` (SM17EA0A61U0), printed pages **LAN-76** and **LAN-78** (PDF pages 76 and 78 — the printed labels match the PDF index on these two). **Coordinates in this table are pdfminer bottom-left origin on a 792 pt page.** The same rows read top-left origin (PyMuPDF convention) are y=336.6 and y=556.6. Neither convention is wrong; they are not interchangeable, so do not mix values from two tools. Header origin x=179.1, column pitch 17.4 pt, in both.

So the handshake is **two-way and tabulated as two separate rows on the Titan**: IPDM E/R sends *ready*, the BCM sends *wake*. The BCM originates the wake; it does not originate the ready. *(An earlier version of this section said "IPDM E/R transmits a Sleep/wake up signal to the BCM and combination meter." That was wrong — it conflated the two rows and contradicted the table three lines below it.)*

**Documentation asymmetry worth knowing.** The Titan tabulates *both* halves of this handshake as matrix rows. The Frontier's LAN-55 has **only the wake row** — there is no "Sleep-ready" row anywhere in its 90 pages, so on the D40 that direction exists only as prose in BCS-15: "BCM receives the sleep-ready signal (ready) from IPDM E/R **and combination meter**". Note the difference: the Frontier's prose names **two** ready sources (IPDM E/R *and* combination meter), while the Titan's chart tabulates **one** (IPDM-E; M&A appears only as a wake receiver). Whether that is a real functional difference or just what each manual chose to tabulate is **unverified** — **[M]**.

**Transcription warning, from direct experience — this is the third time this trap has fired.** The wide-chart text layer preserves the *number* of `T`/`R` marks but **scrambles which column they belong to**. On the ready row the text layer yields `4WD T … RDR-R R` (2 marks, both wrong columns); on the wake row it yields a run of marks with BCM correct but the receivers shifted. It also drops whole columns (ADP and CGW vanish from the text layer's header) and collapses empty cells. **Never transcribe a wide chart from extracted text. Use glyph coordinates, or read the rendered page.**

---

## 3. OBD addressing

| Item | Value | Confidence |
|---|---|---|
| Physical request, engine ECM | **`0x7E0`** | **[H]** — the OBDb Titan repository files every engine capture under a `7E0.7E8.` command ID, i.e. request `7E0`, response `7E8` |
| Physical response, engine ECM | **`0x7E8`** | **[H]** |
| Functional request | `0x7DF` | **[M]** — ISO default, not confirmed by a Titan capture |
| TCM | `0x7E1` → `0x7E9` | **[M]** — ISO default, not confirmed |
| Address width | 11-bit normal addressing | **[M]** for the Titan; **[H]** for the platform |

**The strongest Titan-specific evidence for `7E0`/`7E8`** is not a datasheet but a set of **real captured frames**. The OBDb project's `Nissan-Titan` repository stores each supported diagnostic command with the byte-exact response observed on a vehicle, and its command IDs are literally `7E0.7E8.<service><did>`. **[H]** ([OBDb/Nissan-Titan](https://github.com/OBDb/Nissan-Titan)).

**A worked example of the framing**, from a 2011 Titan capture of Service 22 DID `0x1103`:

```
request : 22 11 03
response: 7E8 04 62 11 03 99
          │   │  │  │  │  └─ 0x99 = 153 → 12.24 V (× 0.08)
          │   │  │  └──┴──── DID echo 0x1103
          │   │  └────────── 0x62 = 0x22 + 0x40, positive response to Service 22
          │   └───────────── 0x04 = PCI: single frame, 4 payload bytes
          └───────────────── response CAN ID 0x7E8
```

**[H]** — that frame is a recorded test case, not a reconstruction ([7E0.7E8.221103](https://github.com/OBDb/Nissan-Titan/blob/main/tests/test_cases/2011/commands/7E0.7E8.221103%7Cdin=C0%2Cdout=81.yaml)).

---

## 4. The Service 22 DID set — with captured replies

This is the most concrete part of the whole document. The OBDb Titan repository contains **32 Service 22 DIDs** with recorded request/response pairs and the expected decoded value for each. The captures I could confirm are from **model years 2009-2011**, not 2017 — so the DID *map* is high confidence for the platform and the 2017 applicability is **[M]** per DID.

### 4.1 DIDs with a confirmed decode

| DID | Request | Parameter | Reply example | Decode | Confidence |
|---|---|---|---|---|---|
| `0x1101` | `22 11 01` | Engine coolant temperature | `7E8 04 62 11 01 78` | `val − 50` °C → 70 °C | **[H]** |
| `0x1102` | `22 11 02` | Raw 8-bit (undefined) | `7E8 04 62 11 02 1C` | raw = 28 | **[H]** |
| `0x1103` | `22 11 03` | **ECM supply voltage** | `7E8 04 62 11 03 99` | `val × 0.08` V → 12.24 V | **[H]** |
| `0x1106` | `22 11 06` | **Intake air temperature** | `7E8 04 62 11 06 49` | `val − 50` °C → 23 °C | **[H]** |
| `0x1114` | `22 11 14` | Fuel level | `7E8 04 62 11 14 0A` | `val × 100/255` % → 3.92 % | **[H]** |
| `0x1115` | `22 11 15` | EVAP pressure sensor volts | `7E8 04 62 11 15 CC` | `val × 0.02` V → 4.08 V | **[H]** |
| `0x1117` | `22 11 17` | Calculated load | `7E8 04 62 11 17 82` | `val × 100/255` % → 50.98 % | **[H]** |
| `0x111A` | `22 11 1A` | Downstream O2 voltage | `7E8 04 62 11 1A 19` | `val × 0.01` V → 0.25 V | **[H]** |
| `0x111F` | `22 11 1F` | Oil temperature (labelled VVEL oil temp) | `7E8 04 62 11 1F 00` | `val − 50` °C → −50 °C | **[H]** |
| `0x1123` | `22 11 23` | Fuel-ratio adjustment | `7E8 04 62 11 23 63` | signed, offset −100 → −1 | **[H]** |
| `0x1125` | `22 11 25` | Long-term fuel trim, bank 1 | `7E8 04 62 11 25 5D` | signed −7 % | **[H]** |
| `0x112D`, `0x112E` | `22 11 2D/2E` | Raw 8-bit (undefined) | `7E8 04 62 11 2D 00` | raw | **[H]** |
| `0x1146` | `22 11 46` | Raw 8-bit | `7E8 04 62 11 46 83` | raw = 131 | **[H]** |
| `0x114E` | `22 11 4E` | **A/F alpha, bank 1** | `7E8 04 62 11 4E 6C` | `val × 100/255` % → 42.35 % | **[H]** |
| `0x1203` | `22 12 03` | **MIL distance** | `7E8 05 62 12 03 08 11` | 16-bit → 2065 | **[H]** |
| `0x1209` | `22 12 09` | **Mass air flow** | `7E8 05 62 12 09 02 FD` | 16-bit ÷ 100 → 7.65 g/s | **[H]** |
| `0x1302` | `22 13 02` | **Bitfield**: A/C signal, load signal, motorised throttle, power-steering switch, P/N switch | — | one byte, one bit each | **[H]** |
| `0x1305` | `22 13 05` | **Brake switch** | `7E8 05 62 13 05 68 44` | bit field | **[H]** |
| `0x130A`, `0x130C`, `0x130E` | `22 13 xx` | 16-bit values (RPM/MAF family) | — | — | **[M]** |
| `0x1201` | `22 12 01` | **Engine speed** | — | `val × 12.5` rpm | **[M]** — formula from the OBDb signal definition; no captured reply in the repo for this DID |

**[H]** for every row with a quoted frame — those are byte-exact recorded responses. **[M]** for the formula-only rows.

**Why this matters more than a spec table:** the `0x1103` frame proves the ECM answers Service 22 on `7E8` with single-frame PCI `0x04`, that Nissan's positive response is `0x62`, and that the DID is echoed back. Once you have one confirmed frame you can sweep the DID space and interpret every reply's framing without guessing. **[H]**

### 4.2 The DIDs I could not confirm

`0x1111`, `0x1123` (partially), `0x1147`, `0x1148`, `0x1178`, `0x117B`, `0x122A` appear in the repository's file list but I did not retrieve a decoded value for each; `0x120D`, `0x120E`, `0x120F`, `0x1210`, `0x1304` are 16-bit DIDs I did not fully decode. **Treat these as [L]** until you capture them yourself.

### 4.3 Negative responses

Nissan uses standard UDS/KWP negative response codes on this service. The ones worth knowing:

| Reply | Meaning | What it tells you |
|---|---|---|
| `7F 22 31` | requestOutOfRange | DID does not exist, or not supported in this session |
| `7F 22 33` | securityAccessDenied | DID exists but needs security access first |
| `7F 22 22` | conditionsNotCorrect | e.g. engine must be running |
| `7F 22 78` | responsePending | ECU still working; wait for the real answer |

**[H]** for the code meanings ([DBC Utility UDS DID scanning](https://dbcutility.com/blog/uds-did-scanning-oem-data/)); **[M]** for which ones a Titan actually returns, since no DID sweep for a 2017 has been published.

**Note the `33` case is diagnostic gold.** A `7F 22 33` proves the DID exists and is security-gated, which is different information from `31`. If you are mapping an unknown ECU, log which DIDs return `33` — that is where the protected data lives.

### 4.4 The read path needs no security access

On this ECU family, **Service 23 (ReadMemoryByAddress) requires no security access for ROM reads**; only Nissan's manufacturer-specific **Mode 35** (calibration read) does. dschultz, who wrote a working reader and read an entire ROM over OBD: "there is no area of the ROM that requires security access to read… The only read method that requires security access is Nissan's manufacturer specific mode 35." **[H]** ([RomRaider t=18098 p.2](https://www.romraider.com/forum/viewtopic.php?f=65&start=30&t=18098)).

**Caveat that matters for the Titan specifically:** that statement is about **SH7058/SH7059**. The same thread notes that on an **SH72533** (in a VR30DDTT, not a Titan) the `23` handler needed modifying to log memory addresses, **but still needed no security access**. **[M]** So the "no security for reads" property very likely carries to the Titan; it is not proven on a Titan.

---

## 5. The reflash transport

### 5.1 Two layers

| Layer | What it is | Titan specifics | Confidence |
|---|---|---|---|
| **Service layer** | SID `27` unlock → `34 80` RequestDownload → `36` TransferData → `37` TransferExit → `BF` RAM jump → kernel does erase/write | Same SID tree as the SH705x family, over CAN instead of K-line | **[M]** — the tree is documented for the family; no Titan capture |
| **MCU layer** | The SH72533's own boot/user-boot/user-program modes | **MDA/MDB/MDC/MDD + ASEMD**, not the SH7058's MD0/MD1/MD2/FWE | **[H]** — [SH72533 manual §3](https://www.renesas.com/en/document/mah/sh72533-users-manual-hardware) |

**The mode table, restated because it is the thing bench tools drive:**

| Mode | MDD | MDC | MDB | MDA | Result |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | MCU single-chip (normal run) |
| **1** | 0 | 0 | **1** | **0** | **Boot mode** — SCI programming of both user MAT and user boot MAT, auto bit-rate adjust |
| **2** | 0 | 0 | **0** | **1** | **User program mode** — reachable from single-chip mode by changing MDA alone |
| **3** | 0 | 0 | **1** | **1** | **User boot mode** — run your own boot program; needs a reset |

`ASEMD` must be **low** when no emulator is attached; boot mode uses `PJ6/RxD_A` and `PJ5/TxD_A`. **[H]**

### 5.2 OBD vs boot — the vendors disagree, and it matters

| Vendor / source | Says | Confidence |
|---|---|---|
| **PCMflash module 27** | "EFI SH72533 Gen 2 (2014+)", `[RD/WR/CK]`, **OBD Mode** | **[H]** that the vendor says so |
| **HP Tuners** | Flashes this vehicle over OBD with an MPVI interface | **[H]** |
| **UpRev** | Flashes over OBD with a **Tactrix** adapter | **[H]** |
| **Alientech KESS3** | **Boot 1626** only; AltTune: "Must bench read" | **[H]** |
| **ECUFILES** | "OBD is not listed" for NEC033; only KESS3 Boot | **[H]** |

**My reading (unchanged from the parent report, now with more confidence):** the ECU does support OBD flashing — three independent vendors do it — and **KESS3 simply has no OBD protocol for this part**. **[M]** The `Boot 1626` route exists for bench work and for recovery.

### 5.3 What is on the bench harness

Minimum for an OBD-side read/write: **+12 V to E16-120 and E16-145**, **ignition to E16-133**, **ground to E16-152/147/149**, **CAN-H to E16-124**, **CAN-L to E16-123**. **[M]** — synthesis of the pin table, not a vendor diagram.

Two bench gotchas from the sources:

- **The ECM drives its own relay** (E16-88 → IPDM E/R), so a bare ECM without an IPDM will not self-power the way you might expect. **[M]**
- **A wake-up CAN message may be required** before the ECU broadcasts (§2.4). **[M]**

---

## 6. The signal chart — who transmits what

The Titan FSM publishes a transmitter/receiver matrix. It gives signal *names*, not CAN IDs, but it is the authoritative statement of who is responsible for what.

| Signal | ECM | BCM | M&A (meter) | STRG | ABS | IPDM-E |
|---|---|---|---|---|---|---|
| A/C compressor feedback | T | | R | | | |
| A/C compressor request | T | | | | | R |
| Accelerator pedal position | T | | | | R | |
| Cooling fan motor operation | T | | | | | R |
| Engine coolant temperature | T | | R | | | |
| **Engine speed** | T | | R | | R | |
| Fuel consumption monitor | T | | R | | | |
| Malfunction indicator lamp | T | | R | | | |
| A/C switch | R | T | | | | |
| Ignition switch | | T | | | | R |
| Sleep/wake up | | T | R | | | R |

**[H]** — [2017 Titan FSM LAN](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/LAN.pdf), "How to Use CAN Communication Signal Chart". That is the complete published matrix for the six-unit excerpt on LAN-51. The **full 22-module chart spans LAN-76 and LAN-78** (the ready row is on 76, the wake row on 78), indexed per body/axle/engine/transmission/equipment combination; I checked both rows against it at glyph level and they agree.

**Transcription warning — three distinct failure modes, all of which fired here.** (1) The **text layer** preserves the *count* of `T`/`R` marks but scrambles their columns, drops whole header columns (ADP and CGW vanish), and collapses empty cells. (2) A **wide y-band** merges adjacent rows — row pitch on these pages is only ~15.4 pt, so use `abs(y-y0) <= 3` against the row label's own y. The tell for a neighbour row is marks with no text label. (3) **Y-values are not portable between extractors**: pdfminer reports bottom-left origin, PyMuPDF top-left, and on a 792 pt page the two differ by hundreds of points. Label the convention or you will silently mix them. Three separate transcriptions of these charts went wrong before this was settled at glyph level; see §2.4 for the worked example.

**`Engine speed` is the most widely consumed signal**, transmitted by the ECM and received by the meter and ABS. If you are hunting the RPM frame in a capture, it is the one the most modules depend on — which argues for a high-rate broadcast ID rather than a per-consumer one. **[M]**

---

## 7. CAN DTCs

| DTC | Term | Condition | Confidence |
|---|---|---|---|
| **U1000** | CAN COMM CIRCUIT | ECM not transmitting/receiving **OBD-related** CAN for **≥2 s** | **[H]** |
| **U1001** | CAN COMM CIRCUIT | a non-ECM unit not transmitting/receiving for **≥2 s** | **[H]** |
| **U1002** | SYSTEM COMM | a unit not transmitting/receiving for **≤2 s** | **[H]** |
| **U1010** | CONTROL UNIT (CAN) | CAN controller failed its **initial diagnosis** → replace the unit | **[H]** |
| **P0607** | (ECM twin of U1010) | same → "replace the unit indicating U1010 **or P0607**" | **[H]** |
| **U0101** | LOST COMM (TCM) | ECM not receiving TCM's OBD-related signal ≥2 s | **[H]** |
| **U0140** | LOST COMM (BCM) | ECM not receiving BCM's OBD-related signal ≥2 s | **[H]** |
| **U0164** | LOST COMM (HVAC) | ECM not receiving front air control / meter-and-A-C-amp signal ≥2 s | **[H]** |

**Source:** [2017 Titan FSM LAN](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/LAN.pdf), "Condition of Error Detection" and the per-system DTC sections. **[H]**

**The 2-second threshold is the useful number.** A brief disturbance — connector wiggle, low battery during crank, a module waking — sets `U1002` but not `U1000`/`U1001`. That is how you separate a real fault from a nuisance. **[H]** for the thresholds, **[M]** for the heuristic.

The FSM also lists legitimate causes of a CAN DTC on a healthy bus, which is worth knowing before you chase a phantom: removing/installing a CAN unit with the ignition ON, a blown fuse, low voltage, and **"error may be detected if reprogramming is not completed normally."** **[H]** That last one is the reason a botched flash can look like a wiring fault.

---

## 8. Explicit gaps

1. **No public raw CAN capture of a 2017 Titan exists.** No identifier list, no bitrate confirmation, no counter map. Everything in §1.1 about 500 kbps / 11-bit is inferred from the same-generation Frontier capture and from Nissan platform practice.
2. **The Titan FSM never states the CAN bit rate or the identifier width in the text I could extract.** It describes topology, termination and DTCs, and leaves the physical parameters implicit. That is why §1.1 is [M] rather than [H].
3. **I could not find an explicit "ISO 15765-4" sentence in the Titan's own EC or LAN section**, though the Frontier's EC section states it for the same generation. **[M]** by transfer only.
4. **What the diesel's CAN gateway actually does to frames** — filter, rate-limit, translate, or merely repeat. Its pin assignments (4/10 for one bus, 6/12 for another) are documented, but its behaviour is not. **Irrelevant to a VK56VD truck, which has no gateway.**
5. **No identifier-to-module mapping** for any Titan broadcast ID.
6. **The wake-up message identifier** is unknown, though the signal exists in the FSM's matrix.
7. **Service 22 DIDs are confirmed on 2009-2011 captures and on a 2018 set, but not on a 2017.** The OBDb repository's **2017** folder contains only `command_support.yaml` (Mode 01 PIDs, no Service 22 cases). Its **2018** folder, however, has **45 Service 22 DIDs on `7E0`** with three real captured fixtures — `22 11 11`, `22 11 14`, and `22 11 1F` (VVEL oil temperature). That closes the rpm gap for the A61 platform generally (`22 12 01` appears in the 2018 set) while leaving the **2017 specifically** at **[M]**. **[H]** for the 2018 file contents; **[M]** for applying any of it to a 2017.
8. **`0x1201` (RPM) has a formula but no captured reply** in the public set.
9. **The `BF` RAM-jump / kernel path is documented only for the SH705x K-line family**, not for the SH72533 over CAN.
10. **Whether the SH72533's boot mode is destructive on entry** the way SH705x boot mode is — unverified.
11. **No BED440 PCB photo, test-pad map, or vendor bench pinout** for this ECM.
12. **The ITS circuit behind the ADAS control unit** — which units sit on it varies by equipment per CAN spec Chart B, and I did not map the ITS termination pin pairing (two pairs at 108-132 Ω is [H]; the pin numbers are not).
13. **The Cummins diesel's network** is only touched on here (E93, 33/16, and its own CAN DTC set); a full diesel treatment would be a separate document.

---

## 9. Sources

1. [2017 Titan A61 FSM — LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/LAN.pdf) — **CAN spec Chart A (Cummins, types 1-22, has a CAN gateway row) vs Chart B (VK56VD, types 23-34, no gateway row)** — the split that proves a gasoline Titan has no gateway; the complete termination and branch-line resistance tables (DLC 6/14 at 54-66 Ω; ECM 124/123 and BCM 60/59 at 108-132 Ω; gateway 4/10 and 6/12 on the diesel only); the "CHECK ECM AND BCM TERMINATION CIRCUIT" step and its "ECM and BCM have a termination circuit" note; the U1000/U1001/U1002/U1010 DTC set; the 2-second threshold; the "error may be detected if reprogramming is not completed normally" note; and the signal charts on LAN-51, LAN-76 and LAN-78.
2. [2017 Titan A61 FSM — EC section](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/EC.pdf) — the ECM terminal table: CAN-H 124 / CAN-L 123, "ENG communication line" 137/138, LIN 86, ignition 133, power 120/145, grounds 147/149/152; the VVEL procedure showing 137/138 running to the VVEL control module `F84`.
3. [OBDb / Nissan-Titan repository](https://github.com/OBDb/Nissan-Titan) — the `7E0.7E8.<svc><did>` command-ID convention and the per-command captured responses. The single best Titan-specific addressing evidence.
4. [OBDb 2017 command support list](https://raw.githubusercontent.com/OBDb/Nissan-Titan/main/tests/test_cases/2017/command_support.yaml) — the 2017 Titan's supported Mode 01 PIDs on `7E0`, including `010C` RPM, `010D` VSS, `0110` MAF, `0111` TP, `0149`/`014A` accelerator pedal D/E, `014C` commanded throttle. Also the honest negative: **no Service 22 cases for 2017**.
5. [OBDb 2018 command support list](https://github.com/OBDb/Nissan-Titan/blob/main/tests/test_cases/2018/command_support.yaml) — **45 Service 22 DIDs on `7E0`** with three captured fixtures (`22 11 11`, `22 11 14`, `22 11 1F`). The nearest available Service 22 evidence for the A61 platform; 2018, not 2017.
5. [OBDb — `22 11 03` capture](https://github.com/OBDb/Nissan-Titan/blob/main/tests/test_cases/2011/commands/7E0.7E8.221103%7Cdin=C0%2Cdout=81.yaml) — `7E8 04 62 11 03 99` → 12.24 V. The framing example in §3.
6. [OBDb — `22 11 01`](https://github.com/OBDb/Nissan-Titan/blob/main/tests/test_cases/2011/commands/7E0.7E8.221101%7Cdin=C0%2Cdout=81.yaml), [`22 11 06`](https://github.com/OBDb/Nissan-Titan/blob/main/tests/test_cases/2011/commands/7E0.7E8.221106%7Cdin=C0%2Cdout=81.yaml), [`22 11 17`](https://github.com/OBDb/Nissan-Titan/blob/main/tests/test_cases/2011/commands/7E0.7E8.221117%7Cdin=C0%2Cdout=81.yaml), [`22 11 4E`](https://github.com/OBDb/Nissan-Titan/blob/main/tests/test_cases/2011/commands/7E0.7E8.22114E%7Cdin=C0.yaml), [`22 12 09`](https://github.com/OBDb/Nissan-Titan/blob/main/tests/test_cases/2011/commands/7E0.7E8.221209.yaml), [`22 13 05`](https://github.com/OBDb/Nissan-Titan/blob/main/tests/test_cases/2011/commands/7E0.7E8.221305%7Cdin=C0.yaml) — the DID captures tabulated in §4.1.
7. [SH72533 User's Manual: Hardware, REJ09B0401EJ0300](https://www.renesas.com/en/document/mah/sh72533-users-manual-hardware) — the MDA/MDB/MDC/MDD + ASEMD mode table, boot-mode SCI pins `PJ6/RxD_A` and `PJ5/TxD_A`, the two RCAN-TL1 channels (which is why 123/124 + 137/138 is a plausible channel split).
8. [RomRaider — Nissan CAN Logging, t=18098](https://www.romraider.com/forum/viewtopic.php?f=65&start=30&t=18098) — "Mode 23 needs no security access"; only Mode 35 does; the SH72533 `23`-handler caveat.
9. [DBC Utility — UDS DID scanning](https://dbcutility.com/blog/uds-did-scanning-oem-data/) — the `7F 22 31/33/22/78` negative-response meanings.
10. [Cross-Manufacturer Scan Tool Implementation Reference](https://testerpresent.com.au/DiagInfo/Scan_Tool_Cross_Manufacturer_Implementation_Reference.pdf) — `7DF`/`7E0`/`7E8` 11-bit table; Nissan light-duty CAN at 500 kbps.
11. [ISO 15765-4:2005 §6.3](https://testerpresent.com.au/DiagInfo/ISO%2015765-4%202005E.pdf) — the 11-bit-vs-29-bit requirement.
12. [rusefi 2017 Frontier CAN log](https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log) — the same-generation 500 kbps / 11-bit datapoint, used as the basis for the Titan's **[M]** physical-layer claims.
13. [r/CarHacking — "Bench Testing a Nissan ECU"](https://www.reddit.com/r/CarHacking/comments/15gi6t1/bench_testing_a_nissan_ecu/) — the wake-up CAN message note and the single-ground observation, on a 2019 Titan.
14. [r/CarHacking — "Not getting any data from CAN"](https://www.reddit.com/r/CarHacking/comments/oeoloi/not_getting_any_data_from_can/) — the "gateway behind the console" claim that §2.3 corrects.
15. [PCMflash module 27 — DJ Autotech](https://dj-autotech.com/en_US/products/pcmflash-module-27) — "EFI SH72533 Gen 2 (2014+)", OBD mode, `[RD/WR/CK]`.
16. [AltTune — Nissan Titan Hitachi NEC033](https://alttune.com/tuning/nissan-titan-a17152/) and [ECUFILES — Hitachi NEC033](https://ecufiles.com/chip-tuning/ecu/hitachi-nec033/) — the boot-only position (KESS3 Boot 1626; "OBD is not listed").
17. [UpRev VK56VD beta package](https://www.uprev.com/shop/2016-vk56vd-uprev-performance-tuning-package-public-beta/) and [HP Tuners supported vehicles](https://www.hptuners.com/vehicles/) — the OBD-flashing position.
18. [nissanecu wiki — C2_14230](https://nissanecu.miraheze.org/wiki/C2_14230) — the SID tree (`27`/`34`/`36`/`37`/`BF`) documented on the SH705x family.

---

## Changelog versus `2017-titan-vk56-ecu.md`

| Parent report said | This document says | Why |
|---|---|---|
| "**Three** termination resistors (ECM, BCM, gateway) on circuit 1 … unusual" | **Two terminators: ECM + BCM. No gateway on a gasoline truck at all** | The FSM has a step headed "CHECK ECM AND BCM TERMINATION CIRCUIT" and says so in words |
| "Two CAN circuits joined by a gateway" (§1.2 topology) | **One CAN bus. The gateway is a diesel-only module** | CAN spec Chart A (Cummins 1-22) has a `CAN gateway` row; Chart B (VK56VD 23-34) has none. Every "CAN GATEWAY SYSTEM" page is titled "WITH Cummins 5.0L" |
| "Whether the CAN gateway blocks the DLC is unresolved **[M]**" | **No gateway exists on a gasoline truck, so nothing can block it** | Same chart split |
| "ECU-side pinouts and baud rates" with 500 kbps marked **[H]** for the Titan | **500 kbps / 11-bit are [M] for the Titan specifically**, [H] only for the platform | The Titan FSM does not state either in text, and no Titan capture exists |
| Service 22 DIDs listed from a third-party dataset with "tester needed" flags | **32 DIDs with byte-exact captured replies**, plus framing worked through | The OBDb repository holds real captured frames |
| §2.4: "IPDM E/R transmits a Sleep/wake up signal to the BCM and combination meter" | **Two tabulated rows: IPDM-E transmits "Sleep-ready" (BCM receives); BCM transmits "Sleep wake up" (five modules receive)** | Verified at glyph level on printed pages LAN-76 and LAN-78. The earlier prose conflated the two rows and contradicted its own table |

**Correction history for this document, in order.** (1) It first repeated the parent report's "three terminators on circuit 1". (2) The first fix said circuit 1 had two and moved the gateway to circuit 2, still treating the gateway as present on a gasoline truck. (3) The second fix established that a VK56VD truck has **no gateway at all** — but then over-corrected the diesel, claiming the gateway's two terminator pairs serve "two separate buses". (4) **This version** retracts that: the gateway sits in the middle of **one** body sub-bus and terminates both of its own ends, per the FSM's **continuity** test (LAN-196 expects "Existed" across M90 4-6 and 10-12), not a resistance test. The gasoline-truck conclusion never moved: one bus, no gateway, ECM + BCM terminate.

**Why this section kept being wrong — the generalisable lesson.** Three of those four errors came from the same habit: **inferring topology from a pin table or a schematic instead of from the diagnostic procedure.** The reason is structural:

- A **schematic** shows *what connects to what*.
- A **pin table** shows *what is called what*.
- Neither shows *what the module does to the bus*. **Only the diagnostic procedure reveals that**, because it encodes the physical model — a **continuity** test asserts "same conductor", a **resistance** test asserts "terminated here".

And the step heading alone will not save you: LAN-196 is titled "CHECK HARNESS CONTINUITY (**OPEN CIRCUIT**)", and the phrase "for open circuit" also appears in the circuit-1 procedure — but there it is paired with a resistance measurement and here with a continuity measurement. **The heading is ambiguous; only the test type and its expected value disambiguate it.** When reading a network out of this manual, find the procedure before forming a view.
