# Titan A61 VK56VD ECU — top findings and best sources

2017 Nissan Titan A61 half-ton and Titan XD, VK56VD 5.6L direct-injection V8, US/CA.
Full report: docs/2017-titan-vk56-ecu.md

## Top 5 findings

1. The platform trap, and where it actually bites. Half-ton Titan and Titan XD share a
   cab and a badge and "do not share any common chassis components" (Nissan's own
   words: "even the lug nuts are different"). Both are model code A61 — Nissan's TSBs
   write "2017 Titan (A61) 2017 Titan XD (A61)" on one line, so the code does NOT
   separate them. The XD diesel is a completely different ECU: Bosch CM3230, Nissan
   23710-EZ40A / 2371M-EZ40A-RE. The split that matters is the 23710- programmed part
   number, not the badge and not the year. Blank assemblies appear to be shared
   (23703-EZ32A → EZ32B → 9FT0A covers Titan, Titan XD and NV2500/3500), but the
   programmed numbers and the 23701- ROM-DATA IDs are split by drive and by XD.

2. It is an SH72533 with 2 MB flash — not SH7058, not SH7059, not RH850. The RomRaider
   stock-ROM list carries a real 2017 Titan row: ECUID EZ11D, HWID 7Z2DDALN42, FID
   7254332, checksum class 0x7 (alt, alt2, RM160), "NAM AT 2WD". The 7253332 token is
   the SH72533 marker, exactly parallel to 705822/705828 for SH7058. PCMflash module 27
   ("EFI SH72533 Gen 2, Hitachi SH72533/2MB") and MMCFlash module 103 confirm it. So the
   Titan is one full generation newer than the 2016-2017 Frontier VQ40DE (Hitachi
   BEM3B3/NEC022 around an SH7058, 1 MB). Case markings seen: BED440-300 A1,
   BED440-310 A1, NEC027-098, NEC033.

3. No HSM, no secure boot — the brief's RH850 worry does not apply. The SH72533 has no
   ICU-S, no AES engine, no signed-firmware chain. Protection is mode-pin and register
   based (MDA/MDB/MDC/MDD + ASEMD, not the SH7058's MD0/MD1/MD2/FWE), plus the FCU's
   command-acceptance conditions and FPROTR. I searched the full 1620-page manual for
   SDIDR/IDCODE/read-protection and found no ID-code gate. The RH850-with-HSM boundary
   starts at parts like R7F701216 ("ICU-S+IFS"), which PCMflash covers under its
   separate UDS module 59. Practical effect: what protects this ECU is the service-layer
   seed/key and the physical-access requirement, not silicon.

4. The Titan's IVIS/NATS is stricter than the Frontier's, and it has anti-scanning.
   BCM-centric like the D40, but: max 4 keys (D40 allows 5), a separate dongle unit the
   BCM verifies (B2196 DONGLE NG), and a documented anti-scanning DTC (B2195) for
   ID-verification that is "out of the specified specification". P1610 LOCK MODE engages
   after five failed start attempts — a real trap for a technician. Nissan states plainly
   "If ECM other than genuine part is installed, the engine cannot be started." The
   5-second virgin-ECM auto-pair exists, but EC-194 also mandates full IVIS initialisation
   and key re-registration after any ECM swap; the two OEM statements do not reconcile
   themselves, so assume full init is required.

5. OBD flashing is contested and the network is not what the folklore says. Alientech
   KESS3 and ECUFILES say boot-only ("Boot 1626", "OBD is not listed"); PCMflash module
   27, HP Tuners and UpRev all flash this vehicle over OBD. Most likely reading: KESS3
   lacks an OBD protocol, the ECU does not. Separately, the 2017 Titan has TWO CAN
   circuits joined by a dedicated CAN gateway module, with THREE termination resistors
   (ECM, BCM, gateway) — and the DLC sits on circuit 1 with the ECM, which contradicts
   the widely repeated "a gateway blocks the OBD port" claim. Also: the ECM has a second
   CAN pair on 137/138 labelled "ENG communication line" that runs to the VVEL control
   module, a private link the VQ40DE Frontier does not have.

## What did not change / honest negatives

No public raw CAN capture of a 2017 Titan exists that I could find; the nissan_2017.dbc
set was tested on an X-Trail. No Titan row in either ECUForum SH725x package, no
PCMHacking Titan thread, no VK56VD definition file on RomRaider. No public BED440 PCB
photo, test-pad map or bench pinout. No genuine Nissan DAMOS. RomRaider's Titan ROM is
real but login-walled. The 2017 model year is specifically flagged "tester needed" for
several Service 22 DIDs in the OBDb/Pelican dataset.

## CAN / protocol companion — and two corrections

A second pass through the LAN section (docs/2017-titan-vk56-can-protocols.md) corrected
two claims from finding 5 above:

- Circuit 1 has TWO terminators (ECM + BCM), not three. The DLC reads 54-66 ohm across
  pins 6/14. The CAN gateway carries two terminators but on CIRCUIT 2 (its terminals
  4/10 and 6/12, each 108-132 ohm). The earlier "three resistors on circuit 1, unusual"
  reading came from the schematic's terminator asterisks without checking which circuit
  each belonged to.
- The DLC is NOT behind the gateway. It sits on circuit 1 as a peer of the ECM, so an
  OBD tap at 6/14 is a direct powertrain tap. That resolves what I had listed as an
  open gap.
- Also new: the DLC carries a SECOND CAN pair on pins 12/13 for circuit 2, so a naive
  6/14 tap misses the around-view, differential-lock and sonar modules.
- And 500 kbps / 11-bit is [M] for the Titan specifically, not [H] — the Titan FSM never
  states either in text and no Titan capture exists. It is [H] only for the platform.

New concrete material in that doc: 32 Service 22 DIDs with byte-exact captured replies
from the OBDb/Nissan-Titan repository (real frames, e.g. `22 11 03` -> `7E8 04 62 11 03
99` = 12.24 V), the full per-unit termination resistance table, and the framing worked
through. Caveat: those captures are 2009-2011, not 2017 — the 2017 folder holds only a
Mode 01 support list, no Service 22 cases.

## 5 most useful sources

1. https://www.romraider.com/forum/viewtopic.php?f=65&t=11098
   The single most useful row in the whole report: "Titan A61 | 17 | VK56VD | EZ11D |
   7Z2DDALN42 | 7254332 | 00, 7253332 | alt,alt2,RM160 | 0x7 | 0004 | NAM AT 2WD".
   Settles the ECUID, the HWID, the FID, the checksum class and the die generation in
   one line. The ROM attachment itself is login-walled.

2. https://github.com/OBDb/Nissan-Titan
   The best Titan-specific addressing evidence that exists: 32 Service 22 DIDs with
   byte-exact recorded request/response pairs under `7E0.7E8.<svc><did>` command IDs.
   Proves the ECM answers Service 22 on 7E8 with single-frame PCI 0x04 and positive
   response 0x62. Its 2017 folder also gives the supported Mode 01 PID list.

2. https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61 Titan (2016-2017)/2017 Titan A61
   Service Manual USDM (SM17EA0A61U0)/EC.pdf
   The 152-terminal ECM reference table — CAN-H 124 / CAN-L 123, the second CAN pair
   137/138 to the VVEL module, grounds 147/149/152, power 120/145, ignition 133 — plus
   EC-194, which is where the mandatory IVIS initialisation on ECM replacement is
   stated, and where "blank ECM is 23703-xxxxx" comes from.

3. https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61 Titan (2016-2017)/2017 Titan A61
   Service Manual USDM (SM17EA0A61U0)/SEC.pdf
   IVIS/NATS: the 4-key limit, the dongle unit, the ECM recommunicating function, and
   the full DTC set P1610/P1611/P1612/P1615/B2192/B2193/B2195/B2196/B2198. B2195
   ANTI-SCANNING is the finding that this generation has active anti-tamper logic.

4. https://static.nhtsa.gov/odi/tsbs/2017/MC-10126441-9999.pdf (NTB17-016e)
   The authoritative 2017 ECM part-number Table A, and the one document that shows the
   split: EZ20x-EZ23x and EZ48A-EZ59A sit under "2016 Titan XD" alone, while EZ01x-EZ39x
   sit under "2017 Titan and Titan XD". Free, citable, and it proves the badge is not
   the key.

5. https://www.renesas.com/en/document/mah/sh72533-users-manual-hardware
   SH72533 manual REJ09B0401EJ0300. 2.0 MB user MAT + 32 KB boot MAT + 32 KB data
   EEPROM, the FCU command model (FCMDR/FPROTR/FENTRYR), the MDA/MDB/MDC/MDD + ASEMD
   mode table, boot-mode PJ6/RxD_A and PJ5/TxD_A, RCAN-TL1 (2 ch, Bosch 2.0B). The
   primary source for every silicon claim, and the one that proves there is no HSM.

Runners-up: https://www.uprev.com/shop/nissan-vk56vd-gen2-tuning-suite (the deepest
vendor support, and the "(Only 2mb ECU)" gating that shows Patrol/QX80 calibrations are
a different set); https://alttune.com/tuning/nissan-titan-a17152/ and
https://ecufiles.com/chip-tuning/ecu/hitachi-nec033/ (both say boot-only, and both name
NEC033, which is the clearest statement of the OBD-vs-boot conflict);
https://forum.hptuners.com/showthread.php?91885-2017-Nissan-Titan= (an HPT employee
posts EZ27A.hpt as a 2017 Titan file); https://mhhauto.com/Thread-2017-Nissan-Titan
(the BED440 clone question with no public answer, which is itself the finding).
