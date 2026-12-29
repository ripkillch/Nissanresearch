---
cursor:
  subagentId: "bc-1a65fda7-ec03-5be9-a295-e83d56460725"
---

# 2017 Nissan Frontier D40 / VQ40DE — BCM Connections Research

**Scope.** The Body Control Module (BCM) as a *node*: which connector terminals do what, what it terminates and what it does not, how it is powered, how the immobilizer hardware attaches to it, and what the FSM says breaks when it is replaced without configuration. US/Canada market, VQ40DE, D40.

**Relationship to the sibling documents — read those, not this, for the rest.**

- `docs/2017-frontier-vq40de-ecu.md` — the ECM report. §3.6 and §4.2 there already cover the *architecture* of NATS (key → antenna amp → BCM → ECM over CAN), the 5-key limit, the ECM re-communicating function, and the fact that the BCM↔ECM handshake frames are unpublished. **This document does not restate any of that**; it adds the terminal-level wiring the ECM report deliberately left out.
- `docs/2017-frontier-vq40de-can-addresses.md` — the bus companion. §1.1 there has the two-terminator model, the ECM 113/114 and IPDM 39/40 resistance pairs, and the U1000/U1001/U1002/U1010 DTC set with the 2-second threshold. **This document adds only the BCM's own branch-line number and what it proves**, and cross-references the rest.

**How to read confidence.** **[H]** high — stated in an OEM document I read. **[M]** medium — inferred from consistent OEM material, or from a parts catalogue rather than a service manual. **[L]** low — pattern-matching. "Unverified" means I found no source and will not guess.

**What is new here versus the siblings.** Three things, and one of them overturns a premise in the brief:

1. **The D40 BCM does *not* terminate the CAN bus.** The brief's hypothesis ("108-132 Ω own-branch reading implies it does") is the right test but the answer is negative — the FSM gives the BCM **54-66 Ω**, not 108-132. §3.3 below.
2. **A complete 70-terminal BCM pinout with wire colours**, transcribed from the FSM's own physical-values table. §9.
3. **The 2017 US/Canada Frontier has no Intelligent Key at all**, and the FSM text that mentions I-KEY is inherited boilerplate from other platforms. §6.

**Ethics framing.** This is repair and reverse-engineering documentation. The immobilizer material below is what Nissan publishes to its dealers for diagnosing a no-start; it describes *what each wire is for and what each DTC means*, not how to defeat a system. The legitimate path for any key or BCM security operation is CONSULT (dealer) or a licensed locksmith tool; see the ECM report §3.6 for why the J2534 reflash subscription does not cover it.

**Revision note.** The primary source is the **2016 Frontier D40 FSM (SM16EA0D40U0), Revision August 2015**, BCS and SEC sections. There is **no 2017-model-year D40 service manual in the jdmfsm.info archive** — the 2016 edition is the last one published for this platform, and it is the correct document for a 2017 truck because the D40 was unchanged for 2017. **[H]** for the archive contents (I listed the directory: editions run 2005 through 2016 and stop); **[M]** for "unchanged for 2017" — that is the usual reading of a carried-over platform, but no 2017 document states it.

---

## 1. BCM identity

### 1.1 Connectors and pin counts

The D40 BCM is a **three-connector, 70-terminal** unit. The FSM's terminal-layout drawing and the PG harness-connector table agree exactly:

| Connector | Cavities | Pin range | Housing colour (PG table) | Confidence |
|---|---|---|---|---|
| **M18** | **40** | 1-40 | W/40 (white, 40-way) | **[H]** — BCS-41 terminal layout; PG harness table "M18 W/40" |
| **M19** | **15** | 41-55 | W/15 | **[H]** — same two sources |
| **M20** | **15** | 56-70 | B/15 (black, 15-way) | **[H]** — same two sources |
| **Total** | **70** | 1-70, continuous across the three housings | — | **[H]** |

The numbering is **continuous across the three connectors** — M18 carries 1-40, M19 carries 41-55, M20 carries 56-70. This matters practically: a pin number alone identifies a wire, and the connector is implied by the range. **[H]** (BCS-41 drawing; every FSM table that cites a single terminal number pairs it with the right housing).

Physically: M18 is the 40-way on one long edge, M19 and M20 are the two 15-ways. **[H]** for the counts and the layout drawing; **[M]** for the mechanical orientation, which I read from a drawing rather than held in my hand.

**Not every cavity is populated.** M18 terminals **10, 14, 16, 17, 22, 24, 26 and 30** do not appear in the physical-values table at all, and M19 has only 8 of its 15 cavities listed (41, 45, 46, 47, 48, 50, 51, 52). **[H]** for the absence from the table; **[M]** for "unpopulated" — a terminal can be listed nowhere and still exist as a bus-bar or a spare.

### 1.2 Physical location

**Behind the lower instrument panel, left-hand (driver) side.** The FSM gives this identically in four places, always with the same instruction to remove the lower instrument panel LH to see it:

> "BCM M18, M19, M20 (view with lower instrument panel LH removed)" — BCS-9, BCS-16, SEC-9, SEC-12

It is mounted with screws to a bracket, sits to the left of the steering column, and the **data link connector (M22) is below it** on the same panel edge. **[H]** (BCS-9 component-parts drawing, LKIA0564E).

Removal is: battery negative off, instrument lower panel LH off, two screws, release, unplug three connectors. **[H]** (BCS-56).

### 1.3 Part numbers

The FSM does not print a BCM part number anywhere — it tells you to read it instead: **CONSULT → BCM → ECU IDENTIFICATION → "The BCM part number is displayed."** **[H]** (BCS-26, SEC-14). So the part number is readable over the diagnostic link without opening anything, which is the practical answer for anyone identifying a module.

From parts catalogues, with the caveat that these are catalogues and not Nissan service documents:

| Part number | Application | Confidence |
|---|---|---|
| **284B1-9BF3A** | Frontier 2012-2019, **SV / SL / PRO-4X**, QR25DE and VQ40DE | **[M]** — NissanPartsDeal fitment table |
| **284B1-9BF3B** | Frontier **S grade**, production **2016-09 → 2018-07** (covers the whole 2017 MY) | **[M]** — PartSouq catalogue row, explicitly tagged `KC.S + CC.S` |
| **284B1-9BP1E** | Current replacement for 9BF3A (and 9BP0E) | **[M]** — NissanPartsDeal "Replaced By" |
| **284B1-9BP1D** | Current replacement for the S-grade 9BF3B/9BP0D line | **[M]** — NissanPartsDeal "Replaced By" |

**The S / non-S split is the single most important part-number fact here**, and it is exactly what the configuration section (§7) predicts: the S-grade module is a cheaper unit ($441 list vs $619) because it is configured without keyless entry, auto lights, DTRL and theft alarm. Two different service part numbers for the same physical module with different factory configuration. **[M]** for the numbers; **[H]** for the mechanism (the FSM's configuration list, §7).

Nissan's own lookup code for the part is **284B1** — that is the number you quote to a parts counter, and it is what the CONSULT screen and the catalogue diagram both key on. **[M]**

---

## 2. What the BCM is, functionally

One paragraph, because the CAN document needs the transmitter list and this document needs the shape of the device.

The BCM is the body-electrical hub: it reads the combination switch (lighting, turn, wiper, washer) as a **5-output × 5-input matrix at 10 ms intervals** — 20 switch states on 10 wires, which is why the switch connector M28 is 10-pin and not 25 — and it drives locks, lamps, wipers, defogger, chime, windows, TPMS and the immobilizer from that plus CAN input. It is also the **power-consumption controller**: it initiates the CAN sleep/wake handshake (§3.4) and owns the shipping/transit modes. **[H]** (BCS-8 control function list; BCS-10 through BCS-12 matrix description; BCS-15/16 sleep conditions).

Two numbers from that worth carrying: the switch matrix is read at **10 ms** normally and **20 ms** in low-power mode (BCS-11 says 60 ms in the "low power consumption control mode" description and BCS-15 says the interval changes "from 10 ms to 20 ms" — a minor internal inconsistency in the FSM, noted but not material). **[H]** that both figures are printed.

---

## 3. CAN connections

### 3.1 The two terminals

| Function | Connector | Terminal | Wire colour | Confidence |
|---|---|---|---|---|
| **CAN-H** | **M18** | **39** | **L** (blue) | **[H]** — BCS-44 physical-values table, "39 / L / CAN high" |
| **CAN-L** | **M18** | **40** | **P** (pink) | **[H]** — same table, "40 / P / CAN low" |

**Cross-check that settles the H/L assignment.** The ECM uses **E55-114 BLU for CAN-H and E55-113 PNK for CAN-L** (ECM report §3.4, from the rusEFI/Mitchell transcription). The BCM uses **blue for high and pink for low on the same bus**. The colour convention is consistent across both ends, which is why I am confident in the polarity despite the FSM's terminal table not spelling out "high/low" beyond the two words in the "Item" column. **[H]** for both pin/colour pairs; **[M]** for "the colour convention is a reliable polarity indicator on this platform" — it holds at two nodes, which is suggestive, not proof.

A note on a conflict I found and resolved: a low-resolution rendering of the LAN wiring diagram (LAN-61, drawing ABMWA2746GB) appears to show pin 40 on the high-side path to DLC pin 6 and pin 39 on the low-side to pin 14. **The BCS-44 text table says the opposite** (39 = high, 40 = low), and the wire colours agree with the text table. I am treating **BCS-44 as authoritative** and flagging the drawing as either mis-rendered or mis-read at the resolution I could extract. **[H]** that both statements exist in the FSM; **[M]** for which is correct, resolved on the colour evidence.

### 3.2 Where the branch lands

The BCM's CAN pair runs as a branch line to **JOINT CONNECTOR-M02 (M167)**, which is one of the two splice blocks on the main line (the other is **M166**, JOINT CONNECTOR-M01). **[H]** (LAN-61 wiring diagram; PG harness table lists both as "Joint connector-M01/M02, L/20"). The main line runs ECM ↔ IPDM E/R, with the DLC and ABS spliced in between (CAN doc §1.1 and its main-line diagnosis procedures).

So the BCM is a **mid-bus branch node, not an end node** — and that is exactly what §3.3 measures.

### 3.3 Does the BCM terminate the bus? **No.**

This is the question the brief asked, and the FSM answers it directly and unambiguously. Here is the complete set of branch-line resistance specs from LAN-82 and LAN-88, with the diagnostic they encode:

| Unit measured (connector disconnected) | Terminals | Spec | What the number means | Confidence |
|---|---|---|---|---|
| **ECM**, VQ except Mexico | E55 **114 / 113** | **108-132 Ω** | sees **one** terminator (the IPDM's) through the harness | **[H]** LAN-76 |
| **IPDM E/R** | E122 **39 / 40** | **108-132 Ω** | sees **one** terminator (the ECM's) | **[H]** LAN-88 |
| **BCM** | M18 **39 / 40** | **54-66 Ω** | sees **two** terminators in parallel — 120 ∥ 120 ≈ 60 | **[H]** LAN-82 |
| TCM | F9 3 / 8 | 54-66 Ω | mid-bus | **[H]** LAN-77 |
| AV control unit | M96 / M107 8 / 17 | 54-66 Ω | mid-bus | **[H]** LAN-78 |
| Front air control | M56 / M59 37 / 36 | 54-66 Ω | mid-bus | **[H]** LAN-79 |
| Transfer control unit | M152 1 / 2 | 54-66 Ω | mid-bus | **[H]** LAN-80 |
| Differential lock control unit | M70 5 / 4 | 54-66 Ω | mid-bus | **[H]** LAN-83 |
| **Data link connector** | M22 **6 / 14** | **54-66 Ω** | sees both terminators — the standard "measure the bus at the OBD port" test | **[H]** LAN-84 |
| Combination meter | M24 12 / 11 | 54-66 Ω | mid-bus | **[H]** LAN-85 |
| Steering angle sensor | M47 3 / 4 | 54-66 Ω | mid-bus | **[H]** LAN-86 |
| ABS actuator/control unit | E127 12 / 13 | 54-66 Ω | mid-bus | **[H]** LAN-87 |

**The logic is clean and it is the FSM's own.** Only the two end nodes read 108-132 Ω when their own connector is pulled, because only they are looking down a single 120 Ω path. Everything in the middle reads ~60 Ω because it sees both ends through the harness. The BCM reads **54-66 Ω**, therefore **the BCM does not carry a termination resistor** and the two terminators remain the ECM and the IPDM E/R. **[H]**

**The FSM states the same thing in words, twice:**

> "ECM and IPDM E/R have a termination circuit. Check other units first." — LAN-90, step 6 of the CAN communication circuit procedure

> "Termination circuit … (Resistance of approx. 120 Ω) … These are the only control units wired with both ends of CAN communication system." — LAN-5

So the brief's hypothesis is the right test, and it fails. **A 108-132 Ω reading on a D40 BCM would actually be a fault indication**, not a confirmation — it would mean one of the two real terminators had gone open, leaving only one in circuit. That inversion is worth stating plainly because it is the kind of thing that gets mis-copied: if you measure ~120 Ω across M18-39/40 with the BCM unplugged, you have lost a terminator, and the BCM is not the suspect. **[H]** for the specs and the FSM wording; **[M]** for the "would indicate a lost terminator" inference, which follows from the arithmetic but is not something the FSM says.

For the bus-level material — bit rate, ID widths, DLC pin map, the 2-second DTC threshold, the Mexico 94/86 exception — see the CAN document §1 and §6. None of it changes for the BCM.

### 3.4 What the BCM sends and receives on the bus

The FSM's CAN communication signal chart (LAN-54/55, transcribed in full in the CAN document §7) lists the BCM as **transmitter** of: door switch, turn indicator, front fog light request, high beam request, horn chirp, daytime running light request, front wiper request, low beam request, position light request, rear window defogger switch, sleep/wake-up, theft warning horn request, ignition switch, and stop lamp switch. As **receiver** it takes engine speed, engine status and the ASCD/lamp signals from the ECM, and vehicle speed, fuel level and buckle switch from the meter. **[H]** for the chart as printed.

The BCM's own **CAN DIAG SUPPORT MNTR** item list is the shortest in the whole manual — it only checks **INITIAL DIAG, TRANSMIT DIAG, ECM, IPDM E/R, METER/M&A, I-KEY** (LAN-58). That is a useful negative: the BCM's monitored receive set is *four units*, which tells you the BCM is not expected to hear from ABS, TCM, HVAC, 4WD, DIFF or STRG directly. **[H]** for the list; **[M]** for the reading, since "not monitored" and "not received" are not the same claim.

The BCM also **owns the sleep/wake handshake, and it is unambiguously the initiator of the outbound half in both states** — this is stated, not inferred:

> "**BCM receives** the sleep-ready signal (ready) from IPDM E/R and combination meter via CAN communication. **BCM transmits** the sleep wake up signal (sleep) to each unit when all of the CAN sleep conditions are fulfilled. Each unit stops the transmission of CAN communication with the sleep wake up signal." — BCS-15

> "**BCM transmits** sleep wake up signal (wake up) to each unit when any condition listed below is established, and then goes into normal mode from low power consumption mode. Each unit starts transmissions with CAN communication by receiving sleep wake up signals. Each unit transmits wake up signals to BCM with CAN communication to convey the start of CAN communication." — BCS-16

The CAN signal chart agrees independently: on the **"Sleep wake up signal"** row, **BCM is marked T (transmit)** and **IPDM-E and M&A are marked R (receive)**. **[H]** (LAN-55; verified against the rendered table because the text extraction scrambles the column alignment — header centres BCM x≈387, M&A x≈450, IPDM-E x≈543; row carries T at 387 and R at 449 and 543).

**The Frontier and the Titan agree: on both platforms the BCM is the sole transmitter of the sleep/wake signal, and the IPDM E/R is a receiver.** This is worth stating explicitly because it is the sort of thing that gets mis-remembered in either direction — I initially had it backwards for the Titan myself, on relayed information, and had to check. **[H]** on both sides, verified independently (below).

I verified the Titan half directly against the **2017 Titan A61 FSM (SM17EA0A61U0)** rather than taking it on relay, and the Titan charts are actually *stronger* evidence than the Frontier's because they split the signal into two rows. Column pitch is **17.4 pt** with the header at x = 179.1, so column *n* sits at 179.1 + 17.4n; every mark below was mapped by that arithmetic, not by eyeballing:

- **LAN-78, full 22-module chart** — header order `ECM | 4WD | ABS | IPDM-E | TCM | ADP | STRG | A-BAG | CGW | ICC | M&A | AV | TCU | TPMS | HVAC | PTC | BCM | RDR-R | RDR-L | AVM | DIFF | SONAR`; the **"Sleep wake up signal"** row (PyMuPDF y = 547.1) carries **six** marks — `R` at x = 202.8, 237.6, 272.5, 324.7, 356.5/359.6 and **`T` at 465.1**, which are columns 1, 3, 5, 8, 10 and **16** = 4WD, IPDM-E, ADP, CGW, M&A and **BCM**. **[H]**
- **LAN-76, the "Sleep-ready signal" row** (PyMuPDF y = 327.1) carries **exactly two** marks — **`T` at x = 237.6 (column 3 = IPDM-E)** and **`R` at x = 465.1 (column 16 = BCM)**. **[H]**

**So the ready signal is IPDM E/R → BCM, a single transmitter.** I previously wrote that 4WD, IPDM-E *and* M&A all transmit ready, and that was wrong — see the method note below for how I got it wrong. **[H]** for the corrected reading.

That second row is the important one, because **it is exactly the direction the Frontier states in prose and does not tabulate.** On the Titan the IPDM E/R *transmits* the sleep-**ready** signal and the BCM *receives* it; the BCM then *transmits* the sleep/wake signal and the IPDM E/R *receives* that. That is the same two-way handshake BCS-15 describes — "BCM receives the sleep-ready signal (ready) from IPDM E/R and combination meter… BCM transmits the sleep wake up signal (sleep)" — with the Titan publishing it as a matrix instead of a paragraph. The Frontier chart (LAN-55) shows only the wake half; the ready half exists only as that BCS-15 sentence. **[H]**

**One discrepancy between the two documents that I could not resolve, and am recording rather than papering over.** Frontier BCS-15 names **two** ready sources — "IPDM E/R **and combination meter**". The Titan's ready row tabulates **one**: IPDM-E transmits, and M&A is a *wake receiver*, not a ready transmitter. Two readings are possible and I cannot distinguish them from the documents:

- **Real difference** — the D40's meter participates in the ready handshake and the Titan's does not. **[L]** — the Frontier chart never tabulates the ready row at all, so there is nothing to cross-check BCS-15's prose against.
- **Tabulation choice** — the Titan's M&A *does* send ready and the chart simply does not list it, or the meter's ready is carried on a row other than the one named "Sleep-ready". **[M]** — this is the reading I lean toward, because BCS-15's two-source sentence is explicit and the Titan chart is a summary matrix.

**Recorded as unverified.** The safe statement is that both platforms run a ready→sleep/wake handshake with the BCM as the wake transmitter, and that the *number of ready sources* differs between the Frontier's prose and the Titan's table. **[H]** for each document's own content; **unverified** for which is functionally correct.

**Method note — this produced a real error in the first version of this section, twice over, and both failure modes are worth writing down.** The Titan LAN section is a 1,618-page PDF whose wide charts defeat *two* successive techniques:

1. **The text layer is lossy.** It collapses runs of empty cells, so a naive read of the wake row yields a bare `R R R R R T` with no reliable column mapping — the ADP and CGW columns vanish entirely.
2. **A wide y-band silently merges adjacent rows.** Switching to rendered word coordinates fixes the column problem but not this one. On LAN-76 the three rows around the target sit at **y = 311.7, 327.1 and 342.6** (PyMuPDF, top-left origin) — a pitch of only **~15.4 pt** — so a band tolerance of `abs(y - y0) <= 20` picks up marks belonging to two *other* signals and blends them into the row you asked about. That is exactly what happened: my first pass sampled `540 < y < 570` on LAN-78 and got a correct six-mark wake row, then sampled a ±17 pt band on the ready row and reported **three** transmitters. The tight read shows **two**. The three spurious marks mapped to 4WD, IPDM-E and ADP; the 4WD and ADP ones were neighbouring rows' marks that fell inside the band.

**A further trap, because it bit during the correction itself: y-coordinates are extractor- and origin-dependent.** PyMuPDF reports a top-left origin and gives each glyph's **top edge**; pdfminer reports from the bottom-left and gives the **bottom edge** of the same box. The same row therefore has two different y-values depending on the tool. On LAN-76 the Sleep-ready row reads **y = 327.1** in PyMuPDF and **y = 455.4** in a pdfminer bottom-origin extract, and the two convert exactly:

> `792 − 455.4 = 336.6`, against a PyMuPDF top edge of `327.1` → **offset 9.5 pt**

That 9.5 pt is not a fudge factor — it is **the glyph box height**, which on this page is 9.4 pt (measured: the label and both marks all have boxes of `327.1 → 336.6`). The same 9.5 pt offset holds on the wake row (`792 − 235.4 = 556.6` vs `547.1`), so the two independent readings of this chart are **cross-validated rather than merely consistent**: one tool measured the top edge, the other the bottom edge, and they agree to within a tenth of a point once the box height is accounted for. That is a stronger confirmation of the two-mark ready row than either reading alone.

The practical rule: **state the tool and the origin with any coordinates you quote**, or better, derive them fresh in the tool you are using rather than copying a value from a note. Quoting one tool's y alongside another's without the convention produces numbers that look irreconcilable when they are in fact exact. The raw y-values are not portable; the *finding* is.

**The rule that works: read the row label's own y first, then sample with `abs(y - y0) <= 3`.** At that tolerance the ready row returns exactly `Sleep-ready signal`, `T` at 235.0 and `R` at 462.1, and nothing else. Every mark in this section has been re-verified that way. Note also that some rows in these charts carry **no text label at all** in the extracted layer — the marks are present but the label is a graphic — so a label-free row found by band-sampling is a strong signal that you have caught a neighbour rather than the row you wanted.

With the column pitch known (17.4 pt, header at x = 179.1), mapping is then pure arithmetic — column *n* = 179.1 + 17.4n — which is how 465.1 resolves to column 16 = BCM rather than to PTC at 440 or RDR-R at 476. The same three-part discipline (label y, ±3 band, pitch arithmetic) applies to every wide CAN signal chart in both manuals, including the Frontier's LAN-54/55.
Two limits on that claim, stated so it is not over-read. First, this describes **who emits the CAN signal**, not which module first *senses* the wake trigger — the BCM's own trigger list (ignition ACC/ON, brake pressed, any door, lighting switch to 1ST/PASS, hazard, RKE receiver) is all BCM-local hardware, which is consistent with the BCM being the originator, but the FSM does not say in as many words that no other module can start the sequence. **[M]** for that. Second, the wake-up text also says "each unit transmits wake up signals to BCM … to convey the start of CAN communication" — so units do transmit something *back*; that is an acknowledgement, not an initiation. **[H]** for the sentence, **[M]** for the acknowledgement reading.

If you are debugging a parasitic drain or a bus that goes silent, this is the state machine to understand, and it is entirely a BCM function.

---

## 4. Power and ground

### 4.1 The four feeds

The FSM publishes this as a single table in both BCS-33 and SEC-26, identically. **This is the complete feed list** — there is no fifth feed:

| Terminal | Signal name | Protection | Condition for battery voltage | Confidence |
|---|---|---|---|---|
| **M18-11** | Ignition ACC or ON | **fuse 4 (10 A)** | ignition switch ACC or ON | **[H]** |
| **M18-38** | Ignition ON or START | **fuse 1 (10 A)** | ignition switch ON or START | **[H]** |
| **M20-57** | Battery power supply | **fuse 21 (10 A)** | ignition OFF (i.e. hot at all times) | **[H]** |
| **M20-70** | Battery power supply | **fusible link G (50 A)** | ignition OFF (hot at all times) | **[H]** |

All four fuses/link live in the **fuse block (J/B)** in the cabin, not the IPDM E/R. **[H]** (SEC-26 wiring diagram, which shows fuses 1, 19 and 21 all in the J/B at connectors M3/M4).

**Two always-hot feeds, one 10 A and one 50 A, is the thing to notice.** The 10 A on M20-57 is BCM logic and keep-alive; the **50 A fusible link G on M20-70 is the body power bus** — it is the feed that the BCM distributes onward (windows, locks, lamps). They are separately protected for a reason: a window motor stall should not take out the module's memory. **[H]** for the two feeds and their ratings; **[M]** for the functional split, which is my reading of why a 50 A link lands on a module rather than a distribution block.

### 4.2 Ground

**One ground: M20-67, wire colour B (black), to body ground M57.** **[H]** (BCS-34 continuity check "M20 67 → Ground, Yes"; PG ground-distribution table "M57 — Body ground").

M57 is the same ground point the NATS antenna amplifier uses (SEC-72). **[H]** That shared ground is a real diagnostic fact: a corroded M57 takes out the immobilizer and the BCM together, and presents as a no-start with B2190. **[M]** for that failure mode — it is the obvious consequence of the shared point, not something the FSM states.

There is **no second BCM ground** in the tables. If you are bench-testing a BCM, one ground is all it needs. **[H]** for "only one listed".

### 4.3 Outputs that are really power rails

Two terminals are not signals but switched supplies, and they are easy to mistake for feeds when reading a pinout:

| Terminal | Function | Behaviour | Confidence |
|---|---|---|---|
| **M20-68** (O on King Cab, SB on Crew Cab) | Power window supply, **RAP** (retained accessory power) | battery voltage with ignition ON and for **45 s** after OFF; 0 V after that, or immediately if a front door opens | **[H]** BCS-46 |
| **M20-69** | Power window supply, **BAT** | battery voltage, ignition OFF | **[H]** BCS-46 |
| **M19-56** | Battery saver output | battery voltage; drops to 0 V **10 minutes** after ignition OFF | **[H]** BCS-45 |

The RAP timeout is configurable: **MODE1 45 s (default), MODE2 off, MODE3 2 min**, via CONSULT WORK SUPPORT "RETAINED PWR SET". **[H]** (BCS-28). The room-lamp battery saver is likewise **MODE1 10 min (default) / MODE2 60 min**. **[H]** (BCS-27).

### 4.4 The internal circuit breaker

The BCM contains a **self-resetting circuit breaker** for the window and moonroof circuits: "when current is 30 A, the circuit is broken within 8 to 20 seconds", resetting when it cools. **[H]** (PG-8, "Circuit Breaker (Built Into BCM)"). This is a genuine oddity of the design — the breaker is *inside* the module, so a dead window circuit with good fuses points at the BCM itself. There is a separate **external PTC thermistor** for power seats and moonroof. **[H]** (PG-8).

---

## 5. Key and immobilizer connections

### 5.1 The BCM *is* the NATS control unit

The FSM's component-description table is explicit: the BCM "verifies the received signal from the ignition key ID, then informs ECM whether to allow engine start", while the ECM is the unit that "prevents the engine from starting if the ID is not registered". **[H]** (SEC-10). The key↔BCM link is RF via the antenna amplifier; the BCM↔ECM link is CAN. **[H]** (SEC-8 input/output chart: NATS antenna amp → key ID → BCM → "security indicator lamp, starter request" → ECM).

**So the BCM, not the ECM, is the unit that holds the key list.** Replacing a BCM therefore erases every key, and every key must be re-registered. See §7.

### 5.2 NATS antenna amplifier — the wiring

Connector **M21**, four terminals, mounted on the ignition key cylinder (view with cluster lid A removed). **[H]** (SEC-9 component location; SEC-79 removal procedure).

| M21 terminal | Function | Measured behaviour | BCM terminal | Confidence |
|---|---|---|---|---|
| **1** | Power supply | battery voltage, ignition ON | — (fed from **fuse 19, 10 A**, J/B) | **[H]** SEC-19 step 3 |
| **2** | Signal line 1 | see below | **M18-21** (GR) | **[H]** SEC-19 step 5; BCS-43 |
| **3** | Ground | continuity to ground | — (ground point **M57**) | **[H]** SEC-19 step 4 |
| **4** | Signal line 2 | see below | **M18-25** (BR) | **[H]** SEC-20 step 6; BCS-43 |

**The signal-line behaviour is the diagnostic gold in this section**, and it is the same on both lines:

> Before inserting the key: **battery voltage**. After inserting the key: **the tester pointer moves for approximately 30 seconds, then returns to battery voltage.** Just after turning the ignition switch ON: **the pointer moves for approximately 1 second, then returns to battery voltage.**

**[H]** (SEC-19 and SEC-20, both tables). That is an **analogue meter** test — the FSM says so explicitly ("with analog tester") — because the signal is a brief burst of pulses that a digital meter will average into nonsense. If you probe M21-2 or M21-4 with a DMM you will see "about 12 V" in every key state and conclude the circuit is fine. **Use a scope or an analogue meter.** **[H]** for the FSM's requirement of an analogue tester; **[M]** for the "a DMM will mislead you" consequence.

The 30-second pulse train after key insertion is the antenna amp's challenge to the transponder; the 1-second burst at ignition ON is the verification exchange with the BCM. **[L]** for that interpretation — the FSM gives the timing but not the protocol, and I am not going to pretend to know the frame format.

### 5.3 Key switch (key inserted)

**M18-37**, wire **B**, from the **key switch M27** on the ignition cylinder. **Battery voltage when the key is inserted, 0 V when removed.** **[H]** (BCS-44; DLK-42 diagnosis procedure, which also confirms the switch itself is a simple 2-terminal make/break: continuity 1-2 when inserted).

This is a *separate* circuit from the antenna amp — it is a mechanical plunger, not RF. It exists so the BCM knows a key is physically present before it energises the antenna. **[H]** for the circuit; **[M]** for the "before it energises" sequencing, which is the only sensible reading but is not spelled out.

### 5.4 Security indicator lamp

The lamp is **inside the combination meter**, not a separate LED, and the BCM drives it on the low side:

| Path | Detail | Confidence |
|---|---|---|
| BCM drive | **M18-23**, wire **G**, "Security indicator lamp / Output" | **[H]** BCS-43 |
| Meter side | **M24-39** ← BCM M18-23, continuity should exist | **[H]** SEC-33 |
| Meter power | **M24-3** ← **fuse 19 (10 A)**, J/B | **[H]** SEC-32/33 |
| Behaviour, ignition OFF | "Goes OFF → illuminates (every 2.4 seconds)" — i.e. the slow NATS blink | **[H]** BCS-43 |
| Behaviour, key in, ignition OFF | "Always flashes with ignition key in the OFF position" | **[H]** SEC-9 |

**The 2.4-second blink is the single most useful immobilizer symptom in the whole system.** Solid-on at ignition ON means a NATS fault (the FSM: "If system detects malfunction, security indicator illuminates when ignition switch is turned to ON"); blinking at 2.4 s with the key out means the system is armed and healthy. **[H]** (SEC-8, BCS-43). NTB03-031 adds the field rule: "If a vehicle will not start and the Dash Security Lamp is ON solid, it is possible that the ignition keys were not properly registered into the vehicle's BCM." **[H]**

The lamp is testable without dismantling anything: CONSULT → BCM → THEFT ALM → ACTIVE TEST → **THEFT IND** (off/on). **[H]** (BCS-27).

### 5.5 Key limit, and the registration semantics

**Five keys maximum.** **[H]** (SEC-8: "ignition key ID or mechanical key ID can be registered for up to 5 keys"; the owner's manual repeats it: "As many as five NISSAN Vehicle Immobilizer System keys can be used with one vehicle"). The ECM report §3.6 already covers this; the point to add here is *why* it is five and not a larger number — the BCM's key table is a fixed-size record set, and registration is **destructive**:

> "The key registration is a procedure that erases the current NATS ID once, and then re-registers a new ID. Therefore the registered key is necessary for this procedure. Before starting the registration operation collect all registered Keys from the customer." — SEC-9

So adding a sixth key is not possible, and adding a *second* key requires presenting every existing key at the same session or the absent ones stop working. **[H]** (SEC-9; owner's manual: "the registration process will erase the memory of all key codes previously registered").

### 5.6 Parts that force NATS registration

The FSM lists six, and the list is longer than most people expect:

**BCM · ECM · IPDM E/R · ignition key · NATS antenna amp. · combination meter** — "It is necessary to perform NATS ID registration when replacing any of the following part. If it's not (or fail to do so), the electrical system may not operate properly." **[H]** (SEC-9, "Maintenance information").

Two entries there are surprising and worth calling out:

- **Combination meter.** Replacing the cluster requires NATS registration. This is not obvious from the wiring (the meter only carries the indicator lamp), so it must be that the meter holds a NATS-participating record. **[H]** that the FSM says it; **unverified** as to *what* the meter stores.
- **IPDM E/R.** Also on the list, though the ECM report §3.6 assessed IPDM as "a power/relay participant, not an immobilizer participant" **[M]**. The FSM's maintenance list contradicts that slightly. I would now rate the IPDM as **a NATS participant of unknown role** — the maintenance list is authoritative that it must be registered. **[H]** for the requirement, **unverified** for the mechanism. This is a correction to the sibling document's assessment and should be reconciled when the parent consolidates.

There is one exemption: **"Initialization is not necessary when only the NATS antenna amp. is replaced with a new one."** **[H]** (SEC-79). So the amp is on the maintenance list but does not need initialisation — it is on the list because a *misinstalled* amp produces "LOCK MODE" or "CHAIN OF IMMU-KEY". **[H]** (SEC-79).

### 5.7 LOCK MODE — the anti-brute-force counter

This is the one piece of immobilizer behaviour that reads as security design rather than repair, and it is worth documenting precisely because it explains a very common "the truck is bricked" report:

> **P1610 LOCK MODE** — "When the starting operation is carried out five or more times consecutively under the following conditions, NATS will shift to the mode which prevents the engine from being started. • Unregistered mechanical key • BCM or ECM's malfunctioning."

**[H]** (SEC-25). Five consecutive failed starts and the system latches. The published recovery is not a bypass — it is: fix the underlying DTC, **erase the DTCs with CONSULT**, then verify a registered key starts the engine. **[H]** (SEC-25 diagnosis procedure). There is no published timer-based self-clear, and the FSM does not describe one; **unverified** whether the latch survives a battery disconnect.

That is as far as I will take it. The recovery path is the documented one, and it runs through CONSULT.

### 5.8 Steering lock

The steering lock is a **separate mechanical/electrical unit** on the column, held by **tamper-resistant self-shear screws that must not be reused**, and the FSM's exploded view lists the **NATS antenna amp. as "(if equipped)"** on the same assembly. **[H]** (DLK-145).

That "(if equipped)" is a genuine oddity on a US truck, where the antenna amp is standard on every NATS-equipped vehicle. The most likely explanation is that the drawing is shared with a market variant that has no immobilizer. **[L]** — flagged, not resolved.

One cross-reference worth making: the FSM's CAN symptom table for a **CAN-H/CAN-L short** includes, under BCM, "**The steering lock does not release** (if an error or malfunction occurs while turning the ignition switch OFF)". **[H]** (LAN-9). So a bus fault can present as a steering lock that will not release, which sends people to the column when the problem is the harness.

---

## 6. Intelligent Key vs mechanical key

**Short answer: a 2017 US/Canada Frontier D40 has no Intelligent Key. Every one is a mechanical key with a transponder.** **[H]**

Evidence, strongest first:

1. **The FSM's configuration list has no I-KEY item.** The 2016/2017 manual's manual-setting list is exactly five rows — **KEYLESS ENTRY, AUTO LIGHT, DTRL, THEFT ALARM, AUTO DOOR UNLOCK TIMING (A/T ⇔ M/T)** — with no Intelligent Key row at all. **[H]** (BCS-5). Compare the **2010** FSM, whose list is six rows and includes "**I-KEY | WITHOUT**" — a *fixed* value, not a choice. **[H]** ([2010 Frontier BCS.pdf](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2010%20Frontier%20D40%20Service%20Manual%20USDM%20(SM0E-1D40U0)/BCS.pdf), CONFIGURATION list). By 2016 even the fixed row is gone: the option does not exist on this platform.
2. **Nissan's own 2017 specification sheet** lists "Remote Keyless Entry (RKE)" as the convenience feature on SV and above, with **no push-button start and no Intelligent Key anywhere in the table**, across all eight trim/drivetrain combinations. **[H]** ([Nissan 2017 Frontier specifications](https://usa.nissannews.com/en-US/releases/us-2017-nissan-frontier-specifications)).
3. **The 2017 owner's manual** describes a conventional key cylinder with LOCK/OFF/ACC/ON/START positions and a "push the key in to go from ACC to LOCK" manual-transmission note — the signature of a mechanical ignition switch. It refers to "Keyless entry **Without Intelligent Key system** (See remote keyless entry system)", i.e. the manual explicitly files this vehicle in the non-I-KEY branch. **[H]** ([2017 Frontier owner's manual](https://www.nissanusa.com/content/dam/Nissan/us/manuals-and-guides/frontier/2017/2017-Nissan-Frontier-owner-manual.pdf)).
4. **The wiring has no I-KEY unit.** There is no Intelligent Key control unit, no door request switches, no push-button start in the BCS or SEC connector lists; the only key-related hardware is the antenna amp (M21), key switch (M27) and RKE receiver (M120). **[H]** (SEC-9, BCS-9, DLK-49).
5. **The CAN layer treats I-KEY as absent**: the BCM's own CAN diag monitor lists I-KEY, and the FSM's standing note on that screen is that "UNKWN is indicated even though the item is not used in the trouble diagnosis" — i.e. it is a template row for a unit this vehicle does not have. **[H]** (LAN-24 note, LAN-58).

**So: does the BCM hardware differ between I-KEY and mechanical-key trucks?** On this platform the question is moot — there is no I-KEY variant to differ from. But the underlying answer for the family is **yes, it would**: the BCM is configured, not hard-strapped, for key type. The 2024 Frontier Hardbody config list makes it explicit with an "**INTELLIGENT KEY TYPE: Half ↔ Full**" row (Half = without door request switches, Full = with). **[H]** ([2024 Frontier BCS configuration list](https://alloemmanuals.com/manual/Nissan-Datsun/2024/Frontier%20Hardbody%20Edition/Repair%20and%20Diagnosis/Electrical/Motors%2C%20Switches%2C%20Relays/Body%20Control%20System/Basic%20Inspection/Inspection%20And%20Adjustment/Configuration%20(BCM)/Configuration%20List)). That is a later generation, but it is direct evidence that Nissan implements key type as a configuration bit rather than different silicon.

**One caveat, stated honestly.** Two FSM sentences mention Intelligent Key in the context of this vehicle:

- BCS-56, installation caution: "For initialization and registration of Intelligent Key, refer to CONSULT Immobilizer mode…"
- The BCM CONSULT application table lists an **IMMU** sub-system alongside the others. **[H]** (BCS-19, SEC-14).

Both are **inherited boilerplate** — the same paragraphs appear in manuals for vehicles that do have I-KEY. **[M]** for that assessment; the alternative (that some US 2017 Frontier had I-KEY) is contradicted by the specification sheet, the owner's manual, the configuration list and the wiring. If the parent wants certainty, the VIN-level check is the trim: S/SV/Desert Runner/PRO-4X/SL, none of which offered it. **[H]** for the trim list ([Edmunds 2017 Frontier trims](https://www.edmunds.com/nissan/frontier/2017/trims/)).

---

## 7. Configuration — what "WRITE CONFIGURATION" actually is on a 2016/2017

### 7.1 The naming changed, and this trips people up

The brief asks about "WRITE CONFIGURATION". That is the **2010-2011 era** wording. From roughly 2012 the FSM renamed the three operations, and the 2016/2017 manual uses:

| 2016/2017 name | What it does | 2010/2011 equivalent |
|---|---|---|
| **"Before Replace ECU"** | reads the current BCM's vehicle configuration and saves it | READ CONFIGURATION |
| **"After Replace ECU"** | writes configuration by manual selection | WRITE CONFIGURATION — Manual setting |
| **"Select Saved Data List"** | writes configuration from the saved file | WRITE CONFIGURATION — Config file |
| **"Manual Configuration"** | a further manual path, named in the notes | — |

**[H]** (BCS-3, BCS-4). The old term survives in exactly two places in the 2016 manual — the removal/installation cautions ("Be sure to perform **'WRITE CONFIGURATION'** when replacing BCM", BCS-56) and the Nissan technical bulletin NTB12-054, which still says "Write Configuration MUST then be performed". **[H]** So both names refer to the same operation, and a technician told to "write configuration" on a 2017 truck will find a menu that says "After Replace ECU". Worth knowing before you go looking for a menu item that is not there.

### 7.2 The configuration list — five items

| Item | Values | Confidence |
|---|---|---|
| KEYLESS ENTRY | WITH ⇔ WITHOUT | **[H]** BCS-5 |
| AUTO LIGHT | WITH ⇔ WITHOUT | **[H]** |
| DTRL | WITH ⇔ WITHOUT | **[H]** |
| THEFT ALARM | WITH ⇔ WITHOUT | **[H]** |
| AUTO DOOR UNLOCK TIMING | A/T ⇔ M/T | **[H]** |

"⇔: Items which confirm vehicle specifications" — i.e. these are the *manually settable* ones; everything else is auto-set from the model selection and is **not visible or confirmable** in CONSULT III plus. **[H]** (BCS-5; NTB12-054: "Auto settings are not visible in CONSULT III plus and it is not possible to confirm these settings").

**That last point is the crux of the whole section**, and it is why the procedure insists on pressing OK even when nothing needs changing:

> "Make sure to select 'Next', confirm each setting value and press 'OK' **even if the indicated configuration of brand new BCM is same as the desirable configuration**. If not, configuration which is set automatically by selecting vehicle model can not be memorized." — BCS-5

**[H]** NTB12-054 says the same thing as a field instruction: "'Write Configuration' MUST then be performed and OK selected, even if there are not any options listed."

### 7.3 What breaks if you skip it, or get it wrong

The FSM is unusually blunt, in four separate places:

- "Vehicle specification needs to be written with CONSULT **because it is not written after replacing BCM**." **[H]** (BCS-4)
- "If you set incorrect 'After Replace ECU', **incidents might occur**." **[H]** (BCS-3, BCS-4)
- "ECU control **may not operate normally** if the setting is not correct." **[H]** (BCS-5)
- "Be sure to perform 'WRITE CONFIGURATION' when replacing BCM." **[H]** (BCS-56)

Beyond that the FSM does not enumerate symptoms, so here is what is defensible and what is not:

| Consequence | Confidence |
|---|---|
| The module will not have memorised its auto-set items, so model-dependent behaviour is undefined | **[H]** — directly implied by BCS-5's "cannot be memorized" |
| Keyless entry, auto lights, DTRL or theft alarm will behave per the wrong setting if the manual items are set wrong | **[H]** — the items are exactly those functions |
| A wrong **A/T vs M/T** setting in "AUTO DOOR UNLOCK TIMING" mis-times the auto-unlock | **[M]** — the item is named, the symptom is not |
| **The engine will not start**, because NATS initialisation is a separate mandatory step in the same procedure | **[H]** — see below; this is the big one |
| A specific list of other symptoms | **unverified** — the FSM does not publish one |

**Configuration alone does not immobilise the truck; failing NATS initialisation does.** They are steps 3 and 4 of the same four-step procedure, and the FSM treats them as independent obligations:

> "When replacing BCM, perform the system initialization (NATS)." **[H]** (BCS-3)
> "When replacing BCM, you must perform 'After Replace ECU' with CONSULT … When replacing BCM, perform the system initialization (NATS)." **[H]** (BCS-3)
> "Initialize NVIS by CONSULT." **[H]** (BCS-32, U1010 procedure)

And the field rule from NTB03-031: "When a NATS ignition key is replaced, a new key added, or the **BCM is replaced**, the Control Unit (C/U) Initialization and Key Registration **MUST BE PERFORMED or THE ENGINE WILL NOT START**." **[H]**

### 7.4 The complete swap procedure

Reconstructed from BCS-3 and BCS-4, in the FSM's own order:

1. **Before Replace ECU** — save or print the current vehicle specification. If this is impossible (dead BCM), skip to step 3 and use After Replace ECU / Manual Configuration. **[H]**
2. Replace the BCM. **[H]**
3. **Write the specification** — Select Saved Data List (if step 1 was done) or After Replace ECU / Manual Configuration. Press **Next**, confirm each value, press **OK**, then **End**. **[H]**
4. **Register ignition keys** (immobilizer initialisation via CONSULT Immobilizer mode) — *if the vehicle has remote keyless entry*. **[H]**
5. **Register keyfob ID** — DLK-60, "ID Code Entry Procedure". **[H]**
6. **Operation check** — confirm each BCM-controlled function works. **[H]**
7. If the vehicle has **no** remote keyless entry, the path is step 4 → step 6 (mechanical keys only). **[H]** (BCS-3: ">> GO TO 4 (with remote keyless entry system). >> GO TO 6 (without remote keyless entry system)")

Plus two cautions that are easy to miss:

- "**Never** perform 'Select Saved Data List' or 'After Replace ECU' except for new BCM." **[H]** (BCS-4). You cannot use this path to re-configure a used module.
- "When replacing BCM, if new BCM does not come with keyfobs attached, **all existing keyfobs must be re-registered**." **[H]** (BCS-56)

That second one is the practical reason a used BCM is a bad buy: even with correct configuration and NATS initialisation, every fob in the customer's possession has to be re-paired, and the keyfob ID entry procedure (DLK-59/60) has a "without CONSULT" variant only for the specific case of *adding* a fob to a known-good system. **[H]** (DLK-59, DLK-60).

### 7.5 Related non-configuration modes that look like faults

Two factory modes are BCM-owned and will confuse a diagnosis if you do not know about them:

- **Shipping mode** — set at the factory, inhibits BCM functions and **stops control units detecting DTCs**; remote keyless entry does not work. Cancelled by pressing in the extended storage switch, ignition ON, ignition OFF, wait 2 s. **[H]** (BCS-6, BCS-17, BCS-54)
- **Transit mode** — turn indicators illuminate for **1 minute** when ignition goes OFF→ON; disables remote door lock, panic and anti-theft alarm. Cancelled by holding the wiper to HI **and** the left turn signal for 2 s with ignition OFF, then checking the indicators stay off. **It can only be cancelled, never re-activated.** **[H]** (BCS-7, BCS-17, BCS-54)

A truck delivered from a dealer that will not respond to its fob is far more likely to be in transit mode than to have a fault. **[H]** for the modes; **[M]** for that diagnostic ranking.

---

## 8. BCM-related DTCs

The FSM's BCM DTC index (BCS-47/48) is reproduced below, with the fail-safe column, which is the part people miss.

| DTC | CONSULT display | Detection condition | Fail-safe | Confidence |
|---|---|---|---|---|
| **U1000** | CAN COMM CIRCUIT | "BCM cannot communicate CAN communication signal continuously for **2 seconds or more**" | **Inhibits engine cranking** | **[H]** BCS-31, BCS-46 |
| **U1010** | CONTROL UNIT (CAN) | "BCM detected internal CAN communication circuit malfunction" | — (replace BCM) | **[H]** BCS-32 |
| **B2190 / P1614** | NATS ANTENNA AMP | "Inactive communication between NATS antenna amp. and BCM" | — | **[H]** SEC-18 |
| **B2191 / P1615** | DIFFERENCE OF KEY | "The ID verification results between BCM and mechanical key are NG. The registration is necessary." | — | **[H]** SEC-21 |
| **B2192 / P1611** | ID DISCORD BCM-ECM | "The ID verification results between BCM and ECM are NG. The registration is necessary." | — | **[H]** SEC-22 |
| **B2193 / P1612** | CHAIN OF BCM-ECM | "Inactive communication between ECM and BCM" — possible cause: **CAN line open or short** | — | **[H]** SEC-24 |
| **P1610** | LOCK MODE | five consecutive failed starts with an unregistered key, or BCM/ECM malfunction | — (no start) | **[H]** SEC-25 |
| **C1704-C1707** | LOW PRESSURE FL/FR/RR/RL | TPMS low pressure | low-pressure lamp ON | **[H]** BCS-47 |
| **C1708-C1711** | [NO DATA] FL/FR/RR/RL | no signal from transmitter | lamp ON | **[H]** |
| **C1712-C1715** | [CHECKSUM ERR] | transmitter checksum bad | lamp ON | **[H]** |
| **C1716-C1719** | [PRESSDATA ERR] | pressure payload bad | lamp ON | **[H]** |
| **C1720-C1723** | [CODE ERR] | transmitter code invalid | lamp ON | **[H]** |
| **C1724-C1727** | [BATT VOLT LOW] | transmitter battery low | lamp ON | **[H]** |
| **C1729** | VHCL SPEED SIG ERR | — | lamp ON | **[H]** |
| **C1735** | IGNITION SIGNAL | — | lamp ON | **[H]** |

**Three things in that table deserve emphasis.**

1. **U1000 on a BCM inhibits engine cranking.** This is the one fail-safe in the BCM's list, and it means a BCM that cannot hear the bus will refuse to let the truck start — not "degrade gracefully". **[H]** (BCS-46). A no-crank with U1000 in the BCM is a bus fault, not a starter fault.
2. **B2193 is a wiring code, not a security code.** "CHAIN OF BCM-ECM — Inactive communication between ECM and BCM" with possible cause "The CAN communication line is open or short". So the immobilizer DTC family includes a plain CAN continuity fault wearing a security name. **[H]** (SEC-24). Anyone chasing B2193 as a key problem is chasing the wrong thing.
3. **B2192 and B2193 both carry the instruction to resolve U1000 and U1010 first.** "If DTC B2192 is displayed with DTC U1000, first perform the trouble diagnosis for DTC U1000." **[H]** (SEC-22, SEC-24). The DTC priority chart confirms the ordering: **priority 1 = U1000; priority 2 = B2190/B2191/B2192/B2193; priority 3 = C1729/C1735; priority 4 = the TPMS set.** **[H]** (BCS-46).

**On the ECM side**, the mirror-image code is **U0140 LOST COMM (BCM)** — "When ECM is not transmitting or receiving CAN communication signal of OBD (emission-related diagnosis) from BCM for 2 seconds or more". **[H]** (LAN-60). The CAN document §6 has the full U-series table and the 2-second threshold analysis; this document does not restate it.

---

## 9. Complete BCM connector pinout, with wire colours

Transcribed from the FSM physical-values tables at **BCS-42 through BCS-46**, cross-checked against the SEC-38 through SEC-40 duplicate. Wire colours are the FSM's own abbreviations. **All rows [H] as printed.** Where a terminal's reference value is a waveform or a "pointer moves" note rather than a voltage, the table says so.

### 9.1 M18 (terminals 1-40)

| Pin | Wire | Function | I/O | Reference value | Confidence |
|---|---|---|---|---|---|
| 1 | BR | Ignition keyhole illumination | Out | battery V when door locked; 0 V when unlocked | **[H]** |
| 2 | P | Combination switch **input 5** ⚠ | In | wiper dial position 4, lighting/turn/wiper off | **[H]** |
| 3 | SB | Combination switch **input 4** ⚠ | In | as above | **[H]** |
| 4 | V | Combination switch **input 3** ⚠ | In | as above | **[H]** |
| 5 | L | Combination switch **input 2** ⚠ | In | as above | **[H]** |
| 6 | R | Combination switch **input 1** ⚠ | In | as above | **[H]** |
| 7 | GR | Front door lock assy LH (key cylinder switch) **unlock** | In | momentary **1.5 V** when turned; 0 V closed | **[H]** |
| 8 | SB | Front door lock assy LH (key cylinder switch) **lock** | In | momentary **1.5 V** when turned; 0 V closed | **[H]** |
| 9 | LG | Brake switch | In | 0 V released; battery V pressed | **[H]** |
| 10 | — | *not listed* | — | — | **[H]** for absence |
| 11 | G/B | **Ignition switch (ACC or ON)** — feed | In | battery V at ACC/ON | **[H]** |
| 12 | LG | Front door switch RH (all); rear door switch upper/lower RH on King Cab | In | 0 V open; battery V closed | **[H]** |
| 13 | L | Rear door switch RH (Crew Cab) | In | 0 V open; battery V closed | **[H]** |
| 14 | — | *not listed* | — | — | **[H]** for absence |
| 15 | W | Tire pressure warning check connector | In | 5 V | **[H]** |
| 16, 17 | — | *not listed* | — | — | **[H]** for absence |
| 18 | BR | RKE receiver **and optical sensor** ground | Out | 0 V | **[H]** |
| 19 | V | RKE receiver power supply | Out | ignition OFF | **[H]** |
| 20 | G | RKE receiver signal | In | waveform on fob button press | **[H]** |
| 21 | GR | **NATS antenna amp.** signal 1 | In | pointer moves ~30 s after key insert, ~1 s after ignition ON | **[H]** |
| 22 | — | *not listed* | — | — | **[H]** for absence |
| 23 | G | **Security indicator lamp** (to meter M24-39) | Out | battery V → 0 V; blinks every 2.4 s | **[H]** |
| 24 | — | *not listed* | — | — | **[H]** for absence |
| 25 | BR | **NATS antenna amp.** signal 2 | In | as pin 21 | **[H]** |
| 26 | — | *not listed* | — | — | **[H]** for absence |
| 27 | W | Compressor ON signal | In | 5 V A/C off; 0 V A/C on | **[H]** |
| 28 | R | Front blower monitor | In | battery V blower off; 0 V blower on | **[H]** |
| 29 | G | Hazard switch | In | 0 V on; 5 V off | **[H]** |
| 30 | — | *not listed* | — | — | **[H]** for absence |
| 31 | GR | Cargo lamp switch | In | 0 V on; battery V off | **[H]** |
| 32 | BG | Combination switch **output 5** ⚠ | Out | wiper dial position 4 | **[H]** |
| 33 | GR | Combination switch **output 4** ⚠ | Out | as above | **[H]** |
| 34 | G | Combination switch **output 3** ⚠ | Out | as above | **[H]** |
| 35 | BR | Combination switch **output 2** ⚠ | Out | as above | **[H]** |
| 36 | LG | Combination switch **output 1** ⚠ | Out | as above | **[H]** |
| **37** | **B** | **Key switch** (key inserted, from M27) | In | **battery V key inserted; 0 V removed** | **[H]** |
| **38** | **W/R** | **Ignition switch (ON)** — feed | In | battery V | **[H]** |
| **39** | **L** | **CAN high** | — | — | **[H]** |
| **40** | **P** | **CAN low** | — | — | **[H]** |

### 9.2 M19 (terminals 41-55)

| Pin | Wire | Function | I/O | Reference value | Confidence |
|---|---|---|---|---|---|
| 41 | Y | Rear window defogger switch | In | 0 V switch on; 5 V off | **[H]** |
| 42-44 | — | *not listed* | — | — | **[H]** for absence |
| 45 | V | Lock switch | In | 0 V on (lock); battery V off | **[H]** |
| 46 | LG | Unlock switch | In | 0 V on (unlock); battery V off | **[H]** |
| 47 | GR | Front door switch LH (all); rear door switch upper/lower LH on King Cab | In | 0 V open; battery V closed | **[H]** |
| 48 | P | Rear door switch LH (Crew Cab) | In | 0 V open; battery V closed | **[H]** |
| 49 | — | *not listed* | — | — | **[H]** for absence |
| 50 | P | Cargo lamp | Out | 0 V any door open; battery V all closed | **[H]** |
| 51 | BG | Trailer turn signal (right) | Out | ON when turn right | **[H]** |
| 52 | LG | Trailer turn signal (left) | Out | ON when turn left | **[H]** |
| 53-55 | — | *not listed* | — | — | **[H]** for absence |

### 9.3 M20 (terminals 56-70)

| Pin | Wire | Function | I/O | Reference value | Confidence |
|---|---|---|---|---|---|
| 56 | R/Y | Battery saver output | Out | 0 V **10 min** after ignition OFF; battery V when on | **[H]** |
| **57** | **R/Y** | **Battery power supply — fuse 21 (10 A)** | In | battery V, ignition OFF | **[H]** |
| 58 | W | Optical sensor | In | ≥3.1 V illuminated; ≤0.6 V dark | **[H]** |
| 59 | GR | Front door lock assy LH (unlock) | Out | 0 V neutral; battery V unlock | **[H]** |
| 60 | LG | Turn signal (left) | Out | ON when turn left | **[H]** |
| 61 | G | Turn signal (right) | Out | ON when turn right | **[H]** |
| 62 | — | *not listed* | — | — | **[H]** for absence |
| 63 | BR | Interior room/map lamp | Out | 0 V any door open; battery V closed | **[H]** |
| 64 | — | *not listed* | — | — | **[H]** for absence |
| 65 | V | All door lock actuators (lock) | Out | 0 V neutral; battery V lock | **[H]** |
| 66 | L | Front door lock actuator RH + rear door lock actuators LH/RH (unlock) | Out | 0 V neutral; battery V unlock | **[H]** |
| **67** | **B** | **Ground** | — | **0 V; continuity to body ground M57** | **[H]** |
| 68 | O (King Cab) / SB (Crew Cab) | Power window supply (**RAP**) | Out | battery V ON and 45 s after OFF; then 0 V | **[H]** |
| 69 | P | Power window supply (**BAT**) | Out | battery V | **[H]** |
| **70** | **W** | **Battery power supply — fusible link G (50 A)** | In | battery V, ignition OFF | **[H]** |

### 9.4 ⚠ The combination-switch discrepancy — a real FSM inconsistency

**The FSM contradicts itself about which terminal group is input and which is output on the combination switch.** Both statements are printed:

- **Physical-values table (BCS-42, BCS-44):** terminals **2-6 are "Combination switch input 5…1"** and terminals **32-36 are "Combination switch output 5…1"**.
- **Circuit-diagnosis tables (BCS-35, BCS-36):** **INPUT 1 = M18-36, INPUT 2 = 35, INPUT 3 = 34, INPUT 4 = 33, INPUT 5 = 32** and **OUTPUT 1 = M18-6, OUTPUT 2 = 5, OUTPUT 3 = 4, OUTPUT 4 = 3, OUTPUT 5 = 2**.

The two are exact mirror images. **[H]** that both are printed as stated.

I cannot resolve which is right from the documents alone. What I can say: the **diagnostic procedures** (the ones a technician actually follows, and which carry continuity tables to the switch connector M28) use the second convention, and the wiring diagram's own labels are consistent with the procedures. So if you are probing, **follow BCS-35/36 (32-36 = inputs, 2-6 = outputs)** and treat the physical-values "input/output" column as suspect. **[M]** for that recommendation — it is a judgement about which of two contradictory statements to trust, not a documented fact.

This does not affect any CAN, power or immobilizer work. It affects only combination-switch diagnosis, where it would send you to the wrong five pins. Flagged because a pinout table with a 50 % chance of inverted direction labels is worse than no table.

### 9.5 Cross-references outside the BCM

| Connector | Unit | Relevant pins | Confidence |
|---|---|---|---|
| **M21** | NATS antenna amp. | 1 power (fuse 19), 2 signal→M18-21, 3 ground M57, 4 signal→M18-25 | **[H]** SEC-19/20, SEC-72 |
| **M27** | Key switch | 1-2 → M18-37 | **[H]** DLK-42 |
| **M24** | Combination meter | 3 power (fuse 19), 39 ← M18-23 security lamp, 11/12 CAN | **[H]** SEC-32/33, LAN-61 |
| **M120** | Remote keyless entry receiver | 1 ground, 2 signal → M18-20, 4 5 V → M18-19 | **[H]** DLK-49/50 |
| **M28** | Combination switch | 1-5 (inputs), 6-10 (outputs) → M18 36-32 / 6-2 | **[H]** BCS-35/36 |
| **M22** | Data link connector | 6 CAN-H, 14 CAN-L | **[H]** LAN-84 |
| **M167** | Joint connector-M02 | BCM branch splice onto the main line | **[H]** LAN-61, PG |
| **M57** | Body ground | BCM-67, antenna amp-3 | **[H]** BCS-34, PG, SEC-72 |

---

## 10. Practical notes for anyone working on this module

- **Reading the part number costs nothing.** CONSULT → BCM → ECU IDENTIFICATION displays it. Do this before ordering anything. **[H]** (BCS-26)
- **Bench power-up:** +12 V to **M20-57** and **M20-70**, +12 V to **M18-11** and **M18-38** to simulate ignition, ground to **M20-67**. CAN-H to **M18-39**, CAN-L to **M18-40**. **[M]** — synthesis of the pinout, not a vendor diagram. Note that a bare BCM on the bench has **no terminator of its own** (§3.3), so if you are talking to it from a single interface you must supply 120 Ω or you will get nothing back. That is a direct, non-obvious consequence of the termination finding and it will waste an afternoon otherwise. **[M]**
- **Expect silence until woken.** The BCM's sleep state machine (§3.4) will drop CAN transmission when the sleep conditions are met. Ignition, brake, a door, the lighting switch, the hazard or a fob press will wake it — and on this platform the **BCM is the unit that emits the wake signal**, not the IPDM. **[H]** (BCS-16)
- **The DLC branch can be open with no symptoms at all** — "when data link connector branch line is open, transmission and reception of CAN communication signals are not affected. Therefore, no symptoms occur." Already flagged in the CAN document §8; repeated here because the BCM branch is the neighbouring splice and the same trap applies. **[H]** (LAN-8)
- **If you are chasing a no-crank with a solid security lamp**, that is a NATS registration failure, not a starter fault — see §5.7 and §7.3. **[H]**

---

## 11. Explicit gaps

1. **No 2017-model-year D40 service manual exists in the archive I used.** The 2016 edition (Rev. Aug 2015) is the latest. Any 2017-specific wiring change is therefore invisible to this document. **[H]** for the archive contents.
2. **The combination-switch input/output labelling contradicts itself** between BCS-42/44 and BCS-35/36, and I could not resolve which is correct from the documents. §9.4.
3. **No BCM internal schematic, MCU part number, or memory map is published.** The FSM treats the module as a black box with a pinout. Anything about the BCM's processor, flash layout or key-table storage is **unverified** — the Core Auto Logic page claims "cloning supported: yes, chip level" for 2015-2020 but publishes no chip identification, and I would not treat a repair-shop marketing page as a source. **[L]** at best.
4. **What the combination meter stores that requires NATS registration is not explained** by the FSM. The requirement is stated (SEC-9); the mechanism is not. **Unverified.**
5. **What the IPDM E/R's NATS participation actually is** is likewise unexplained, and the FSM's maintenance list contradicts the ECM report's assessment that the IPDM is "a power/relay participant, not an immobilizer participant". This needs reconciling — see §5.6. **[H]** for the contradiction.
6. **The NATS signal-line protocol is not published.** The FSM gives timings (30 s after key insert, 1 s at ignition ON) but no frame format, no baud, no modulation. **Unverified**, and I did not attempt to derive it.
7. **Whether P1610 LOCK MODE survives a battery disconnect** is not stated. **Unverified.**
8. **The exact symptom set from a mis-written configuration** is not enumerated. The FSM says "incidents might occur" and "may not operate normally" and stops there. §7.3 lists what is defensible and marks the rest unverified.
9. **No public CAN capture identifies which frames the BCM transmits.** The FSM gives the signal names (CAN document §7) and the capture gives 31 IDs (CAN document §4.2), and nothing joins them. Unchanged from the sibling document's gap #1.
10. **The BCM branch-line spec is given only for M18-39/40 at 54-66 Ω.** I found no separate spec for the branch harness itself, and no statement of where on the harness the branch is spliced beyond "JOINT CONNECTOR-M02 (M167)". **[H]** for the spec; **unverified** for the splice geometry.
11. **"NATS antenna amp. (if equipped)"** in the steering-lock exploded view (DLK-145) is unexplained for a US truck where the amp is standard. **[L]** reading: shared drawing with a non-immobilizer market.
12. **Whether any unit other than the BCM can *initiate* the sleep/wake sequence is not stated.** The FSM is explicit that the BCM transmits the sleep and wake signals and the IPDM E/R and combination meter answer with a "ready" (BCS-15/16, LAN-55), and all six listed wake triggers are BCM-local inputs. But it does not say in as many words that no other module can start the sequence, and the wake-up text's "each unit transmits wake up signals to BCM" leaves an acknowledgement path whose semantics are not defined. **Unverified** for the negative; the positive (BCM originates) is **[H]**.
13. ~~The D40's sleep/wake direction is the opposite of the Titan's.~~ **Resolved and withdrawn — the platforms agree on the wake half.** I had recorded the Titan as having the IPDM E/R transmit the wake signal, on relayed information rather than my own reading, and used that to claim a reversed arrow. Verified against the 2017 Titan A61 FSM directly: the Titan's full 22-module chart (**LAN-78**) marks **BCM = T** on the "Sleep wake up signal" row with 4WD, IPDM-E, ADP, CGW and M&A = R, and its separate **"Sleep-ready signal"** row (**LAN-76**) marks **IPDM-E = T** with **BCM = R**. So the BCM is the sole wake transmitter on both platforms, and the ready signal runs IPDM E/R → BCM on both. **[H]** both sides. See §3.4.
14. **The Frontier chart does not tabulate the sleep-ready direction.** LAN-55 carries only "Sleep wake up signal"; there is no "Sleep-ready signal" row anywhere in the 90-page Frontier LAN section, so the ready half of the handshake exists only as the BCS-15 prose sentence. The Titan publishes both rows. This is a documentation asymmetry, not a functional difference. **[H]**
15. **Ready-source count differs between the Frontier's prose and the Titan's table.** BCS-15 names **two** ready sources ("IPDM E/R and combination meter"); the Titan's LAN-76 ready row tabulates **one** (IPDM-E transmits, M&A is a wake receiver only). I could not determine whether this is a real functional difference or a tabulation choice. **[H]** for each document's own content; **unverified** for the reconciliation. See §3.4.
16. **Method caution for these charts, learned the hard way.** Three techniques fail on the wide CAN signal charts and the first two produced errors in earlier drafts of §3.4: (a) the **text layer** collapses runs of empty cells and drops columns; (b) a **wide y-band** merges adjacent rows, because row pitch is only ~15 pt on these pages — use the row label's own y and sample `abs(y - y0) <= 3`; (c) **y-values are not portable between extractors** — PyMuPDF gives the glyph box's top edge from a top-left origin, pdfminer its bottom edge from a bottom-left one, a difference equal to the **glyph box height** (9.4 pt on the Titan charts, giving a constant 9.5 pt offset that converts exactly). Rows that appear with marks but **no text label** are a strong sign you have caught a neighbour. Applies equally to the Frontier's LAN-54/55. **[H]**

---

## 12. Sources

1. **[2016 Frontier D40 FSM (SM16EA0D40U0), BCS section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/BCS.pdf)** — *the primary source for this document.* Supports: the M18/M19/M20 connector IDs and 40/15/15 pin counts and the 1-70 terminal layout (BCS-41); the BCM's physical location (BCS-9); the four power feeds and their fuses and the single ground (BCS-33/34); the CAN terminals 39/40 and their wire colours (BCS-44); the **BCM branch-line resistance of 54-66 Ω** (LAN-82 reference, printed in the BCS DTC procedures); the full 70-terminal physical-values table with wire colours (BCS-42-46); the configuration list, the Before/After Replace ECU procedure and the "press OK even if identical" caution (BCS-3, 4, 5); the removal/installation cautions including the surviving "WRITE CONFIGURATION" wording (BCS-56); the U1000 and U1010 DTCs and the cranking-inhibit fail-safe (BCS-31, 32, 46); the DTC priority chart (BCS-46); the TPMS DTC set (BCS-47/48); the shipping and transit modes (BCS-6, 7, 17, 54); the RAP and battery-saver work-support settings (BCS-27, 28); the combination-switch matrix and the input/output contradiction (BCS-10-12 vs BCS-35/36); the CAN sleep/wake state machine and the verbatim sleep-ready / sleep / wake-up sentences establishing the BCM as the originating node (BCS-15, BCS-16); and the internal 30 A circuit breaker reference (via PG).
2. **[2016 Frontier D40 FSM, SEC section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/SEC.pdf)** — Supports: the BCM as NATS control unit and the BCM/ECM division of responsibility (SEC-10); the five-key limit and the destructive re-registration semantics (SEC-8, SEC-9); the six parts requiring NATS registration including IPDM E/R and combination meter (SEC-9); the antenna amp exemption from initialisation (SEC-79); the NATS antenna amp connector M21 pinout and the 30 s / 1 s signal behaviour (SEC-19, SEC-20); the security indicator circuit BCM M18-23 → meter M24-39 with meter power from fuse 19 (SEC-32, SEC-33); the B2190/B2191/B2192/B2193 and P1610 DTC definitions and detection conditions (SEC-18, 21, 22, 24, 25); the ECM re-communicating function (SEC-7); and the NVIS wiring diagram ABKWA2336GB (SEC-72).
3. **[2016 Frontier D40 FSM, LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf)** — Supports: the **BCM branch line at M18 39/40 = 54-66 Ω** and the contrast with the ECM and IPDM 108-132 Ω readings (LAN-82, LAN-76, LAN-88); the DLC 54-66 Ω check (LAN-84); "ECM and IPDM E/R have a termination circuit. Check other units first." (LAN-90); "These are the only control units wired with both ends" (LAN-5); the BCM's CAN diag monitor item list (LAN-58); the CAN signal chart rows for the BCM (LAN-54/55), including the **"Sleep wake up signal" row with BCM = T and IPDM-E / M&A = R**, verified against the rendered table because text extraction scrambles the column alignment; the CAN-short symptom table including the steering-lock symptom (LAN-9); the open-DLC-branch note (LAN-8); the U0140 mirror code (LAN-60); and the joint connector M167 in the CAN wiring diagram (LAN-61, drawing ABMWA2746GB).
4. **[2016 Frontier D40 FSM, PG section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/PG.pdf)** — Supports: the harness-connector table giving M18 as W/40, M19 as W/15 and M20 as B/15 (PG-8 area); M57 as a body ground; the **30 A circuit breaker built into the BCM** (8-20 s trip) and the external PTC thermistor (PG-8); and the fuse-block/J-B location of fuses 1, 4, 19 and 21.
5. **[2016 Frontier D40 FSM, DLK section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/DLK.pdf)** — Supports: the key switch M27 → M18-37 circuit and its 2-terminal continuity behaviour (DLK-42); the key cylinder switch on M18-7/8 with the 1.5 V bias (SEC-28/29, cross-referenced); the RKE receiver M120 pinout and its three wires to M18-18/19/20 (DLK-49/50); the keyfob ID entry procedures with and without CONSULT (DLK-59, DLK-60); and the steering lock unit's tamper-resistant screws and "(if equipped)" antenna amp note (DLK-145).
6. **[2010 Frontier D40 FSM, BCS section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2010%20Frontier%20D40%20Service%20Manual%20USDM%20(SM0E-1D40U0)/BCS.pdf)** — Supports the *older* configuration vocabulary (READ CONFIGURATION / WRITE CONFIGURATION — Manual setting / Config file) and, critically, the presence of a fixed "**I-KEY | WITHOUT**" row in the 2010 configuration list, which is the cleanest evidence that I-KEY was a platform option this truck did not take and later dropped entirely.
7. **[2014 Frontier D40 FSM, BCS section (nicoclub mirror)](https://www.nicoclub.com/service-manual?fsm_download=Frontier%2F2014%2Fbcs.pdf)** — Corroborates the 2016 configuration list verbatim (same five manual items) and the four-step replacement procedure, confirming the wording is stable across 2014-2016 and not a transcription artefact.
8. **[Nissan NTB12-054, "Configurable BCM Replacement Information" (26 Jun 2012)](https://charm.li/Nissan-Datsun/2008/Frontier%204WD%20V6-4.0L%20%28VQ40DE%29/Repair%20and%20Diagnosis/Relays%20and%20Modules/Relays%20and%20Modules%20-%20Powertrain%20Management/Relays%20and%20Modules%20-%20Computers%20and%20Control%20Systems/Body%20Control%20Module/Technical%20Service%20Bulletins/Body%20Controls%20-%20Configurable%20BCM%20Replacement%20Information/)** — Supports: "always select Save Configuration whether or not it has any manually configurable options"; "'Write Configuration' MUST then be performed and OK selected, even if there are not any options listed"; "Auto settings are not visible in CONSULT III plus and it is not possible to confirm these settings"; and the post-configuration order (I-Keys, fob, TPMS).
9. **[Nissan NTB03-031, "Engine Will Not Start — NVIS/NATS System Description / Key Registration"](https://www.5021.tips/ujanja/wp-content/uploads/2024/12/NATSxx-1.pdf)** — Supports: "the BCM in this system controls the information necessary to 'tell' the ECM to start the vehicle"; "If a vehicle will not start and the Dash Security Lamp is ON solid, it is possible that the ignition keys were not properly registered into the vehicle's BCM"; and the all-keys-must-be-present registration rule. Applied vehicles include the D40 Frontier.
10. **[Nissan 2017 Frontier specifications (NissanNews, 28 Oct 2016)](https://usa.nissannews.com/en-US/releases/us-2017-nissan-frontier-specifications)** — Supports the **absence of Intelligent Key and push-button start** across all 2017 trims: "Remote Keyless Entry (RKE)" is the only keyless feature listed, and "Immobilizer — S (except S grade)" / "VSS — optional on SV, standard on PRO-4X, SL" are the only security rows.
11. **[2017 Frontier owner's manual (Nissan USA)](https://www.nissanusa.com/content/dam/Nissan/us/manuals-and-guides/frontier/2017/2017-Nissan-Frontier-owner-manual.pdf)** — Supports: the mechanical key cylinder with LOCK/OFF/ACC/ON/START positions; "Keyless entry — Without Intelligent Key system (See remote keyless entry system)"; "As many as five NISSAN Vehicle Immobilizer System keys can be used with one vehicle"; and the destructive re-registration warning ("the registration process will erase the memory of all key codes previously registered").
12. **[2017 Frontier brochure (Nissan USA)](https://www.nissanusa.com/content/dam/Nissan/us/vehicle-brochures/2017/2017-nissan-frontier-brochure-en.pdf)** — Corroborates "remote keyless entry" as the SV-and-above feature with no Intelligent Key mention anywhere in the trim/feature grid.
13. **[Edmunds, 2017 Frontier trims](https://www.edmunds.com/nissan/frontier/2017/trims/)** — Supports the five-trim list (S, SV, Desert Runner, PRO-4X, SL) used to bound the I-KEY question, and confirms keyless ignition is not offered on any trim.
14. **[NissanPartsDeal — Frontier Body Control Module listing](https://www.nissanpartsdeal.com/oem-nissan-frontier-body_control_module.html)** and **[284B1-9BF3A part page](https://www.nissanpartsdeal.com/parts/nissan-controller-asmy~284b1-9bf3a.html)** — Supports: lookup code **284B1**; **284B1-9BF3A** fits 2012-2019 SV/SL/PRO-4X with QR25DE or VQ40DE; superseded by **284B1-9BP1E**; the S-grade line **284B1-9BP0D → 284B1-9BP1D** at a lower list price. Catalogue data, **[M]** not **[H]**.
15. **[PartSouq — Frontier electrical unit catalogue](https://partsouq.com/catalogs/nissan/diagram/frontier-c7eix/body-electrical-sjdyvd/electrical-unit-sjfnc9/inst-body-djfnd5/plain/)** — Supports the S-grade part number **284B1-9BF3B** with production window **2016-09 → 2018-07** and the `KC.S + CC.S` specification tag, which is what covers the 2017 model year. Catalogue data, **[M]**.
16. **[2024 Frontier Hardbody BCS configuration list (alloemmanuals mirror)](https://alloemmanuals.com/manual/Nissan-Datsun/2024/Frontier%20Hardbody%20Edition/Repair%20and%20Diagnosis/Electrical/Motors%2C%20Switches%2C%20Relays/Body%20Control%20System/Basic%20Inspection/Inspection%20And%20Adjustment/Configuration%20(BCM)/Configuration%20List)** — Used only for the cross-generation point that key type is a **configuration item** ("INTELLIGENT KEY TYPE: Half ↔ Full"), not different hardware. Not a 2017 source.
17. **[jdmfsm.info D40 directory listing](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/)** — Supports the negative finding that **no 2017-model-year D40 FSM exists** in the archive: editions run 2005 through 2016 and stop.
18. **[rusEFI 2017 Frontier VQ40DE ECM pinout](https://github.com/rusefi/rusefi_documentation/blob/master/OEM-Docs/Nissan/2017-Nissan-Frontier-VQ40DE-ECM-pinout.md)** — Used only for the wire-colour cross-check that establishes CAN-H/CAN-L polarity at the BCM (ECM CAN-H = BLU on 114, CAN-L = PNK on 113). Full ECM pinout material is in `docs/2017-frontier-vq40de-ecu.md`.
19. **[2017 Titan A61 FSM (SM17EA0A61U0), LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/LAN.pdf)** — fetched solely to check the cross-platform claim in §3.4, not as a Titan reference document. Supports: the 22-column header order `ECM|4WD|ABS|IPDM-E|TCM|ADP|STRG|A-BAG|CGW|ICC|M&A|AV|TCU|TPMS|HVAC|PTC|BCM|RDR-R|RDR-L|AVM|DIFF|SONAR` at x = 179.1 with **17.4 pt pitch**; the **"Sleep wake up signal"** row on **LAN-78** (PyMuPDF y = 547.1) with six marks — `R` at x = 202.8/237.6/272.5/324.7/356.5 (4WD, IPDM-E, ADP, CGW, M&A) and **`T` at 465.1 (BCM)**; the **"Sleep-ready signal"** row on **LAN-76** (PyMuPDF y = 327.1) with **two** marks — **`T` at 237.6 (IPDM-E)** and **`R` at 465.1 (BCM)**; and the finding that both the text layer and a wide coordinate band fail on these charts, requiring `abs(y - y0) <= 3` around the row label's own y. All **[H]**, read from the PDF at page level with the column mapping confirmed by pitch arithmetic. **Note the coordinate convention:** y-values are PyMuPDF top-left origin; a bottom-origin extractor (pdfminer) reports different values for the same row on a 792 pt page.

### What I actually fetched, and what I could not reach

- **BCS.pdf and SEC.pdf both returned HTTP 200** at the URLs given in the brief — 56 pages and 80 pages respectively. No 404, no substitution needed. I additionally fetched **LAN.pdf** (90 pp), **PG.pdf** (91 pp) and **DLK.pdf** (146 pp) from the same directory for the branch-line specs, ground and fuse tables, and the key-switch and RKE-receiver circuits.
- **The jdmfsm.info directory listing is not browsable as a file index** — the URL returns a meta-refresh to `site/index.html`, and the PDFs are enumerated there under `site/s/<n>.html` sub-pages. That is how I found the DLK and PG sections and how I established that no 2017 edition exists. Worth recording for anyone repeating this.
- **Could not reach:** nissanpartsdeal.com returns **403 Forbidden** to a direct fetch; the part-number content above comes from search-result extracts of those pages rather than a live read, which is part of why I have tagged those rows **[M]**.
- **Cross-checked outside the Frontier archive:** the 2017 Titan A61 LAN section, fetched only to settle whether the sleep/wake direction differs between platforms. It does not — see §3.4 and source 19. I did not read any other part of the Titan manual.
- **Not attempted:** any attempt to obtain, read or reproduce immobilizer key data, seed/key material, or a BCM dump. Out of scope and out of bounds.
