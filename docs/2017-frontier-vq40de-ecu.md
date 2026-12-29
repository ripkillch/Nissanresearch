# 2017 Nissan Frontier D40 / VQ40DE 4.0L V6 — Factory ECU Technical Report

**Scope.** The engine control module (Nissan calls it ECM; the tuning trade says ECU/PCM) fitted to the 2017 Nissan Frontier D40 with the 4.0 L VQ40DE V6, US/Canada market, plus the diagnostics, flashing and keying infrastructure around it. Because the same platform is sold under several nameplates, §0 maps the aliases and §1.6, §2.7, §3.7 and §4.5 cover what changes in the non-North-American markets.

> **Revision note (this version).** The first version of this report searched only the "Frontier" name. That was a scope error: the same D40 platform is sold as **Navara** across Europe, the UK, Australia, New Zealand, South Africa, Asia and Latin America. Re-running the search under the Navara name changed two substantive conclusions and produced one correction to my own earlier reasoning — see §1.4 (the SH7059 inference does not survive) and §1.6 (the part-number series is completely different). It also produced one genuine win: **a public stock ROM for a VQ40DE D40 does exist**, just not under the name I was searching (§2.7).

**How to read confidence.** Every substantive claim is tagged **[H]** high, **[M]** medium, **[L]** low. "Unverified" means I could not find a public source and will not guess. Part numbers, MEC/NEC markings and algorithms are only stated where a source states them.

**Ethics/legality framing.** Everything here is written as reverse-engineering and repair knowledge. Nothing in this document is an instruction for defeating an immobilizer or for taking a vehicle that is not yours. Where a procedure touches security material (NATS pairing, security access, MCU read-out), the legitimate path is named and physical-access requirements are flagged. See §2.6 for the legal picture on ROM redistribution.

---

## 0. Naming and market aliases (read this before searching)

The 2017 "Frontier VQ40DE" is one build of one platform sold under at least seven names. Searches that use only one name miss most of the world's material. This section exists so future searches use all of them.

### 0.1 The nameplate map

| Name | Markets | Model code(s) | Body-code by factory | Engines offered |
|---|---|---|---|---|
| **Frontier** | US, Canada; also Bolivia, Peru, Brazil, Nicaragua, Argentina | D40 | `D40` (US/Mexico assembly) | QR25DE, **VQ40DE**, later VQ38DD |
| **Frontier V6** | Mexico (a trim/name of the D40, distinct from NP300) | D40 | `D40` | **VQ40DE** |
| **Navara** | Europe, UK, Australia, NZ, South Africa, Asia, Chile, Colombia, Ecuador, Guatemala, Panama, Honduras, Paraguay | D40 | `D40M` (Barcelona, Spain), `D40T`/`D40TT` (Thailand), `D40L` (Malaysia) | YD25DDTi, V9X (Europe); YD25DDTi, **VQ40DE**, V9X (AU/NZ/ZA) |
| **Navara** (diesel only) | Australia, NZ, Europe, Bolivia, Nicaragua, Chile, Paraguay — i.e. the V6 petrol was *not* universal | D40 | `D40M`, `D40T` | see above |
| **Hardbody** | South Africa (the D22-based work truck, *not* the D40) | D22 | — | 2.0, 2.4 petrol, 2.5 diesel — **never a V6** |
| **NP300 / NP300 Navara / NP300 Frontier** | Mexico, Latin America, Europe, Australia, Asia, South Africa | **D23** | — | 2.5 QR25DE, 2.3 YS23 dCi, 2.5 YD25DDTi — **never a V6** |
| **Terrano** | Chile (a distinct model from Navara in that market) | — | — | — |
| **Suzuki Equator** | North America (badge-engineered D40) | D40 | `D40` | VQ40DE |
| **ACMAT ALTV** | Military | D40 | — | — |

Sources for the table: [Wikipedia, Nissan Navara](https://en.wikipedia.org/wiki/Nissan_Navara) **[H]** for the also-called list, assembly list and engine list; [es.wikipedia.org, Nissan Frontier](https://es.wikipedia.org/wiki/Nissan_Frontier) **[H]** for the per-country name list (Frontier / Frontier V6 / Navara / Hardbody / Terrano); [clubfrontier.org "Making Sense of Sales Market, Body Code, and Source Factory"](https://www.clubfrontier.org/threads/making-sense-of-sales-market-body-code-and-source-factory.369286/) **[M]** for the D40/D40M/D40T/D40TT/D40L body-code split and which engines each factory built — this is a well-researched forum post, not an OEM document, and the author flags Mexico and Brazil as unknown.

### 0.2 The distinction that matters most: D40 vs D23

**Do not conflate D40 with D23.** They are different platforms, different size classes, different engine families, and different ECUs. **[H]**

- **D40** = 2004/2005-2021 (US), the F-Alpha platform shared with Xterra/Pathfinder/Titan. V6 petrol available. This is the subject of this report.
- **D23** = 2014-present, the "NP300 Navara", a global mid-size truck built in Thailand/Spain/Mexico/Argentina/China/South Africa. **Four-cylinder only — no V6 was ever offered.** Wikipedia states it directly: "After the release of the D23, which is only available with 4-cylinder engines, the D40 remained in production only with the V6 and automatic transmission." **[H]** ([Wikipedia, Nissan Navara](https://en.wikipedia.org/wiki/Nissan_Navara))
- In **Mexico 2015-2020** both were on sale simultaneously: the D23 as "NP300" (base) and "Frontier" (upper trims), four-cylinder only, built at CIVAC; and the **D40** continuing as "Frontier V6" with the 4.0. A 2020 Mexican NP300 Frontier brochure lists only QR25 (166 hp) and YD25 (161/188 hp) — no V6 **[H]** ([nissan.com.mx NP300 Frontier MY20 catalogue](https://www.nissan.com.mx/content/dam/Nissan/mexico/brochures/np300-frontier/MY20/np300Frontier_2020_catalogo.pdf)).
- Practical consequence for anyone searching: an "NP300 4.0 V6" listing is almost always mislabelled, and a "Frontier" listing in Mexico or Brazil may be a D23 with a 2.5.

### 0.3 Where the VQ40DE was actually sold (this is the crux)

**The 4.0 VQ40DE was not a worldwide engine, and the 2017 model year is a North-America-only phenomenon.** **[H]** for each row below:

| Market | VQ40DE offered? | Years | Evidence |
|---|---|---|---|
| US / Canada | Yes, standard engine | 2005-2019 (replaced by VQ38DD for 2020) | Wikipedia; Nissan US parts catalogue |
| Mexico | Yes, as "Frontier V6", D40 built at CIVAC | through ~2018-2019, alongside the D23 | [Nissan Mexico newsroom](https://mexico.nissannews.com/es-MX/releases/las-nuevas-nissan-np300-y-nissan-frontier-2021-se-presentan-oficialmente-en-mexico-mas-robustas-atrevidas-y-emocionantes); [QueAutoCompro D40 vs D23 comparison](https://queautocompro.com/nissan-frontier-d40-2022-vs-frontier-np300-2021/) |
| **Australia** | Yes — but **only 2005-2011**, then dropped | 2005-2011 | [australiancar.reviews D40 spec table](https://www.australiancar.reviews/review-nissan-d40-navara-utility-2005-14/) lists "4.0-litre petrol V6 (VQ40DE) ... 2005-11"; [GoAuto, Jul 2014](https://www.goauto.com.au/future-models/nissan/navara/range/first-drive-nissan-navara-evolves-the-breed/2014-07-29/13413.html): "both outgoing Navaras have been strictly diesel in their diet since the 198kW/385Nm 4.0-litre V6 petrol engine was phased out in the D40 during 2011" |
| **New Zealand** | Yes, same Australian sourcing | ~2005-2011 | PartsWorld NZ lists D40 VQ40DE ECUs from 2006-2012 vehicles — **[M]**, salvage listings are not model-year-authoritative |
| **South Africa** | Yes, from launch (Nov 2005) | 2005-~2011 | [Nissan SA press release, Nov 2005](https://africa.nissanmotornews.com/en-ZA/releases/nissan-launches-new-double-cab-range): "Class-leading power and torque comes from the new 4,0-litre version of Nissan's award-winning VQ Series six-cylinder petrol engine … 198kW … 385Nm in both 4x2 and 4x4" |
| **Europe / UK** | **Effectively no.** Barcelona-built D40M was diesel-only (2.5 dCi, then V9X) | — | [Wikipedia](https://en.wikipedia.org/wiki/Nissan_Navara): "The Frontier is called Navara when sold in Europe. The engine is a 2.5-litre YD25DDTi diesel"; [pick-up-trucks.de](https://pick-up-trucks.de/nissan-navara-d40-3-generation-2005-2015/): "Außerhalb Europas wurde der Nissan Navara … auch mit einem 198 kW starken 4,0-Liter-V6-Ottomotor angeboten" (outside Europe it was also offered with the 4.0 V6) |
| **UK specifically** | A handful only | ~2005-2006 | [nissan-navara.net thread](https://www.nissan-navara.net/threads/4-0-v6-petrol-d40-auto-4x4.72018/): "From a UK perspective only 50 were registered, they were dropped in 06 (Pathfinder) … some places like Norway got them, although the bulk of the sales were in Australia." **[M]** — enthusiast forum, but the number is specific and the poster is a long-standing member |
| **Norway** | Some | — | same thread **[L]** |
| **GCC (UAE, Saudi, Bahrain, Kuwait, Oman, Qatar)** | Yes, in some markets | D40 facelift era, 2010-2015 | [auto.ae listings](https://auto.ae/sale/car/all/nissan/navara_frontier/2010-2015-iii-d40-facelift/to-10000000/) show 2014-2015 "Navara (Frontier) III (D40) Facelift, 4.0 l, 265 hp, Petrol, AWD, AT" in Saudi and Bahrain **[M]**; the clubfrontier body-code post lists GCC as QR25DE + YD25DDTi only **[L]** — these two disagree, so treat GCC V6 presence as **[M]** |
| **Thailand / Malaysia / rest of Asia** | No V6 in the Thai/Malaysian build | — | clubfrontier body-code post lists D40T/D40TT/D40L as QR25DE/YD25DDTi only **[M]** |

**The headline for this revision:** a search for "2017 Navara 4.0 V6" is searching for a vehicle that did not exist in most markets. The 2017 VQ40DE D40 was a **North America and Mexico** product. Everywhere else the V6 D40 is a **2005-2011** vehicle, and Europe never got it at all. That single fact explains why the Navara search produced no 2017 material — and why it *did* produce a large amount of 2005-2011 material.

---

## 1. ECU identity

### 1.1 Nissan part numbers (the ones you order)

| Part number | Application | Confidence |
|---|---|---|
| **23703-9BM0A** | Blank ("Non-Programmed") ECM assembly, Frontier 4.0L, production 2016-09 → 2017-08; also NV1500/NV2500/NV3500 4.0L | **[H]** — Nissan's own parts catalogue lists it as `BLANK ENGINE CONTROL MODULE`, PNC 22611N, spec `VQ40DE`, production window `2016-09 – 2017-08` ([parts.nissanusa.com](https://parts.nissanusa.com/parts/nissan-engine-control-module-ecm-237039bm0a); [PartSouq catalogue view](https://partsouq.com/catalogs/nissan/diagram/frontier-c7eix/engine-electrical-sje1hl/engine-control-module-sjfjzd/226-djfk09/plain/)) |
| 23703-9BP1A | Blank ECM, same engine, production 2017-08 → 2018-08 | **[H]** — same PartSouq catalogue rows |
| 23703-9BS0A | Blank ECM, production 2018-08 → | **[H]** — same |
| 23703-9CF0A | Blank ECM, earlier 4.0L (to 09/2016) | **[H]** — Nissan parts listing |
| **23710-9BG0A … 9BG5C** | The **programmed** ECM part numbers actually in 2017 trucks (the "23710-" family). NTB18-027 Table A lists 9BG0A/1A/2A/3A/4A/5A and 9BG0B/1B/2B/3B/4B/5B as "Current ECM Part Number" for 2017 Frontier VQ40DE | **[H]** — [NHTSA copy of NTB18-027](https://static.nhtsa.gov/odi/tsbs/2018/MC-10133206-9999.pdf), [oemdtc mirror](https://oemdtc.com/tsb/10133206/) |

Nissan's numbering convention: `23703-xxxxx` = blank/replacement assembly, `23710-xxxxx` = programmed unit, and the 5-character suffix (`9BG2A`) is the **ECUID** used by every tuning tool. UpRev's own support matrix lists exactly the 2017 VQ40DE ROMs as `9BG2A, 9BG2B, 9BG4B, 9BG5A, 9BG5B, 9BG5C` (AT) and `9BG3A, 9BG3B, 9BG3C` (MT) — **[H]** ([uprev.com/support](https://www.uprev.com/support/)).

### 1.2 Hitachi marking numbers (what is printed on the box)

This is where the public record gets muddy, so I will be explicit about what is solid and what is not.

- **`NEC022-xxx`** is the Hitachi family marking for this generation of Nissan V6 ECM. Observed suffixes in the wild: **NEC022-010** (paired with BEM3B3-300A1, 2016-2017 Frontier 4.0), **NEC022-012** (a 2017 Frontier owner's unit), **NEC022-019** (paired with 23703-9BM0A). **[M]** — these pairings come from salvage/reman listings and one forum thread, not from Nissan: [Empire Automotive](https://www.empireautomotiveelectronics.com/products/237039bm0a-nissan-frontier-engine-computer) ("also written NEC022-019"), [oemusedautoparts1](https://oemusedautoparts1.com/products/2016-2017-nissan-frontier-pcm-engine-control-computer-ecu-ecm-pcu-oem-p-n-bem3b3-300a1-nec022-010-fits-2016-2017-oem-used-auto-parts) ("BEM3B3-300A1 NEC022-010"), [MHH Auto thread "2017 Nissan Frontier ECM NEC022-012"](https://mhhauto.com/Thread-2017-Nissan-Frontier-ECM-NEC022-012).
- **`BEM3B3-300A1`** is the Hitachi hardware/assembly number printed on the case of the 2016-2017 4.0L unit. **[H]** for the marking existing — multiple independent salvage listings and eBay photos show `BEM3B3-300A1` on 2016-2017 Frontier/NV 4.0L ECMs ([iwcautoparts](https://iwcautoparts.com/products/16-17-nissan-frontier-4-0l-4wd-engine-computer-control-module-ecu-ecm-bem3b3300a), [petesauto](https://petesauto.net/parts/NISSAN/FRONTIER/JJ0261/2017/ENG.MOTOR_CONT_MOD/5597066), [Weber Brothers](https://www.weberbrothersauto.com/product/engine-control-module-computer-1000704668-tb234/)).
- Other NEC markings attributed to the same 4.0L Frontier/NV application by parts sellers: **NEC017-023**, **NEC025-013**, **NEC032-028**. **[L]** — these appear only in salvage listings and one Caracal compatibility index ([caracaltechmotors.com/ecus/nissan](https://caracaltechmotors.com/ecus/nissan) lists NEC015/NEC017/NEC024/NEC029/NEC030/NEC032/NEC033 as Hitachi, Alientech-supported families). Whether NEC017/025/032 are the *same* ECM as NEC022 under a different label batch, or different hardware revisions, is **unverified**. Treat "NEC022-019" as the safest label for a 2017 4.0L unit and always match the physical sticker.
- **Do not** trust the generic web claim that this is a "121-pin" ECU. The 2017 VQ40DE ECM has **three connectors, 48 + 48 + 32 = 128 terminals** (F73 pins 1-48, F57 pins 49-96, E55 pins 97-128). **[H]** — transcribed from Mitchell wiring diagram 561664-561668 in [rusefi_documentation](https://github.com/rusefi/rusefi_documentation/blob/master/OEM-Docs/Nissan/2017-Nissan-Frontier-VQ40DE-ECM-pinout.md), and corroborated by the factory service manual connector end-view for E55 ([lemon-manuals mirror of the 2016 Frontier FSM](https://lemon-manuals.la/Nissan-Datsun/2016/Frontier%20PRO-4X%2C%204D%20Pickup%2C%20Automatic%20Trans/Repair%20and%20Diagnosis/Electrical/Wiring%20Diagrams/OEM%20Connector%20End%20Views/ECM%20%28With%20VQ40DE%20Except%20For%20MEXICO%29%20Connector%20End%20View%20%28E55%29/)). The 121-pin unit is the 2005-2012 Xterra/Pathfinder/early-Frontier ECM; the changeover year inside D40 is not documented publicly **[L]**.

### 1.3 Manufacturer: Hitachi, not Keihin, not JECS

**Hitachi** (Hitachi Automotive Systems; the silicon is Renesas, which is Hitachi's semiconductor spin-off). **[H]**

- Every tuning-tool compatibility database classifies the 4.0 VQ40 Frontier ECM under Hitachi: Autotuner `NISSAN / Hitachi / BEDxxx/MECxxx / SH705x/SH725xx` ([autotuner.com compatibility PDF, export 2026-12-14](https://www.autotuner.com/cdn/shop/files/compatibility-list.pdf)), BitBox `Nissan Hitachi Gen1 CAN (FID 300)` ([bitsoftware.com/bitbox/catalog/63](https://bitsoftware.com/bitbox/catalog/63)), PCMflash module 18 "Nissan/Infiniti CAN-bus … Hitachi SH7058/1MB, SH7059/1.5MB, SH72531, SH72533" ([PCMflash module list PDF](https://scanmatik.ru/downloads/PCM_module_list.pdf)).
- BitBox's own vehicle database maps `Frontier | 4.0 VQ40 | Petrol | 300 Hitachi SH705X/SH72XX | CAN Nissan Hitachi Gen1 CAN` ([bitsoftware.com/portal/misc/cardb-download](https://bitsoftware.com/portal/misc/cardb-download)).
- "JECS" appears in Nissan ECU listings (e.g. ECUdatabase's 300ZX rows) as a *brand label* on much older Nissan ECUs; JECS (Japan Electronic Control Systems) was a Nissan-affiliated supplier. It is **not** the 2017 4.0L supplier. Keihin shows up in the Nissan world only for some throttle-body/DBW and motorcycle/Keihin-SH7058 applications in Autotuner's list, not this engine. **[H]** for the negative, based on the same compatibility tables.

### 1.4 MCU family and package — the honest answer

Public documentation does **not** pin the exact die for the 2017 4.0L unit, and the sources disagree by one generation. What is solid:

| Claim | Evidence | Confidence |
|---|---|---|
| It is a **Renesas SuperH SH-2E** family part, i.e. SH7058 / SH7059 / SH7253x class, not SH72546, not 76F0038, not M32R | All tool vendors classify it as `SH705x/SH725xx`; the Nissan RE wiki documents that Nissan gasoline ECMs of this era are SH7055/SH7058/SH7059 ([nissanecu.miraheze.org](https://nissanecu.miraheze.org/wiki/Sh_docs)) | **[H]** for the family |
| **SH7059 (1.5 MB)** was my earlier inference for the 2017 4.0L. **It does not survive re-checking — see the correction below.** | The evidence was that BitBox's SH7059 module supported-software list contains `19BG2B`/`19BN2B`. On re-reading, that list belongs to the **Denso Diesel SH7059** section of the ecutune page, and `19BG2B` is a *calibration* number, not an ECUID. Separately, `19BG0B00000` is confirmed as the software number of a **Hitachi NEC032 on a 2.5 QR25DE Frontier** — i.e. the `19BG` prefix is not specific to the V6. | **Withdrawn** |
| **SH7058 (1 MB)** is the better-supported die for the V6 D40 family | Multiple independent Navara D40 V6 data points: a 2008 Australian Navara D40 VQ40DE owner reports **"Renesas SH7058 (1MB ROM dump)"** with ECU `23710-EC570`/`1EC570` and posts the stock ROM ([RomRaider t=22909](https://www.romraider.com/forum/viewtopic.php?f=65&t=22909)); a 2008 Navara 4.0 V6 269 hp stock file is **1,048,576 bytes** read by PCMflash ([stefanel](https://stefanel-performance.com/pages/ori-nissan-navara-4-0-v6-269hp-hitachi-hitachi-1ec420)); a Navara D40 V6 tuner thread is titled "Help with Nissan Navara D40 **SH7058** Addresses" ([MHH Auto](https://mhhauto.com/Thread-Help-with-Nissan-Navara-D40-SH7058-Addresses-Please)); BitEdit's **SH7058** module is the one sized 1024 Kb for this family | **[H]** for the V6 D40 family being SH7058-class |
| For the **2017 US** unit specifically, still unresolved | The 2017 has a different ECM (128-pin, BEM3B3/NEC022) from the 2005-2011 Navara V6 (121-pin, MEC80/NEC… ). Nobody has publicly posted a 2017 VQ40DE dump with the die identified. The MHH Auto "7058 vs 7059" brick was on a **2016 NV1500**, which is the same BEM3B3 family as the 2017 Frontier — so the ambiguity is live for the 2017 specifically | **unverified** |
| Package | SH7058: 256-pin FQFP (FP-256H) or 272-pin BGA (BP-272) — **[H]** ([SH7058 hardware manual, Table 1.2](https://www.renesas.com/en/document/mah/sh-2e-sh7058-f-ztat-tm-hardware-manual)). SH7059: same two packages — **[H]** ([SH7059 datasheet page](https://www.renesas.com/en/products/sh7059)). For the actual 2017 unit: **unverified** without opening one. |  |

> **Correction to the previous version of this report.** I previously wrote that SH7059 was "the most likely die" on the strength of `19BG2B`/`19BN2B` appearing in a SH7059 supported-software list. That was a bad inference on two counts: the list I was reading sits under a **diesel** heading on the ecutune page, and `19BG…` is a software/calibration prefix that also appears on a **2.5 QR25DE** ECU (`19BG0B00000` on Hitachi NEC032). The prefix therefore carries no information about the V6's die. What *does* carry information is the 2008 Australian Navara VQ40DE owner who states his dump is **SH7058, 1 MB**, and the 1,048,576-byte Navara 4.0 V6 stock files sold by file shops. **Revised position: the V6 D40 family is SH7058 (1 MB); the 2017 US-specific unit remains unverified but is more likely SH7058 than SH7059.** This also removes the earlier claim that the 1 MB file size implied a partial read of a larger device — a 1 MB file on a 1 MB part is simply a full read.

**Do not** accept "SH72546" for this vehicle. SH72546 in Autotuner's list belongs to Valeo VD46.1, Mazda Denso S552/S553, Hyundai/Kia Denso MB275700 — not Nissan VQ40. **[H]** for that mapping, **[H]** for "not this ECU".

The one thing I would do to settle it: read the part marking off the MCU itself (`64F7058F80…` vs `R5F7059…`) on an opened unit. The wiki notes that the `LOADER`/`FID` strings inside a Nissan ROM carry a CPU code (`SH705822`, `SH705927` etc.) that *usually* matches the die — so a dump of a 9BGx ROM would answer this from software alone **[M]** ([Firmware RE](https://nissanecu.miraheze.org/wiki/Firmware_re)). Cheaper still: the `9HA7D` row in the checksum table is a **7058** with `IVT2 = 0x20004`; if a 9BGx dump shows `IVT2 = 0x20004` and `ck_std`/`ck_alt` at the expected offsets, it is a 1 MB part, because the checksum areas are sized to the ROM.

### 1.5 Flash size and memory map, as publicly documented

For the SH7058/SH7059 silicon itself (this part is well documented by Renesas, so it is high confidence even though the exact die in the truck is not):

| | SH7058 | SH7059 |
|---|---|---|
| On-chip flash | 1 MB (16 blocks: 4 KB × 8, 96 KB × 1, 128 KB × 7) plus an 8 KB user-boot MAT | 1.5 MB (4 KB × 8, 96 KB × 1, 128 KB × 3, 256 KB × 4) plus a 12 KB user-boot MAT |
| RAM | 48 KB SRAM | 80 KB SRAM |
| CPU | SH-2E, 32-bit, 80 MHz max (12.5 ns/instruction), 5-stage pipeline, single-precision FPU | same |
| Peripherals | 5-ch SCI, 2-ch HCAN-II, ATU-II timers, 32-ch 10-bit ADC, DMAC, AUD, H-UDI | same |
| Packages | 256-pin FQFP / 272-pin BGA | 256-pin FQFP / 272-pin BGA |

Sources: [SH7058 hardware manual REJ09B0046 Rev 3.0](https://www.renesas.com/en/document/mah/sh-2e-sh7058-f-ztat-tm-hardware-manual); [SH7059/SH7058S manual REJ09B0177 Rev 5.0](https://www.renesas.com/en/document/mah/sh-2e-sh7059-f-ztattm-sh7058s-f-ztattm-hardware-manual); [SH7059 product page](https://www.renesas.com/en/products/sh7059). **[H]**

Address map relevant to RE (from the SH7058 manual, Table 4.x / §26): on-chip flash is mapped at `H'00000000` upward in "MCU mode with on-chip ROM enabled"; **on-chip RAM is `H'FFFF0000–H'FFFFBFFF`** (48 KB on SH7058) **[H]**; peripheral registers sit at `H'FFFFE000`–`H'FFFFFFFF` (e.g. IPRA at `H'FFFFED00`, BCR1 at `H'FFFFEC20`, SYSCR2 at `H'FFFFF70A`) **[H]**.

Nissan's *firmware-level* layout, as reverse-engineered by the community (this is the map that actually matters when you open a `.bin`):

| Region | Meaning | Confidence |
|---|---|---|
| `0x000000`–`0x000FFF` | Primary interrupt vector table (IVT1), only a partial table; power-on reset fetches PC/SP from `0x0`/`0x4` | **[H]** (datasheet) / **[M]** (Nissan usage) |
| `0x001000`, `0x002000`, or `0x00020004` | Secondary IVT (IVT2) — VBR is repointed here by the reset code; which of the three depends on firmware revision | **[M]** — [nissanecu wiki, Tools/IDA notes](https://nissanecu.miraheze.org/wiki/Tools) |
| Near start of ROM | `LOADERxx` + `DATABASE` + CPU string block (~50 bytes) — a production bootloader/metadata block | **[M]** — [Firmware RE page](https://nissanecu.miraheze.org/wiki/Firmware_re) |
| A few KB in | `FID` struct: FID string (e.g. `5X61BECCNA`), `DATABASE`, CPU string + CPU code, then "RAMF" (RAM pointers + checksum region descriptors) | **[M]** — same page |
| End of ROM − 4 | `N H U 0xF8` signature (`4E 48 55 F8`) and a "ROM written" flag; if absent the ROM boots a minimal ISO 14230 rescue loader | **[M]** — same page |
| `0xFFFF8003` (RAM) | Where the interrupt-driven ISO 14230 frame parser deposits the payload; `0xFFFF8000`-ish holds src/dst addresses | **[M]** — same page |
| `0xFFFF8408` / `0xFFFF8416` / `0xFFFF8418` (RAM) | Key/scode scratch locations used by the security code on several ROMs | **[M]** — [RomRaider SID27 thread](https://www.romraider.com/forum/viewtopic.php?f=65&t=10897), [Firmware RE](https://nissanecu.miraheze.org/wiki/Firmware_re) |

**Important caveat:** none of that firmware map is confirmed *for a 9BGx ROM specifically*. The wiki's Rom DB was last maintained around 2017 and contains no `9BG`/`9BN` rows ([Rom_db](https://nissanecu.miraheze.org/wiki/Rom_db)). Everything above is "the SH705x Nissan pattern", not "verified on this calibration". Treat as **[M]** and verify against your own dump.

---

### 1.6 Navara / non-US part-number series

**This is the biggest factual change in this revision: the Navara D40 V6 does not use the `23710-9BGxx` family at all.** It uses `23710-ECxx` and, from ~2010, `23710-5Xxx`. **[H]** for the series existing and being distinct; the mapping of individual suffixes is **[M]** (salvage and catalogue data, not an OEM parts index).

| Series | Market / era | Example part numbers | ECUID / SW | Confidence |
|---|---|---|---|---|
| **`23710-9BGxx`** | **US/Canada 2017** Frontier VQ40DE | 23710-9BG0A…9BG5C | 9BG0A…9BG5C | **[H]** (NTB18-027, UpRev) |
| `23710-9BNxx` | US/Canada 2016 Frontier VQ40DE | 9BN0A…9BN3D | 9BN… | **[H]** (NTB18-027, UpRev) |
| `23710-9BAxx` | US 2010-2012 Frontier VQ40DE | 23710-9BA5A (superseded by 9BA5B) | 19BA5A00000 | **[H]** (Nissan US parts catalogue) |
| **`23710-ECxx`** | **Navara D40 V6, 2005-~2010**, Spain (`D40M`) and Australia/NZ/ZA | **23710-EC05A**, **23710-EC07E**, **23710-EC470**, **23710-EC505**, **23710-EC51A**, **23710-EC570** | **1EC420, 1EC470, 1EC51A, 1EC570** | **[H]** for the numbers existing on real vehicles (PartsWorld NZ salvage records with VINs, Niss 4X4 AU, RomRaider, UpRev matrix); **[M]** for the exact year/suffix mapping |
| **`23710-5Xxx`** | **Navara D40 V6, ~2010-2015** | **23710-5X03A** (2011 and 2012 VQ40DE double cabs) | **5X14A** (2010 MT, per UpRev) | **[H]** for 5X03A existing on 2011/2012 VQ40DE vehicles; **[M]** for 5X14A↔5X03A being the same family |
| `23710-KHxx` | **Navara D40T (Thailand) QR25DE 2.5** — *not* V6 | 23710-KH40A, 23710-KH47A | — | **[H]** (PartSouq Navara-THI-MAKE catalogue, spec `QR25DE`) — listed here to stop people mistaking it for a V6 number |
| `23710-JSxx` | **Navara D40 diesel** (YD25DDTi, Thailand `MNT`) — *not* V6 | 23710-JS49A, 23710-JS57A | — | **[H]** (ECUOEM listings, Denso 275800-xxxx) |
| `23710-EBxxx` | **Navara D40 2.5 dCi diesel** — *not* V6 | 23710-EB310 | E20KU4C_T2F2H61B | **[H]** ([RomRaider D40 diesel dump thread](https://www.romraider.com/forum/viewtopic.php?f=65&t=11098)) |
| `2371M-…` | — | — | — | **unverified.** I found no `2371M-` Nissan ECM number anywhere. Do not use this pattern. |

Key detail: **the ECUID for a Navara V6 is `1ECxxx` or `15Xxx`-style, not `9BGxx`.** UpRev's own support matrix confirms this directly — it lists `Navara | 2007 | VQ40DE | MT | EC420`, `Navara | 2008 | VQ40DE | AT | EC47B`, `Navara | 2008 | VQ40DE | AT | EC51A`, `Navara | 2010 | VQ40DE | MT | 5X14A` as separate rows from the Frontier's `9BG…`/`9BN…` rows **[H]** ([uprev.com/support](https://www.uprev.com/support/)). That is the cleanest single proof that the Navara and Frontier V6 calibrations are disjoint sets.

**The `MEC` marking also differs by era.** The 2005-2007 Navara/Frontier V6 ECM is marked **`MEC80-450`** (and `MEC80-450 B1`, `MEC80-020 B1`, `MEC80-030`, `MEC80-060`), not `NEC022`. **[H]** for the marking existing on real units ([Alientech Powergate 4 catalogue](https://www.powergate4.co.uk/product/nissan-frontier-4-0-v6-5at-petrol-2006-261-hp-195-kw/) lists `ECU Version MEC80-450` for a 2006 D40 4.0 V6 5AT; [Module Mechanics](https://modulemechanics.com/product/mec80-450-ecu-with-programming-vin-security-nissan-frontier-ecm-pcm-engine-control-computer-oem/) sells MEC80-450 and MEC80-450 B1 as 2005-2006 Frontier 4.0L units; [PEC Australia](https://peconline.com.au/products/electronic-control-module-ecm-repair-service-for-nissan-navara-d40-4-0l-rae-ecmec80rep-r1) repairs Navara D40 4.0L ECMs under OEM refs `MEC80030/MEC80030B1/MEC80060/MEC80060B1`; [allcarpartsonline AU](https://www.allcarpartsonline.com.au/nissan-pathfinder-engine-ecu-r51-05-05-09-13) lists `MEC80-020 B1` for a VQ40 Pathfinder R51). So the `MEC80-xxx` → `NEC022-xxx` change is a **generational** change inside the VQ40DE's life, not a market difference — the 2005-2011 Navara/Frontier/Xterra/Pathfinder V6 use MEC80, and the 2016-2017 US Frontier uses BEM3B3/NEC022.

**Do not cross-fit them.** A Navaraforum thread documents the physical difference in the connector: D40 ECUs come with either a **red or black release lever**, the connector shells are a different shape, and "a D40 with a black lever won't accept an ECU from a Red levered car and vice versa"; the same thread warns "Don't buy an ECU from a Spain built (VSK) as it's not compatible" with a Thai-built (MNT) vehicle **[M]** ([navaraforum.com t=38980](https://www.navaraforum.com/threads/nissan-navara-ecu.38980/)) — enthusiast forum, but with photographs and consistent with the D40M/D40T body-code split.

**Australia-specific gotcha:** the V6 was dropped from the Australian D40 range **during 2011**, so an "Australian 2012-2015 Navara V6" is either a misdescribed earlier build or a grey import. **[H]** ([australiancar.reviews](https://www.australiancar.reviews/review-nissan-d40-navara-utility-2005-14/) table: VQ40DE `2005-11`; [GoAuto 2014](https://www.goauto.com.au/future-models/nissan/navara/range/first-drive-nissan-navara-evolves-the-breed/2014-07-29/13413.html): "phased out in the D40 during 2011"). The `23710-5X03A` units on 2011 and 2012 New Zealand double cabs are consistent with a late-2010/2011 run-out rather than a 2015 model **[M]**.

## 2. Base / stock binary

### 2.1 What a "stock file" actually is here

Terminology, because it causes most of the confusion in forum threads:

- **ECUID / ROM ID** — the 5-character suffix, e.g. `9BG2A`. This is the primary key. UpRev calls the newest revision within a family the **"Master ROM"** and lists which older ROMs it supersedes ([UpRev support matrix](https://www.uprev.com/support/); [UpRev tuning guide](https://www.my4dsc.com/uprev-nissan-tuning-guide/) — "The 'MASTER' ROMs are the ROMs that overwrite any older versions. Use the master ROM for tuning").
- **Full flash read** — whole device, 1 MB or 1.5 MB depending on die.
- **Calibration-only / "map area" read** — many commercial tools read only the calibration region. BitBox Gen1 CAN "reading with auto size recognition" ([catalog/63](https://bitsoftware.com/bitbox/catalog/63)); MMCFlash module 43 "map area reading/writing" for the SH72533 generation ([ecutools.eu](https://ecutools.eu/chip-tuning/mmc-flasher/)).
- **`.bin` vs `.ori`** — pure convention. auto-remap ships a ZIP containing an `.ori` and says "if your tool expects .bin, simply rename it" ([auto-remap file page](https://auto-remap.com/original-files/HITACHI/F40_E1F9/1ZP57A1ZP57AS)). origbin ships `.bin` ([origbin.com](https://origbin.com/)). Nissan's own J2534 files are not raw binaries at all: a purchased C-III plus file is a ZIP containing a data file (`.dat`, `.kwp`, `.pdx`, or `.xcal`), a `.csv`/`.xml`, and `Reprog_readme.pdf` ([oemdtc Nissan J2534 writeup](https://oemdtc.com/nissan-j2534-reprogramming/); [nissan-techinfo ECU data files](https://www.nissan-techinfo.com/?ecu=ciiip&tab=ecu)).

### 2.2 Sizes you will encounter for this vehicle

| Size | What it is | Source |
|---|---|---|
| 1,048,576 B (1 MB, `0x100000`) | SH7058 full flash — the canonical size for `SH705821N/822N/823N/826N/828N` | BitBox/PCMflash both key on 1024 KB for SH7058 **[H]**; a 2018 Frontier 4.0 stock file is explicitly listed as `Dateigröße 1.048.576 Byte`, reader "PCM-Flash", ECU "SH705828N", SW `2X61BJZN111` ([stefanel-performance](https://stefanel-performance.com/pages/ori-nissan-frontier-4-0-hitachi-sh705828n-ubqhwcvi5-2x61bjzn111)) **[H]** |
| 1,572,864 B (1.5 MB, `0x180000`) | SH7059 full flash — `SH705927N` | PCMflash module 18 "SH705927N (Hitachi SH7059/1.5MB)" **[H]**; BitEdit SH7059 module "Supported filesize 1.5 Mb" **[H]** |
| 2,097,152 B (2 MB, `0x200000`) | SH72533 full flash — `S7253332N` | PCMflash module 18 "S7253332N (Hitachi SH72533/2MB)"; [origbin's Frontier SH72533 file](https://origbin.com/item/26023-nissan-frontier-sh72533) is exactly 2,097,152 B **[H]** |
| 512 KB / 1024 KB / 2048 KB / 3072 KB | Same calibration, different tool containers. File shops warn explicitly: "Different tools may write the same calibration into files of different size (e.g. 512 KB, 1024 KB, 2048 KB or 3072 KB)" | [V-Tuning product note](https://www.v-tuning.pl/sklep/produkt/plik-oryginalny-nissan-frontier-4000-269hp-vq40de-ecu-hitachi-sh705521n-8x61bdjn4,244023) **[H]** for the practice, **[M]** for which size your 9BGx is |

**I could not find a public, first-hand statement of the byte size of a `9BGxA` dump.** Anything claiming one is inference. The 1,048,576 B figure above is for a *2018* 261 hp Frontier 4.0 file, which is the closest published data point. Treat the size as **[L]** until you read your own unit.

### 2.3 Checksum layout (this part is genuinely well documented)

Nissan SH705x ROMs carry a layered checksum scheme, and the community RE is solid on it. From [nissanecu.miraheze.org/wiki/Checksums](https://nissanecu.miraheze.org/wiki/Checksums) (high confidence — it is backed by working reflash kernels):

1. **`ck_std`** — two `u32` slots in ROM, `sumt` and `xort`. `sumt` = 32-bit sum of every `u32` in the ROM excluding those two slots; `xort` = XOR of the same. *Continuously recalculated and verified at runtime.* **[H]**
2. **`ck_alt` ("secondary"/"alt")** — same algorithm applied to a sub-region described by the RAMF struct; the `alt_sumt`/`alt_xort` words are stored just after IVT2 (`&IVT2 + 0x400`), region starts `&IVT2 + 0x408`, ends at the FID struct (or arbitrary). Also continuously verified. **[H]**
3. **`ck_alt2`** — present on ROMs that also have RIPEMD-160. Area `&ECUREC` → end of ROM, skipping 4 words (the alt2 sum/xor pair, the first SUM16 offset, and `&IVT2 − 4`). **[M]** — the wiki itself flags this as under-documented.
4. **`SUM16`** — two 16-bit sums covering two areas in "recent CAN-type ROMs":
   - area A: `0x8202 … (&IVT2 − 4)`, stored at `0x8200`
   - area B: `(&IVT2 − 2) … end_of_ROM`, stored at `0x10000`
   - Worked table from the wiki: `9HA7D` (7058, 1 M) → IVT2 `0x20004`, area A `0x8202…0x20000`, area B `0x20002…0x100000`; `1A30D` (7059, 1.5 M) → IVT2 `0x20004`, area B `0x20002…0x180000`. **[H]** for those two ROMs.
5. **RIPEMD-160** — some newer ROMs (e.g. `1KA6A`) embed a RIPEMD-160 implementation (same magic constants as SHA-1: `0x67452301` is a good search anchor). The wiki marks this **TODO** — "needs to be investigated". **[M]** that it exists in the family, **unverified** whether a 9BGx ROM uses it.

Practical consequence: any hand-edited 9BGx file needs at minimum `ck_std`, `ck_alt`, `SUM16` (both areas) corrected, and possibly `ck_alt2`/RIPEMD. Tools do this for you — PCMflash module 18 is listed as `[RD/WR/CK]` (read/write/checksum correction) for the whole Hitachi family **[H]**. origbin warns that its Stage-1 files ship with checksums *not* corrected and the buyer must fix them **[H]** — a good illustration that checksum correction is a separate step from editing.

### 2.4 Where stock ROMs are publicly obtainable, honestly

I will separate four categories: (a) free/open community archives, (b) paid file shops, (c) tool-vendor stock databases, (d) the legitimate OEM path.

**(a) Free community archives — and what they actually contain**

- **RomRaider "Nissan stock ROM list"** (`romraider.com/forum`, Nissan ECU Analysis subforum f=65, thread t=11098, 22 pages as of Dec 2026) is the canonical free archive. It has an explicit policy against commercial use: a moderator reply states *"It is forbidden to upload firmware for commercial projects here"* ([thread p.18, May 2023](https://www.romraider.com/forum/viewtopic.php?f=65&start=255&t=11098)) **[H]**. Content skews 2001-2012 (SH7055/SH7058), with the 2017-era SH72533 only now being explored — there is a thread titled *"Anyone working on the later Sh72533 2MB?"* (last post Jul 2026) in the same subforum **[H]** ([f=65 index](https://www.romraider.com/forum/viewforum.php?f=65)). **I found no 9BGx post.** That is a real negative result, not an omission.
- **nissanecu.miraheze.org** (fenugrec's wiki) — the deepest technical resource, but its Rom DB stops around 2017 and has no D40 VQ40DE 2017 rows **[H]** ([Rom_db](https://nissanecu.miraheze.org/wiki/Rom_db), whose own header says "Not updated since ~2017").
- **PCMHacking.net** — I searched it specifically. There is **no** Frontier VQ40 thread. The Nissan content there is: *"Nissan Patrol tune"* (t=7710, ZD30 diesel, Jan 2022) and *"Nissan NERS"* (t=7714, Jan 2022 → May 2023, where `narkeleptk` explains NERS is "OEM J2534 flashing software for aftermarket to be able to flash ecm and tcm with j2534 device on Nissans and Infiniti's" and confirms it works "long as you have the correct calibration to put in flash directory and a compatible j2534 ptd") **[H]**. Those two threads are the useful PCMHacking sources for this task, and they support §2.6 rather than §2.4.
- **ECUForum.ru** — has a "Serial ECU firmware files" category, but the public files there are Infiniti FX35/FX37 and Nissan Quest, **no Frontier 9BG** **[H]** ([ecuforum.ru/files/category/1-seriynye-proshivki-ebu/](https://ecuforum.ru/files/category/1-seriynye-proshivki-ebu/)). What ECUForum *does* have is a paid group-buy package: *"Складчина на пакет прошивок для работы с Nissan/Infiniti SH7058x"* (topic 9534, Aug 2021) — 214 serial software versions across `SH705821N/822N/823N/826N/828N/830N`, delivered as 856 files in four variants (**Original, ORI_E2, MOD, MOD_E2**), encrypted to your dongle serial, **writable only with PCMflash** ("Прошивки предоставляются в крипте под ваш номер ключа в формате загрузчика PCMflash. Запись другими загрузчиками невозможна") **[H]**. I checked that page for `9BG`/`9BN` strings: **zero hits** — the published version list covers 1xx/3xx/Zxx calibrations, not the 2017 9BG family. So: relevant thread, correct format conventions, but **does not contain this vehicle's file**.
- **Digital Kaos** — the relevant thread is *"DIMSPORT ECU Pinout Connection"* (thread 1049702), which is a pinout/PDF index, not a ROM archive. It does list `HITACHI SH7058 NEC022-xxx NISSAN 1033.pdf` among its attachments **[H]** ([digital-kaos.co.uk](https://www.digital-kaos.co.uk/forums/showthread.php/1049702-DIMSPORT-ECU-Pinout-Connection)). Useful for §3, not for ROMs.
- **NefMoto / NefariousMotorsports** — the only Nissan-relevant thread I found is *"HITACHI BED430 Renesas R5F7253FPU"* (topic 15914, Mar 2019), where a member opens a 2017 Juke BED430, finds an `R5F72533FPU`, notes the case is "glued together very well", and that Consult lists it as not replaceable **[H]** ([nefariousmotorsports.com](http://nefariousmotorsports.com/forum/index.php?topic=15914.0)). Directly relevant as a *method* precedent (Hitachi BED/BEM cases are potted/glued), not as a 9BG source.
- **MHH Auto** — three directly relevant threads, all with the same shape (question asked, no answer given):
  - *"2017 Nissan Frontier ECM NEC022-012"* (Nov 2026) — "Can someone guide me which tool can read ECM from 2017 Nissan Frontier its NEC022-012" → next day: "no one can help?" **[H]** ([mhhauto.com](https://mhhauto.com/Thread-2017-Nissan-Frontier-ECM-NEC022-012))
  - *"need full bdm read or backup 16 nissan nv1500"* (Jul 2026) — a tech bricked a 2016 NV1500 4.0 ECM by writing with **the wrong PCMflash protocol (7058 vs 7059)** and is asking for a BDM read of `NEC017-023 BEM3B-300` **[H]** ([mhhauto.com](https://mhhauto.com/Thread-need-full-bdm-read-or-backup-16-nissan-nv1500)). This is the single most useful data point in the whole report: it is direct evidence that (i) the 7058-vs-7059 distinction is live and consequential on this exact ECM family, and (ii) the community itself has not settled which one a given BEM3B3 is.
  - *"HITACH NEC-022 ecu NISSAN PATROL READ/WRITE"* (Nov 2022) — same ECU marking on a TB48DE Patrol, same unanswered question **[H]**
  - *"Nissan Frontier 4.0L Auto"* (Sep 2024) — 2012 Frontier, `Hitachi MEC150-471 C1 2720A`, "what MCU?" **[H]**
- **r/CarHacking** — no Frontier-specific thread. Two threads carry the general method: *"Learning to write to ECU with OpenSource"* (Oct 2020), where u/MotorvateDIY summarises a year of Nissan/Infiniti RE: find maps → determine checksum type and location ("Every time you start the car, the ROM is checked for corruption") → "the final challenge is to reverse engineer the seed/password and the encryption used to upload" **[H]**; and *"J2534 Programming and Seek Key Finding"* (Mar 2020) **[H]**.
- **5channel** — I found nothing relevant. **Unverified/no result.**
- **CarMasters.org** — the relevant thread is *"Nissan NERS 03.xx + 04.xx + ECU Reprogramming files + Operation Manual"* (topic 74425, Apr 2026), which posts NERS installers and a manual and states the important boundaries: NERS 03.xx covers MY1999-2018, 04.xx covers MY1999-2019, **from 2020 programming moved to Consult III Plus**; it works with any J2534 VCI (Scanmatik 2 Pro, MongoosePro Nissan/MFC2, CarDAQ-Plus 3, OpenPort 2.0); and it explicitly **cannot** do diagnostics, live data, service functions, or **keys/immobilizer** — "NERS — это инструмент ИСКЛЮЧИТЕЛЬНО для записи заводских файлов калибровок" **[H]** ([carmasters.org](https://carmasters.org/topic/74425-nissan-ners-03xx-04xx-ecu-reprogramming-files-operation-manual/)). That thread is the best single description of the legitimate reflash path in the whole forum list.

**(b) Paid file shops** — these *do* carry Frontier 4.0 VQ40DE stock files, but the attributions are inconsistent, which tells you something:

| Shop | Listing | Format | Price | Confidence |
|---|---|---|---|---|
| auto-remap.com | `Hitachi SH705823N`, SW `1ZP57A1ZP57AS`, "Frontier 4.0 270hp" | ZIP → `.ori`, rename to `.bin` | €20 | **[H]** for listing ([link](https://auto-remap.com/original-files/HITACHI/F40_E1F9/1ZP57A1ZP57AS)) |
| auto-remap.com | `Hitachi SH705521N`, SW `8X61BDJN4`, "Frontier 4.0 269hp · VQ40DE" | same | €20 | **[H]** ([link](https://auto-remap.com/original-files/HITACHI/FRO_A1AE/8X61BDJN4)) |
| auto-remap.com | `Hitachi MEC100`, "Frontier 4.0 270hp" | `.bin` by e-mail | €20 | **[H]** ([link](https://auto-remap.com/original-files/HITACHI/FROX87A7/FROX87A7)) |
| originalecu.com | `Hitachi SH705521N` `5ZV1GN50`, `8X61BDJN4` (VQ40DE, 269 hp); `SH705823N` `1ZP57A1ZP57AS` (270 hp); `SH705828N`, `MEC100`, `BED501` (270 hp) | `.bin` by e-mail | €18-20 | **[H]** ([Frontier index](https://originalecu.com/make/nissan/frontier/)) |
| stefanel-performance.com | `SH705828N`, HW `UBQHWCVI5`, SW `2X61BJZN111`, 2018 Frontier 4.0 261 hp, **1,048,576 B**, reader PCMflash | e-mail | €34.99 | **[H]** ([link](https://stefanel-performance.com/pages/ori-nissan-frontier-4-0-hitachi-sh705828n-ubqhwcvi5-2x61bjzn111)) |
| origbin.com | "Nissan Frontier SH72533", PN `S7253332N`, **2,097,152 B**, identifiers `7253332 S7253332N 8877527 7421000` | `.bin`, 12 h | — | **[H]** ([link](https://origbin.com/item/26023-nissan-frontier-sh72533)) |
| valenzecu.mx | "BACKUP NISSAN FRONTIER 4.0 2016 **23710-9BN2A**", read with PCM Flash, FLASH only, no EEPROM | digital | 400 MXN | **[H]** ([link](https://valenzecu.mx/products/backup-nissan-frontier-4-0-2016-23710-9bn2a)) — **closest published match to a 9BN-family 2016 truck; no `9BGxA` listing found** |

**None of these lists a `9BGxA` file by name.** The nearest are `9BN2A` (2016, valenzecu) and the generic "Frontier 4.0 261hp" entries. Every shop's own disclaimer says the vehicle name is not enough — match HW/SW against your own read **[H]** (auto-remap: "The vehicle name alone is not enough: the identifiers decide").

**(c) Tool-vendor stock/VR databases**

- **UpRev Osiris** ships stock + "Back to Stock" ROMs with the licence: *"Osiris Tuner includes: 1 Interface Cable, 1 Osiris Re-Flash license, ROM Editor, **Stock ROM, and Back to Stock ROM**"* **[H]** ([tunerzstore listing](https://tunerzstore.com/uprev-osiris-tuner-engine-management-software-free-shipping/)). The 2017 VQ40DE is supported and the ROM matrix is public (see §1.1). This is the cleanest legitimate way to get a matching stock file *and* the ability to return to it. UpRev also has a `$200` "patch fee" path for unsupported non-core ROMs **[H]** (same listing).
- **EcuTek ProECU** — its VQ35DE/HR/**VQ40DE** suite covers **2005-2008 Frontier (D40)** only; the 2020+ VQ38DD Frontier has a separate suite. So EcuTek does **not** cover a 2017 VQ40DE **[H]** ([shop.ecutek.com VQ40DE suite](https://shop.ecutek.com/products/nissan-vq35de-hr-and-vq40de-tuning-suite), [VQ38DD suite](https://shop.ecutek.com/products/nissan-frontier-vq38dd-tuning-suite)). Important correction to a common assumption.
- **HP Tuners** supports `05-19 Frontier (VQ40DE)` at 4 universal credits, MPVI2/2+/3/4 **[H]** ([hptuners.com/vehicles](https://www.hptuners.com/vehicles/)). Its **Stock File Provider** tool pulls factory stock files by segment ID **[H]** ([docs.hptuners.com](https://docs.hptuners.com/Tuner_Tools/Stock_File_Provider/Stock_File_Provider/)) — though the documented flow is GM/Ford/Dodge-centric, so Nissan segment-ID support is **[L]**.
- **BitBox** — has *BitEdit* modules (map editing, keyed to a supported-SW list) and *BitBox* modules (read/write). The **SH7058** Gen1 module is `1024 Kb` and is the one that matches the V6 D40 family; the SH7059 module is `1.5 Mb` **[H]** ([bitedit/catalog/46](https://bitsoftware.com/bitedit/catalog/46), [bitedit/catalog/47](https://bitsoftware.com/bitedit/catalog/47)). Note: I previously cited the SH7059 module's supported-SW list (`19BG2B`, `19BN2B`) as evidence for a SH7059 die in the 2017 Frontier. **That inference is withdrawn** — see the correction in §1.4; the `19BG` prefix also appears on a 2.5 QR25DE ECU.
- **PCMflash** — module 18 (Nissan/Infiniti CAN-bus) covers `SH705822N/828N` (1 MB), `SH705927N` (1.5 MB), `SH725331N` (1.25 MB), `S7253332N` (2 MB), all `[RD/WR/CK]`, plus a generic read-only Hitachi entry; module 27 is "Nissan CAN-bus Generation 2 … SH72533 Gen2 (2014+) calibration" **[H]** ([PCMflash module list PDF](https://scanmatik.ru/downloads/PCM_module_list.pdf); [DJ Autotech module 18](https://dj-autotech.com/en_US/products/pcmflash-module-18)).
- **KESS3 / KTAG (Alientech)** — AltTune's catalogue for the 4.0 V6 261 hp Frontier lists *"Control unit Hitachi MEC80-450 or NEC030 ECU — Variant to be confirmed"*, KESS3 protocols **OBD 2968** and **Boot 1383** **[L]** for the ECU attribution (their own page says "to be confirmed"), **[H]** for the protocol IDs existing in their catalogue ([alttune.com](https://alttune.com/tuning/nissan-frontier-27025/)). Alientech's own vehicle list is the authoritative check ([alientech-tools.com/en/vehicles](https://www.alientech-tools.com/en/vehicles/)).
- **Autotuner** — `NISSAN / Hitachi / BEDxxx/MECxxx / SH705x/SH725xx`, methods **OBD** (read+write via the diagnostic socket) and **DTC** **[H]** ([autotuner ECU page](https://www.autotuner.com/pages/ecu/hitachi-bedxxxmecxxx-sh705xsh725xx)).
- **WinOLS / DAMOS mappacks** — WinOLS is the de-facto editor; the demo version is enough to find and visualise maps ([nissanecu wiki Tools page](https://nissanecu.miraheze.org/wiki/Tools)). DAMOS/A2L definition files for Nissan are not publicly distributed; vendors sell "map packs" (e.g. originalecu advertises "7 WinOLS map packs for the Nissan Frontier, from €54" **[H]**). A genuine Nissan DAMOS for a 9BGx is **unverified** in public.

**(d) The legitimate OEM path — this is the one to lead with**

- **Nissan/Infiniti TechInfo, CONSULT-III plus R2R (Repair-to-Repair)**: $55/day, $250/30 days, $1,250/year; covers diagnostics on 2018+ and **ECU programming back to 1999**, VIN writing 2018+; works with validated J2534 devices (CarDAQ-Plus 3, Mongoose-Plus Wired, TOPDON RLink, LAUNCH Smartlink); **immobilizer diagnosis not supported** **[H]** ([nissan-techinfo.com subscriptions](https://www.nissan-techinfo.com/?tab=subscriptions)).
- **NERS** (Nissan ECU Reprogramming Software): the older J2534 reprogramming app, MY1999-2019, ~$350 licence plus ~$50 **per calibration file** **[H]** ([oemdtc.com/nissan-j2534-reprogramming](https://oemdtc.com/nissan-j2534-reprogramming/); [CarMasters thread](https://carmasters.org/topic/74425-nissan-ners-03xx-04xx-ecu-reprogramming-files-operation-manual/)). From NERS 04.00.01 you must log in with your TechInfo credentials to program **[H]** (Nissan PC479 bulletin text).
- **File purchase mechanics**: you enter the **10-digit ECU part number** (first 5 + last 5), the site returns a purchasable calibration if one exists; the ZIP lands in your account for **24 hours only** **[H]** ([nissan-techinfo ECU data files](https://www.nissan-techinfo.com/?ecu=ciiip&tab=ecu)). A real-world gotcha documented on Diagnostic Network: a 2011 Frontier owner with ECU `23710-9CA1A` initially got no file because the site silently requires *both* halves of the part number typed in the same session **[H]** ([diag.net thread](https://diag.net/discussion/spt9p8pbowtr82gnngcth2nsxu)).
- **A concrete TSB for this exact vehicle**: **NTB18-027** (Mar 22 2018, class EC18-007), "2016-2017 Frontier; MIL ON with P2097 and/or P2099", action = reprogram the ECM via C-III plus **[H]** ([NHTSA PDF](https://static.nhtsa.gov/odi/tsbs/2018/MC-10133206-9999.pdf)). Also **PC479** (Aug 16 2016), a dealer-inventory service action on 103 MY16 Frontiers where "the incorrect ECM ROM data was installed" **[H]** ([oemdtc mirror](https://nissan.oemdtc.com/279/ecm-reprogram-dealer-service-action-2016-nissan-frontier/)). These are your citable, legitimate reasons a 2017 truck's ROM may not match its original build.

### 2.5 "Base file" conventions, summarised

1. Key on **ECUID** (`9BG2A`), not on model/year.
2. Within a family, use the **Master ROM** — UpRev's term; the newest revision that supersedes older ones.
3. Keep **stock and modified as separate files**, and keep the stock read of *your own* ECU, because checksum layout and the `alt`/`SUM16` region boundaries are derived from that ROM's own IVT2/FID structures (§2.3).
4. Expect **different byte sizes for the same calibration** across tools; the shop-side rule is "compare with the size of your own read" **[H]**.
5. `.ori` ≈ `.bin`. Nissan's `.dat`/`.kwp`/`.pdx`/`.xcal` are **not** raw binaries and are for NERS/C-III plus, not for a chip-tuning tool **[H]**.

### 2.6 Licence and legal constraints, stated plainly

- **Nissan's calibration files are licensed, not sold.** TechInfo purchases grant 24-hour download access to a file tied to an account; NERS requires credential login to program **[H]** (both cited above). Redistributing those files is a licence breach regardless of what a forum says.
- **Community archives restrict redistribution.** RomRaider's stock ROM thread explicitly bans uploads "for commercial projects" **[H]**. ECUForum's package is dongle-encrypted and PCMflash-only specifically to prevent resale **[H]**.
- **File shops operate in a grey zone.** Their own disclaimers lean on "motorsport/export" framing: stefanel's German notice invokes "Art. 55 VO (EU) 2018/858" and states that disabling AGR/DPF/SCR voids EU type approval **[H]**. In the US, **§1201 of the DMCA** is the relevant anti-circumvention statute and **§117** the interoperability/repair carve-out; I am not asserting how either applies to a given act, and this is not legal advice **[M]** for the statutory citations themselves.
- **Emissions law is the sharp edge, not copyright.** Reflashing an emissions-certified ECM is regulated under the Clean Air Act (42 U.S.C. §7522) in the US; "off-road use only" language on a tune file does not change that for a registered road vehicle. **[M]**
- **Practical legitimate paths, ranked:** (1) read your own vehicle with an owned tool; (2) buy the calibration from TechInfo and flash with NERS/C-III plus R2R; (3) buy a vendor stock file (UpRev/HP Tuners/BitBox) that comes with a licence and a return-to-stock; (4) buy a shop stock file only to repair/clone a module you own.

### 2.7 Navara D40 V6 stock ROMs — what the renamed search actually found

This is the payoff from re-running under "Navara". **Yes, there are publicly posted VQ40DE D40 stock ROMs under the Navara name — but they are 2005-2011 vehicles, not 2017, and they are ECUID `1EC…`/`5X…`, not `9BG…`.**

#### 2.7.1 A genuinely public, free, posted ROM (the one thing the Frontier search never found)

**[H]** — RomRaider thread *"Need definition file please"*, topic **t=22909**, posted **23 Dec 2026** ([romraider.com/forum/viewtopic.php?f=65&t=22909](https://www.romraider.com/forum/viewtopic.php?f=65&t=22909)):

- Vehicle: **Australian Nissan Navara D40, VQ40DE, manual transmission**
- **ECU part number / internal ID: `23710-EC570` / `1EC570`**
- **Processor: Renesas SH7058, 1 MB ROM dump**
- **"I've attached my stock rom."** — the ROM is attached to the post (attachment requires a forum login to download; the post itself is public)

This is the closest thing to the deliverable the brief was after: a VQ40DE D40 owner publicly posting a stock read, with the die and size stated. It is **not** a 2017, and it is **not** a `9BGx`. But it is the same engine, the same platform, and it settles the die question for the family (§1.4).

#### 2.7.2 ROM IDs, sizes and URLs for the Navara V6

| ECUID / SW | Part number | Vehicle | Size | Where | Confidence |
|---|---|---|---|---|---|
| **1EC570** | 23710-EC570 | 2008 AU Navara D40 VQ40DE MT | 1 MB (1,048,576 B), SH7058 | **Free**, attached to [RomRaider t=22909](https://www.romraider.com/forum/viewtopic.php?f=65&t=22909) | **[H]** |
| **1EC420** | — | 2008 Navara 4.0 V6 269 hp, 6MT | **1,048,576 B** exactly | €34.99, PCMflash OBD read — [stefanel](https://stefanel-performance.com/pages/ori-nissan-navara-4-0-v6-269hp-hitachi-hitachi-1ec420) | **[H]** |
| `EC420` | — | 2007 Navara VQ40DE MT (Master ROM) | — | UpRev support matrix | **[H]** |
| `EC47B` | — | 2008 Navara VQ40DE AT | — | UpRev support matrix | **[H]** |
| `EC51A` | 23710-EC51A | 2008 Navara VQ40DE AT | — | UpRev matrix; PartsWorld NZ lists a 23710-EC51A from a 2007 VQ40DE VSK double cab | **[H]** / **[M]** |
| `5X14A` | — | 2010 Navara VQ40DE MT | — | UpRev support matrix | **[H]** |
| — | 23710-5X03A | 2011 & 2012 NZ Navara D40 VQ40DE double cab (RE5R05A auto) | — | PartsWorld NZ salvage, with chassis + engine numbers | **[H]** |
| — | 23710-EC05A, 23710-EC07E | Navara D40 VSK 4.0 petrol, 2005-2015 (listing range) | — | Niss 4X4 Autospares AU, AUD 169, 25 in stock each | **[H]** |
| — | 23710-EC470, 23710-EC505 | 2006 Navara D40 VSK VQ40DE | — | PartsWorld NZ salvage | **[H]** |
| `5ZVUDN12` | — | Navara 4.0 269 hp, Hitachi **SH705521N** | — | [originalecu.com](https://originalecu.com/file/0yrq9x2-nissan-navara-4-0-269hp-hitachi-sh705521n-5zvudn12) | **[H]** |
| `19BA5A00000` | **23710-9BA5A** | "NP 300 – Navara 4.0L Gasoline", D40 2005→2015 | "project size 100000" (hex → 1,048,576) | [cartelematics](https://www.cartelematics.fr/winols/25195-NP+300+-+Navara...19BA5A00000..html) €20; [cairocar4u](https://cairocar4u.com/product/19ba5a00000-bin) USD 20 | **[H]** for the listing, **[L]** for it actually being a Navara — see the warning below |

**Warning on the `19BA5A00000` / `23710-9BA5A` listing.** Cartelematics catalogues this under "NP 300 – Navara 4.0L Gasoline, D40 2005→2015", but `23710-9BA5A` is documented by Nissan's own US parts catalogue as a **2011 Frontier 4.0L 2WD** ECM (superseded by 9BA5B) **[H]** ([parts.nissanusa.com](https://parts.nissanusa.com/parts/nissan-engine-control-module-ecm-237109ba5a)). The file shop has most likely put a US Frontier calibration under a Navara label. This is a concrete illustration of why the shops' own advice is "the vehicle name alone is not enough: the identifiers decide" — and a reason to treat any Navara-labelled file whose part number is a `9BA`/`9BG` as a US file.

#### 2.7.3 Forum results, forum by forum (including the ones that came up empty)

| Forum | Result for Navara D40 4.0 VQ40DE | Confidence |
|---|---|---|
| **RomRaider** (f=65) | **The one public free ROM** (t=22909, 1EC570, SH7058, 1 MB). Also the canonical stock-ROM list t=11098, whose Navara content is *diesel* (EB310, YD25DDTi, EURO3) posted in 2014 | **[H]** |
| **MHH Auto** | *"navara D40 original file need"* (Oct 2024) — a buyer wanting a stock file back after an unknown remap; `Alexejlaz` (VIP) replies "HERE YOUR FILE" with a password-gated attachment **[H]** ([thread](https://mhhauto.com/Thread-navara-D40-original-file-need)). *"Help with Nissan Navara D40 SH7058 Addresses Please?"* (Feb 2024) — a tuner attaches an **Ori (PCM Tuner Flash)** read and asks for MAP-sensor linearisation addresses **[H]** ([thread](https://mhhauto.com/Thread-Help-with-Nissan-Navara-D40-SH7058-Addresses-Please)). Both are 2.5 diesel in all likelihood, but the second confirms SH7058 + PCMflash for D40 | **[M]** on engine, **[H]** on the thread existing |
| **ECUForum.ru** | The SH7058x group-buy package (topic 9534) is Frontier/Nissan-wide and has no 9BG or 1EC rows; its published list is 1xx/3xx/Zxx calibrations | **[H]** |
| **CarMasters** | Only the NERS software thread (topic 74425). No Navara ROM | **[H]** |
| **Digital Kaos** | Only the Dimsport pinout index (1049702), which includes `HITACHI SH7058 NEC022-xxx NISSAN` and `HITACHI SH7058 MEC100 NISSAN` sheets | **[H]** |
| **ECU Connections** | **Blocked.** The forum requires registration to view anything: "MUST BECOME A MEMBER TO VIEW REST OF THE FORUM". I could not search it, so I cannot report either way | **unverified** |
| **ECUEdit** | No forum of that name surfaced in searches; ECUEdit is a commercial ROM-editing product (EcuTek-adjacent), not a thread archive | **unverified** |
| **Chiptuningforum** | No relevant thread surfaced. Commercial file vendors (LYTECH, MyChiptuningFiles, ecufiles.io) cover "Navara 4.0 V6 269 hp" but that is a service, not a posted ROM | **[M]** negative |
| **HP Academy** | No D40 VQ40DE content. HP Academy is paid training; the only Nissan CAN mention I found is Haltech's firmware note | **[M]** negative |
| **Link ECU** | **No D40 support at all.** Link's Nissan plug-in range is 300ZX, 350Z, GT-R, S13, S15 and TB48 Patrol — no Navara, no VQ40DE | **[H]** ([linkecu.com downloads](https://linkecu.com/pages/downloads), [plug-in ECUs](https://linkecu.com/collections/plug-in-ecus)) |
| **Haltech** | Indirectly relevant: firmware **Nexus V1.24.1 / Elite V3.10.1** (Oct 2023) added a **"Nissan Navara D40 2012" Vehicle CAN** option — useful if you are running a standalone and need the dash/ABS to talk, and evidence that the D40 CAN dataset is documented well enough for a third party to implement | **[H]** ([haltech.com tech news](https://www.haltech.com/news-category/tech/)) |
| **nissan-navara.net** | *"4.0 v6 petrol D40 Auto 4x4"* (Mar 2017) — the "only 50 registered in the UK, bulk of sales in Australia" thread. Best public statement of the UK V6 rarity | **[M]** |
| **navaraforum.com** | *"Nissan Navara ECU"* (t=38980, Oct 2022) — the red/black connector-lever and VSK-vs-MNT incompatibility thread | **[M]** |
| **Nissan-specific: PartSouq** | **The best structural source.** Catalogues the V6 D40 under `NAVARA SPA MAKE` (Destination SAF, VQ40DE, `200705-`) and `NAVARA SPN MAKE` (Destination AST, VQ40DE, `200505-`), and separately `NAVARA THI MAKE` (QR25DE only, `23710-KH40A`/`KH47A`) | **[H]** ([SPA](https://partsouq.com/catalogs/nissan/vehicle/navara-spa-make-c6a5l/engine-electrical-sfdu09/engine-control-module-sfdzwp/), [SPN](https://partsouq.com/catalogs/nissan/vehicle/navara-spn-make-ccmtl/engine-electrical-sox9wp/engine-control-module-soxa89/), [THI](https://partsouq.com/catalogs/nissan/diagram/navara-thi-make-c69d5/engine-electrical-sfa87d/engine-control-module-sfaxyh/226-dfaxzd/plain/)) |
| **Nissan-specific: PartSouq, Frontier side** | For contrast, the US Frontier VQ40DE numbers in the same catalogue are `23710-ZP37A` (2005-09→2006-09), `23710-ZP51A` (2006-09→2008-07), `23710-ZS02A` (2007-09→2008-07) — a **completely different series** from the Navara's `EC`/`5X` | **[H]** |

**Bottom line on §2.7:** the renamed search found a **free public VQ40DE D40 ROM** (1EC570, SH7058, 1 MB, RomRaider) that the Frontier-only search missed entirely, plus a coherent `EC`/`5X` part-number series and a 1,048,576-byte commercial file with an exact size. It did **not** find a 2017 `9BGx` file, because none of those vehicles exist outside North America.

### 2.8 Navara-specific licence/market note

The EU file shops frame their Navara products under the motorsport/export exemption and state that disabling AGR/DPF/SCR voids EU type approval (Art. 55 VO (EU) 2018/858) **[H]** (stefanel's German notice, on every product page). For a **petrol** V6 that framing is largely irrelevant — there is no DPF/EGR to delete — which is one reason the V6 gets less attention than the diesels in the EU shops: the commercial motive (emissions deletion) does not exist. That is my inference, not a sourced claim **[L]**.

---

## 3. Communication protocols in and around the ECU

### 3.1 The three diagnostic generations, and which one this truck uses

| Generation | Physical | Speed | Where it appears on a 2017 D40 |
|---|---|---|---|
| **Consult-I / DDL1** | Nissan 14-pin "Consult" connector near the fuse box; 3-wire bus: TX (12 V idle-low), RX (open-collector, 5 V idle-high), **CLK at 153.6 kHz** (16× the data rate, free-running, generated by the tester) | **9600 baud, 8N1**, LSB-first | **Not used on this vehicle.** Legacy 1989-2000. Init string `FF FF EF` → ECU replies `10` **[H]** ([obdtester.com/nissan_ddl](https://www.obdtester.com/nissan_ddl); [Consult protocol spec issue 7](https://clara.nz/docs/cars/Nissan/Consult%20(Diagnostics%20Interface)/Consult-Protocol-specification-issue-7.pdf); [pinoutguide 14-pin](https://pinoutguide.com/CarElectronics/nissan_14pin_diag_pinout.shtml)) |
| **Consult-II / DDL2** | **K-line on J1962 pin 7**, optional L-line on pin 15; ISO 9141-2 for generic OBD, **ISO 14230-4 (KWP2000)** for the enhanced "Consult-II" session | **10,400 bps**, fast-init, tester `0xFC` → dest `0x10`, physical addressing | **Present but vestigial.** The 2016 D40 LAN section lists `DDL2 K-LINE` as a harness name used "for trouble diagnosis", alongside `DDL1 Tx Rx` and `Diag on CAN` **[H]** ([2016 Frontier FSM, LAN.pdf, LAN-6](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf)). And the ECM still has a **K-LINE terminal at E55 pin 104** **[H]** ([rusefi pinout](https://github.com/rusefi/rusefi_documentation/blob/master/OEM-Docs/Nissan/2017-Nissan-Frontier-VQ40DE-ECM-pinout.md); FSM E55 end view). |
| **Consult-III / III+ and "Diag on CAN"** | **ISO 15765-4 on CAN-H/CAN-L, J1962 pins 6/14** | **500 kbps**, **11-bit** IDs | **This is the primary path on a 2017.** FSM: `Diag on CAN — CAN-H CAN-L — It is used for trouble diagnosis and control` **[H]** (LAN-6). The FSM's generic-scan-tool section states `ISO15765-4 is used as the protocol` **[H]** ([2016 Frontier EC.pdf](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2010%20Frontier%20D40%20Service%20Manual%20USDM%20(SM0E-1D40U0)/EC.pdf)). |

**11-bit vs 29-bit.** ISO 15765-4 requires a legislated-OBD ECU to use **one** identifier size, either 11-bit or 29-bit, and to accept the matching functional request ID **[H]** (ISO 15765-4:2005 §6.3.1.2, [copy](https://testerpresent.com.au/DiagInfo/ISO%2015765-4%202005E.pdf)). Nissan light-duty uses **11-bit**: `7E0` request / `7E8` response for the ECM, `7DF` functional **[H]** ([Cross-Manufacturer Scan Tool Implementation Reference §7.2, §14.6](https://testerpresent.com.au/DiagInfo/Scan_Tool_Cross_Manufacturer_Implementation_Reference.pdf); [Pelican Frontier parameter list](https://pelican.clutch.engineering/cars/nissan/frontier/parameters) shows `Module 7E0 → 7E8 Engine` for this vehicle).

**Independent confirmation from a real truck.** The rusefi project published a 24-second CAN capture from a 2017 Frontier 4.0 (`2017_Frontier_FWD.log`, BUSMASTER 3.2.2, channel "Canary1 - **500000 bps**") **[H]** ([log](https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log)). I parsed it: **31 unique IDs, all standard 11-bit frames, zero extended frames, no `7Ex` traffic** (it is a broadcast-only listen, not a diagnostic session). The high-rate set is `0x002, 0x352, 0x372, 0x374, 0x375, 0x384, 0x386, 0x421, 0x505, 0x533, 0x534, 0x581, 0x640, 0x644, 0x645, 0x658, 0x734` at ~10-100 Hz, with slower body IDs at `0x042, 0x852, 0x853, 0x856, 0x861, 0x901, 0x1057, 0x1361, 0x1376, 0x1408, 0x1477, 0x1549, 0x1573, 0x1762`. This confirms 11-bit/500 k on the vehicle bus and gives a starting ID map — but I have **not** mapped those IDs to modules, so treat the ID→module mapping as **unverified**.

### 3.2 The reflash/bootloader protocol over OBD

There are two layers, and confusing them is the classic mistake.

**Layer 1 — the ECU's own ISO 14230 "Consult-II" service set** (K-line, and the same SID tree over CAN on later units). From the Nissan RE wiki's [C2_14230 page](https://nissanecu.miraheze.org/wiki/C2_14230) — this is the best public description of the SID tree **[H]** for the SH705x K-line family, **[M]** for applicability to a 2017 CAN unit (the wiki itself flags "TODO: document availability… between K line command set and CAN-only UDS / iso14229"):

Supported SIDs: `09` ReadVIN, `11` ResetECU, `12` ReadFreezeFrame, `14` ClearDTC, `17` ReadDTC, `1A` ReadECUId, `20` StopDiagnosticSession, `21` RDBLI, `22` RDBCI, `27` SecurityAccess, `30` IOControlLocalId, `31` StartRoutine, `32` StopRoutine, `33` RequestRoutineResults, **`34` RequestDownload**, **`36` TransferData**, **`37` RequestTransferExit**, `3B` WriteDataByLocalId, `3E` TesterPresent, `81` StartCommunication, `82` StopCommunication, `A3` ReadDTCTime, `AC` RequestDynamicallyDefinedLocalId. Manufacturer-specific: `A0`, `A3`, `A4` (ReadByte), **`BF` RAM jump** (`BF 00` check / `BF 01` jump).

Sub-function detail worth quoting: `27 01` RequestSeed → ECU returns a 32-bit seed; `27 02` + 4-byte key. `34 80` RequestDownload prepares the transfer. `36` carries `BLOCKNO_H BLOCKNO_L` + up to 0x20 bytes. `37` returns **`7F 37 91`** if the checksum is bad. `1A` has manufacturer IDOPTs `80/81/82/83` (ISO 14230 reserves `0x80-0xFF` for manufacturer-specific).

**The actual reflash sequence** (from [nisprog's command reference](https://deepwiki.com/fenugrec/nisprog/3.1-command-reference) and the [Firmware RE page](https://nissanecu.miraheze.org/wiki/Firmware_re)):

```
SID 27 (unlock, see §4.1)
 → SID 34 80 (RequestDownload)
 → SID 36 (TransferData: RAM kernel payload, encrypted with the SID36 key)
 → SID 37 (checksum)
 → SID BF (RAM jump)      ← ECU now running npkern from RAM
 → kernel SID 0xBC subcommands: unprotect / erase block / write 128-byte chunks
```

The kernel is loaded to a firmware-dependent RAM address, padded to a 32-byte multiple, and must be ≤ ~10 KB (`KERNEL_MAXSIZE`). The payload is encrypted with the `genkey1` algorithm and the SID36 key **[H]**.

**Layer 2 — the MCU's own flash programming modes** (Renesas SH-2E, §1.5), used for bench/boot work:

| Mode | MD2/MD1/MD0/FWE | What it does |
|---|---|---|
| Boot mode | 1/0/0/1 | SCI-based; **erases both user MAT and user boot MAT**; auto bit-rate adjust |
| User program mode | 1/1/1/1 | Programs user MAT only, via a downloaded program |
| User boot mode | 1/0/0/0 | Runs your own boot program from user-boot MAT |
| Programmer mode | 0/1/1/0 (per FSM table) | Off-board PROM programmer |

**[H]** — SH7058 manual §23 / Table 4.1; the mode-bit table is also reproduced in the [RomRaider unbrick thread](https://www.romraider.com/forum/viewtopic.php?f=65&start=45&t=12821) where a user quotes "Boot Mode requires RES:1 FWE:1 MD0:0/1 MD1:0 MD2:1; Programmer Mode requires RES:1 FWE:0/1 MD0:1 MD1:1 MD2:0".

**Bench/boot-pin mode in practice (physical access required):**

- Two sets of 6 test pads on the PCB back: one is power (`VBat`, `GND`, `+5V`), the other has **WDT (PL5), MD1, SCI1_TX, SCI1_RX, nRES** **[M]** ([Bootmode wiki page](https://nissanecu.miraheze.org/wiki/Bootmode)). Equivalent pads exist on the component side.
- Sequence: hold `nRES` low through ≤22 Ω, hold `MD1` low through ≤22 Ω, power up **while injecting a WDT pulse train**, release `nRES`, verify WDT still pulsing and `nRES` still 5 V for 2-3 s **[M]**.
- Handshake test at **19200 bps 8N1**: send `0x00` up to 30× until `0x00` echoes, send `0x55` (bit-rate adjust) → receive `0xE6` ("boot OK"); `0x20` = supported-device inquiry, reply contains ASCII e.g. `0601` + `HD64F7058` **[M]**.
- **These MCUs erase the whole ROM on entering programming mode.** The wiki says this in bold; the RomRaider thread corroborates with a real 370Z brick/unbrick **[H]** for the warning's importance.
- Nissan-specific twist vs Subaru: `nRES` is pulled up internally *and* driven by an external supervisor (the wiki names a `789101` mask-ROM supervisor on type-A boards), so hardwiring `nRES` to Vcc is wrong; and `SCI_RX` may sit behind a resistor to the K-line transceiver (`L9762`), so two transmitters on the line is tolerated but a 5.6 kΩ pull-up on `SCI_RX` was needed on some boards to kill crosstalk **[M]** ([Bootmode](https://nissanecu.miraheze.org/wiki/Bootmode); [RR unbrick thread](https://www.romraider.com/forum/viewtopic.php?f=65&start=45&t=12821)).

### 3.3 UDS

- The 2017 truck's legislated diagnostics are **ISO 15765-4 / SAE J1979** on 11-bit CAN **[H]** (FSM + log above).
- Enhanced (non-emissions) Nissan diagnostics on this generation are "UDS-like" rather than strict ISO 14229: `22` ReadDataByIdentifier with manufacturer DIDs in the `$1xxx-$9xxx` range, plus routines for throttle relearn, CVT reset, steering-angle calibration **[M]** ([Cross-Manufacturer reference §14.6](https://testerpresent.com.au/DiagInfo/Scan_Tool_Cross_Manufacturer_Implementation_Reference.pdf)). Confirmed in practice for this vehicle: Pelican's Frontier parameter list shows `Service 22 DID 1103` → "Battery voltage, engine module", `Module 7E0 → 7E8` **[H]** ([pelican.clutch.engineering](https://pelican.clutch.engineering/cars/nissan/frontier/parameters)).
- Nissan genuinely moved to UDS on the *newer* Hitachi RH850 generation — PCMflash module 59 is literally "Renault/Nissan UDS" covering `1.2L Hitachi BEM548 UDS (R7F701216/4MB)`, `1.8T/2.0T Hitachi UDS (RH850/4MB)`, `Hitachi BED511` **[H]** ([PCMflash module 59 description](https://eobd.ru/pcmflash-module-59)). Whether the 2017 BEM3B3/NEC022 is "UDS" or "KWP-style SIDs over CAN" is **unverified** — the tool vendors put it in the Gen1 CAN bucket, not the UDS bucket.

### 3.4 Pinouts and baud rates (ECU side, 2017 VQ40DE)

From the rusefi transcription of Mitchell diagram 561664-561668 and the FSM E55 end view — **[H]** for the pin numbers, with the two sources agreeing on E55:

**Power / ground / comms (the bench-relevant subset):**

| Function | Terminal | Wire | Note |
|---|---|---|---|
| Battery + (hot at all times) | **F73 pin 26** | RED/BLK | via fuse 53 (20 A) from IPDM E/R E121 pin 30 |
| ECM relay coil drive | **F73 pin 31** | BRN | to IPDM E/R E119 pin 7 |
| ECM relay output (switched power) | **F57 pin 49** | GRY | power monitor node |
| Ignition switch input | **E55 pin 109** | WHT/RED | `IGNSW` |
| Grounds | **F73 pin 12, F73 pin 16** (to E24), **E55 pins 123, 124, 127, 128** | BRN/PPL/V/GR/B/BR | multiple, all must be tied on the bench |
| **CAN-H** | **E55 pin 114** | BLU (FSM: L) | to "computer data lines system" |
| **CAN-L** | **E55 pin 113** | PNK (FSM: P) | ditto |
| **K-LINE** | **E55 pin 104** | PPL (FSM: V) | ditto |
| VBR (relay output) | E55 pin 121 | RED | IPDM E/R E119 pin 4 |
| Stop lamp switch | E55 pin 122 | LT GRN | |

**A minimal bench harness for a CAN read/write is therefore: +12 V to F73-26, switched +12 V to E55-109, ground to E55-123/124 (and F73-12/16), CAN-H to E55-114, CAN-L to E55-113** — and K-line on E55-104 if your tool needs the fallback **[M]** (this is a synthesis of the pinout, not a vendor-published bench diagram for this exact part; vendors supply their own diagrams after purchase).

**Vendor pinout artefacts that exist publicly for this family** (useful, but *not* verified for BEM3B3):
- Dimsport New Trasdata `HITACHI SH7058 NEC022-xxx NISSAN` pinout sheet (plugin 0481, cable `F32GN037C` for power, flat `F34NTF53` for read, `F34NTF51` for write, **4 LINK jumpers required for reading**) — the sheet exists and is listed in Digital Kaos' index **[H]** for existence ([Digital Kaos index](https://www.digital-kaos.co.uk/forums/showthread.php/1049702-DIMSPORT-ECU-Pinout-Connection)), **[M]** for the cable details (taken from the sibling BED301 sheet, [PDF](https://ecutools.vn/wp-content/uploads/2024/10/ECUTools-Vietnam-Pinout-Dimsport-Open-Mode-Hitachi-BED301-000-Nissan.pdf), which is the same Trasdata family and same cable set).
- `ecu.design` has a page titled *"Pinout Hitachi SH7058 NEC022-XXX Nissan"* — the page blocks scraping (403) but the title/URL are indexed **[H]** for existence, **[L]** for content.
- The generic Hitachi MEC/BED 121-pin bench pinout circulating on vendor blogs (`+12 V` 120 & 109, `GND` 115, `CAN-H` 95, `CAN-L` 87, `K-Line` 85) is for the **old 121-pin** units and **must not** be applied to the 128-pin 2017 ECM **[H]** for the pinout itself ([ecupinouts.com](https://ecupinouts.com/en/hitachi-mec32-37/), [PCMTuner support post](https://pcmtunersupport.blog.jp/archives/14940759.html)), **[H]** for the "wrong connector" warning (rusefi + FSM).

**Baud rates, consolidated:** Consult-I 9600 bps / 153.6 kHz clock; Consult-II K-line 10,400 bps; CAN 500 kbps; SH boot-mode SCI 19,200 bps (auto-adjusted) **[H]** each, per the sources above.

### 3.5 Internal links: MCU ↔ the ECU's own drivers/ASIC

This is the least-documented area, and I will not invent it.

What *is* documented, for the SH705x Nissan boards (not specifically BEM3B3):

- The MCU's **HCAN-II** peripheral (2 channels on SH7058/SH7059) is the CAN controller; an **external transceiver** provides the physical layer. The wiki's type-A board inventory names `L9762` as "all-in-one mess, with voltage regulators, **CAN + K transceivers**, unknown other stuff", plus a `93C66` SPI EEPROM and a `789101` mask-ROM supervisor that provides reset/watchdog **[M]** ([Ecu_hw](https://nissanecu.miraheze.org/wiki/Ecu_hw)).
- **SCI** channels drive the K-line (via the transceiver) and are also the boot-mode interface. On 6Z68A, `SCI_RX` reaches the `L9762` through a 3.3 kΩ resistor **[M]**.
- **Injector and ignition drivers are not inside the MCU** — they are external smart drivers/IGBTs on the board, commanded by timer outputs (ATU-II) and GPIO. On this ECM the FSM/pinout shows the MCU-side signals going to coil pins (`IGN 1..6` on F73 pins 11/10/9/15/14/13) and injector pins (`INJ 1..6` on F73 33/44/…/45) **[H]** for the pin functions, **unverified** for the specific driver part numbers on a BEM3B3 board.
- **Wideband A/F sensors** are driven by an external ASIC; the ECM pins are `AF+1/AF−1` per bank (`F57` pins 69, 73, …) **[H]** for pins, **unverified** for the ASIC identity.
- **AUD** (Advanced User Debugger) and **H-UDI** (JTAG) are the two silicon debug ports. AUD has branch-trace and RAM-monitor modes and has been used to dump entire ROMs; the wiki documents an FT232R-based AUD interface with 22 Ω series resistors and 5.6 kΩ pull-ups on `AUD_RST`/`AUD_CK`/`AUD_SYNC` **[M]** ([AUD page](https://nissanecu.miraheze.org/wiki/AUD), [audprog](https://github.com/v-ladimir/audprog)).

The honest summary: **no public schematic or ASIC list exists for BEM3B3-300A1/NEC022.** Everything above is the SH705x-Nissan pattern from 2001-2010 boards. Anyone claiming a full internal block diagram for the 2017 unit is guessing.

### 3.6 NATS / immobilizer traffic: ECM ↔ BCM ↔ IPDM

**Architecture (from the D40 factory service manual, SEC section) [H]:**

- Components: NATS ignition key (transponder), **NATS antenna amplifier** around the key cylinder, **BCM** (which is the NATS control unit), **ECM**, and the security indicator LED.
- The key↔BCM link is **RF**, not a bus: "The NATS uses a digital radio frequency (RF) to transmit a key code between the NATS key ID chip … and the BCM."
- The **BCM↔ECM link is CAN**: "The communication between ECM and BCM uses the CAN communication system" **[H]** ([2016 Frontier SEC.pdf, SEC-8](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/SEC.pdf); also [charm.li NVIS description](https://charm.li/Nissan-Datsun/2005/Maxima%20V6-3.5L%20%28VQ35%29/Repair%20and%20Diagnosis/Accessories%20and%20Optional%20Equipment/Antitheft%20and%20Alarm%20Systems/Description%20and%20Operation/NVIS%20%28Nissan%20Vehicle%20Immobilizer%20System%20-%20NATS%29/)).
- Sequence: key present → BCM verifies key ID → ignition ON → **BCM performs ID verification with ECM** → if OK, ECM permits start. If not, `P1611` / `B2192` **"ID DISCORD, IMMU-ECM"** is set and the engine will not start **[H]** ([P1611 page, charm.li](https://charm.li/Nissan-Datsun/2011/Frontier%202WD%20L4-2.5L%20%28QR25DE%29/Repair%20and%20Diagnosis/A%20L%20L%20%20Diagnostic%20Trouble%20Codes%20%28%20DTC%20%29/Testing%20and%20Inspection/P%20Code%20Charts/P1611/)).
- The CAN-level framing of that handshake (which CAN IDs, which payload) is **not published**. The service manual describes the *behaviour* and the DTCs, not the frames. **Unverified.**
- **IPDM E/R** is on the same CAN and is the power distributor: it feeds the ECM relay, the throttle-motor relay, and fuse 53 to ECM `BATT`. It also has a documented fail-safe: "When CAN communication with ECM and BCM is impossible, IPDM E/R performs fail-safe control" **[H]** (SEC.pdf §CAN COMMUNICATION CONTROL). **CORRECTION:** an earlier version of this report called IPDM "a power/relay participant, not an immobilizer participant" **[M]**. The FSM contradicts that. Its own maintenance warning reads: *"It is necessary to perform NATS ID registration when replacing any of the following part. If it's not (or fail to do so), the electrical system may not operate properly. • BCM • ECM • **IPDM E/R** • Ignition key • NATS antenna amp. • **Combination meter**"* **[H]** ([2016 Frontier SEC.pdf](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/SEC.pdf), "MAINTENANCE INFORMATION"). So **IPDM E/R is a NATS participant of undocumented role**, and so is the **combination meter** — neither of which the wiring predicts. Treat "NATS is only BCM↔ECM" as wrong. **[H]** for the list; **unverified** for what the IPDM and meter actually contribute to the handshake.
- **Key capacity and registration:** up to **5 keys**; registration erases the existing NATS ID first and re-registers all keys at once; ECM, BCM, ignition key and remote-keyless receiver replacement all require registration; "NATS trouble diagnosis, system initialization and additional registration … must be carried out using CONSULT" **[H]** (SEC.pdf SEC-8, "Precautions for key registration").
- **ECM replacement has a special case**: the **"ECM RE-COMMUNICATING FUNCTION"** — if the ECM is **brand new (never energized on-board)**, you install it, turn ignition ON **with an already-registered key**, hold ≥5 s, turn OFF, start. No Consult initialisation needed. If the ECM is *not* brand new, you must use Consult Immobilizer mode **[H]** (SEC.pdf SEC-7, INFOID:0000000012563996/97). This is the single most useful repair fact in this section.
- **Consult III Plus R2R does not do immobilizer** ("Immobilizer diagnosis not supported" on both R2R tiers) **[H]** ([nissan-techinfo](https://www.nissan-techinfo.com/?tab=subscriptions)). So the legitimate DIY path for NATS work is a dealer, or a locksmith tool with the appropriate (licensed) capability — not the J2534 reflash subscription.

### 3.7 Do Navara / EU-market units differ in protocol?

**Short answer: the CAN picture is the same; the diagnostic generation is not, and that difference tracks model year rather than market.** **[H]** for the generation split, **[M]** for the market attribution.

| Aspect | 2005-2011 Navara/Frontier V6 (MEC80 era) | 2016-2017 US Frontier V6 (BEM3B3/NEC022 era) |
|---|---|---|
| Primary factory tool generation | **CONSULT-II** — the European 2005 Navara D40 service manual's EC section is written entirely around "CONSULT-II Function (ENGINE)" | **CONSULT-III plus** — the 2016 US manual is written around CONSULT-III and the NTB18-027 procedure explicitly says "Start C-III plus" |
| CAN | Present; CAN-H/CAN-L, with U1000/U1001 CAN-comm DTCs defined | Present; ISO 15765-4, 500 kbps, 11-bit |
| K-line | Present (D40-era DDL2 lineage) | Present on ECM E55 pin 104 |
| OBD requirement | EU petrol: EOBD; AU/NZ/ZA: ADR/whatever local; US: OBD-II | US OBD-II / CARB |

Evidence: the **European** 2005 Navara D40 service manual ([EC.pdf, jdmfsm.info](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2005%20Navara%20D40%20Service%20Manual%20Europe/EC.pdf)) is titled around CONSULT-II throughout and defines `U1000`/`U1001` "CAN COMM CIRCUIT"; it contains no CONSULT-III or ISO 15765-4 references at all **[H]**. The **US 2016** manual's generic-scan-tool section states "ISO15765-4 is used as the protocol" **[H]**. So the protocol change is a **model-year** change (roughly the 2016 refresh), not an EU-vs-US change.

**On the 500 kbps / 11-bit question specifically:** I found no evidence of any market variant running a different CAN bit rate on the D40 powertrain bus. Every independent source — the 2017 US capture (500000 bps), Racelogic's D40 database ("The CAN bus must be configured at a baud rate of 500k"), and the cross-manufacturer reference ("Nissan CAN-H 500 kbps, pins 6/14") — agrees **[H]**. What *does* differ by market is **which messages carry what**: a navaraforum engine-swap thread documents that after fitting a Navara ECU/TCM into a US Frontier, "the engine speed (Tacho) and the accelerator pedal CAN messages are not the same between the Navara and Frontier", producing U1000/U1001 across ECU, TCU, cluster, 4WD and ABS, and that the fix was to swap the **gauge cluster and transfer control unit** **[M]** ([navaraforum.com t=39973 p.2](https://www.navaraforum.com/threads/usa-spec-frontier-yd25-engine-swap.39973/page-2)). That is the strongest public evidence that **D40 CAN payload semantics are market-specific even when the physical layer is identical** — important if you are contemplating a cross-market ECU swap. Note the thread is about a **YD25 diesel**, not a VQ40DE **[M]**, so treat the specific claim as diesel-derived.

**Bench/read implications:** the tools do not distinguish Navara from Frontier — Autotuner has a single `NISSAN / Hitachi / BEDxxx/MECxxx / SH705x/SH725xx` bucket; BitBox FID 300 covers the whole family; PCMflash module 18 covers SH705822N/828N/927N/S7253332N regardless of nameplate **[H]**. That is why the part number, not the nameplate, is the thing to match.

---

## 4. "Key pairs" on the MCU

The phrase "key pair" means four different things in this ECU, and they are independent. I will take them one at a time and be explicit about documented vs inferred.

### 4.1 Consult security access (SID 27 seed/key) — **publicly documented, algorithm published**

This is the best-understood piece of Nissan ECU security, thanks to fenugrec's open-source work.

**Handshake** (ISO 14230 SID 27, over K-line; the same SID exists in the CAN-era service set) **[H]**:

```
tester → 27 01                       (RequestSeed)
ECU    → 67 01 S3 S2 S1 S0           (32-bit pseudo-random seed)
tester → 27 02 K3 K2 K1 K0           (SendKey, 32-bit)
ECU    → 67 02                       (positive) | 7F 27 xx (negative)
```

**Key computation:** `key = fwd_01(seed, scode)` where `scode` is a **32-bit "scrambling code" hardcoded in the ECU firmware**. The same `fwd_01`/`rev_01` pair is used for three things: SID 27 key generation (forward), SID 36 RAM-kernel payload **decryption** (reverse), and SID 36 firmware payload decryption (reverse). Nissan internally calls the algorithm **"01"** **[H]** ([Firmware RE §security/encryption](https://nissanecu.miraheze.org/wiki/Firmware_re)).

- Two algorithm variants are implemented in `nisprog`:
  - **Algo 1 "NPT_DDL2"** — `genkey1(seed, scode)`: splits seed and scode into 16-bit halves and applies two helper transforms (`mess1`, `mess2`) plus a register swap. Test vector published in the source: `seed=0xF811D1E2, scode=0xb4395810 → key=0x55AA6699` **[H]** ([nis_algo1.c](https://github.com/fenugrec/nissutils/blob/master/cli_utils/nis_algo1.c), [nislib.c](https://github.com/fenugrec/nissutils/blob/master/cli_utils/nislib.c)).
  - **Algo 2 "KLINE_AT"** — `genkey2(seed)`: no scode; derives an iteration count `ecx` and index `ki` from selected seed bits, then runs a shift-and-XOR loop over a **16-entry key table** (`0x14FA3579, 0x27CD3964, 0x1777FE32, …`) **[H]** ([nis_backend.c](https://github.com/fenugrec/nisprog/blob/500553bf/nis_backend.c)).
- **Where the scode lives:** not at a fixed offset — it is somewhere in the ROM, found by locating code that writes the computed key to a known RAM slot (`0xFFFF8408` on the ROMs fenugrec examined) **[M]** ([RomRaider SID27 post, Aug 2014](https://www.romraider.com/forum/viewtopic.php?f=65&t=10897)).
- **How Nissan's own J2534 software gets the scode — this is the important bit:** fenugrec reverse-engineered the J2534 tool and found it **loads the scode out of the `.dat` calibration file** it downloaded, rather than deriving it. His conclusion: *"all ECU firmware revisions within a family (probably related to part #) use the same scode"* **[H]** for the observation, **[M]** for the generalisation ([same thread](https://www.romraider.com/forum/viewtopic.php?f=65&t=10897)). Practical implication: a purchased Nissan calibration file is itself the key material — one more reason the OEM path is the legitimate one.
- **Key recovery from a dump:** `nisprog gk` sends `27 01`, then scans ECU RAM (`0xFFFF8416` first, then `0xFFFF8000`–`0xFFFFA000` in 128-byte chunks) comparing 32-bit values against a known-keyset database, using SID `AC` to read RAM **[H]** ([command reference](https://deepwiki.com/fenugrec/nisprog/3.1-command-reference)).
- **Three keys per ROM**: one SID27 key and **two** SID36 keys. SID36 key 1 decrypts the RAM kernel; SID36 key 2 is stored but only used by the factory reflash path (in K-line ROMs it is copied into a "preload" struct passed to the payload) **[H]** ([Firmware RE §Of keys](https://nissanecu.miraheze.org/wiki/Firmware_re)).

**Applicability to a 2017 BEM3B3: unverified.** The published work is on SH7055/SH7058 K-line ROMs (2001-2010). The 2017 unit is in the CAN/Gen1 bucket, and the wiki explicitly leaves CAN-era security as a TODO. Assume the *shape* (SID 27 seed/key with a ROM-resident scode, plus SID 36 payload crypto) carries over — that is how every commercial tool's `[RD/WR/CK]` claim on this family is plausible — but do not assume the exact `scode` or key table. **[M]** for shape, **unverified** for constants.

### 4.2 NATS/immobilizer ECU↔BCM pairing — **documented behaviourally, frames not public**

Covered in §3.6. To restate the "key pair" aspect precisely:

- The pairing is **BCM-centric**: the BCM holds the key IDs and the ECM is told "start allowed". The FSM is explicit that "the BCM in this system controls the information necessary to 'tell' the ECM to start the vehicle" **[H]** (NTB03-031 text, [PDF](https://www.5021.tips/ujanja/wp-content/uploads/2024/12/NATSxx-1.pdf)).
- **PIN code**: the older procedure used a **"BCM-specific" 5-digit number** read via CONSULT-II with the purple NATS program card, decoded through ASIST into a **4-digit PIN** for C/U initialisation **[H]** (NTB03-031). For the 2017-era system the FSM simply says "using CONSULT"; third-party locksmith documentation describes an escalation from 5-digit → 12/20-digit pre-PIN → 28-digit rolling codes across 2013-2019, with encrypted BCM processors (RH850) and gateway bypass adapters **[L]** ([amdriveusa IMMO reference](https://amdriveusa.com/immo/vehicle/nissan-frontier-navara-d41/)) — that is a locksmith vendor's page, not an OEM source, and its year boundaries are fuzzy.
- **Does replacing the ECM require re-initialisation?** On this generation: **no, if the ECM is brand new** (the 5-second re-communicating function, §3.6). Yes, via Consult, if it is a used ECM **[H]** (SEC.pdf; NTB03-031 says of the 2005+ system "unlike earlier NATS systems, this NATS system DOES NOT need to be Re-Initialized if the ECM is replaced").
- **Which parts require physical access:** NATS *registration* does not require opening anything — it is an OBD/CAN + Consult operation. What requires physical access is (a) reading the BCM's stored PIN/immobilizer data off the board when the OEM path is unavailable, and (b) any ECM EEPROM work. **[M]**

### 4.3 MCU read-out protection / debug key — **silicon-documented, and notably weak by modern standards**

This is where I can be precise, because Renesas documents it.

- **There is no ID-code-based read-out protection on SH7058/SH7059.** The `SDIDR` register is a *fixed* JTAG IDCODE (`H'001D200F` on SH7058; `H'08016447` on SH7058SF; `H'0800B447` on SH7059F), it "cannot be written via TDI", and "read/write by the CPU cannot be performed" — i.e. it identifies the die, it does not gate access **[H]** ([SH7058 manual §19.3.6](https://www.renesas.com/en/document/mah/sh-2e-sh7058-f-ztat-tm-hardware-manual); [SH7059/SH7058S manual §20.3.6](https://www.renesas.com/en/document/mah/sh-2e-sh7059-f-ztattm-sh7058s-f-ztattm-hardware-manual)).
- **Flash protection is three-layered, and all of it is bypassable by mode pins:**
  1. **Hardware** — `FWE` low forces program/erase-protected. `FWE` is a pin ("Connected to ground in normal operation. Apply VCC during on-board programming") **[H]**.
  2. **Software** — the `FKEY` key-code register (different codes for "download the on-chip program" vs "program/erase"), the `SCO` bit in `FCCS` (clearing it disables downloading the programming program), and the `RAMER`/`RAMS` bit ("When 1 is written to this bit, all flash memory blocks are write/erase-protected") **[H]**.
  3. **Error protection** — `FLER` in `FCCS`, suspends programming on abnormality **[H]**.
- **Consequence, stated carefully:** because protection is pin/key based rather than a fuse, **an attacker with physical possession of the board and the mode pins can read the flash**, which is exactly why every commercial bench tool works by pulling the ECU and using boot mode or BDM/JTAG-style pads. That is a *repair and cloning* capability, not a remote one. There is no published "debug key" that unlocks a Nissan ECU over OBD beyond the SID 27 seed/key of §4.1. **"MCU read-out protection key" as a concept does not exist on this silicon — the correct statement is "there is no read-out fuse; access is gated by mode pins and by the boot-mode erase."** **[H]**
- **A caution that matters for repair**: entering boot mode **erases the ROM**. So "reading" via boot mode on these parts is not a non-destructive dump unless your tool uses a read-capable path (e.g. AUD RAM monitor, or a tool that reads before erase). The wiki's warning is unambiguous **[H]**.
- **`H-UDI` (JTAG)** exists as a separate 5-wire port (TCK/TMS/TDI/TDO/TRST) and is the other physical debug route **[H]** (pin table).

### 4.4 Any documented crypto or rolling-key scheme

- **In the ECU's own protocol:** the only published crypto is the "01" algorithm (`fwd_01`/`rev_01`) of §4.1, used for SID 27 and SID 36. It is a lightweight reversible transform keyed by a 32-bit scode — **not** a modern block cipher. RIPEMD-160 appears in *some* newer ROMs for integrity, per the checksum page, but its role is checksum/hash, not authentication, and the wiki marks it TODO **[M]**.
- **In the immobilizer:** the key↔BCM link is RF with a transponder ID; the BCM↔ECM link is CAN with an ID-verification exchange. No public source describes the CAN payload or any rolling-code construction for the *ECM↔BCM* pair. Claims of "rolling codes" in the 2013-2019 Nissan immobilizer come from locksmith vendor pages and refer to the **key/BCM** side, with year boundaries that don't match the OEM documents **[L]**.
- **On the silicon:** SH7058/SH7059 have **no** HSM/security module — no ICU-S, no AES engine, no secure boot. (Contrast: the later Hitachi RH850/E1M-S2 `R7F701216` used in 2018+ Nissan/Infiniti does have "ICU-S+IFS" security **[H]**, [Renesas product page](https://www.renesas.com/en/products/rh850-e1m-s2/part-details/r7f701216eabg-ac0).) This is a clean, citable generation boundary: **the 2017 SH705x-class ECU has no hardware root of trust; the 2018+ RH850-class ECU does.**
- **Community-inferred, not documented:** the exact keyset for 9BGx; whether the CAN-era SID 27 uses algo 1 or algo 2; whether a `9BGx` ROM contains RIPEMD-160. All **unverified**.

### 4.5 EU/UK/RoW Navara NATS — and one correction to the framing

**The EU/UK Navara NATS architecture is the same as the US one: key → antenna amp → BCM → ECM over CAN.** **[H]**

The **European 2005 Navara D40** service manual (BL section) states it in the same terms as the US manual:

- Components: "NATS ignition key / NATS antenna amp. located in the ignition key cylinder / Body control module (BCM) / Engine control module (ECM) / Security indicator (Built in combination meter)" — and, in a note: **"The communication between ECM and BCM uses the CAN communication system."** **[H]** ([2005 Navara D40 Service Manual Europe, BL.pdf](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2005%20Navara%20D40%20Service%20Manual%20Europe/BL.pdf))
- Max **5 key IDs** **[H]** — same as US.
- **ECM Re-communicating Function** is present in the EU manual with identical wording: install ECM, ignition ON with a previously-used registered key, hold **≥5 seconds**, OFF, start. "New one means a **virgin ECM which has never been energized on-board**" **[H]**.

So the **new-ECM auto-pair trick is not US-specific** — it works on EU/UK/ROW D40s of the same era. That is the single most useful repair fact for the EU market and it transfers directly.

**Where the EU/UK procedure genuinely differs:**

1. **Tool generation.** The EU manual specifies **CONSULT-II hardware plus CONSULT-II NATS software** and a **NATS program card**: "Insert NATS program card into CONSULT-II … Program card : NATS (AEN04A-1) … Select 'NATS V.5.0'" **[H]** (EU BL.pdf). The US 2016 manual just says "using CONSULT". So an EU D40 needs the older CONSULT-II + NATS card path, not C-III plus R2R.
2. **The PIN chain is explicitly a dealer step in both.** EU manual: NATS initialisation "must be carried out using CONSULT-II hardware and CONSULT-II NATS software"; the 5-digit BCM-specific code → 4-digit PIN decode runs through Nissan's ASIST/iNISCOM. **[H]** for the requirement, **[M]** for the iNISCOM naming (from a third-party locksmith manual, [AD100 Nissan manual](https://dev-srv.tlkeys.com/storage/files/AD100/Nissan_Manual.pdf), which also states the general rule "On CAN systems the immobilizer function is part of the Body Control Module (BCM)").
3. **A market-specific hardware variant exists.** The same AD100 manual notes: the NATS immobiliser unit "is sometimes also fitted with a **dongle unit**, and is fitted on **right hand drive European vehicles** for extra security" **[M]**. That is a real EU/RHD-specific component not present on US trucks. Worth knowing before you assume a UK truck matches a US one.
4. **Australia: NATS is not universal.** A Nissan training document states the D40 **ST-X variants only** carry NATS (V5.0B BCM-controlled, "basically the same as that found on D40 Navara ST-X, R51 Pathfinder, C11 Tiida, Z33 350Z, Z50 Murano & J31 Maxima") **[M]** ([Nissan Learning Academy, Y61 CRD training PDF](http://www.nissanpatrol.com.au/Y61-CRD-TM1.pdf)). So a base-model AU Navara may have **no immobilizer at all** — which changes what "ECU pairing" even means for that vehicle. This is a genuine market difference and it is not in the US documentation.

**Answering the question as asked:** EU/UK units do **not** use a different BCM pairing *procedure* — same CAN handshake, same 5-key limit, same virgin-ECM auto-pair. They use a **different tool generation** (CONSULT-II + NATS card), may have an **extra RHD dongle**, and in Australia NATS may be **absent entirely** on non-ST-X trims.

### 4.6 What requires physical access — summary table

| Task | OBD/CAN only? | Physical access? | Legitimate route |
|---|---|---|---|
| Read DTCs, live data | Yes | No | Any scan tool / Consult |
| Read/write calibration (tune) | Yes, on this family per Autotuner/BitBox/PCMflash | No | Owned tool + owned vehicle, or a shop |
| Full flash read incl. boot area | Usually needs bench/boot | **Yes** | Bench tool with the ECU removed |
| Recover a bricked ECU | No | **Yes** (boot mode + WDT generator) | Bench/boot |
| NATS key registration | Yes | No | Consult (dealer) / licensed locksmith tool |
| NATS on a **used** ECM | Yes | No | Consult Immobilizer mode |
| NATS on a **new** ECM | Yes | No | 5-second re-communicating function, registered key |
| Dump the ROM without a tool | No | **Yes** (AUD / H-UDI) | RE research |
| Extract scode / keyset | From a dump | Indirectly | RE research on your own unit |

---

## 5. What I could not verify (explicit gaps)

1. **The exact MCU die in a 2017 BEM3B3/NEC022.** The V6 D40 family is now well-evidenced as **SH7058 (1 MB)** — see §1.4 — but the 2017-specific unit is still unconfirmed, and the MHH Auto thread where someone bricked a 2016 NV1500 by choosing "7058 vs 7059" proves the ambiguity is live for that exact ECM family.
2. **The byte size of a `9BGxA` full read.** Still not published. But the family is now pinned at **1,048,576 B (1 MB)** by two independent Navara V6 data points (§2.7), so 1 MB is the expected size.
3. **Whether a `9BGx` ROM uses RIPEMD-160 / `ck_alt2`.** Only older ROMs are documented. Related and now **verified**: no public code implements the RIPEMD-160 ROM self-test at all — `nissutils` only *detects* it (magic constants `0x67452301`/`0x98BADCFE` → `has_rm160` flag, never computes), and the wiki's section is still "TODO". So this cannot be settled from open-source tooling even in principle.
4. **The SID 27 algorithm and scode for the CAN-era 9BGx.** Published algorithms are from K-line ROMs.
5. **CAN identifiers for NATS BCM↔ECM exchange**, and the mapping of the 31 broadcast IDs in the rusefi log to modules.
6. **A free, public `9BGxA` binary.** None found on RomRaider, ECUForum, PCMHacking, Digital Kaos, NefMoto, MHH Auto, or r/CarHacking — *and none under the Navara name*, because 2017 V6 D40s were not sold outside North America (§0.3). **Now also verified absent from GitHub**: a systematic code sweep found no `9BGxA`/`9BNxA` image and no 1,048,576-byte Nissan file for this vehicle. Paid shops list adjacent calibrations (`9BN2A`, generic "Frontier 4.0 261hp") but not `9BGxA` by name. One repo (`EL19A-`) *references* `237109BGxx.dat` for 9BG2A-9BG5C in a catalogue TSV while **not containing those files** — easy to over-read as a hit; it is not one.
7. **A public schematic or ASIC inventory for BEM3B3-300A1.**
8. **NEC017/025/032 vs NEC022** — same hardware or not.
9. **EcuTek coverage of the 2017 VQ40DE** — confirmed **not** covered (their suite stops at 2008 for D40), which corrects a common assumption.
10. **ECU Connections** — registration-walled, so I could not search it at all. This is the one forum on the supplied list I could not clear, and it is plausibly where the remaining Navara V6 material lives.
11. **The exact `EC`/`5X` suffix → model-year mapping** for the Navara V6. I have real part numbers on real VINs but not an OEM parts index that assigns each suffix to a year/transmission. PartSouq's Navara SPA/SPN catalogues would answer this but are Cloudflare-gated to scraping.
12. **Whether any GCC-market D40 actually shipped the VQ40DE.** The auto.ae listings say yes (2014-2015, 265 hp), the clubfrontier body-code post says the GCC got QR25DE/YD25DDTi only. These conflict and I could not adjudicate.
13. **A `2371M-…` Nissan ECM series.** The brief suggested it as a possibility; I found no such number anywhere. Recorded as not existing rather than guessed.

---

## 6. Source list (primary, with what each supports)

**OEM / regulatory**
1. [Nissan parts catalogue — 23703-9BM0A](https://parts.nissanusa.com/parts/nissan-engine-control-module-ecm-237039bm0a) and [PartSouq D40 ECM diagram](https://partsouq.com/catalogs/nissan/diagram/frontier-c7eix/engine-electrical-sje1hl/engine-control-module-sjfjzd/226-djfk09/plain/) — blank ECM part numbers, production windows, PNC 22611N.
2. [NTB18-027 (NHTSA PDF)](https://static.nhtsa.gov/odi/tsbs/2018/MC-10133206-9999.pdf) — the 23710-9BGx part-number list for 2017 Frontier VQ40DE; the official reprogram procedure.
3. [Nissan PC479 dealer service action](https://nissan.oemdtc.com/279/ecm-reprogram-dealer-service-action-2016-nissan-frontier/) — "incorrect ECM ROM data", NERS login requirement.
4. [2016 Frontier D40 FSM — LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/LAN.pdf) — DDL1/DDL2/Diag-on-CAN table, 120 Ω termination, CAN fundamental.
5. [2016 Frontier D40 FSM — SEC section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2016%20Frontier%20D40%20Service%20Manual%20USDM%20(SM16EA0D40U0)/SEC.pdf) — NVIS/NATS system description, ECM RE-COMMUNICATING FUNCTION, P1611/B2193, 5-key limit.
6. [2010 Frontier D40 FSM — EC section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2010%20Frontier%20D40%20Service%20Manual%20USDM%20(SM0E-1D40U0)/EC.pdf) — "ISO15765-4 is used as the protocol".
7. [FSM E55 connector end view (2016, VQ40DE)](https://lemon-manuals.la/Nissan-Datsun/2016/Frontier%20PRO-4X%2C%204D%20Pickup%2C%20Automatic%20Trans/Repair%20and%20Diagnosis/Electrical/Wiring%20Diagrams/OEM%20Connector%20End%20Views/ECM%20%28With%20VQ40DE%20Except%20For%20MEXICO%29%20Connector%20End%20View%20%28E55%29/) — pin-by-pin E55 (CAN 113/114, K-line 104, IGNSW 109, grounds).
8. [NTB03-031 NATS key registration](https://www.5021.tips/ujanja/wp-content/uploads/2024/12/NATSxx-1.pdf) — 5-digit BCM code → 4-digit PIN, no re-init on ECM replacement for 2005+.
9. [Nissan TechInfo subscriptions](https://www.nissan-techinfo.com/?tab=subscriptions) / [ECU data files](https://www.nissan-techinfo.com/?ecu=ciiip&tab=ecu) — R2R pricing, coverage, 24-hour file access, no immobilizer.
10. [ISO 15765-4:2005 §6.3](https://testerpresent.com.au/DiagInfo/ISO%2015765-4%202005E.pdf) — 11-bit vs 29-bit requirement, addressing table.

**Silicon**
11. [SH7058 hardware manual REJ09B0046 Rev 3.0](https://www.renesas.com/en/document/mah/sh-2e-sh7058-f-ztat-tm-hardware-manual) — 1 MB flash block map, 48 KB RAM at `H'FFFF0000-BFFF`, mode table, FWE/FKEY/SCO protection, SDIDR, AUD/H-UDI pins, boot-mode SCI.
12. [SH7059/SH7058S manual REJ09B0177 Rev 5.0](https://www.renesas.com/en/document/mah/sh-2e-sh7059-f-ztattm-sh7058s-f-ztattm-hardware-manual) — 1.5 MB / 80 KB RAM variant, user-boot MAT sizes.
13. [SH7059 product page](https://www.renesas.com/en/products/sh7059) / [R7F701216 (RH850/E1M-S2) page](https://www.renesas.com/en/products/rh850-e1m-s2/part-details/r7f701216eabg-ac0) — generation boundary; ICU-S security on the later part.

**Reverse-engineering (community, high quality)**
14. [nissanecu.miraheze.org — Firmware RE](https://nissanecu.miraheze.org/wiki/Firmware_re) — "01" algorithm, three keys per ROM, SID tree, IVT/FID/LOADER layout, `NHU 0xF8` signature.
15. [nissanecu.miraheze.org — Checksums](https://nissanecu.miraheze.org/wiki/Checksums) — `ck_std`, `ck_alt`, `ck_alt2`, SUM16 with the worked 7058/7059 table, RIPEMD-160 TODO.
16. [nissanecu.miraheze.org — C2_14230](https://nissanecu.miraheze.org/wiki/C2_14230) — full SID list, 27/34/36/37 sub-functions, `7F 37 91`, `BF` RAM jump.
17. [nissanecu.miraheze.org — Connect](https://nissanecu.miraheze.org/wiki/Connect) — 10.4 kbps, fast-init `0xFC`→`0x10`, example frames, SHBootmode, AUD.
18. [nissanecu.miraheze.org — Bootmode](https://nissanecu.miraheze.org/wiki/Bootmode) — test pads, nRES/MD1/WDT sequence, 19200 bps handshake, erase-on-entry warning.
19. [nissanecu.miraheze.org — Ecu_hw](https://nissanecu.miraheze.org/wiki/Ecu_hw) — L9762 transceiver/regulator, 93C66 EEPROM, 789101 supervisor, board types.
20. [nissanecu.miraheze.org — Tools](https://nissanecu.miraheze.org/wiki/Tools) — IVT2 at 0x1000/0x2000/0x20004, IDA/Ghidra/WinOLS workflow.
21. [nisprog source — nis_backend.c](https://github.com/fenugrec/nisprog/blob/500553bf/nis_backend.c) and [nissutils — nis_algo1.c](https://github.com/fenugrec/nissutils/blob/master/cli_utils/nis_algo1.c) — the two key algorithms, key table, published test vector.
22. [nisprog command reference](https://deepwiki.com/fenugrec/nisprog/3.1-command-reference) — `gk` RAM scan, `runkernel` sequence, `flblock`.
23. [RomRaider — Nissan stock ROM list](https://www.romraider.com/forum/viewtopic.php?f=65&t=11098) and [p.18](https://www.romraider.com/forum/viewtopic.php?f=65&start=255&t=11098) — the free archive, ECUID/HWID/FID/CKS columns, no-commercial-upload policy.
24. [RomRaider — SID 27 thread](https://www.romraider.com/forum/viewtopic.php?f=65&t=10897) — seed/key handshake, scode in ROM at `0xFFFF8408`, and the finding that Nissan's `.dat` carries the scode.
25. [RomRaider — unbrick thread](https://www.romraider.com/forum/viewtopic.php?f=65&start=45&t=12821) — mode-pin tables, 370Z unbrick, 5.6 kΩ SCI_RX pull-up.
26. [RomRaider — Frontier EA21A definition](https://www.romraider.com/forum/viewtopic.php?f=64&t=18675) — a 2005 VQ40DE dump exists; the ROM-list PDF is wrong about which ECUID.
27. [rusefi — 2017 Frontier VQ40DE ECM pinout](https://github.com/rusefi/rusefi_documentation/blob/master/OEM-Docs/Nissan/2017-Nissan-Frontier-VQ40DE-ECM-pinout.md) — the 128-pin three-connector layout, full pin tables.
28. [rusefi — 2017 Frontier CAN log](https://raw.githubusercontent.com/rusefi/rusefi_documentation/master/OEM-Docs/Nissan/2017-frontier/2017_Frontier_FWD.log) — 500 kbps, 11-bit, 31 IDs (parsed for this report).
29. [rusEFI wiki — Nissan 121-pin variations](https://wiki.rusefi.com/Nissan-121-variations/) — the 121-pin vs 128-pin distinction and the changeover uncertainty.
30. [Digital Kaos — DIMSPORT pinout index](https://www.digital-kaos.co.uk/forums/showthread.php/1049702-DIMSPORT-ECU-Pinout-Connection) — `HITACHI SH7058 NEC022-xxx NISSAN` sheet exists.
31. [MHH Auto — NEC022-012 (2017 Frontier)](https://mhhauto.com/Thread-2017-Nissan-Frontier-ECM-NEC022-012), [NV1500 BDM request](https://mhhauto.com/Thread-need-full-bdm-read-or-backup-16-nissan-nv1500), [NEC-022 Patrol](https://mhhauto.com/Thread-HITACH-NEC-022-ecu-NISSAN-PATROL-READ-WRITE), [2012 MEC150](https://mhhauto.com/Thread-Nissan-Frontier-4-0L-Auto) — unanswered community questions; the 7058-vs-7059 brick.
32. [ECUForum — SH7058x group-buy package](https://ecuforum.ru/topic/9534-skladchina-na-paket-proshivok-dlya-raboty-s-nissaninfiniti-sh7058x/) — Original/ORI_E2/MOD/MOD_E2 convention, PCMflash-only crypto, 214 SW versions (no 9BG).
33. [PCMHacking — Nissan NERS](https://pcmhacking.net/forums/viewtopic.php?t=7714) and [Nissan Patrol tune](https://pcmhacking.net/forums/viewtopic.php?t=7710) — NERS described as OEM J2534 flashing; no Frontier VQ40 content.
34. [CarMasters — NERS 03/04 + files](https://carmasters.org/topic/74425-nissan-ners-03xx-04xx-ecu-reprogramming-files-operation-manual/) — NERS scope (1999-2019, J2534 devices) and its explicit limits.
35. [NefariousMotorsports — BED430 R5F72533FPU](http://nefariousmotorsports.com/forum/index.php?topic=15914.0) — Hitachi case is glued; 2017 Juke precedent.
36. [r/CarHacking — Learning to write to ECU](https://www.reddit.com/r/CarHacking/comments/jg2h7g/learning_to_write_to_ecu_with_opensource/) and [J2534 seed/key](https://www.reddit.com/r/CarHacking/comments/fn8tri/j2534_programming_and_seek_key_finding/) — method framing, checksum-on-boot.

**Tool vendors (compatibility and stock-file claims)**
37. [Autotuner compatibility PDF](https://www.autotuner.com/cdn/shop/files/compatibility-list.pdf) + [Hitachi BEDxxx/MECxxx page](https://www.autotuner.com/pages/ecu/hitachi-bedxxxmecxxx-sh705xsh725xx) — `NISSAN/Hitachi/BEDxxx/MECxxx/SH705x/SH725xx`, OBD R/W.
38. [PCMflash module list PDF](https://scanmatik.ru/downloads/PCM_module_list.pdf) + [module 18](https://dj-autotech.com/en_US/products/pcmflash-module-18) + [module 59](https://eobd.ru/pcmflash-module-59) — the size↔part-number table (SH7058 1 MB, SH7059 1.5 MB, SH72531 1.25 MB, SH72533 2 MB), UDS module for the RH850 generation.
39. [BitBox catalog/63 (Gen1 CAN, FID 300)](https://bitsoftware.com/bitbox/catalog/63), [BitEdit 46 (SH7058, 1024 KB)](https://bitsoftware.com/bitedit/catalog/46), [BitEdit 47 (SH7059, 1.5 MB, lists 19BG2B/19BN2B)](https://bitsoftware.com/bitedit/catalog/47), [vehicle DB](https://bitsoftware.com/portal/misc/cardb-download) — Frontier 4.0 → FID 300.
40. [UpRev support matrix](https://www.uprev.com/support/) — 2017 VQ40DE ROMs 9BG2A…9BG5C, Master ROM concept.
41. [EcuTek VQ40DE suite](https://shop.ecutek.com/products/nissan-vq35de-hr-and-vq40de-tuning-suite) — D40 coverage stops at 2008.
42. [HP Tuners vehicle list](https://www.hptuners.com/vehicles/) — 05-19 Frontier VQ40DE, 4 credits, MPVI2+.
43. [Alientech vehicle list](https://www.alientech-tools.com/en/vehicles/) + [AltTune Frontier 4.0 page](https://alttune.com/tuning/nissan-frontier-27025/) — KESS3 OBD 2968 / Boot 1383, ECU variant "to be confirmed".
44. [MMCFlash module 37 / RH850 module](https://ecutools.eu/chip-tuning/mmc-flasher/) — SH705x/SH7253x CAN, map-area vs full-image distinction.

**Stock-file vendors (format conventions, not endorsements)**
45. [auto-remap Frontier 4.0 files](https://auto-remap.com/original-files/car/nissan/frontier/), [originalecu Frontier index](https://originalecu.com/make/nissan/frontier/), [origbin Frontier SH72533](https://origbin.com/item/26023-nissan-frontier-sh72533), [stefanel 1,048,576 B file](https://stefanel-performance.com/pages/ori-nissan-frontier-4-0-hitachi-sh705828n-ubqhwcvi5-2x61bjzn111), [valenzecu 23710-9BN2A](https://valenzecu.mx/products/backup-nissan-frontier-4-0-2016-23710-9bn2a), [V-Tuning size note](https://www.v-tuning.pl/sklep/produkt/plik-oryginalny-nissan-frontier-4000-269hp-vq40de-ecu-hitachi-sh705521n-8x61bdjn4,244023).

**Protocol references**
46. [Consult protocol spec, issue 7](https://clara.nz/docs/cars/Nissan/Consult%20(Diagnostics%20Interface)/Consult-Protocol-specification-issue-7.pdf) — 9600 baud, 153.6 kHz clock, 12 V idle-low TX, `FF FF EF` init.
47. [obdtester DDL page](https://www.obdtester.com/nissan_ddl) / [pinoutguide 14-pin](https://pinoutguide.com/CarElectronics/nissan_14pin_diag_pinout.shtml) / [pinoutguide OBD-II](https://pinoutguide.com/CarElectronics/nissan_obd2_diag_pinout.shtml) — DDL1 pinout, OBD-II pin functions.
48. [K-Line / ISO 9141 OEM reference §12 (Nissan)](https://testerpresent.com.au/DiagInfo/K-Line%20-%20ISO%209141%20OEM%20Bus%20%26%20ECU%20Addressing%20Reference.pdf) — Consult-I/II/III generations, 10,400 bps, pin 7/15.
49. [Cross-Manufacturer Scan Tool reference](https://testerpresent.com.au/DiagInfo/Scan_Tool_Cross_Manufacturer_Implementation_Reference.pdf) — 11-bit 7DF/7E0/7E8 table, Nissan CAN buses at 500 kbps, UDS-like enhanced services.
50. [Pelican Frontier OBD parameters](https://pelican.clutch.engineering/cars/nissan/frontier/parameters) — `7E0 → 7E8`, Service 22 DID 1103 for this vehicle.
51. [Racelogic Frontier D40 CAN database](https://www.racelogic.co.uk/_downloads/vbox/Vehicles/Other/Docs/Nissan-Frontier%20(D40)%202004-2021.pdf) — 500 kbps, pins 6/14.
52. [Automotive Tech Info — U1000 in Nissan networks](https://automotivetechinfo.com/wp-content/uploads/2021/05/The-Infamous-U1000-Code-A-Study-in-Nissan-Network-Diagnositcs.pdf) — Nissan CAN voltage offsets, 120 Ω terminators, BCM pins 39/40.

**Navara / market-variant sources (added in this revision)**
53. [Wikipedia, Nissan Navara](https://en.wikipedia.org/wiki/Nissan_Navara) — also-called list (Frontier, NP300, Suzuki Equator, ACMAT ALTV), assembly list, per-market engine lists, and the explicit statement that the D23 is four-cylinder only and the D40 stayed on "only with the V6 and automatic transmission".
54. [es.wikipedia.org, Nissan Frontier](https://es.wikipedia.org/wiki/Nissan_Frontier) — the per-country nameplate map: Frontier (US, CA, BO, PE, BR, NI, AR), **Frontier V6 (Mexico)**, Navara (CO, EC, CL, GT, PA, HN), Navara diesel (AU, NZ, EU, BO, NI, CL, PY), Hardbody (ZA), Terrano (CL).
55. [clubfrontier.org — "Making Sense of Sales Market, Body Code, and Source Factory"](https://www.clubfrontier.org/threads/making-sense-of-sales-market-body-code-and-source-factory.369286/) — the D40 / D40M / D40T / D40TT / D40L factory-and-engine matrix. Forum research, not OEM.
56. [australiancar.reviews — D40 Navara 2005-14 spec table](https://www.australiancar.reviews/review-nissan-d40-navara-utility-2005-14/) — VQ40DE listed as **2005-11** only, with 198 kW / 385 Nm.
57. [GoAuto, 29 Jul 2014](https://www.goauto.com.au/future-models/nissan/navara/range/first-drive-nissan-navara-evolves-the-breed/2014-07-29/13413.html) — "strictly diesel in their diet since the 198kW/385Nm 4.0-litre V6 petrol engine was phased out in the D40 during 2011".
58. [Nissan South Africa press release, Nov 2005](https://africa.nissanmotornews.com/en-ZA/releases/nissan-launches-new-double-cab-range) — VQ40DE launched in ZA at 198 kW / 385 Nm in 4x2 and 4x4.
59. [nissan-navara.net — "4.0 v6 petrol D40 Auto 4x4"](https://www.nissan-navara.net/threads/4-0-v6-petrol-d40-auto-4x4.72018/) — "only 50 were registered" in the UK, dropped 2006, bulk of sales in Australia, some in Norway.
60. [pick-up-trucks.de — Navara D40 2005-2015](https://pick-up-trucks.de/nissan-navara-d40-3-generation-2005-2015/) — European range was 2.5 dCi / V9X only; "Außerhalb Europas … auch mit einem 198 kW starken 4,0-Liter-V6-Ottomotor".
61. [RomRaider t=22909 — "Need definition file please"](https://www.romraider.com/forum/viewtopic.php?f=65&t=22909) — **the free public VQ40DE D40 stock ROM**: 2008 AU Navara D40, `23710-EC570`/`1EC570`, **Renesas SH7058, 1 MB**, ROM attached to the post.
62. [stefanel-performance — Navara 4.0 V6 269 hp, SW 1EC420](https://stefanel-performance.com/pages/ori-nissan-navara-4-0-v6-269hp-hitachi-hitachi-1ec420) — **1,048,576 B** exactly, PCMflash OBD read.
63. [originalecu — Navara 4.0 269 hp, Hitachi SH705521N, SW 5ZVUDN12](https://originalecu.com/file/0yrq9x2-nissan-navara-4-0-269hp-hitachi-sh705521n-5zvudn12) — second Navara V6 ROM ID.
64. [cartelematics — "NP 300 – Navara 4.0L Gasoline", SW 19BA5A00000, P/N 23710-9BA5A](https://www.cartelematics.fr/winols/25195-NP+300+-+Navara...19BA5A00000..html) — €20 ORI; the mislabelling case study in §2.7.2.
65. [cairocar4u — 19BA5A00000.bin](https://cairocar4u.com/product/19ba5a00000-bin) — USD 20, in stock.
66. [Nissan US parts — 23710-9BA5A](https://parts.nissanusa.com/parts/nissan-engine-control-module-ecm-237109ba5a) — proves 9BA5A is a **2011 US Frontier 4.0L 2WD** ECM, superseded by 9BA5B.
67. [PartSouq — NAVARA SPA MAKE engine control module](https://partsouq.com/catalogs/nissan/vehicle/navara-spa-make-c6a5l/engine-electrical-sfdu09/engine-control-module-sfdzwp/) — VQ40DE, Destination SAF, production from 200705.
68. [PartSouq — NAVARA SPN MAKE engine control module](https://partsouq.com/catalogs/nissan/vehicle/navara-spn-make-ccmtl/engine-electrical-sox9wp/engine-control-module-soxa89/) — VQ40DE, Destination AST, production from 200505.
69. [PartSouq — NAVARA THI MAKE engine control module](https://partsouq.com/catalogs/nissan/diagram/navara-thi-make-c69d5/engine-electrical-sfa87d/engine-control-module-sfaxyh/226-dfaxzd/plain/) — Thai build is **QR25DE only**, ECM `23710-KH40A` / `23710-KH47A`. The negative proof that `23710-KHxx` is not a V6 number.
70. [PartsWorld NZ — 23710-EC470](https://new.partsworld.co.nz/parts/nissan/navara/3226_d40+2006-2014/88_computerse.c.u/788353135), [23710-EC570](https://new.partsworld.co.nz/parts/nissan/navara/3226_d40+2006-2014/88_computerse.c.u/788353167), [23710-EC505](https://partsworld.co.nz/parts/nissan/navara/3226_d40+2006-2014/88_computerse.c.u/788346374), [23710-EC51A](https://new.partsworld.co.nz/parts/nissan/navara/3226_d40+2006-2014/88_computerse.c.u/788353176), [23710-5X03A (2011)](https://new.partsworld.co.nz/parts/nissan/navara/3226_d40+2006-2014/88_computerse.c.u/787731687), [23710-5X03A (2012)](https://new.partsworld.co.nz/parts/nissan/navara/3226_d40+2006-2014/88_computerse.c.u/788353178) — salvage records with chassis and engine numbers, the basis for the `EC`/`5X` series table in §1.6.
71. [Niss 4X4 Autospares AU — 23710-EC05A](https://niss4x4.com.au/product/nissan-navara-d40-vsk-ecu-p-n-23710-ec05a-genuine-used-2005-2015/) and [23710-EC07E](https://niss4x4.com.au/product/nissan-navara-d40-vsk-ecu-p-n-23710-ec07e-genuine-used-2005-2015/) — two more Navara V6 suffixes, 25 in stock each.
72. [navaraforum.com t=38980 — "Nissan Navara ECU"](https://www.navaraforum.com/threads/nissan-navara-ecu.38980/) — the red-vs-black connector-lever difference and the VSK-vs-MNT incompatibility, with photos.
73. [navaraforum.com t=39973 p.2 — USA-spec Frontier YD25 swap](https://www.navaraforum.com/threads/usa-spec-frontier-yd25-engine-swap.39973/page-2) — the Navara-vs-Frontier CAN payload mismatch (engine speed and APP messages differ), fixed by swapping cluster and transfer control unit.
74. [Alientech Powergate 4 — Frontier 4.0 V6 5AT (2006)](https://www.powergate4.co.uk/product/nissan-frontier-4-0-v6-5at-petrol-2006-261-hp-195-kw/) — **ECU version `MEC80-450`** for the D40 4.0 V6, OBD protocol 2948.
75. [Module Mechanics — MEC80-450](https://modulemechanics.com/product/mec80-450-ecu-with-programming-vin-security-nissan-frontier-ecm-pcm-engine-control-computer-oem/) and [MEC80-450 B1](https://modulemechanics.com/product/mec80-450-b1-ecu-with-programming-vin-security-nissan-frontier-ecm-pcm-engine-control-computer-oem/) — MEC80 marking on 2005-2006 Frontier 4.0L.
76. [PEC Australia — Navara D40 4.0L ECM repair](https://peconline.com.au/products/electronic-control-module-ecm-repair-service-for-nissan-navara-d40-4-0l-rae-ecmec80rep-r1) — OEM refs `MEC80030/MEC80030B1/MEC80060/MEC80060B1` for the Navara D40 4.0L.
77. [allcarpartsonline AU — Pathfinder R51 VQ40 ECU](https://www.allcarpartsonline.com.au/nissan-pathfinder-engine-ecu-r51-05-05-09-13) — `MEC80-020 B1` on a VQ40DE.
78. [2005 Navara D40 Service Manual (Europe) — BL section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2005%20Navara%20D40%20Service%20Manual%20Europe/BL.pdf) — EU NATS description, "communication between ECM and BCM uses the CAN communication system", 5-key limit, ECM Re-communicating Function, CONSULT-II + NATS program card `AEN04A-1`, "NATS V.5.0".
79. [2005 Navara D40 Service Manual (Europe) — EC section](https://jdmfsm.info/Auto/Japan/Nissan/Frontier/D40%20Frontier%20Navara%20(2005-2016)/2005%20Navara%20D40%20Service%20Manual%20Europe/EC.pdf) — the EU manual is CONSULT-II based throughout, with U1000/U1001 CAN DTCs and no ISO 15765-4 reference. The evidence for the model-year (not market) protocol split in §3.7.
80. [Nissan Learning Academy — Y61 CRD training PDF](http://www.nissanpatrol.com.au/Y61-CRD-TM1.pdf) — "D40 ST-X variants only" carry NATS V5.0B; shared with R51 Pathfinder, C11 Tiida, Z33 350Z, Z50 Murano, J31 Maxima.
81. [Autoland / AD100 Nissan NATS manual](https://dev-srv.tlkeys.com/storage/files/AD100/Nissan_Manual.pdf) — "On CAN systems the immobiliser function is part of the Body Control Module (BCM)"; the RHD-European NATS **dongle** variant.
82. [Nissan Mexico — 2020 NP300 Frontier catalogue](https://www.nissan.com.mx/content/dam/Nissan/mexico/brochures/np300-frontier/MY20/np300Frontier_2020_catalogo.pdf) — the Mexican D23 "Frontier" is QR25 / YD25 only, no V6. The D23-vs-D40 disambiguation.
83. [Nissan Mexico newsroom — 2021 NP300 and Frontier launch](https://mexico.nissannews.com/es-MX/releases/las-nuevas-nissan-np300-y-nissan-frontier-2021-se-presentan-oficialmente-en-mexico-mas-robustas-atrevidas-y-emocionantes) — NP300 = base trims, Frontier = upper trims of the same CIVAC-built D23.
84. [QueAutoCompro — Frontier D40 2022 vs Frontier NP300 2021](https://queautocompro.com/nissan-frontier-d40-2022-vs-frontier-np300-2021/) — side-by-side table: D40 = 4.0 V6 petrol / 5AT, D23 = 2.5 four-cylinder diesel.
85. [Nissan SA — "most expansive pickup range", Mar 2017](https://global.nissannews.com/en/releases/nissan-set-to-offer-the-most-expansive-pickup-range-in-south-africa) — by 2017 ZA had NP200 / NP300 Hardbody (2.0, 2.4 petrol, 2.5 diesel — no V6) / Patrol Pickup / new Navara (D23). Confirms no V6 in the 2017 ZA range.
86. [Nissan SA — NP300 Hardbody brochure](https://www.nissan-cdn.net/content/dam/Nissan/za/brochures/NP300_HARDBODY.pdf) — the ZA "Hardbody" is D22-based and four-cylinder only; the name does not denote a D40 V6.
87. [Link ECU — downloads / plug-in ECU list](https://linkecu.com/pages/downloads) and [plug-in ECUs](https://linkecu.com/collections/plug-in-ecus) — Nissan coverage is 300ZX, 350Z, GT-R, S13, S15, TB48 Patrol. **No Navara, no VQ40DE.**
88. [Haltech — firmware news](https://www.haltech.com/news-category/tech/) — Nexus V1.24.1 / Elite V3.10.1 (Oct 2023) added a **"Nissan Navara D40 2012"** Vehicle CAN option.
89. [ECU Connections forum index](https://ecuconnections.com/forum/) — registration-walled; recorded as a search gap rather than a negative result.
90. [MHH Auto — "navara D40 original file need"](https://mhhauto.com/Thread-navara-D40-original-file-need) — Oct 2024, stock file request answered with a password-gated attachment.
91. [MHH Auto — "Help with Nissan Navara D40 SH7058 Addresses Please?"](https://mhhauto.com/Thread-Help-with-Nissan-Navara-D40-SH7058-Addresses-Please) — Feb 2024, an attached "Ori (PMC Tuner Flash)" read on a D40; corroborates SH7058 + PCMflash for the platform.
92. [RomRaider t=11098 — Nissan stock ROM list](https://www.romraider.com/forum/viewtopic.php?f=65&t=11098) — the 2014-era Navara content is **diesel** (EB310, YD25DDTi, EURO3, "all are from nissan navara"), not V6.
