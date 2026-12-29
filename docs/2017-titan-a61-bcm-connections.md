---
cursor:
  subagentId: "bc-65ca39d1-390a-5ae3-9847-5a78c8f330f2"
---

# 2017 Nissan Titan A61 — BCM Connections Research

**Scope.** The Body Control Module as a *node*: connector identity and pin counts, the CAN terminals and whether it terminates the bus, every power feed and ground, the complete Intelligent Key / IVIS (NATS) attachment, the configuration that must be written after a swap, and the BCM-side DTC set. Gasoline VK56VD 5.6 L, US/Canada market. The Cummins 5.0 L diesel appears only where it changes a BCM answer, because its BCM is the *same part* but its surrounding network is not.

**Relationship to the sibling documents — read those, not this, for the rest.**

- `docs/2017-titan-vk56-ecu.md` — the ECM report. §3.7 there already covers the IVIS architecture (key → NATS antenna amp → BCM → ECM over CAN), the 4-key limit, the dongle unit's existence, the ECM re-communicating function, and the P1610/P1611/P1612/P1615 codes. **This document does not restate any of that**; it supplies the terminal-level wiring the ECM report deliberately left out, and corrects one thing the ECM report could not settle.
- `docs/2017-titan-vk56-can-protocols.md` — the CAN companion. It holds the per-unit termination resistance table, the DLC pinout, the Service 22 DID set, and the OBD addressing. **This document adds only the BCM's own branch-line number and what it proves**, plus one correction to that document's topology section (§2.3 below). Nothing about DIDs, bit rates or OBD framing is repeated here.

**How to read confidence.** **[H]** high — stated in an OEM document I read. **[M]** medium — inferred from consistent OEM material, or from a parts catalogue rather than a service manual. **[L]** low — pattern-matching. "Unverified" means I found no source and will not guess. Part numbers, fuse numbers and pin numbers are only stated where a source states them.

**Market tagging.** Every finding carries **[HT]** (half-ton A61), **[XD]** (A61 XD), or **[BOTH]**. Where a source does not say which truck, the tag drops to **[M]** and the claim says so.

**Ethics framing.** This is repair and reverse-engineering documentation. The immobilizer material below describes *what each wire is for and what each DTC means* — it is what Nissan publishes to its dealers for diagnosing a no-start. It is not a procedure for defeating a system or for taking a vehicle that is not yours. The legitimate path for any key, BCM or IVIS security operation is CONSULT at a dealer or a licensed locksmith tool; the J2534/TechInfo reflash subscription does **not** cover immobilizer functions (see the ECM report §2.3(d)).

**Revision note — two corrections, recorded rather than rewritten.** Rev 1 of this document claimed the diesel CAN gateway terminates "the far end of two separate buses (circuit 2 and circuit 3)." **That was wrong**, and §2.4.1 says why and what the right answer is: it is one body sub-bus that the gateway sits in the middle of, terminated at both of its own ends, which the FSM addresses as circuit 2 (pins 4/10) and circuit 3 (pins 6/12). The error was mine and it was the same species as the one this document was written to fix — inferring topology from a pin table instead of from a continuity test. It affects the **diesel only**; nothing in the VK56VD findings changes. Separately, the original "circuit 3" *label* was correct and is the FSM's own (LAN-227, LAN-229) — the mistake was what I concluded from it.

---

## 0. The headline finding, stated up front

**The 2017 Titan's CAN gateway is a Cummins-diesel part, not a Titan part.** The two-CAN-circuit-plus-gateway topology that the CAN companion document describes is the **Cummins XD** network. A **VK56VD truck — half-ton or XD — has a single CAN communication circuit, terminated at the ECM and the BCM, with no CAN gateway module at all.** On ADAS-equipped gasoline trucks a *second* bus exists, but it is the **ITS** circuit behind the ADAS control unit, not a body sub-bus behind a gateway.

This matters because the platform trap in the brief is real and it bit the earlier work: the network schematic the CAN companion cites (`JSMIA2507GB`) is the **diesel** diagram, and the FSM's own specification chart puts "CAN gateway" in the Cummins column and omits it entirely from the VK56VD column. §2.3 has the evidence chain.

**Second finding, and it is a happy one: the BCM itself is the same part on both trucks, diesel included.** One part number, `284B2-9FT0A`, covers 2016-2018 Titan XD (5.0 L diesel *and* 5.6 L gas) and 2017-2018 half-ton Titan (5.6 L gas). **[H]** ([Nissan parts 284B2-9FT0A](https://parts.nissanusa.com/parts/nissan-body-control-module-284b29ft0a), [Parts for Nissans fitment list](https://www.partsfornissans.com/oem-parts/nissan-body-control-module-284b29ft0a)). The truck-specific behaviour is carried in **configuration**, not in hardware — the BCM's own configuration list has an `ALT TYPE` item whose values are literally "GASOLINE: With VK56VD" and "DIESEL: With Cummins 5.0L" (§5.2). So almost everything at the BCM terminal level in this report is **[BOTH]**, and the HT/XD split lives in the network around it and in the configuration bytes.

---

## 1. BCM identity

### 1.1 Connectors, pin counts and housing colours

The Titan BCM is a **five-connector, 143-terminal** unit. Terminal numbering is **continuous across all five housings** — M18 carries 1-40, M19 carries 41-80, M20 carries 81-104, M80 carries 105-128, M81 carries 129-143. **[H]** for the counts and the ranges (BCS-60 and BCS-61 connector tables, BCS-38…BCS-51 physical-values table which runs to terminal 143).

| Connector | Cavities | Terminals | Housing colour | Connector type | Confidence |
|---|---|---|---|---|---|
| **M18** | 40 | 1-40 | GREEN | `TH40FG-NH` | **[H]** — BCS-60 |
| **M19** | 40 | 41-80 | BLACK | `TH40FB-NH` | **[H]** — BCS-60; LAN-126, LAN-205 |
| **M20** | 24 | 81-104 | GRAY | `TH24FGY-NH` | **[H]** — BCS-61 |
| **M80** | 24 | 105-128 | BLACK | `TH24FB-NH` | **[H]** — BCS-61 |
| **M81** | 15 | 129-143 | WHITE | `FEA05FW-FHA6-SA` | **[H]** — BCS-61 |
| **Total** | **143** | **1-143, continuous** | — | — | **[H]** |

**[BOTH]** — the BCS section is a single document that covers both trucks; it never branches the BCM connector tables by body style.

The PG section's harness-connector table corroborates every one of these independently, giving cavity counts and colours: "M18 G/40 : BCM", "M19 B/40 : BCM", "M20 GR/24 : BCM", "M80 B/24 : BCM", "M81 W/15 : BCM". **[H]** (PG-2x harness connector table).

**M81 is the odd one out and it is the one people mis-order.** It is a 15-way *high-power* housing (`FEA05…` series, not the `TH…` series used by the other four) and it carries the two ground terminals, all four battery feeds, and the door-lock actuator outputs. If you are buying a pigtail, M81 is not the same connector family as the rest. **[H]** for the type code; **[M]** for the "high-power" characterisation, which I read from the terminal assignments rather than from a connector datasheet.

**Not every cavity is populated.** M18 has no listed terminal at 5, 6, 7, 8, 9, 15, 16, 19, 22, 24, 28, 31, 33, 34, 37, 38 or 40; M19 has none at 43-47, 49-51, 53, 56-58, 63, 65, 73, 74, 80; M20 has none at 81, 83-85, 88-91, 95, 98-102, 104; M80 has none at 106, 109, 110, 112, 118, 120, 125. **[H]** for the absence from the tables; **[M]** for "unpopulated" — a terminal can be absent from the reference table and still exist as a bus-bar or a spare cavity.

### 1.2 Physical location

**Left-hand side of the dash, behind the instrument lower panel LH, above the driver's footwell.** The FSM gives it twice, in the same words:

> "A. LH side of dash (view from drivers footwell with steering column removed) — 1. BCM" — BCS-5 (drawing `AWMIA1841ZZ`)
> "NOTE: The BCM is located on the LH side of the instrument panel." — BCS-79

**[BOTH]**, **[H]**.

Removal (BCS-79): disconnect the battery, remove the instrument lower panel LH (IP-22), remove **two** screws, release the BCM, disconnect the harness connectors. **[H]**. The CAN gateway, where fitted, is elsewhere — "Behind cluster lid C" (LAN-223) — so the two modules are not neighbours and cannot be confused in situ. **[XD]**, **[H]**.

### 1.3 Part numbers

The FSM never prints a BCM part number; it tells you to read it: **CONSULT → BCM → ECU Identification → "The BCM part number is displayed."** **[H]** (BCS-19). That is the practical answer for identifying a module without opening anything.

The parts catalogues do give the number, and the supersession chain is clean:

| Part number | Application window | Notes | Confidence |
|---|---|---|---|
| **284B2-EZ60A** | 2016-2018, superseded | Original fitment; lookup code **284B1** | **[H]** ([NissanPartsDeal EZ60A](https://www.nissanpartsdeal.com/parts/nissan-controller-assy-bcm~284b2-ez60a.html)) |
| **284B2-9FT0A** | **to 11/2017** | Replaces EZ60A; "TITAN XD, TITAN. Body control. To 11/2017." | **[H]** ([Nissan parts 9FT0A](https://parts.nissanusa.com/parts/nissan-body-control-module-284b29ft0a)) |
| **284B2-9FT0B** | **from 11/2017 to 04/18** | "TITAN XD, TITAN. To 04/18. Body control. From 11/2017." | **[H]** ([Nissan parts 9FT0B](https://parts.nissanusa.com/parts/nissan-body-control-module-284b29ft0b)) |

**The fitment is explicitly both trucks, both engines.** The 9FT0A listing enumerates: "2018 Nissan TITAN … 5.6L V8 – Gas; 2018 Nissan TITAN XD … 5.0L V8 – Diesel, 5.6L V8 – Gas; 2017 Nissan TITAN … 5.6L V8 – Gas; 2017 Nissan TITAN XD … 5.0L V8 – Diesel, 5.6L V8 – Gas; 2016 Nissan TITAN XD … 5.0L V8 – Diesel, 5.6L V8 – Gas." **[H]** ([Parts for Nissans](https://www.partsfornissans.com/oem-parts/nissan-body-control-module-284b29ft0a)). Salvage listings agree from the other direction: a 2017 XD Cummins unit is tagged `284B29FT0A, 284B2EZ60A` and a 2017 half-ton unit is tagged `284B2 EZ60A`, both described as "Body Control Module … under LH dash". **[H]** ([Pete's Auto XD](https://petesauto.net/parts/NISSAN/TITAN_XD/250376/2017/CHASSIS_CONT_MOD/2760776), [Weber Brothers half-ton](https://www.weberbrothersauto.com/product/chassis-control-module-computer-not-engine-1000675782-sa418/)).

**Practical consequence, and it is the useful one:** because the hardware is common, a BCM pulled from a Cummins XD will physically and electrically work in a VK56VD half-ton — and will then behave wrongly until `ALT TYPE` is configured to GASOLINE. That is a real and easily-made mistake in the salvage market, and §5.3 says what it produces. **[M]** — this is my inference from the shared part number plus the existence of the `ALT TYPE` configuration item, not a documented failure mode.

**What the parts catalogues do not give:** the BCM's own case markings, its MCU, or any internal part number. No source I found photographs or opens a Titan BCM. **Unverified.**

---

## 2. CAN connections

### 2.1 The two terminals — the brief's hypothesis confirmed

**CAN-H is M19 pin 60, wire colour L (blue). CAN-L is M19 pin 59, wire colour P (pink).** **[H]**, confirmed four independent ways:

- The BCM physical-values table: "59 (P) Ground — CAN low — Input/Output"; "60 (L) Ground — CAN high — Input/Output" (BCS-41). **[H]**
- The BCM connector table: "59 | P | CAN-L", "60 | L | CAN-H" (BCS-60, drawing `AAMIA5061GB`). **[H]**
- The LAN connector table: "59 | P | CAN-L", "60 | L | CAN-H" (LAN-126, drawing `AAMIA4836GB`). **[H]**
- The LAN branch-line procedure, which measures between exactly those two: "BCM harness connector M19, terminal 60 … 59" (LAN-205). **[H]**

**[BOTH]** — the BCM connector tables do not branch by body style, and the branch-line procedure appears identically in every CAN system type's section.

**The brief's pin numbers are correct.** The only refinement worth stating: those are **circuit** terminal numbers, not physical cavity positions. The M19 housing is a 40-way whose cavity-to-terminal mapping is not printed as a clean table anywhere I could read — see §7.4.

### 2.2 The branch-line resistance spec — 108-132 Ω

**BCM own-branch reading: approx. 108-132 Ω, measured M19 terminal 60 to 59 with the BCM disconnected.** **[H]** — the LAN "BCM BRANCH LINE CIRCUIT" procedure (LAN-205), and it is repeated verbatim in the per-type sections (e.g. LAN-1141 for CAN SYSTEM TYPE 23, the base VK56VD configuration).

By the FSM's own convention — a unit reads **108-132 Ω if it contains a terminator**, and **54-66 Ω if it does not** (because with that unit unplugged the meter sees the two *other* terminators in parallel) — **the BCM contains a termination resistor.** **[H]** for the numbers; **[M]** for the explanation, which is standard CAN practice that Nissan does not spell out.

This is the opposite of the Frontier D40 result, where the BCM reads 54-66 Ω and does *not* terminate. The Titan and the Frontier differ here, and it is worth knowing before applying Frontier lore to a Titan. (Cross-reference: `internal/frontier-d40-bcm-connections-research.md` §3.3.)

### 2.3 Circuit 1's two terminators are the ECM and the BCM — **CONFIRMED**, and here is the sentence that settles it

The CAN companion concluded that circuit 1's two terminators are the ECM and the BCM. **That conclusion holds, and it is not an inference — the FSM says it in words.** **[H]**

The "CAN COMMUNICATION CIRCUIT 1" procedure (LAN-216) has a step titled, in the FSM's own heading:

> "4. CHECK **ECM AND BCM TERMINATION CIRCUIT**
> 1. Remove the ECM and the BCM.
> 2. Check the resistance between the ECM terminals.
> 3. Check the resistance between the BCM terminals."

with the specification table:

| Unit | Terminals | Resistance | Engine |
|---|---|---|---|
| ECM | 33 / 16 | Approx. 108-132 Ω | Diesel |
| ECM | 124 / 123 | Approx. 108-132 Ω | Gasoline |
| BCM | 60 / 59 | Approx. 108-132 Ω | both |

and a later step that removes all doubt:

> "NOTE: **ECM and BCM have a termination circuit.** Check other units first." — LAN-217

**[H]** for all of it. The same text appears in the per-type gasoline section at LAN-1142 (CAN SYSTEM TYPE 23), so it is not a generic boilerplate page — it is the procedure a technician actually runs on a VK56VD truck.

So, stated plainly and answering the brief's question:

- **Does the Titan BCM terminate circuit 1? Yes.** 108-132 Ω own-branch, and the FSM names it a termination circuit. **[BOTH]**, **[H]**.
- **Are circuit 1's two terminators the ECM and the BCM? Yes.** **[BOTH]**, **[H]**.
- **Does the DLC read 54-66 Ω across pins 6/14? Yes** — two 120 Ω resistors in parallel. **[BOTH]**, **[H]** (LAN-1135 for TYPE 23; LAN-189/20533-region for the generic page).

**The ECM+BCM conclusion survives intact. The topology *around* it does not — see next.**

### 2.4 **[CORRECTED]** The CAN gateway is a Cummins-diesel module. A VK56VD truck has no gateway.

This is the substantive correction to `docs/2017-titan-vk56-can-protocols.md`, and it is exactly the platform trap the brief warned about. That document's §1.2 describes "a three-tier arrangement": circuit 1 (powertrain/body), circuit 2 (low-speed body sub-bus), and an ITS circuit, joined by a CAN gateway (M90) and the ADAS control unit. **That is the Cummins XD's network. It is not the VK56VD's.**

Four independent lines of evidence, all from the same FSM:

**(a) The specification chart puts the gateway in the diesel column only.** The FSM's "CAN System Specification Chart" is split into **Chart A (Cummins Diesel, CAN system types 1-22)** and **Chart B (VK56VD, CAN system types 23-34)**. Chart A has a row **"CAN gateway"** with crosses against many types. **Chart B has no "CAN gateway" row at all** — the row simply does not exist. Its control-unit list is ECM, transfer control unit, ABS, IPDM E/R, TCM, driver seat control unit, DLC, steering angle sensor, air bag diagnosis sensor unit, ADAS control unit, combination meter, AV control unit, TCU, low tire pressure warning unit, A/C auto amp./front air control, BCM — and then straight into the ITS list. **[H]** (LAN-69…LAN-73).

A corroborating tell inside the same chart: **"PTC heater control unit" is crossed only for Chart A types 1 and 8**, and the PTC heater is a Cummins-only component (BCS-59 legend; PG-6 item 26, "PTC heater control (with manual A/C) (with Cummins 5.0L)"). So Chart A is unambiguously the diesel chart. **[H]**

**(b) Every "CAN GATEWAY SYSTEM" page is titled for the Cummins.** The gateway's own wiring diagram is headed **"CAN GATEWAY SYSTEM - WITH Cummins 5.0L"** and its connector section **"CAN GATEWAY SYSTEM CONNECTORS - WITH Cummins 5.0L"** (LAN-229). There is no VK56VD gateway diagram in the LAN section at all. **[H]**

**(c) The SEC wiring legend binds the gateway to the Cummins by code.** The security-section legend defines: **[V2]** "WITH VK56VD AND WITH DRIVER ASSISTANCE SYSTEM", **[V3]** "WITH VK56VD AND WITHOUT DRIVER ASSISTANCE SYSTEM", and **[V4]** "**WITH CAN GATEWAY SYSTEM AND CUMMINS 5.0L**". **[H]** (SEC-41 legend; the same codes appear on the BCS-54/BCS-59 BCM wiring sheets). A gateway exists only under V4.

**(d) The per-type DTC sections split the same way.** The VK56VD types (23, 24, 25, 34) contain **no** "CGW BRANCH LINE CIRCUIT" procedure, **no** "CAN COMMUNICATION CIRCUIT 2" procedure, and no "main line … and CAN gateway" procedure. The Cummins types (2, 3, 6, 9, 10, 11, 13, 16, 18, 21) contain all three. **[H]** — I enumerated the procedures in each contiguous type section rather than sampling.

**What a VK56VD truck actually has, therefore:**

| | VK56VD **[HT]** and VK56VD **[XD]** | Cummins 5.0 L **[XD]** |
|---|---|---|
| CAN communication circuit 1 (powertrain + body, incl. BCM, DLC) | **Yes**, terminated ECM + BCM | **Yes**, terminated ECM + BCM |
| CAN gateway (M90) | **No** | **Yes** |
| CAN communication circuit 2 / circuit 3 | **No** | **Yes** — **one** body sub-bus, which the gateway sits in the middle of and terminates at both of its own ends (see §2.4.1) |
| ITS communication circuit | **Yes on ADAS trucks** — terminated both ends by the ADAS control unit | Yes on ADAS trucks, in addition to the two CAN circuits |
| DLC pins 6/14 | circuit 1, 54-66 Ω | circuit 1, 54-66 Ω |
| DLC pins 12/13 | **ITS** on ADAS trucks; **not used** on non-ADAS trucks | the circuit-2/3 body sub-bus, 54-66 Ω |

**[H]** for every row except the DLC 12/13 line on non-ADAS gasoline trucks, which is **[M]** — see §2.6.

**The gateway's own pinout, for completeness:** M90 (`TH12FW-NH`, white, 12-way) — pin 1 = CAN 1 H (L), pin 7 = CAN 1 L (P); pin 4 = CAN 2 H (L), pin 10 = CAN 2 L (R); pin 6 = CAN 3 H (L), pin 12 = CAN 3 L (R); pin 3 = battery (BG) via a 5 A fuse; pin 9 = ignition (G) via a 10 A fuse; pins 5 and 11 = ground (B). **[H]** (LAN-229 connector table, drawing `AAMIA4427GB`; LAN-227 physical values). Its branch-line check on the circuit-1 side reads **54-66 Ω** across M90 1/7 — i.e. **no** terminator on circuit 1. **[H]** (LAN-195).

### 2.4.1 **[CORRECTED AGAIN]** "Circuit 2" and "circuit 3" are two *ends* of one bus, not two buses

This corrects an error I introduced in the first version of this report, and it is worth recording rather than quietly fixing, because it is the same species of mistake as the one that produced the original gateway error: **reading a pin table and inferring topology from it.**

**What I claimed first:** that 4/10 is "circuit 2" and 6/12 is "circuit 3", therefore the gateway terminates "the far end of two separate buses."

**Why that is wrong — three independent tests, all from the FSM:**

1. **The two branch-line procedures are of different *kinds*.** The circuit-1 procedure is headed "CHECK HARNESS **FOR OPEN CIRCUIT**" and measures **resistance** (108-132 Ω would indicate a break). The circuit-2 procedure is headed "CHECK HARNESS **CONTINUITY**" and measures **continuity** — "Existed" across M90 **4-6** and "Existed" across M90 **10-12**. **[H]** (LAN-195 vs LAN-196). A continuity test only makes sense if pins 4 and 6 are *two ends of the same conductor*. If they were two different buses, "continuity existed" would be the fault, not the pass condition.
2. **The bus is unbroken from end to end.** The gateway wiring drawing puts the gateway, the sonar unit, the differential-lock unit, the around-view unit and the **DLC** all on *one* pair, with the DLC at pins **12/13** — the same 12/13 the circuit-2 termination procedure measures at 54-66 Ω. **[H]** (LAN-88 drawing `AAMWA1966GB`; LAN-218).
3. **The termination figures are two halves of one number.** LAN-218 measures **4/10 = 108-132 Ω** *and* **6/12 = 108-132 Ω**. Two 120 Ω resistors in series, measured from the midpoint between them, is exactly 240 Ω — but each half reads 108-132 Ω, and the pair straddles one bus with the DLC tapped at its middle. That is one bus terminated at both ends **by the gateway**, which is physically what "the gateway sits in the middle of the bus" means. **[H]** for the numbers; **[M]** for the series-resistance reading.

**So the correct model is:** the diesel's body sub-bus is a **single** bus, and the gateway is **in the middle of it**, terminating both of its own ends — pins 1/7 facing the powertrain side (circuit 1, no terminator there) and pins 4/10 + 6/12 facing the body side. The FSM numbers the two halves of that body bus "circuit 2" and "circuit 3" because it addresses them separately for diagnosis, not because they are electrically distinct networks. **[H]** for the pin and continuity facts; **[M]** for the "one bus, two halves" synthesis — the FSM never draws it as a single line.

**On the naming:** "circuit 3" is the **FSM's own term**, not mine — LAN-227 lists "CAN-H (CAN communication circuit 3)" and "CAN-L (CAN communication circuit 3)" for M90 pins 6 and 12, and the connector table abbreviates them "CAN 3 H"/"CAN 3 L". **[H]**. But the FSM is inconsistent about it: the only *diagnostic procedure* that touches pins 6/12 is titled "CGW BRANCH LINE CIRCUIT (**CAN COMMUNICATION CIRCUIT 2**)" and tests 4-6 / 10-12 together, and **there is no "CAN COMMUNICATION CIRCUIT 3" procedure anywhere in the 1,618-page LAN section** — I searched the whole file and the phrase occurs only on LAN-227. **[H]** for the absence. So the FSM names a circuit 3 in its pin table and then never diagnoses it separately, which is itself evidence that it is a half of circuit 2 rather than a network of its own.

*This also corrects the CAN companion a second time, in the opposite direction from my first correction.* That document said the gateway "terminates both ends of the circuit-2 segment" — **that was right**, and my "two separate buses" correction of it was wrong. The useful refinement is narrower: the two ends are *addressed* as circuit 2 (4/10) and circuit 3 (6/12), and the FSM's own procedure proves they are continuous with each other. **[XD]**, **[H]** for the continuity test; **[M]** for the synthesis.

### 2.5 What the BCM sends and receives on the bus

The FSM's transmitter/receiver matrix names the BCM as a **transmitter** for exactly three signals and a **receiver** for two, in the six-unit excerpt the CAN companion already tabulates:

| Signal | BCM role |
|---|---|
| A/C switch | **Transmit** |
| Ignition switch | **Transmit** |
| Sleep / wake up | **Transmit** |
| Engine coolant temperature | Receive |
| Engine speed | Receive |
| Fuel consumption monitor | Receive |
| Malfunction indicator lamp | Receive |

**[H]** (LAN "How to Use CAN Communication Signal Chart"). **The BCM is the authority for ignition state on this truck** — the IPDM E/R and combination meter both take it from the BCM, which is why the BCM's own view of the push-button switch matters so much and why a mis-configured BCM produces ignition-position faults rather than comfort faults. **[M]** for that causal reading.

Beyond that, the FSM documents the BCM↔ECM **ID-verification** exchange (B2192/B2193) and the BCM↔IPDM E/R starter-request exchange (B2608, B260A) at DTC level only. **The CAN identifiers and payloads of either exchange are not published. Unverified.** (This is the same negative the ECM report records at §5 gap 10.)

### 2.6 The DLC's second pair — what it actually is

The CAN companion says "there is a second CAN pair at the DLC, on pins 12/13, carrying circuit 2," and that "a naive pin-6/14 tap will miss the around-view, differential-lock and sonar modules." **The advice is right; the label is wrong for a VK56VD truck.**

- On a **VK56VD truck with ADAS**, pins 12/13 carry the **ITS** circuit, and the modules behind it are the side radars, around-view monitor, differential lock and sonar — reached through the **ADAS control unit**, not through a CAN gateway. The FSM has a dedicated "DLC BRANCH LINE CIRCUIT (**ITS** COMMUNICATION CIRCUIT)" procedure measuring M22 13/12 at 54-66 Ω, and it exists for gasoline types 24, 25 and 34. **[H]** (LAN-1166, LAN-1208, LAN-1598).
- On a **VK56VD truck without ADAS** (CAN SYSTEM TYPE 23 — the base configuration), the DLC branch-line procedure covers **6/14 only**, and there is no 12/13 procedure in that type's section at all. Whether the pins are physically present but dead, or absent, is **unverified**; the FSM simply does not test them. **[M]** (LAN-1135 is the only DLC branch-line page in the TYPE 23 section).
- On a **Cummins XD**, pins 12/13 are circuit 2 and are tested in every diesel type. **[XD]**, **[H]**.

**[BOTH]** for the "don't tap only 6/14 on an ADAS truck" advice; the circuit name differs by engine.

---

## 3. Power and ground

### 3.1 The battery feeds

The BCM has **four** battery-side feeds plus one special "shorting input". All are on **M81** except the shorting input, which is on M18. **[BOTH]**, **[H]** for the terminals; **[M]** for the fuse numbering, which the OCR of the wiring sheets renders inconsistently.

| Terminal | Wire | Signal name (FSM) | Fed from | Confidence |
|---|---|---|---|---|
| **M81-139** | W | "Fusible link battery power" / "BAT power F/L" | **50 A fusible link** — `R` on Cummins, `N` on VK56VD | **[H]** terminal; **[M]** fuse letter |
| **M81-131** | W | "BCM battery fuse" / "BAT BCM fuse" | **10 A** "BCM battery fuse 1" (fuse 1 in the fuse block J/B) | **[H]** terminal; **[M]** fuse number |
| **M81-138** | V | "Rear door battery" | battery (rear-door circuit) | **[H]** |
| **M81-142** | Y | "Front door battery" | battery (front-door circuit) | **[H]** |
| **M18-26** | L | "Shorting input" / "short in pin input" | **5 A** (fuse 16, J/B) | **[H]** terminal; **[M]** fuse |

**The 50 A / 10 A split is the FSM's own, from the power-supply-and-ground procedure (BCS-72):**

> "Signal name | Fuse and fusible link No. — Cummins 5.0L | VK56VD
> Fusible link battery power | R (50A) | N (50A)
> BCM battery fuse 1 | 10A | 1 (10A)"

**[H]** for the values; **[M]** for the column alignment, which the extracted text does not preserve cleanly. What is unambiguous is that **139 is the high-current feed behind a 50 A fusible link and 131 is the logic feed behind a 10 A fuse**, and that the BCM will not run on either alone.

**The wiring sheet shows an intermediate fuse level.** On BCS-54, the two feeds reach the BCM through **fuse 65 (15 A)** and **fuse 70 (15 A)** in the fuse block (J/B), and the same sheet shows the 50 A `R`/`N` fusible link upstream of the block. **[M]** — the drawing's fuse numerals are legible but their correspondence to 139 vs 131 is not certain from the raster. Treat it as: fusible link → J/B fuse → BCM pin.

**Pin 26 is not a power feed and must not be treated as one.** It is a **shorting-input / connector-detect** line: the FSM's reference table lists it as "Shorting input — Push-button ignition switch OFF → Battery voltage" and the DTC table pairs it with nothing. Its purpose is to let the BCM sense that the harness connector is seated. **[H]** for the description; **[M]** for the function.

**What the four feeds are for, functionally:** 139 and 131 are the module's own supply (the FSM's low-voltage DTC B2562 watches exactly these two — "BCM power circuit (terminal 139 and 131 and ground)", threshold "Less than 8.8V", delay "120 seconds or more"). 138 and 142 are the door-lock/power-window feed rails that the BCM passes on. **[H]** (BCS-69).

### 3.2 Ground

**Two ground terminals, both on M81, both to body ground M57.**

| Terminal | Wire | Signal name | Ground point |
|---|---|---|---|
| **M81-134** | B | "Ground 2" (GND2) | **M57** |
| **M81-143** | B | "Ground 1" (GND1) | **M57** |

**[H]** — BCS-72 step 3: "Check continuity between BCM connector M81 terminals 134, 143 and ground"; BCS-50/51 physical values; PG harness table lists "M57 — Body ground".

**The connector table also shows M18 pins 2 and 5 as grounds** ("2 | B | GROUND", "5 | B | GROUND" on BCS-60). **[M]** — they appear in the connector pinout table but *not* in the physical-values table and *not* in the ground-circuit procedure, so either they are signal returns rather than chassis grounds, or the connector table is a shared drawing. **Do not assume four chassis grounds.** The two the FSM tests are 134 and 143.

**Ground path detail worth having:** on the security wiring sheet the BCM's ground path to M57 runs through joint connector **M191** and the engine-room interface **E152/M31**; the CAN gateway's grounds (pins 5 and 11) reach M57 through the same joint connector M191. **[H]** for the gateway (LAN-229); **[M]** for the BCM path, which is drawn but whose intermediate pins I read from a raster.

### 3.3 Circuit protection inside and beside the BCM

- **A 30 A circuit breaker is built into the BCM** and protects the **power windows**: "when current is 30A, the circuit is broken within 8 to 20 seconds." **[H]** (PG-7). This is a self-resetting breaker inside the module, not a serviceable fuse — a truck whose windows die and recover is showing this, not a wiring fault.
- **An external PTC thermistor** provides the second tier: "The PTC thermistor generates heat in response to current flow … Excessive current flow will cause the element's temperature to rise … the electrical resistance will rise sharply to reduce the circuit current." **[H]** (PG-7).
- **B259A ROOM LAMP FUSE** exists as a BCM DTC precisely because the BCM watches its own 10 A feed: detection condition "BCM power circuit (terminal 131 and ground), threshold Approx. 0V, delay 120 seconds or more", and the procedure names the fuse — "131 | BCM battery fuse 1 (10A)". **[H]** (BCS-70). A blown 10 A fuse therefore produces a *specific, named* BCM code rather than a dead module.

**[BOTH]** for all three.

### 3.4 Outputs that are really power rails

Several M81 terminals are not signals but switched supplies the BCM hands to other systems. Anyone probing M81 and expecting logic levels will be misled. **[H]** for the assignments:

| Terminal | Wire | Signal |
|---|---|---|
| 129 | R/G | Battery saver output |
| 136 | L | Room lamp control |
| 140 | LG | Power window ignition power supply |
| 141 | V | Power window battery power supply |
| 113 | L | ACC relay output |
| 130 / 132 / 133 / 135 / 137 | LG / Y / BR / O / V | Door lock and unlock actuator drives |

---

## 4. Intelligent Key / IVIS connections

### 4.1 **[CORRECTED]** M19 is the BCM. The dongle is M27.

The brief flags this as easy to confuse, and it is right to — but the answer is clean and it is the *opposite* of the worry: **M19 is the BCM's own 40-way connector, and the dongle unit is M27.** **[H]**, three ways:

- The connector tables: "Connector No. **M19** | Connector Name **BCM (BODY CONTROL MODULE)** | Connector Type TH40FB-NH | Connector Color BLACK" (BCS-60, LAN-126, LAN-205).
- The PG harness table: "**M19** B/40 : BCM (Body control module)"; "**M27** W/4 : Dongle unit".
- The B2196 procedure itself, which shows the two connectors side by side: "Check continuity between BCM harness connector and dongle unit harness connector — **M19** (BCM) terminal **52** → **M27** (dongle unit) terminal **1** — Yes."

So M19 appears in the SEC section because **the BCM's M19 connector carries the dongle wire at pin 52**, not because M19 is the dongle. **[BOTH]**, **[H]**.

### 4.2 The dongle unit — and the market split the brief did not expect

**The dongle is a Canada-only part. A US-market Titan is built without one.** This is the single most checkable correction in this section, and it comes straight from the BCM's own configuration list:

> "**DONGLE** | WITH ⇔ WITHOUT | • **WITH: With dongle (Canada)** • **WITHOUT: Without dongle (USA)**"

**[H]** (BCS-64, `CONFIGURATION (BCM) : Configuration List`). The security wiring sheet agrees: the BCM pin 52 line to the dongle is marked with the **[N]** flag, and the legend defines **[N] = "For Canada."** **[H]** (SEC-41 legend and drawing). The BCM reference table also carries pin 52 unconditionally, which is why the *pin* exists on every truck even though the *unit* does not. **[H]**

| Property | Value | Tag | Confidence |
|---|---|---|---|
| Dongle connector | **M27**, 4-way, white (`W/4`) | [BOTH] hardware, [XD]/[HT] Canada fitment | **[H]** |
| BCM side | **M19 pin 52**, wire **W**, signal name "**AUDIO DONGLE**" | [BOTH] | **[H]** |
| Dongle pin 1 | ← BCM M19-52 | — | **[H]** |
| Dongle pin 4 | → ground (M79 body ground) | — | **[H]** |
| Dongle pins 2, 3 | **not stated** in any source I found | — | **unverified** |
| Electrical character | BCM pin 52 reads **5 V** with the push-button ignition switch OFF; "Input/Output" | [BOTH] | **[H]** for the 5 V; **[M]** for the bus type |
| Function | "BCM performs ID verification between BCM and dongle unit. When verification result is OK, BCM permits cranking." | [BOTH] | **[H]** |
| Failure code | **B2196 DONGLE NG** — "The ID verification results between BCM and dongle unit is not good"; no fail-safe listed | — | **[H]** |
| Location | **not stated** in any source I found | — | **unverified** |

**The signal name is genuinely "AUDIO DONGLE"** in both the BCS connector table and the BCS physical-values table, which is odd for an immobilizer part and is worth flagging as an FSM naming quirk rather than a transcription error — it appears identically in two independently-typeset tables. **[H]** for the name; **unverified** whether it reflects a shared harness circuit with an audio component.

**On the brief's framing:** the brief describes the Titan as "push-button Intelligent Key with a dongle unit and a 4-key limit." The 4-key limit is right for both markets (§4.7). The dongle is right for **Canada only**. A US truck has no dongle unit and B2196 should be unreachable on it — so a US truck that *sets* B2196 is telling you something unusual (a Canada-spec BCM configured WITH dongle, or a harness fault). **[M]** for that diagnostic reading; **[H]** for the configuration split itself.

### 4.3 NATS antenna amplifier — the wiring

The **NATS antenna amp.** (connector **M21**, 3-way, white, `W/3`) is the transponder reader for the flat-battery case. It is **mechanically integral with the push-button ignition switch** — the FSM's removal procedure separates them by releasing pawls ("separate the push-button ignition switch (1) from the NATS antenna amp. (2)"). **[H]** (SEC-151).

| BCM terminal | Wire | NATS amp terminal | Confidence |
|---|---|---|---|
| **M80-127** | BG | **M21-1** | **[H]** — B2198 procedure continuity table |
| **M80-126** | P | **M21-3** | **[H]** — same table |
| — | — | M21-2: **not stated** | **unverified** |

**[BOTH]**, **[H]** for 126/127. Both are on **M80**, not M19 — a useful discriminator when chasing an intermittent.

**How it works, and why the pin numbers matter diagnostically:**

> "When the brake pedal is depressed while the selector lever is in the P (Park) position, the BCM **activates** the NATS antenna amp. that is located behind the push-button ignition switch. When Intelligent Key (transponder built-in) backside is contacted to push-button ignition switch, BCM starts NVIS (NATS) ID verification between BCM and Intelligent Key (transponder built-in) via NATS antenna amp."

**[H]** (SEC-13). So pins 126/127 are **bidirectional** — the BCM drives the antenna during the challenge and reads the transponder reply — which is why the FSM's own test is an **oscilloscope** measurement, not a resistance check:

> "Check voltage signal between NATS antenna amp. harness connector and ground using an oscilloscope … M21 terminals 1, 3 … Intelligent Key battery removed, brake pedal depressed … **Battery voltage** … NOTE: Waveform varies each time when brake pedal is depressed." **[H]** (SEC-86)

**Practical note that saves a wrong diagnosis:** "Initialization is not necessary when only the NATS antenna amp. is replaced with a new one." **[H]** (SEC-151). But an incorrectly installed amp produces "LOCK MODE" or "CHAIN OF IMMU-KEY" on CONSULT — i.e. it *looks* like a key-pairing fault. **[H]** (SEC-151 note).

### 4.4 Inside key antennas

Two inside antennas, both on **M80**, both 2-way gray (`GR/2`) — so they are electrically identical parts and the difference is position only. **[H]** for pins and connector IDs (PG table: "M84 GR/2 : Inside key antenna (Instrument center)", "M85 GR/2 : Inside key antenna (Console)").

| Antenna | Connector | BCM A terminal | BCM B terminal | Confidence |
|---|---|---|---|---|
| Inside key antenna (**instrument centre**) | **M84** | **M80-123** (W) | **M80-124** (G) | **[H]** |
| Inside key antenna (**console**) | **M85** | **M80-116** (W) | **M80-128** (B) | **[H]** |

**[BOTH]**. The reference table's test condition for all four: "Push-button ignition switch OFF — When Intelligent Key is in the passenger compartment / When Intelligent Key is not in the passenger compartment", with an analog meter used to watch the pointer move. **[H]** (BCS-47…BCS-50).

**Note the BCM-side asymmetry:** the console antenna's two wires are 116 and **128**, which straddle the M80 range rather than sitting adjacent. Anyone assuming A/B pairs are consecutive will mis-probe the console antenna. **[H]** for the numbers; **[M]** for the "watch out" framing.

### 4.5 Outside key antennas and door request switches

Each front door carries an outside antenna (two wires, A and B) **and** a request switch, all in the outside-handle assembly. The BCM sees them on M80 and M19 respectively.

| Function | BCM terminal | Wire | Connector | Confidence |
|---|---|---|---|---|
| Outside antenna **driver side A** | **M80-122** | P | Front outside handle LH (**D15**) | **[H]** |
| Outside antenna **driver side B** | **M80-121** | G | D15 | **[H]** |
| Outside antenna **passenger side A** | **M80-114** | W | Front outside handle RH (**D115**) | **[H]** pin; **[M]** A/B pairing |
| Outside antenna **passenger side B** | **M80-115** | BG | D115 | **[H]** pin; **[M]** A/B pairing |
| Request switch **driver** | **M19-71** | O | D15 | **[H]** |
| Request switch **passenger** | **M19-72** | G | D115 | **[H]** |

**[BOTH]**, **[H]** — BCS-46…BCS-48 physical values; BCS-58 wiring sheet; BCS-60 pinout. The request-switch signal is **0 V pressed, ~1.0 V unpressed** (a pull-up through the switch), which is a handy in-situ check. **[H]**

### 4.6 Remote keyless entry receiver and the security indicator

**RKE receiver: connector M86, 4-way black (`B/4`), behind the instrument upper panel.** Its output is **BCM M19 pin 119, wire R**, signal name "remote keyless entry receiver signal" in the reference table and "RF NIMOCO" in the connector table — the two tables disagree on the label, and I record both rather than pick. **[H]** for the pin and the conflict (BCS-48; BCS-61; PG table "M86 B/4 : Remote keyless entry receiver"; SEC-152 removal). Test condition: "Push-button ignition switch ON — standby state / when receiving the signal from the transmitter." **[H]**

**Security indicator: BCM M18 pin 18, wire V, output, and the lamp itself is in the combination meter.** Reference values: "ON 0 V; Blinking 11.3 V; OFF Battery voltage." **[H]** (BCS-39; BCS-60; SEC-6 item 10: "Security indicator lamp is located on combination meter"). Active test to prove it: **IMMU → Active Test → THEFT IND** ("This test is able to check security indicator lamp operation [On/Off]"). **[H]** (SEC-23).

**This is a genuinely useful repair fact:** the indicator is *not* a BCM-mounted LED. A dead security lamp with a healthy BCM is a meter fault, and the BCM will happily report correct behaviour while the dash shows nothing. **[M]** for that reading.

### 4.7 The 4-key limit and what registration actually does

**Four keys maximum, and the count includes the key the truck shipped with.** The FSM says it twice, in the Intelligent Key section and again in the NATS section:

> "Up to 4 Intelligent Keys can be registered (Including the standard Intelligent Key) upon request from the customer." — SEC-11
> "Up to 4 Intelligent Keys can be registered (including the standard ignition key) upon request from the owner." — SEC-12

**[H]**. The BCM's data monitor confirms the ceiling in hardware: the monitor items run **CONFIRM ID1…CONFIRM ID4** and **TP 1…TP 4** and stop at four — there is no ID5. **[H]** (BCS-32/BCS-36; SEC-23).

**Registration is destructive, and this is the operational trap:**

> "The ID registration is a procedure that **erases the current NVIS (NATS) ID once, and then reregisters a new ID**. Therefore, before starting the registration operation, **collect all registered Intelligent Keys** from the customer."

**[H]** (SEC-13). So a technician who registers one new key without the others present ends up with a truck that starts on one key and refuses the rest. This is the single most common way to turn a key job into a tow.

**Both IDs are written in one operation:**

> "When registering the Intelligent Key, perform only one procedure to simultaneously register both ID [NVIS (NATS) ID and Intelligent Key ID]."

**[H]** (SEC-13). There is no separate "transponder ID" step — the Intelligent Key carries two IDs and the BCM writes both at once. **[H]** (SEC-11: the key "carries two IDs — Intelligent Key ID and IVIS (NATS) ID").

**Related codes when registration goes wrong:** **B26FC KEY REGISTRATION** — "Intelligent Key that does not match the vehicle is registered"; repair path is replace key → replace BCM. **B26F7 BCM** — "Inside key antenna output circuit in BCM is malfunctioning"; repair path is replace BCM. **[H]** (SEC-125, SEC-126). **B26F7 is the one that condemns the module** — it is the only BCM DTC in the set whose sole cause is listed as "BCM" and whose only remedy is replacement.

---

## 5. Configuration

### 5.1 The naming changed between sections, and that is the brief's first question answered

The brief asks about "READ CONFIGURATION" / "WRITE CONFIGURATION". **Both naming sets exist in the same manual, for the same function**, and knowing which section you are in tells you which words CONSULT will show:

| Section | CONSULT wording | Confidence |
|---|---|---|
| **BCS-62/63** | "**Before Replace ECU**" / "**After Replace ECU**" / "**Manual Configuration**" / "**Select Saved Data List**" | **[H]** |
| **SEC-67/68** | "**READ CONFIGURATION**" / "**WRITE CONFIGURATION - Config file**" / "**WRITE CONFIGURATION - Manual selection**" | **[H]** |

**[H]** for both. They are the same three operations — read-and-save, write-from-saved-file, write-manually — and the SEC text explicitly cross-references BCS-63 for the procedure. The BCS wording matches the CONSULT menus on this generation; the SEC wording is the older phrasing carried over. **[M]** for that explanation.

### 5.2 The configuration list — twelve items, and one of them is the HT/XD discriminator

**[H]** for the whole table (BCS-64, `CONFIGURATION (BCM) : Configuration List`):

| Setting item | Values | What it selects |
|---|---|---|
| AUTO LIGHT | WITHOUT ⇔ MODE3 ⇔ MODE4 | No auto light / auto light + DRL / auto light without DRL |
| DRL | WITHOUT ⇔ MODE4 | With or without daytime running lamps |
| SIGNATURE LIGHT SETTING | WITH ⇔ WITHOUT | **WITH: With LED headlamps** / WITHOUT: halogen |
| WELCOME LIGHT | WITH ⇔ WITHOUT | Welcome-light function |
| RAIN SENSOR CONFIG | WITH ⇔ WITHOUT | Rain-sensing front wipers |
| **DONGLE** | WITH ⇔ WITHOUT | **WITH: With dongle (Canada)** / **WITHOUT: Without dongle (USA)** |
| CAN ERR DETECT TELEMATICS | WITH ⇔ WITHOUT | Telematics system fitted |
| CAN error detect transfer control unit | WITH ⇔ WITHOUT | **WITH: 4WD models** / WITHOUT: 2WD models |
| Key Fob Type | LCK/UNLCK/ALRM ⇔ ENST/LCK/UNLCK/ALRM | 3-button (no engine start) vs 4-button (with engine start) |
| INTELLIGENT KEY TYPE | Half ⇔ Full | **Half: without door request switches** / Full: with request switches |
| **ALT TYPE** | **GASOLINE ⇔ DIESEL** | **GASOLINE: With VK56VD** / **DIESEL: With Cummins 5.0L** |
| TRAILER LIGHT CHECK | WITH ⇔ WITHOUT | Trailer light-check function |

**`ALT TYPE` is the item that explains the shared part number.** One BCM serves both trucks because the engine identity is a configuration byte, not a hardware variant. **[H]** for the item and its values; **[M]** for that being *why* the part is shared — the FSM does not say so in those words, but the parts catalogue shows one part across both engines and the configuration list shows one item that distinguishes them.

**Three of these items are also market or drivetrain discriminators that people forget:** `DONGLE` (Canada), `CAN error detect transfer control unit` (4WD), and `INTELLIGENT KEY TYPE` (whether the truck has door request switches at all). Getting any of the three wrong on an otherwise-correct BCM produces a truck that is subtly wrong rather than dead. **[M]**

### 5.3 What the FSM says breaks if you skip it, or get it wrong

The FSM is unusually blunt here, and the three sentences are worth quoting because they are the answer to the brief's question:

> "When replacing BCM, **always** perform 'WRITE CONFIGURATION' with CONSULT. **Not doing so will cause the BCM control function to not operate normally.**" — SEC-67

> "If you set **incorrect** 'WRITE CONFIGURATION', **incidents might occur**." — SEC-67

> "Thoroughly read and understand the vehicle specification. **ECU control may not operate normally if the setting is not correct.**" — BCS-63, BCS-64

**[H]**. "Incidents" is Nissan's term of art for an unexpected actuation — the same word the SRS section uses. Read plainly: a wrongly-configured BCM can **command something the vehicle should not do**, not merely fail to command something it should.

**And the FSM guards against the obvious shortcut:**

> "**Never** perform 'Select Saved Data List' or 'After Replace ECU' **except for new BCM**." — BCS-63

**[H]**. Configuration write is a **new-module** operation. Writing config into a used BCM that already holds another vehicle's data is outside the documented procedure — which is exactly what a salvage-market swap does.

**Also, and this catches people:** the FSM warns that even a brand-new BCM whose displayed values *already look right* must still be walked through:

> "Make sure to select 'Next', confirm each setting value and press 'OK' **even if the indicated configuration of brand new BCM is same as the desirable configuration**. If not, configuration which is set automatically by selecting vehicle model cannot be memorized." — BCS-63

**[H]**. Skipping the confirmation because the values look correct leaves the module unconfigured.

### 5.4 The complete swap procedure, and the two extra registrations the brief did not mention

**[H]** for every step (BCS-62, BCS-63, BCS-79, SEC-67):

1. **Before removal** — CONSULT → "Re/Programming, Configuration" → **"Before Replace ECU"** (BCS) / **"READ CONFIGURATION"** (SEC) → save or print the vehicle specification. If this was not done, you must use "After Replace ECU" / "Manual Configuration" afterwards instead.
2. **Replace** the BCM (battery off, instrument lower panel LH off, two screws).
3. **Write configuration** — the "Operation Log Selection" screen appears automatically if step 1 was done; select the saved file and confirm. Otherwise **"After Replace ECU"** or **"Manual Configuration"** against the configuration list.
4. **Initialize BCM (NATS)** and **register all Intelligent Keys** — CONSULT Immobilizer mode, on-screen instructions. Note: *all* keys, not just the customer's.
5. **Register the low tire pressure warning system IDs** — BCS-79: "When replacing BCM, perform ID registration procedure of low tire pressure warning system."

**Steps 4 and 5 are the two that get forgotten.** Step 4 is documented in both sections; step 5 appears only in the BCS removal-and-installation cautions and **not** in the SEC replacement procedure or the BCS "Additional Service" workflow — so a technician following the workflow page alone will finish the job with a truck whose TPMS is unregistered. **[H]** for the requirement; **[M]** for "it gets forgotten", which is my reading of why it is documented in only one place.

**One more caution specific to this module:** the CAN gateway's own CONSULT page carries a warning that applies to any BCM sleep-state work — "After disconnecting the CONSULT vehicle interface (VI) from the data link connector, the ignition must be cycled OFF → ON (for at least 5 seconds) → OFF. If this step is not performed, **the BCM may not go to sleep mode**, potentially causing a discharged battery and no-start condition." **[H]** (LAN-225). It is filed under the gateway but the mechanism is the BCM's sleep logic, so it applies to any long CONSULT session on either truck. **[XD]** for the page, **[BOTH]** for the mechanism — **[M]**.

---

## 6. BCM-related DTCs

### 6.1 CAN codes

| DTC | CONSULT term | Detection | Fail-safe | Confidence |
|---|---|---|---|---|
| **U1000** | CAN COMM CIRCUIT | ignition ON, **2 seconds or more** | — | **[H]** |
| **U1010** | CONTROL UNIT (CAN) | ignition ON, 2 s | — | **[H]** |
| **U0415** | VDC CAN CIR2 (vehicle speed) | ignition ON, 2 s | — | **[H]** |

**[BOTH]**, **[H]** (BCS-66…BCS-68; SEC-69, SEC-70). **U1010 has exactly one remedy: "When DTC U1010 is detected, replace BCM."** **[H]** — there is no diagnostic procedure, because the code means the BCM's own CAN controller failed its initial diagnosis. **U0415's** remedy is unusual and worth noting: check the ABS unit for DTCs, and if ABS is clean, "Replace BCM". **[H]**

**Priority order** when several set at once: **1. B2562 (low voltage) → 2. U1000/U1010 → 3. B2192/B2193/B2195/B2196/B2198 → 4. the B25xx/B26xx start-and-shift group → 5. B2621/B2622/B2626/B2627 (antennas) → 6. B259A (room lamp fuse).** **[H]** (BCS-51). The low-voltage code outranks everything, which is the FSM telling you that a weak battery mimics half this list.

### 6.2 IVIS / theft-warning codes

| DTC | CONSULT term | Condition | Fail-safe | Cancel by | Confidence |
|---|---|---|---|---|---|
| **B2192** | ID DISCORD BCM-ECM | ID verification results between BCM and ECM not good | **Inhibit engine cranking** | Erase DTC | **[H]** |
| **B2193** | CHAIN OF BCM-ECM | **Inactive communication** between BCM and ECM | **Inhibit engine cranking** | Erase DTC | **[H]** |
| **B2195** | ANTI-SCANNING | ID verification out of specification | **Inhibit engine cranking** | Ignition ON → OFF | **[H]** |
| **B2196** | DONGLE NG | BCM↔dongle verification not good | **none listed** | — | **[H]** |
| **B2198** | IMMOBI ANT NG | NATS antenna amp. ↔ BCM inactive, detected when BCM enters sleep | **Inhibit engine cranking** | — | **[H]** |
| **B260F** | ENG STATE SIG LOST | BCM has not received engine status from ECM at ignition ON | **Inhibit engine cranking** | — | **[H]** |
| **B26FC** | KEY REGISTRATION | a key that does not match the vehicle is registered | — | — | **[H]** |
| **B26F7** | BCM | inside key antenna **output circuit in BCM** malfunctioning | — | — | **[H]** |
| **B261E** | VEHICLE TYPE | BCM mis-configuration / wrong ECM installed | **Inhibit engine cranking** | BCM initialization | **[H]** |
| **B261B** | (BCM) | BCM requested ignition OFF but ECM kept running >10 s | — | — | **[H]** |

**[BOTH]** for all of these — the SEC section is not body-style-branched.

**The distinction that matters most, and it is not obvious from the names:**

- **B2192 is an ID mismatch** — both modules are talking, but they disagree about identity. The FSM's repair path is: re-register all keys → if it persists, **replace BCM** → if it *still* persists, **replace ECM**. **[H]** (SEC-78/79).
- **B2193 is a communication failure** — the modules are not talking at all. Its possible cause is explicitly "Harness or connectors (The CAN communication line is open or shorted.)". **[H]** (SEC-80). So B2193 is a *wiring* code wearing an immobilizer name, and the FSM's own priority note tells you to clear U1000/U1010 first.

**B2195 ANTI-SCANNING is the one to understand before touching a truck.** "ID verification between BCM and ECM that is out of the specified specification is detected", fail-safe "Inhibits engine cranking", and — remarkably — the FSM's **first** diagnostic step is not electrical at all:

> "Check that **unspecified accessory part related to engine start** is not installed. Is unspecified accessory part related to engine start installed? YES >> Obtain the customer's approval to remove unspecified accessory part related to engine start, and then remove it."

**[H]** (SEC-82/83). That is Nissan saying, in a dealer document, that an aftermarket remote-start or alarm module spliced into the start circuit will trip the anti-scanning logic. It is the most useful single paragraph in the section for anyone working on a modified truck, and it is also the reason a truck can pass every resistance check and still refuse to crank. **[M]** for the "modified truck" framing.

**B2198's detection condition is unusual and worth quoting**, because it explains an intermittent nobody can reproduce: "Inactive communication between NATS antenna amp. and BCM is detected **when BCM enters in the low power consumption mode (BCM sleep condition)**." **[H]** (SEC-85). So the code sets as the truck goes to sleep, not while it is awake — you must let it sleep to reproduce it, which the confirmation procedure says explicitly ("Make the conditions that BCM enters in the low power consumption mode"). **[H]**

### 6.3 The theft-warning (vehicle security) system's own codes

The **vehicle security system** — the alarm that honks the horn and flashes the headlamps — is a BCM function (`THEFT ALM` sub-system) with its own data monitor and active tests, but **it does not have a dedicated DTC of its own in the BCS index.** **[H]** for the absence: the BCS DTC index runs B2192…B26FF and contains no "theft" or "security alarm" entry; the `THEFT ALM` CONSULT page offers only Data Monitor and Active Test. **[H]** (BCS-30, BCS-52/53).

The codes that *are* security-adjacent, and their real meaning:

| DTC | What it actually is | Confidence |
|---|---|---|
| **B26FE** | HOOD SWITCH CAN DIAG FAIL — the hood switch is an **alarm input** (open hood in ARMED state triggers the alarm); its signal reaches the BCM via the IPDM E/R over CAN | **[H]** |
| **B26FF** | INTELLIGENT TUNER COMMUNICATION FAIL | **[H]** for the code; **unverified** what "intelligent tuner" denotes on this platform |
| **B26FD** | SHIFT LOCK SOLENOID INSIDE F/B FAIL — not security, listed here because it shares the block | **[H]** |

**[H]** (BCS-52/53 index; SEC-6/7 for the hood switch's role: "Hood switch detects that hood is open and then transmits ON/OFF signal to IPDM E/R. IPDM E/R transmits hood switch signal to BCM via CAN communication. Hood switch is integrated into hood lock assembly LH.").

**That hood-switch chain is a real diagnostic trap:** the hood switch is not wired to the BCM at all. It goes hood switch → IPDM E/R (two separate inputs, E122 pin 46 and E130 pin 71) → CAN → BCM. **[H]** (SEC-32 IPDM tables). So a phantom alarm on a truck with a good hood switch is a CAN or IPDM fault, and B26FE is the code that says so.

### 6.4 The two codes that describe configuration failure

**B261E VEHICLE TYPE** is the only BCM code that directly describes a mis-configured module:

> "There are two types of vehicles. • HEV • Conventional … POSSIBLE CAUSE: • **BCM mis-configuration** • **Wrong ECM installed**" — fail-safe "Inhibit engine cranking", cancel by "BCM initialization"

**[H]** (SEC-121). The FSM's own wording is HEV-vs-conventional, which is inherited boilerplate from the hybrid platforms — but the **cause list is the useful part**: this is the code a Titan throws when the BCM and the ECM disagree about what vehicle they are in. Combined with `ALT TYPE` (§5.2), it is the code to expect after a BCM swap between a Cummins XD and a VK56VD truck. **[M]** — that specific pairing is my inference; the FSM states the cause category, not the example.

**B2562 LOW VOLTAGE** is the one that produces phantom everything: "BCM power circuit (terminal 139 and 131 and ground), threshold **Less than 8.8V**, delay **120 seconds or more**". **[H]** (BCS-69). Two minutes below 8.8 V — so a long crank on a weak battery, or a CONSULT session on a charger-less battery, sets it, and the FSM then puts it at **priority 1** above the CAN and IVIS codes it probably caused.

---

## 7. Connector pinout tables, transcribed

Read this section with §7.4's warning in mind: the FSM has **two** pinout sources that disagree in places, and I present the authoritative one first.

### 7.1 Which table to trust

The FSM prints the BCM's terminals twice:

1. **The physical-values table** (BCS-38…BCS-51) — Titan-specific, gives terminal, wire colour, signal name, direction, test condition and expected value. **This is the authoritative source.** **[H]**
2. **The connector tables** (BCS-60, BCS-61) — give terminal, wire colour and signal name only, grouped by housing. These are shared drawings (`AAMIA5061GB`, `AAMIA5062GB`) and **disagree with the physical-values table at several terminals.** **[H]** for the disagreement.

Where they differ I give the physical-values reading and flag the conflict. **Do not build a bench harness from the connector table alone.**

### 7.2 M18 — terminals 1-40, 40-way, green, `TH40FG-NH`

| Term | Wire | Signal | Direction | Note / expected value | Confidence |
|---|---|---|---|---|---|
| 1 | G | Engine start switch (push-button) | Input | Pressed 0 V / not pressed battery V | **[H]** |
| 2 | B | Ground | — | *connector table only* — see §3.2 | **[M]** |
| 3 | R | Auto light power supply | Output | IGN OFF 0 V / ACC or ON 5 V | **[H]** |
| 4 | W/R | Auto light signal | Input | Bright ≈5 V / dark ≈0 V | **[H]** |
| 5 | B | Ground | — | *connector table only* — see §3.2 | **[M]** |
| 10 | SB | Combination switch input 5 | Input | OFF 0 V / TURN RH or HI BEAM 1.0 V | **[H]** |
| 11 | G/Y | Combination switch input 4 | Input | OFF 0 V / fog or TURN LH or PASSING 1.0 V | **[H]** |
| 12 | Y | Combination switch input 3 | Input | OFF 0 V / wiper LOW or INT, TAIL, AUTO 1.0 V | **[H]** |
| 13 | G/B | Combination switch input 2 | Input | OFF 0 V / washer, INT dial 2/3 1.0 V | **[H]** |
| 14 | V | Combination switch input 1 | Input | OFF 0 V / wiper HI, dial 1/5 1.0 V | **[H]** |
| 17 | P | Auto light reference ground | Input | IGN ON 0 V | **[H]** |
| **18** | **V** | **Security indicator** | **Output** | **ON 0 V / blinking 11.3 V / OFF battery V** | **[H]** |
| 20 | R | Shift P | Input | P 0 V / other battery V | **[H]** |
| 21 | R/W | Step lamp control | Output | ON 0 V / OFF battery V | **[H]** |
| 23 | Y | A/C switch | Input | OFF 9.0-12.0 V / ON 0 V | **[H]** |
| 25 | W | Brake switch fuse | Input | Battery V | **[H]** |
| 26 | L | Shorting input | Input | IGN OFF battery V — **not a ground** | **[H]** |
| 27 | R/G | Brake switch lamp | Input | released 0 V / depressed battery V | **[H]** |
| 29 | W | Blower fan switch | Input | ON battery V / OFF 0 V | **[H]** |
| 30 | P | Driver door lock status | Input | LOCK 11.8 V / UNLOCK 0 V | **[H]** |
| 32 | Y | Rear window defogger switch | Input | OFF 5 V / ON 0 V | **[H]** |
| 35 | R/G | **conflict** — ref table: "Trailer brake control unit brake switch"; connector table: "REVERSE SW" | Input | pinch switch off 0 V / on battery V (ref table) | **[H]** conflict |
| 36 | W/B | Hazard switch | Input | pressed 0 V / not pressed 1.1 V | **[H]** |
| 39 | B/R | Shift N/P | Input | P or N battery V / else 0 V | **[H]** |

**M18's populated terminals are mostly inputs.** It carries the whole combination-switch matrix (10-14), the brake and hazard inputs, and the security indicator output — the one output on the connector. That shape is a useful sanity check: if you are looking for a *drive* and you are on M18, you are probably on the wrong housing. **[M]**

### 7.3 M19 — terminals 41-80, 40-way, black, `TH40FB-NH`

| Term | Wire | Signal | Direction | Note / expected value | Confidence |
|---|---|---|---|---|---|
| 41 | Y/L | Trailer light check relay output | Output | battery V during light-check | **[H]** |
| 42 | R/Y | Cargo lamp output | Output | switch ON 0 V / OFF battery V | **[H]** |
| 48 | R | High side start switch LED | Output | illumination ON 5.5 V / OFF 0 V | **[H]** |
| **52** | **W** | **Audio dongle** | **I/O** | **5 V with IGN OFF** — see §4.2 | **[H]** |
| 54 | W/L | Power window LIN/UART | I/O | IGN ON 10.2 V / OFF or ACC 0 V | **[H]** |
| 55 | W/B | Rain sensor K-line | I/O | IGN OFF 0 V / ON 8.0-9.0 V | **[H]** |
| **59** | **P** | **CAN-L** | **I/O** | see §2.1 | **[H]** |
| **60** | **L** | **CAN-H** | **I/O** | see §2.1 | **[H]** |
| 61 | O | Rear defogger relay output | Output | active battery V / inactive 0 V | **[H]** |
| 62 | W | Starter relay output | Output | P or N + brake battery V / else 0 V | **[H]** |
| 64 | P | Buzzer output | Output | sounding 0 V / not sounding battery V | **[H]** |
| 66 | W | Blower fan relay output | Output | IGN OFF or ACC 0 V / ON battery V | **[H]** |
| 67 | G | Ignition electrical relay output 2 | Output | OFF or ACC 0 V / ON battery V | **[H]** |
| 68 | L | **conflict** — ref table: "Dimmer signal output"; connector table: "MR OUTPUT" | Output | 0 V bright / battery V dark (ref table) | **[H]** conflict |
| 69 | R/B | A/T device output | Output | battery V | **[H]** |
| 70 | P | IPDM E/R ignition output 1 | Output | OFF or ACC battery V / ON 0 V | **[H]** |
| 71 | O | Driver door request switch | Input | pressed 0 V / not pressed 1.0 V | **[H]** |
| 72 | G | Passenger door request switch | Input | pressed 0 V / not pressed 1.0 V | **[H]** |
| 75 | L/W | Combination switch output 5 | Output | OFF 7.0-8.0 V / fog or dial 1.2 V | **[H]** |
| 76 | P | Combination switch output 4 | Output | OFF 7.0-8.0 V / TAIL or AUTO 1.2 V | **[H]** |
| 77 | L | Combination switch output 3 | Output | OFF 7.0-8.0 V / HEADLAMP 2, HI BEAM 1.2 V | **[H]** |
| 78 | O/B | Combination switch output 2 | Output | OFF 7.0-8.0 V / HEADLAMP 1, PASSING 1.2 V | **[H]** |
| 79 | R/W | Combination switch output 1 | Output | OFF 7.0-8.0 V / TURN, WIPER 1.2 V | **[H]** |

**M19 is the "everything else" housing** — CAN, the dongle, the starter relay drive, the request switches, and the combination-switch *outputs* (M18 has the matching inputs). **[H]** for the assignments; **[M]** for the characterisation.

**Note the combination-switch arrangement, because it is genuinely odd and worth stating:** the BCM drives five outputs (75-79, resting 7-8 V) and reads five inputs (10-14, resting 0 V), and the *switch* sits between them as a resistor matrix. That is why a single stalk fault shows up as a *pattern* across several monitor items rather than one — which is exactly what the FSM's symptom table (§7.5) exploits. **[H]** for the voltages; **[M]** for the matrix explanation.

### 7.4 M20, M80 and M81 — terminals 81-143

**M20** — 24-way, gray, `TH24FGY-NH`. **[H]**

| Term | Wire | Signal | Note |
|---|---|---|---|
| 82 | W | Rear left door switch | closed 11.8 V / open 0 V |
| 86 | G/B | Trailer flasher RL | ON, turn off battery V / LH 6.0-7.0 V |
| 87 | Y/B | Trailer flasher RR | ON, turn off battery V / RH 6.0-7.0 V |
| 92 | O | Right rear flasher | off 0 V / RH 6.5 V |
| 93 | R | Rear right door switch | closed 11.8 V / open 0 V |
| 94 | G | Passenger (front RH) door switch | closed 11.8 V / open 0 V |
| 96 | BG | Driver (front LH) door switch | closed 11.8 V / open 0 V |
| 97 | P/L | Cargo lamp switch | OFF 11.8 V / ON 0 V |
| 103 | G/B | Left rear flasher | off 0 V / LH 6.5 V |

**M80** — 24-way, black, `TH24FB-NH`. This is the **Intelligent Key housing**. **[H]**

| Term | Wire | Signal | Note |
|---|---|---|---|
| 105 | G/Y | Right front flasher | off 0 V / RH 6.5 V |
| 107 | W | Low side start switch LED | IGN OFF 0 V |
| 108 | L/R | Shift lock solenoid output | P 0 V / other battery V |
| 111 | P | ACC LED | OFF battery V / ACC or ON 0 V |
| 113 | L | ACC relay output | OFF 0 V / ACC or ON battery V |
| **114** | W | Outside key antenna (passenger) **A** | see §4.5 — *pin pairing from the wiring sheet, [M]* |
| **115** | BG | Outside key antenna (passenger) **B** | see §4.5 — *[M]* |
| **116** | W | Inside key antenna (console) **A** | see §4.4 |
| 117 | G/B *(connector table: G/R)* | Left front flasher | off 0 V / LH 6.5 V |
| **119** | R | RKE receiver signal | standby / receiving |
| **121** | G | Outside key antenna (driver) **B** | see §4.5 |
| **122** | P | Outside key antenna (driver) **A** | see §4.5 |
| **123** | W | Inside key antenna (instrument centre) **A** | see §4.4 |
| **124** | G | Inside key antenna (instrument centre) **B** | see §4.4 |
| **126** | P | NATS antenna amp. **B** | see §4.3 |
| **127** | BG | NATS antenna amp. **A** | see §4.3 |
| **128** | B | Inside key antenna (console) **B** | see §4.4 |

**M81** — 15-way, white, `FEA05FW-FHA6-SA`. **Power, ground and lock actuators.** **[H]**

| Term | Wire | Signal | Note |
|---|---|---|---|
| 129 | R/G | Battery saver output | after saver time out 0 V / else battery V |
| 130 | LG | Super lock / door unlock AS | actuating battery V / else 0 V |
| **131** | W | **BCM battery fuse** | battery V at all times — §3.1 |
| 132 | Y | Door lock AS/RR/RL | actuating battery V |
| 133 | BR | Door unlock AS/RR/RL | actuating battery V |
| **134** | B | **Ground 2** | 0 V — §3.2 |
| 135 | O | Door lock DR/AS/FL | actuating battery V |
| 136 | L | Room lamp control | lamp OFF battery V / ON 0 V |
| 137 | V | Door unlock DR/AS/FL | actuating battery V |
| 138 | V | Rear door battery | battery V — §3.1 |
| **139** | W | **Fusible link battery power** | battery V — §3.1 |
| 140 | LG | Power window ignition supply | IGN ON battery V |
| 141 | V | Power window battery supply | battery V |
| 142 | Y | Front door battery | battery V — §3.1 |
| **143** | B | **Ground 1** | 0 V — §3.2 |

### 7.5 The physical cavity map — partially legible, treat as unverified

The connector tables print a harness-side cavity diagram alongside each pinout, and for M19 the extracted rendering gives a partial cavity→terminal map:

> "Pin 1: 60, Pin 2: 61, Pin 3: 58, Pin 4: 59, Pin 5: 56, Pin 6: 57, Pin 7: 54, Pin 8: 55, Pin 9: 52, Pin 10: 53, Pin 11: 50, Pin 12: 51, Pin 13: 48, Pin 14: 49, Pin 15: 46, Pin 16: 47, Pin 17: 44, Pin 18: 45, Pin 19: 42, Pin 20: 43, Pin 21: 40, Pin 22: 41, Pin 23: 38, Pin 24: 39, Pin 25: 36, Pin 26: 37, Pin 27: 34, Pin 28: 35 …"

A second rendering of the same drawing gives a different reading — "Top row, left to right: 63, 59, 56, 53, 50, 47, 44, 41. Bottom row: 60, 57, 54, 51, 48, 45, 42, 39" — which is consistent with the first if the rows run right-to-left and the cavity numbers are the odd/even interleave.

**I am not going to present a cavity map I cannot read reliably.** What can be said with confidence: **M19's cavities are interleaved, not sequential** — terminal 60 sits at cavity 1 and terminal 59 at cavity 4, so the CAN pair is *not* adjacent on the housing. **[M]** — both renderings agree on that specific fact, and it is the practically important one.

**Anyone pinning out an M19 should buzz it rather than trust a drawing.** The circuit terminal numbers in §7.3 are solid; the physical positions are not.

### 7.6 Cross-references outside the BCM worth having

| Component | Connector | Type / colour | Relevant BCM terminal | Confidence |
|---|---|---|---|---|
| Data link connector | **M22** | `BD16FW`, white, 16-way | via bus | **[H]** |
| NATS antenna amp. | **M21** | `W/3` | M80-126, M80-127 | **[H]** |
| Dongle unit | **M27** | `W/4` | M19-52 | **[H]** |
| Push-button ignition switch | **M46** | `W/8` | M18-1, M80-111 | **[H]** |
| Combination switch | **M28** | `TH16FW-NH`, white, 14-way | M18-10…14, M19-75…79 | **[H]** |
| Lighting switch | **M59** | `G/8` | M18-76/77/78 | **[H]** |
| Front fog switch | **M16** | — | M19-75 / M18-76 | **[H]** |
| Inside key antenna (instrument centre) | **M84** | `GR/2` | M80-123/124 | **[H]** |
| Inside key antenna (console) | **M85** | `GR/2` | M80-116/128 | **[H]** |
| RKE receiver | **M86** | `B/4` | M19-119 | **[H]** |
| Optical sensor | **M52** | `W/3` | M18-4/17/3 | **[H]** |
| A/T shift selector | **M68** | `W/8` | M19-69, M18-20 | **[H]** |
| Stop lamp switch | **E38** | — | M18-25, M18-27 | **[H]** |
| Stop lamp relay | **E12** | — | M18-27 | **[H]** |
| IPDM E/R | **E122** | `TH12FW-NH`, white, 12-way | M19-62, M19-70 | **[H]** |
| CAN gateway *(Cummins only)* | **M90** | `TH12FW-NH`, white, 12-way | — (not connected to BCM directly) | **[XD]**, **[H]** |
| Body ground | **M57** | — | M81-134, M81-143 | **[H]** |
| Body ground (dongle return) | **M79** | — | via M27-4 | **[H]** |

---

## 8. What I could not verify (explicit gaps)

1. **The physical cavity-to-terminal map for M18, M19, M20, M80 and M81.** The connector tables print harness-side diagrams, but the extracted renderings are mutually inconsistent and I could not read a reliable mapping. The *circuit* terminal numbers throughout §7 are solid; the *cavity positions* are not. Buzz the connector.
2. **Whether M18 pins 2 and 5 are populated chassis grounds** on a Titan, or signal returns, or shared-drawing artefacts. The connector table lists them as "GROUND"; the physical-values table and the ground-circuit procedure do not mention them. The FSM tests only M81-134 and M81-143.
3. **The exact fuse numbering feeding M81-139 and M81-131.** The FSM's own table gives "Fusible link battery power R (50A) / N (50A)" and "BCM battery fuse 1 10A / 1 (10A)" in a two-column layout whose alignment the text extraction does not preserve, and the wiring sheet shows J/B fuses 65 and 70 (15 A) in the same path. The *levels* (50 A fusible link, 10 A fuse) are certain; which numeral goes with which terminal is not.
4. **The signal-name conflicts at M18-35 and M19-68** ("trailer brake control unit brake switch" vs "REVERSE SW"; "dimmer signal output" vs "MR OUTPUT"). One of the two tables is from a shared drawing. I have given both and flagged them rather than choosing.
5. **The dongle unit's electrical protocol and physical location.** Only pins 1 (to BCM) and 4 (to ground) are documented; pins 2 and 3 are unstated, and no source gives its mounting position. The signal is a 5 V idle line labelled "Input/Output", which suggests a single-wire bidirectional link, but that is **[M]** at best.
6. **Whether any US-market Titan is ever fitted with the dongle.** The configuration list says "WITHOUT: Without dongle (USA)" and the wiring sheet flags the circuit **[N] = For Canada**, which together imply no. But no source states "US trucks have no dongle unit" in those words, and a Canada-spec truck sold into the US would break the rule.
7. **The BCM's own part-number marking on the case**, its MCU, its PCB, and any internal part numbers. No source photographs or opens a Titan BCM. Everything in §1.3 comes from parts catalogues, not from the module.
8. **Any part number for the dongle unit, the NATS antenna amp., the inside/outside key antennas, or the RKE receiver.** None found in any source.
9. **The CAN identifiers and payloads of the BCM↔ECM ID-verification exchange (B2192/B2193) and the BCM↔IPDM E/R starter-request exchange (B2608/B260A).** Documented at DTC level only. No public Titan CAN capture exists at all, so this is not merely unpublished — it is unobserved.
10. **What "INTELLIGENT TUNER" denotes** in DTC B26FF. The code exists in the index with no descriptive text I could reach.
11. **Whether the `ALT TYPE` mis-configuration actually produces B261E**, as opposed to some other symptom. B261E's cause list says "BCM mis-configuration", and `ALT TYPE` is the only engine-identity item, so the link is plausible — but the FSM does not name the item.
12. **The BCM's behaviour when a used module from the other truck is fitted.** The FSM forbids config-writing to a non-new BCM ("Never perform … except for new BCM"), which means the documented procedure does not cover the salvage swap at all. What actually happens is **[L]** and undocumented.
13. **Whether the ITS circuit's DLC pins 12/13 are physically present but dead on a non-ADAS VK56VD truck**, or absent. TYPE 23's section tests 6/14 only.
14. **The ADAS control unit's exact ITS termination pin pairing.** The termination procedure (LAN-220) gives two pairs at 108-132 Ω — rendered as "(2, 18)" and "(5, 6)" — but the ITS wiring drawings' pin numbers for the ADAS unit came out differently again in each rendering I could read (18/6 on one, 10/9 and 5/2 on another). The extracted drawings are mutually inconsistent and I could not resolve which pin set is correct. **The fact that the ADAS unit terminates the ITS circuit at both ends (two pairs, 108-132 Ω each) is [H]; the pin numbers are unverified.**
15. **Whether a CAN gateway can be retrofitted or deleted across the HT/XD boundary.** Not addressed by any source; the configuration list has no gateway item, so presumably not — **[L]**.
16. **Whether the diesel body sub-bus is physically one bus or two.** I concluded one bus addressed as "circuit 2" and "circuit 3" (§2.4.1), on the strength of the continuity test at M90 4-6 / 10-12 and the fact that no separate circuit-3 diagnostic procedure exists. But **the FSM never draws it as a single line** — the gateway drawing (LAN-88) shows one pair of bus conductors, and the pin table names two circuits. If Nissan intends two electrically distinct segments that happen to be continuous when the gateway is fitted, the label would be literal rather than diagnostic. **[M]** — and it does not affect the VK56VD truck this report is about, which has neither.

---

## 9. Source list, with what each supports

**Primary — 2017 Titan A61 FSM (SM17EA0A61U0), Revision August 2016**

1. **[BCS section — `BCS.pdf`](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/BCS.pdf)** (fetched successfully, HTTP 200, 80 pages, 4.5 MB). Supports: BCM component location (BCS-5); the full 143-terminal physical-values table with wire colours, conditions and expected values (BCS-38…BCS-51); the fail-safe and DTC priority tables (BCS-51); the complete DTC index (BCS-52/53); the six wiring-diagram sheets including the M18/M19/M20/M80/M81 connector pinout tables (BCS-54…BCS-61); the BCM replacement workflow and the `Before/After Replace ECU` configuration procedure (BCS-62/63); **the twelve-item configuration list including `DONGLE` (Canada/USA) and `ALT TYPE` (VK56VD/Cummins)** (BCS-64); the power-supply-and-ground procedure with the 50 A fusible link / 10 A fuse table (BCS-72); the U0415/U1000/U1010/B2562/B259A DTC pages (BCS-66…BCS-70); the BCM branch-line resistance of 108-132 Ω (cited via LAN, same figure).
2. **[LAN section — `LAN.pdf`](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/LAN.pdf)** (fetched, 1618 pages, 10.8 MB). Supports: **the CAN specification chart split into Chart A (Cummins Diesel, types 1-22) and Chart B (VK56VD, types 23-34), with "CAN gateway" present only in Chart A** (LAN-69…LAN-73); the two network schematics and their membership lists (LAN-63/64); the CAN control-circuit description naming the 120 Ω termination (LAN-69); the VK56VD CAN wiring diagrams with no gateway (LAN-111…LAN-130); the BCM CAN terminals 59/60 in the LAN connector table (LAN-126); the generic termination procedures — **"CHECK ECM AND BCM TERMINATION CIRCUIT"** with ECM 124/123 and BCM 60/59 at 108-132 Ω and the note "ECM and BCM have a termination circuit" (LAN-216/217); the BCM branch-line procedure M19 60/59 at 108-132 Ω (LAN-205); the DLC branch-line procedures at 6/14 and 13/12 (LAN-189/190); the CAN-gateway system description, location, pinout and 108-132 Ω terminations (LAN-223…LAN-229); the CGW branch-line procedures (LAN-195/196); the ITS termination procedure (LAN-220); **the per-type CAN SYSTEM sections used to prove the VK56VD types contain no CGW, no circuit-2 and no gateway main-line procedures, while the Cummins types do** (LAN-1121…LAN-1618 vs LAN-263…LAN-454); the BCM branch-line and ECM+BCM termination figures repeated inside CAN SYSTEM TYPE 23 (LAN-1141/1142).
3. **[SEC section — `SEC.pdf`](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/SEC.pdf)** (fetched, 154 pages, 7.8 MB). Supports: the component-parts list and the NATS antenna amp. description (SEC-6/7); the Intelligent Key and NATS system descriptions with the **4-key limit stated twice** and the erase-then-reregister semantics (SEC-11…SEC-13); the vehicle security system description (SEC-14/15); the IMMU and THEFT ALM CONSULT functions with the `THEFT IND` active test and the ID1-4/TP1-4 monitor items (SEC-22/23); **the `READ CONFIGURATION` / `WRITE CONFIGURATION` wording and the "always perform … Not doing so will cause the BCM control function to not operate normally" caution** (SEC-67/68); U1000/U1010 (SEC-69/70); **B2192/B2193/B2195/B2196/B2198 including the dongle M19-52 → M27-1 continuity table and the NATS amp M21 → M80 continuity table** (SEC-78…SEC-87); B260F (SEC-118); B261B (SEC-120); B261E (SEC-121); B26FC and B26F7 (SEC-125/126); the IPDM E/R connector tables with the hood-switch inputs (SEC-32); the NATS amp. and RKE receiver removal procedures (SEC-151/152); the **V2/V3/V4/N legend binding the CAN gateway to the Cummins and the dongle to Canada** (SEC-41 and its drawing).
4. **[PG section — `PG.pdf`](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/PG.pdf)** (fetched, 195 pages, 42 MB). Supports: the electrical-units location list (PG-6); **the 30 A circuit breaker built into the BCM and the external PTC thermistor** (PG-7); **the harness-connector table giving every BCM connector's cavity count and colour (M18 G/40, M19 B/40, M20 GR/24, M80 B/24, M81 W/15) plus M21 W/3 NATS amp., M27 W/4 dongle, M57 body ground, M84/M85 key antennas, M86 B/4 RKE receiver** (PG harness table).

**Secondary — Nissan parts catalogues (part numbers and cross-model fitment)**

5. **[Nissan parts — 284B2-9FT0A](https://parts.nissanusa.com/parts/nissan-body-control-module-284b29ft0a)** — "TITAN XD, TITAN. Body control. To 11/2017"; supersedes 284B2-EZ60A.
6. **[Nissan parts — 284B2-9FT0B](https://parts.nissanusa.com/parts/nissan-body-control-module-284b29ft0b)** — "TITAN XD, TITAN. To 04/18. Body control. From 11/2017."
7. **[Parts for Nissans — 284B2-9FT0A fitment](https://www.partsfornissans.com/oem-parts/nissan-body-control-module-284b29ft0a)** — the year/engine enumeration proving **one BCM across Titan 5.6 L gas, Titan XD 5.6 L gas and Titan XD 5.0 L diesel**, 2016-2018.
8. **[NissanPartsDeal — 284B2-EZ60A](https://www.nissanpartsdeal.com/parts/nissan-controller-assy-bcm~284b2-ez60a.html)** and **[284B2-9FT0B](https://www.nissanpartsdeal.com/parts/nissan-controller-assy-bcm~284b2-9ft0b.html)** — lookup code **284B1**; supersession chain.
9. **[Pete's Auto — 2017 Titan XD BCM](https://petesauto.net/parts/NISSAN/TITAN_XD/250376/2017/CHASSIS_CONT_MOD/2760776)** — a diesel XD salvage unit tagged `284B29FT0A, 284B2EZ60A`, "5.0L, 4X4, BCM".
10. **[Weber Brothers — 2017 Titan BCM](https://www.weberbrothersauto.com/product/chassis-control-module-computer-not-engine-1000675782-sa418/)** — a half-ton salvage unit tagged `284B2 EZ60A`, applications "TITAN 17-21 Body Control (BCM); (under LH dash) TITAN XD 16-17 Body Control (BCM)".

**Cross-references inside this Project**

11. `docs/2017-titan-vk56-ecu.md` — the ECM report: IVIS architecture (§3.7), the ECM re-communicating function, P1610/P1611/P1612/P1615, and the "ECM other than genuine part" warning. **Not restated here.**
12. `docs/2017-titan-vk56-can-protocols.md` — the CAN companion: the per-unit termination table, DLC pinout, Service 22 DID set, OBD addressing, CAN DTC thresholds. **§2.4 above corrects its §1.2 topology claim for VK56VD trucks.**
13. `internal/frontier-d40-bcm-connections-research.md` — the D40 counterpart, where the BCM reads **54-66 Ω** and does *not* terminate. The contrast with this truck's 108-132 Ω is the single most important cross-platform difference in either document.

---

## 10. The five things worth remembering

1. **The BCM is one part for both trucks and both engines** (`284B2-9FT0A` → `284B2-9FT0B`), and the truck-specific behaviour is a configuration item called `ALT TYPE`. That is why an XD BCM will physically work in a half-ton and then misbehave. **[BOTH]**
2. **The BCM terminates circuit 1, and circuit 1's two terminators are the ECM and the BCM** — 108-132 Ω own-branch, and the FSM says so in words ("ECM and BCM have a termination circuit"). The CAN companion's conclusion holds. **[BOTH]**
3. **The CAN gateway is a Cummins part.** A VK56VD truck — half-ton or XD — has one CAN circuit and no gateway; an ADAS-equipped gasoline truck adds an ITS circuit behind the ADAS control unit, not a body sub-bus behind a gateway. **[HT]/[XD] by engine**
4. **M19 is the BCM; the dongle is M27 and it is Canada-only.** BCM M19 pin 52 → dongle M27 pin 1; dongle M27 pin 4 → ground. A US truck is configured `DONGLE = WITHOUT` and has no dongle unit. **[BOTH]** for the wiring, Canada for the fitment
5. **Skipping or mis-setting `WRITE CONFIGURATION` does not merely disable features — the FSM warns "incidents might occur."** And the swap needs two registrations beyond configuration: **NATS initialisation with all keys present** (registration erases the existing IDs first) and **TPMS ID registration**, which is documented in only one of the three places it should be. **[BOTH]**
