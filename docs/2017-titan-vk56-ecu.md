# 2017 Nissan Titan A61 / VK56VD 5.6L V8 — Factory ECU Technical Report

**Scope.** The engine control module (Nissan calls it ECM; the tuning trade says ECU/PCM) fitted to the 2017 Nissan Titan A61 half-ton and the 2017 Titan XD A61, both with the 5.6 L VK56VD direct-injection V8, US/Canada market. Covers ECU identity, stock binaries, diagnostics and flashing protocols, and the security/keying material around it.

**The platform trap, stated up front.** The 2017 Titan family is **two different trucks that share a cab and a name and almost nothing else**. Nissan's own language: "The TITAN and the TITAN XD do not share any common chassis components … Even the lug nuts are different" **[H]** ([Nissan press release, 11 Feb 2016](https://usa.nissannews.com/en-US/releases/nissan-releases-details-of-upcoming-all-new-half-ton-titan-pickup-at-chicago-auto-show)). This report labels every finding **[HT]** (half-ton A61), **[XD]** (A61 XD) or **[BOTH]** (VK56VD gasoline, applies to both). Where a source does not say which truck, the claim is downgraded to **[M]** or **[L]** and flagged. §0 does the mapping properly. **Do not reuse a Titan XD finding on a half-ton Titan, or the reverse, without checking the part number.**

**How to read confidence.** Every substantive claim is tagged **[H]** high, **[M]** medium, **[L]** low. "Unverified" means I could not find a public source and will not guess. Part numbers, NEC/BED markings and algorithms are only stated where a source states them.

**Ethics/legality framing.** Everything here is written as reverse-engineering and repair knowledge. Nothing in this document is an instruction for defeating an immobilizer or for taking a vehicle that is not yours. Where a procedure touches security material (IVIS/NATS pairing, security access, MCU read-out), the legitimate path is named and physical-access requirements are flagged. See §2.7 for the legal picture on ROM redistribution.

---

## 0. Naming and market aliases (read this before searching)

### 0.1 The nameplate and platform map

| Name | What it actually is | Model code | Engines | Confidence |
|---|---|---|---|---|
| **Titan** (half-ton) | Second-generation light-duty Titan, **own chassis**, 139.8 in wheelbase (crew cab), rack-and-pinion steering, MA210/M226 axles | **A61** | **VK56VD 5.6L V8**, 7AT RE7R01B; a V6 was announced for later | **[H]** ([Nissan 2016-02-11](https://usa.nissannews.com/en-US/releases/nissan-releases-details-of-upcoming-all-new-half-ton-titan-pickup-at-chicago-auto-show); [Wikipedia, Nissan Titan](https://en.wikipedia.org/wiki/Nissan_Titan)) |
| **Titan XD** | Second-generation "bridge" truck, **different chassis** derived from Nissan's commercial NV line, 151.6 in wheelbase, recirculating-ball steering, MA235/MA248 axles | **A61** (Nissan's TSBs write "Titan XD (A61)") | **Cummins 5.0L ISV V8 diesel** (2016-2019) **or VK56VD 5.6L V8**, 7AT RE7R01B (gas) / Aisin A466ND 6AT (diesel) | **[H]** ([Wikipedia](https://en.wikipedia.org/wiki/Nissan_Titan); [NTB17-016e, NHTSA](https://static.nhtsa.gov/odi/tsbs/2017/MC-10126441-9999.pdf)) |
| **A61** | The model code for the whole second generation (2016-2024). **It does not distinguish half-ton from XD** — Nissan's own bulletins write "2017 Titan (A61) 2017 Titan XD (A61)" on the same line | A61 | both | **[H]** (NTB17-016e; [Wikipedia](https://en.wikipedia.org/wiki/Nissan_Titan) marks the code `[citation needed]`, but Nissan's TSBs use it) |
| **A60** | First-generation Titan, 2004-2015, **VK56DE** (port injection), 5AT RE5R05A | A60 | VK56DE | **[H]** ([Wikipedia](https://en.wikipedia.org/wiki/Nissan_Titan)) — listed here because A60 files and A60 ECUs are constantly mis-sold as "Titan 5.6" |
| **NV2500 / NV3500 / NV Passenger** | Full-size commercial vans, **same VK56VD engine and same ECM family**, 2017-2021 | — | VK56VD | **[H]** ([Nissan parts, 23703-EZ32B](https://parts.nissanusa.com/parts/nissan-engine-control-module-ecm-23703ez32b): "5.6L, 2017-21. Nv full size Van. 5.6l. All. TITAN.") |
| **Armada (Y62)** | Full-size SUV, **same VK56VD**, 2017+ | Y62 | VK56VD | **[H]** (NTB17-016e lists "2017 Armada (Y62)") |
| **Patrol Y62** | Rest-of-world SUV, **same VK56VD**, 2010+ | Y62 | VK56VD (and VK56DE early) | **[H]** ([UpRev VK56VD suite](https://www.uprev.com/shop/nissan-vk56vd-gen2-tuning-suite) lists "2010+ Nissan Patrol (Only 2mb ECU)") |
| **Infiniti QX56 / QX80** | Badge-engineered Y62, VK56VD | Y62 | VK56VD | **[H]** (UpRev suite: "2011-2024 Infiniti QX80 (Only 2mb ECU)") |

### 0.2 The three distinctions that matter most

**1. Half-ton Titan vs Titan XD — different chassis, different calibration, and (for the diesel) a completely different ECU supplier.** **[H]**

- Half-ton: separate chassis, 228.1 in long, rack-and-pinion, MA210/M226. **[H]** (Nissan 2016-02-11; Wikipedia)
- XD: commercial-van-derived frame, 242.8 in long, recirculating ball, MA235/MA248, "extensively reinforced and strengthened". **[H]** ([2017 Titan XD press kit](https://usa.nissannews.com/en-US/releases/us-2017-nissan-titan-xd-press-kit))
- **The XD diesel ECM is not a Nissan/Hitachi unit at all.** It is a **Bosch** module, Bosch P/N `0 281 020 384`, Nissan P/N `23710-EZ40A` new / `2371M-EZ40A-RE` reman, and HP Tuners classifies it as **CM3230**. **[H]** ([2017 Titan XD control modules, Nissan parts](https://parts.nissanusa.com/v/2017/nissan/titan-xd/engine--control-modules); [HP Tuners vehicle list](https://www.hptuners.com/vehicles/): "16-19 Titan XD 5.0 ISV Cummins (Diesel) (CM3230)"); **[M]** for the Bosch P/N itself (eBay listing [16-19 Nissan Titan 5.0 XD Cummins ECM Bosch 0281020384](https://www.ebay.com/itm/175525299763), a single seller). Everything in §1-§4 of this report about Hitachi/Renesas silicon applies to the **gasoline** ECM only.

**2. The XD diesel and XD gasoline are different trucks under the same badge.** A 2017 XD with the Cummins has the Bosch CM3230 and a 6-speed Aisin; a 2017 XD with the VK56VD has the Hitachi unit and the 7-speed RE7R01B. **[H]** (Wikipedia transmission list; HP Tuners list).

**3. The half-ton and the XD gasoline do *not* share a calibration part number — but they may share a blank assembly.** This is the subtlest point and it is where most published lists go wrong:

- **Blank assembly:** `23703-EZ32A` (production 2016-07 → 2017-02) then `23703-EZ32B` (2017-02 → 2017-09), then `23703-9FT0A` (2017-09 →). Nissan's own catalogue lists **one** blank ECM per production window with spec "VK56VD", and the aftermarket interchange explicitly applies `23703-EZ32A`/`EZ32B` to **"TITAN 17 … TITAN XD 16-17 … NV 2500 17 … NV 3500 17"**. **[H]** for the part numbers and windows ([PartSouq Titan ECM diagram](https://partsouq.com/catalogs/nissan/diagram/titan-c7ssp/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/); [Nissan parts 23703-EZ32B](https://parts.nissanusa.com/parts/nissan-engine-control-module-ecm-23703ez32b)); **[M]** for the cross-application (salvage interchange, e.g. [Tom's Foreign Auto](https://www.tomsforeign.com/products/ecu-ecm-computer-nissan-nv2500-nv3500-titan-2016-16-2017-17-1364700), [Pete's Auto](https://petesauto.net/parts/NISSAN/TITAN/FF0767/2017/ENG.MOTOR_CONT_MOD/4975410)).
- **Programmed/calibration identity:** the `23710-` numbers are the *programmed* part numbers and they are **split by drive and by XD-vs-half-ton**. The 2017 bulletin's Table A groups "2017 Titan and Titan XD" together for the `EZ10x`/`EZ11x`/`EZ13x`/`EZ14x`/`EZ16x`/`EZ17x`/`EZ19x`/`EZ24x` families, while listing **`EZ20x`-`EZ23x` separately under "2016 Titan XD"** and **`EZ48A/EZ49A/EZ58A/EZ59A` separately**. **[H]** for the tables ([NTB17-016b](https://oemdtc.com/tsb/10109256/), [NTB17-016e PDF](https://static.nhtsa.gov/odi/tsbs/2017/MC-10126441-9999.pdf)); **[M]** for the interpretation that `EZ20x`-`EZ23x` is an XD-only calibration family — the bulletin's column layout implies it but the text does not say it.
- **The `23701-` "ROM-DATA ID" numbers are explicitly split by XD.** PartSouq's 2WD/LWB Titan entry lists `23701-9FT6B` for "2WD/LWB.VK56VD.(SV/BASE+SV/COMF+SL+PLATINUM) **+2WD/MWB.XD.VK56VD**…". **[H]** that an XD qualifier appears inside a `23701` spec string ([PartSouq Titan c7svd](https://partsouq.com/catalogs/nissan/diagram/titan-c7svd/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/)); **unverified** whether any `23703` blank is XD-specific.

**Practical rule:** match the **`23710-` programmed number** (or the ECUID inside it), never the model year and never the badge. **[H]** — this is the same rule Nissan's own reprogram procedure enforces: the technician reads the current P/N off C-III plus and compares it to Table A before any flash. **[H]** (NTB17-016b step 6).

### 0.3 Shared-VK56VD vehicles as cross-reference sources — and the warning

The VK56VD is shared with the **NV2500/NV3500 (2017-2021), Armada Y62 (2017+), Patrol Y62 (2010+), Infiniti QX56/QX80 (2011+), Infiniti M56 (2011-2013), Q70 (2014-2019)**. **[H]** ([UpRev VK56VD Gen2 suite](https://www.uprev.com/shop/nissan-vk56vd-gen2-tuning-suite); [EcuTek VK56VD support page](https://ecutek.atlassian.net/wiki/spaces/SUPPORT/pages/1962147844/VK56VD+Patrol+Titan+Armada)).

**These are the same engine and the same ECU generation but different calibrations.** UpRev's own product description splits them explicitly: the Titan/Titan XD/NV rows are unrestricted, while QX80 and Patrol are annotated **"(Only 2mb ECU)"** — i.e. UpRev has to gate those rows by ECU size, which only makes sense if the calibrations differ. **[H]** for the annotation, **[M]** for my reading of it. The Armada Y62 uses its **own** `23710-5ZWxx` series entirely (`5ZW0B`…`5ZW3E`), completely disjoint from the Titan's `EZxx` series. **[H]** (NTB17-016e Table A).

So: a Patrol Y62 or QX80 ROM is a **useful structural reference** — same MCU, same Nissan ROM layout, same checksum scheme, and (per EcuTek) "ECU architecture most closely resembles 370Z with added strategies similar to the VR30 engine control for Direct Injectors and Exhaust VTC angles" **[H]** ([EcuTek wiki](https://ecutek.atlassian.net/wiki/spaces/SUPPORT/pages/1962147844/VK56VD+Patrol+Titan+Armada)) — but it is **not** a Titan calibration and must never be flashed to one.

---

## 1. ECU identity

### 1.1 Nissan part numbers — blank vs programmed

| Part number | What it is | Application / window | Confidence |
|---|---|---|---|
| **23703-EZ32A** | **Blank** ECM assembly, spec `VK56VD`, PNC 22611N | Production **2016-07 → 2017-02** | **[H]** ([PartSouq Titan ECM](https://partsouq.com/catalogs/nissan/diagram/titan-c7ssp/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/)) |
| **23703-EZ32B** | **Blank** ECM, supersedes EZ32A | **2017-02 → 2017-09** | **[H]** ([Nissan parts](https://parts.nissanusa.com/parts/nissan-engine-control-module-ecm-23703ez32b), [PartSouq](https://partsouq.com/catalogs/nissan/diagram/titan-c7sjt/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/)) |
| **23703-9FT0A** | **Blank** ECM, supersedes EZ32B | **2017-09 →** ("From 10/2017", "2018-2021") | **[H]** ([Nissan parts](https://parts.nissanusa.com/parts/nissan-engine-control-module-ecm-237039ft0a)) |
| **23703-9FV0A** | **Blank** ECM, **9-speed** application | 2020-2021 VK56VD with 9AT | **[H]** ([Medicine Hat Nissan assembly](https://parts.medicinehatnissan.com/showAssembly.aspx?modelYear=0&ukey_assembly=10717353&ukey_driveline=0&ukey_make=5802&ukey_model=89967&ukey_product=95958769&ukey_trimlevel=170203)) — listed to show the family continued past this report's scope |
| **23710-EZ10A … EZ10E, EZ11x, EZ13x, EZ14x, EZ16x, EZ17x, EZ19x, EZ24x** | **Programmed** ECM part numbers found in 2017 Titan **and** Titan XD | 2017 MY, revisions A→E | **[H]** (NTB17-016b Table A; NTB17-016e Table A) |
| **23710-EZ01x … EZ08x** | Programmed, 2017 Titan and Titan XD | 2017 MY | **[H]** (NTB17-016e Table A) |
| **23710-EZ26x, EZ27x, EZ28x, EZ29x, EZ36x, EZ37x, EZ38x, EZ39x** | Programmed, 2017 Titan and Titan XD | 2017 MY | **[H]** (NTB17-016e Table A) |
| **23710-EZ20x, EZ21x, EZ22x, EZ23x** | Programmed, listed under **"2016 Titan XD"** | 2016 XD, revisions B→E | **[H]** for the listing; **[M]** for XD-exclusivity (see §0.2) |
| **23710-EZ48A, EZ49A, EZ58A, EZ59A** | Programmed, listed under "2016 Titan XD" | 2016 XD | **[H]** (NTB17-016e) |
| **23710-EZ40A / 2371M-EZ40A-RE** | **Diesel** ECM, Bosch | 2016-2017 XD diesel | **[H]** (Nissan parts) — **not the gasoline unit** |
| **23710-EZ44x, EZ45x, EZ46x, EZ47x, 9FT9A, 9FU5C** | **Diesel** ECM programmed numbers | 2017-2019 XD diesel | **[H]** ([PC731/NTB20-030](https://static.nhtsa.gov/odi/tsbs/2020/MC-10174724-0001.pdf), [NTB19-011a](https://static.nhtsa.gov/odi/tsbs/2020/MC-10172240-0001.pdf)) — **not gasoline** |
| **23701-EZ11D, EZ03x, EZ04x, EZ13x, EZ14x, EZ56A, EZ63C, 9FT2B, 9FT3B, 9FT4B, 9FT6B, 9FU1C** | **ROM-DATA ID / "ID NO FOR PROGRAMMING ECM"** — the programming data identifier, PNC 23701, which is where the **ECUID** lives | 2016-07 onward, split by cab/drive/grade | **[H]** (PartSouq Titan ECM diagrams, e.g. [c7seh](https://partsouq.com/catalogs/nissan/diagram/titan-c7seh/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/), [c7six](https://partsouq.com/catalogs/nissan/diagram/titan-c6six/), [c7svd](https://partsouq.com/catalogs/nissan/diagram/titan-c7svd/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/)) |

Nissan's numbering convention here is the same as everywhere else in this era: `23703-xxxxx` = **blank** assembly, `23710-xxxxx` = **programmed** unit, `23701-xxxxx` = the **programming-data identifier** whose 5-character suffix is the ECUID every tuning tool keys on. **[H]** — the FSM states it directly: "Part number of blank ECM is **23703-×××××**" ([2017 Titan FSM EC-194](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/EC.pdf), "ADDITIONAL SERVICE WHEN REPLACING ECM").

**ECUID confirmed on a real dump:** `EZ11D`, paired with **HWID `7Z2DDALN42`**, **FID `7254332`**, LOADER `0004`, checksum class `0x7`, note "Titan A61 17 VK56VD … NAM AT 2WD". **[H]** ([RomRaider Nissan stock ROM list, t=11098](https://www.romraider.com/forum/viewtopic.php?f=65&t=11098)). That single row is the most useful identifier in this report: it confirms a 2017 **A61 half-ton, 2WD, automatic** truck, and it confirms the **FID/calibration prefix is `7254332`** — i.e. an **SH72533** part, not SH7058/7059 (§1.4).

### 1.2 What is printed on the case: NEC and BED markings

This is where the public record is thin and where salvage listings are the only evidence, so confidence drops.

| Marking | Where seen | Confidence |
|---|---|---|
| **BED440-300 A1** | 2017 Titan 5.6L; listed alongside `NEC027-098` | **[M]** ([Sea Breeze Auto Parts](https://seabreezeautoparts.com/products/2017-17-nissan-titan-5-6l-nec027-098-computer-engine-control-ecu-ecm-ebx-module.html): "Manufacturer Part Number: NEC027-098 / Other Part Number: NEC027098 **BED440-300 A1 BED440300A1**") |
| **BED440-310 A1** | 2016-2017 Titan **and** Titan XD, 2017 NV2500/NV3500; interchange `23703EZ32A`/`EZ32B` | **[M]** ([Sea Breeze](https://seabreezeautoparts.com/products/16-17-nissan-titan-bed440-310-a1-computer-brain-engine-control-ecu-ecm-module.html), [Tom's Foreign](https://www.tomsforeign.com/products/ecu-ecm-computer-nissan-nv2500-nv3500-titan-2016-16-2017-17-1364700) "Part # On Part: BED440310A1", [Pete's Auto](https://petesauto.net/parts/NISSAN/TITAN/FF0767/2017/ENG.MOTOR_CONT_MOD/4975410) "BED440310") |
| **NEC027-098** | 2017 Titan 5.6L | **[M]** (same Sea Breeze listing) |
| **NEC033** | 2017 Titan 5.6L, 389-394 hp — used by two independent tuning catalogues | **[M]** ([AltTune](https://alttune.com/tuning/nissan-titan-a17152/): "Control unit Hitachi NEC033 ECU … Kess3 Protocols Boot 1626"; [ECUFILES](https://ecufiles.com/chip-tuning/ecu/hitachi-nec033/): "Nissan Titan 5.6 V8 | H61 2017 | Petrol | 394 hp | Hitachi NEC033") |

**The honest read:** `BED440` is the **Hitachi hardware/assembly number** (the `BED` prefix is Hitachi's Nissan-ECM series, sibling to the Frontier's `BEM3B3`), and `NEC0xx-yyy` is the **Hitachi family marking** (sibling to the Frontier's `NEC022-xxx`). **[M]** — this is inference from consistent naming across two vehicles, not an OEM statement. **`BED440-300` vs `BED440-310` are not explained by any source I found**, and both are claimed to interchange with the same `23703-EZ32x` blank. **Whether they are different hardware revisions or the same board with different calibration labels is unverified.** Treat the sticker as authoritative and match it.

Note also that **`NEC033` and `NEC027-098` are both claimed for a 2017 Titan 5.6.** Either there are two different boards in the 2017 run, or one catalogue is wrong. **Unverified** which.

### 1.3 Manufacturer: Hitachi, not Bosch, not Denso, not Continental

**Hitachi (Hitachi Automotive Systems; silicon is Renesas) for the gasoline VK56VD. Bosch for the XD diesel.** **[H]**

- Every tuning-tool compatibility database files the VK56VD gasoline unit under Hitachi: **PCMflash module 27** is literally "Nissan CAN-bus 2nd generation. EFI SH72533 Gen 2 (2014+) Calibration (**Hitachi SH72533/2MB**)" **[H]** ([TuningTools](https://www.tuningtools.com/module-27-nissan-can-bus-2nd-gen-for-pcm-flash), [DJ Autotech](https://dj-autotech.com/en_US/products/pcmflash-module-27), [iobd.io](https://iobd.io/pcmflash-module-27)). **MMCFlash module 103** is "Nissan Hitachi SH72533/SH72543" **[H]** ([ECUTools](https://ecutools.vn/en/103-master-module-nissan-hitachi-sh72533-sh72543/)). **AltTune** files it as "Hitachi NEC033" **[H]**. **Caracal Tech**'s Nissan index lists NEC027/NEC029/NEC030/NEC033 all as Hitachi **[M]** ([caracaltechmotors.com/ecus/nissan](https://caracaltechmotors.com/ecus/nissan)).
- The **diesel** is Bosch: HP Tuners names the controller **CM3230** (a Bosch EDC17-family designation), not a Hitachi one **[H]** ([HP Tuners vehicles](https://www.hptuners.com/vehicles/)).
- **Denso** and **Continental** do not appear for this engine in any compatibility list I checked. **[M]** for the negative (absence in a vendor list is weaker evidence than presence).

### 1.4 MCU family, package and flash size

**This is the most consequential single fact in the report, and it is well-supported: the 2017 Titan VK56VD gasoline ECM is a Renesas SH72533 with 2 MB of flash — one full generation newer than the Frontier's SH7058, and with a different boot/debug architecture.** **[H]**

| Claim | Evidence | Confidence |
|---|---|---|
| **Renesas SH72533, 2.0 MB flash** | (a) The RomRaider dump row records **FID `7254332`** with checksum class `0x7` — the `7253332` FID/IC token is the SH72533 marker, exactly parallel to `705822`/`705828` for SH7058. **[H]** (b) **PCMflash module 27** is the module for this vehicle and is specified "Hitachi SH72533/2MB", `[RD/WR/CK]`. **[H]** (c) **AltTune** lists the Titan's read method as **"Kess3 Boot 1626"** and **"Clonable: Yes … Must bench read"** — i.e. it is a boot-mode-only part, not OBD. **[H]** (d) **auto-remap** sells a "Hitachi SH72533 ORI file – Nissan Titan 5.6 405hp". **[H]** | **[H]** |
| **2 MB is the correct full-read size** (`0x200000` = 2,097,152 B) | Three independent lines: (a) SH72533 datasheet "This LSI incorporates **2.0 Mbytes of flash memory (ROM)**", user MAT 2.0 MB + user boot MAT 32 KB; (b) **`nissutils` carries `FID7254332.ROMsize = 2048*1024U`** — the exact FID from the Titan ROM row, so the size is declared per-calibration in public code; (c) PCMflash module 27 and MMCFlash 103 both specify "SH72533/2MB". Caveat on (b): its author marks the entry **"tentative"**, sets `.ktype = NPK_UNK` (no kernel), and the Ghidra loader line is commented out — so it is corroboration, not proof. **[H]** for the size, **[M]** for the `nissutils` entry specifically | **[H]** |
| **Package** | SH72533 is offered as **R5F72533KFPU / R5F72533DKFPU** — the `FPU` suffix is a **QFP**, and the manual's pin table goes past 176 pins. **The exact pin count of the package used on a BED440 board is unverified** — no source I found photographs or lists it. | part number **[H]**, package on this board **unverified** |
| **It is NOT an RH850 and has NO HSM** | See §4.3. The SH72533 has no ICU-S/ICU-M, no AES engine, no secure boot. The RH850-with-HSM boundary begins with parts like the **R7F701216** (RH850/E1M-S2, "ICU-S+IFS"), which PCMflash module 59 covers as "1.2L Hitachi BEM548 UDS (R7F701216/4MB)". **[H]** ([Renesas R7F701216](https://www.renesas.com/en/products/rh850-e1m-s2/part-details/r7f701216eabg-ac0); [PCMflash module 59](https://eobd.ru/pcmflash-module-59)) | **[H]** |
| **It is NOT SH7058/SH7059** | Those are the 1 MB / 1.5 MB parts in the **Frontier** and the **A60 Titan VK56DE** (`ZJ05B`, FID `705823`). The 2017 VK56VD's FID token is `7253332`. **[H]** for both FIDs (RomRaider list). | **[H]** |

**Direct answer to the brief's question about silicon generation:** the 2017 Titan VK56VD is **not** the same era, **not** the same die and **not** the same flash size as the 2016-2017 Frontier VQ40DE. The Frontier is a Hitachi `BEM3B3-300A1` / `NEC022-xxx` board around an **SH7058, 1 MB**; the Titan is a Hitachi `BED440-xxx` / `NEC027`/`NEC033` board around an **SH72533, 2 MB**. Both are Renesas SuperH, both are Hitachi-built, and both are in the same tool "generation 2" bucket — but the Titan's part is **twice the flash, a newer core revision, and a different on-board-programming architecture** (§3.2). **[H]** for the die/flash difference; **[M]** for "newer core revision" as a claim about the SH72533 core itself (the SH72533 manual shows RCAN-TL1, ATU-III, a 32 KB EEPROM and an FCU-based flash sequencer, none of which the SH7058 has **[H]** — that is a real architectural difference, not just a size bump).

### 1.5 Flash and memory map of the SH72533

Straight from the Renesas manual (REJ09B0401EJ0300 Rev 3.00, Apr 2014):

| | SH72533 |
|---|---|
| User MAT (program flash) | **2.0 MB**, addresses `H'00000000`–`H'001FFFFF` |
| User boot MAT | **32 KB**, aliased at `H'00000000`–`H'00007FFF` when selected (also visible at `H'80800000`+) |
| Data EEPROM | **32 KB**, four 8 KB blocks, writable in 8-byte units, erasable in 8 KB units |
| ROM cache | present — both user and boot MAT are read through the ROM cache |
| Programming engine | **FCU** (flash control unit) driven by commands over the peripheral bus; the CPU can execute from ROM while the FCU programs EEPROM and vice versa |
| CAN | **RCAN-TL1, two channels**, TTCAN level 1, **Bosch 2.0B active**, 31 TX/RX + 1 RX-only buffers per channel, per-message-buffer parity |
| Debug | **JTAG** (IEEE 1149.1) with SDIR/SDID/SDBPR/SDBSR; plus **ASE mode** via the `ASEMD` pin for the on-chip emulator |

**[H]** for all rows ([SH72533 User's Manual: Hardware](https://www.renesas.com/en/document/mah/sh72533-users-manual-hardware)).

Two notes that matter for reverse engineering:

- **The 32 KB data EEPROM is new relative to the Frontier.** The SH7058/SH7059 have no data EEPROM — everything non-volatile lives in flash. The SH72533 has a **separate 32 KB EEPROM array with its own read/program/erase enable registers** (`EEPRE0`, `EEPWE0`, `FENTRYR`, `EEPBCCNT`, `EEPMAT`). **[H]** (manual §24). That is very likely where adaptation data, VIN, and possibly immobilizer-adjacent values live on this ECU, and it means a "full flash read" that only covers the 2 MB MAT **does not necessarily include it**. **Unverified** whether the Titan's tool reads cover the EEPROM; the commercial tool that explicitly advertises it is MMCFlash module 103, which lists "5. Read EEPROM / 6. Write EEPROM" separately from full flash. **[H]** for the tool capability ([ECUTools](https://ecutools.vn/en/103-master-module-nissan-hitachi-sh72533-sh72543/)), **unverified** for whether the Titan's specific read includes it.
- **Nissan's own firmware layout on this part is not publicly documented.** The `LOADER`/`FID`/`IVT2`/`NHU 0xF8` structure the nissanecu wiki describes was reverse-engineered on **SH7055/SH7058** ROMs, and the wiki's Rom DB has no 2017 Titan row. **[M]** at best for carrying that layout to a `7254332` ROM; **unverified** in detail.

### 1.6 Connectors and pin count — what the factory manual actually shows

**The 2017 Titan VK56VD ECM has 152 terminals across at least three harness connectors: `E16`, `F78` and `F79`.** **[H]** for the connector IDs and the 152-terminal ceiling; **[M]** for the exact per-connector split.

Evidence, all from the 2017 Titan A61 factory service manual (SM17EA0A61U0), EC section:

- The **"ECM Terminals and Reference Value"** table (EC-114 through EC-131) runs **terminal numbers 1 to 152**, with **152 = "ECM ground" (B, black)** as the highest. **[H]** — I counted 109 distinct populated terminal rows in that table, max 152, no duplicates.
- Multiple DTC procedures reference the three connectors by name and by terminal, which is what fixes the split:
  - **`F78`** carries the low-numbered engine signals — e.g. "EVAP canister purge volume control solenoid valve … `F30` pin 2 → **`F78` 106**" and "ECT sensor 2 `F93` pin 2 → **`F78` 43**". **[H]**
  - **`F79`** carries the mid/high engine signals — e.g. "IVT control solenoid valve … **`F79` 112 / 113**", "EVT control solenoid … **`F79` 114 / 115**", "HO2S2 heater … **`F79` 118 / 119**", "ignition signal No. 1-4 on **91, 92, 95, 104**", "CAN-L **123**, CAN-H **124**". **[H]**
  - **`E16`** carries the power/ground/chassis-side terminals — "power supply for ECM **145**", "ignition switch **133**", "power supply back-up **120**", "ground **147, 149, 152**", "**ENG communication line (CAN-L) 137 / (CAN-H) 138**". **[H]**

**The honest caveat:** the FSM does not print a connector-to-terminal-range table, so **which connector owns terminals 1-50 vs 51-106 vs 107-152 is my reconstruction from the DTC procedures, not a quoted table.** The pattern is consistent (F78 = low, F79 = mid, E16 = power/ground/comms) but I would not bet a bench harness on it without the wiring-diagram sheets. **[M]**

**Do not confuse this with the 121-pin unit.** The 2004-2015 A60 Titan (VK56DE) uses the classic **single 121-pin** Hitachi header (CAN-L on **86**, CAN-H on **94**, K-line on **85**) **[H]** ([rusEFI Nissan 121-pin variations](https://wiki.rusefi.com/Nissan-121-variations/)). The 2017 A61 is a different connector system entirely. A "121-pin Titan" pinout applied to a 2017 is wrong.

### 1.7 Consolidated identity table

| Property | 2017 Titan / Titan XD, VK56VD gasoline |
|---|---|
| Blank assembly | 23703-EZ32A → 23703-EZ32B → 23703-9FT0A **[H]** |
| Programmed P/N family | 23710-EZ01x…EZ39x, 23710-9FTxx **[H]** |
| Programming-data ID (ECUID host) | 23701-EZxx / 23701-9FTxx **[H]** |
| Example ECUID | EZ11D (HWID 7Z2DDALN42, FID 7254332) **[H]** |
| Case markings | BED440-300 A1 / BED440-310 A1; NEC027-098 / NEC033 **[M]** |
| Manufacturer | Hitachi (Renesas silicon) **[H]** |
| MCU | Renesas **SH72533**, SH-2E core **[H]** |
| Flash | **2,097,152 B** user MAT + 32 KB boot MAT **[H]** |
| Data EEPROM | **32 KB**, separate array **[H]** |
| Connectors / terminals | ≥3 connectors (`E16`, `F78`, `F79`), **152 terminals** **[H]** / split **[M]** |
| HSM / secure boot | **None** **[H]** |
| OBD flash | **Not supported by KESS3** (boot only) **[H]**; PCMflash module 27 claims OBD **[H]** — see §2.4 |
| Diesel sibling | Bosch CM3230, 23710-EZ40A family **[H]** — **different ECU entirely** |

---

## 2. Base / stock binary

### 2.1 What a "stock file" is here

Same vocabulary as everywhere in this family, with one Titan-specific twist:

- **ECUID / ROM ID** — the 5-character suffix (`EZ11D`). This is the primary key. **[H]**
- **HWID** — a hardware-ish string that is *not* unique per calibration (`7Z2DDALN42`). The RomRaider list is explicit that HWID is "not unique and not necessarily related to ECUID". **[H]**
- **FID / CAL ID** — the calibration token (`7254332` for the Titan; `7253332` is the IC/die token). **[H]**
- **Full read** — 2,097,152 B for this part. **[H]** for the size; **unverified** that any published Titan file is exactly that size (see §2.3).
- **`.hpt` vs `.bin`** — HP Tuners ships its own container; the HP Tuners forum thread where an HPT employee posts `EZ27A.hpt` for a 2017 Titan is the clearest public evidence that a **Titan stock file exists in a vendor container** **[H]** ([forum.hptuners.com t=91885](https://forum.hptuners.com/showthread.php?91885-2017-Nissan-Titan=&p=652849)). It is not a raw binary and is not directly usable outside VCM Suite.

### 2.2 Sizes you will encounter

| Size | What it is | Confidence |
|---|---|---|
| **2,097,152 B (2 MB, `0x200000`)** | SH72533 user MAT full read — the canonical size | **[H]** (SH72533 manual; PCMflash module 27 "SH72533/2MB"; MMCFlash 103 "filesize 2.0Mb") |
| 2,129,920 B (`0x208000`) | 2 MB MAT + 32 KB boot MAT, if a tool reads both | **unverified** — I found no published Titan file at this size |
| 1,572,864 B (1.5 MB) | **Wrong part** — SH7059. Would be a **VK56DE/A60-era or different-vehicle** file | **[H]** as a negative (this part is not SH7059) |
| 1,048,576 B (1 MB) | **Wrong part** — SH7058. Frontier VQ40DE / older Nissan | **[H]** as a negative |

**I did not find a single published statement of the byte size of a 2017 Titan dump.** The 2 MB figure is derived from the silicon datasheet plus the tool specifications, both of which are solid, but it is not confirmed against a file anyone has posted. **[M]** for the size of any given Titan file you might download.

### 2.3 Where stock ROMs are publicly obtainable — honestly

**(a) Free community archives**

| Forum / archive | Result for 2017 Titan VK56VD | Confidence |
|---|---|---|
| **RomRaider** (Nissan ECU Analysis, f=65) | **A real Titan row exists** in the canonical stock-ROM list (t=11098): `Titan A61 | 17 | VK56VD | EZ11D | 7Z2DDALN42 | 7254332 | 00, 7253332 | alt,alt2,RM160 | 0x7 | 0004 | NAM AT 2WD`. **The ROM attachment is behind a login** ("You do not have the required permissions to view the files attached to this post"). **[H]** for the metadata; the file itself is not freely downloadable. | **[H]** |
| RomRaider, V8 definitions | No VK56VD definition file. The V8 thread is about a **VK45DE** swap and points at the `ZJ05B` (A60 VK56DE) definition as the closest available. **[H]** | **[H]** negative |
| **nissanecu.miraheze.org** | No 2017 Titan row in the Rom DB (which stops ~2017 and never covered A61). The wiki's firmware/checksum work is SH7055/7058-based. **[M]** | **[M]** negative |
| **PCMHacking.net** | **No Titan thread.** The Nissan content is the NERS thread (t=7714) and a Patrol tune. **[H]** | **[H]** negative |
| **ECUForum.ru** | Two AVT "Commercial Tuning Files" packages exist for Nissan/Infiniti Hitachi: **SH725x Gen1** (topic 10159) and **SH725x Gen2** (topic 10160). **Neither list contains a Titan VK56VD row** — Gen1 is QX80/QX56 5.6 (SH72543) plus 2.5L fours; Gen2 is Murano/Pathfinder/Maxima/Qashqai/X-Trail/Quest 3.5 and 2.0. **[H]** for the absence. A separate Russian retail listing sells a **Titan** file, but it is an **SH705822N** file (`8ZHFAUN5_1ZR34B_SH705822N_ST1_E2`) — i.e. an **A60 VK56DE-era** part, not the 2017. **[M]** ([listing](https://xn--23-vlc2a1b.xn--p1ai/product/proshivka-8zhfaun5_1zr34b_sh705822n_st1_e2-dlya-nissan-titan)) | **[H]** / **[M]** |
| **MHH Auto** | **One directly relevant thread**: *"2017 Nissan Titan"*, 23 Sep 2025 — "I have a customer with a 2017 Nissan titan. Has the **Hitachi bed440 ecm**. What's a good way to clone these ecus so used is plug and play." **No public answer in the indexed page.** **[H]** ([mhhauto.com/Thread-2017-Nissan-Titan](https://mhhauto.com/Thread-2017-Nissan-Titan)). This is the single best evidence that (i) BED440 is the real marking and (ii) the community has not settled a cloning method publicly. | **[H]** |
| **Digital Kaos / NefMoto / CarMasters** | No Titan VK56VD ROM content found. CarMasters' useful thread is the NERS one (topic 74425), which is about the OEM flasher, not a Titan file. **[M]** negatives | **[M]** |
| **ECU Connections** | **Registration-walled** — "MUST BECOME A MEMBER TO VIEW REST OF THE FORUM". I could not search it, so I cannot report either way. | **unverified** |
| **r/CarHacking** | No Titan ROM thread. The one Titan-relevant thread is a **bench-testing** question about a **2019** Titan ECU with a Godiag GT100+, where u/MotorvateDIY replies that on Nissan ECUs one ground wire suffices and warns "You might need a specific **'Wake Up' CAN bus message**, for the ECU to start to broadcast… especially if the Titan has remote start." **[H]** ([r/CarHacking 15gi6t1](https://www.reddit.com/r/CarHacking/comments/15gi6t1/bench_testing_a_nissan_ecu/)) — useful for §3, not for ROMs | **[H]** |
| **HP Academy / Link ECU** | No Titan VK56VD content. Link's Nissan plug-in range does not include Titan. **[M]** negatives | **[M]** |

**(b) Paid file shops — these DO carry Titan 5.6 files**

| Shop | Listing | Format / size | Price | Confidence |
|---|---|---|---|---|
| **auto-remap.com** | "Hitachi SH72533 ORI file – Nissan Titan 5.6 405hp #NXXXE556" | `.bin` by e-mail, "original read only" | €20 | **[H]** ([link](https://auto-remap.com/original-files/HITACHI/NXXXE556/NXXXE556)) |
| **auto-remap.com** (index) | 21 Titan files across 8 ECU types; the 405 hp VK56VD row is the **only** SH72533 one. Older rows are SH705520N/SH705828N/MEC100/BED501 = **A60 VK56DE** | — | €20 | **[H]** ([Titan index](https://auto-remap.com/original-files/car/nissan/titan/)) |
| **R-Lab (r-tun.com)** | **`NITITP0002`** "Nissan Titan 5.6AT **405HP Gen2 SH7253x** `19FW4E_20Z2DDPMN82` ST1" — a **Gen2 / SH7253x** Titan remap, i.e. the right generation. Also `NITITP0001` "Titan 5.6AT **SH7059** `1ZV32A`" — **the wrong part** | digital | $79 / $52.70 | **[H]** ([r-tun Titan](https://r-tun.com/en/car/nissan/titan/)) |
| **ECUFILES / AltTune** | Both index a **Hitachi NEC033** for "Nissan Titan 5.6 V8 H61 2017"; **ECUFILES states "OBD is not listed" and the only method is Alientech KESS3 Boot** | service | — | **[H]** ([ECUFILES](https://ecufiles.com/chip-tuning/ecu/hitachi-nec033/)) |

**Note the pattern in the shops:** the Titan entries are split across **three different parts** — `SH705520N`/`SH705828N`/`MEC100`/`BED501` (A60 VK56DE), `SH7059` (wrong), and `SH72533`/`SH7253x` (the actual 2017 VK56VD). Only the SH72533/SH7253x rows can be a 2017 half-ton or XD gasoline truck. **[H]** for the split; **[M]** for any individual file matching your truck, because the shops themselves say "the vehicle name alone is not enough: the identifiers decide". **[H]** (auto-remap's own repeated disclaimer).

**(c) Tool-vendor stock databases — the ones that actually list this vehicle**

| Tool | Lists 2017 Titan VK56VD? | Detail | Confidence |
|---|---|---|---|
| **HP Tuners** | **Yes.** "05-24 Titan (VK56DE and VK56VD), 4 credits, MPVI2/2+/3/4"; diesel XD listed separately as "16-19 Titan XD 5.0 ISV Cummins (Diesel) (CM3230)" | **[H]** ([hptuners.com/vehicles](https://www.hptuners.com/vehicles/)). An HPT employee posted `EZ27A.hpt` (a 2017 Titan file) publicly on the HPT forum **[H]** | **[H]** |
| **UpRev** | **Yes**, and it is the deepest support. **VK56VD Gen2 Tuning Suite, $1,500**, covers "2016-2024 Titan, 2016-2024 Titan XD, 2017+ Armada, 2011-2024 QX80 (2mb only), 2010+ Patrol (2mb only), 2017-2021 NV2500/3500/Passenger"; **400 flash credits (~$400) per ECU**. Also a **$750-$1,000** public-beta package bundling a USB key and a **Tactrix** adapter | **[H]** ([suite](https://www.uprev.com/shop/nissan-vk56vd-gen2-tuning-suite), [credits](https://www.uprev.com/shop/v3-flasher-ecu-flash-credits-vk56vd), [beta package](https://www.uprev.com/shop/2016-vk56vd-uprev-performance-tuning-package-public-beta/)) | **[H]** |
| **EcuTek ProECU** | **Yes** — "2017-2024 Nissan Titan" is in the VK56VD coverage list | **[H]** ([EcuTek wiki](https://ecutek.atlassian.net/wiki/spaces/SUPPORT/pages/1962147844/VK56VD+Patrol+Titan+Armada)). **This is a change from the Frontier, where EcuTek stops at 2008.** | **[H]** |
| **PCMflash** | **Yes** — module 27, "EFI SH72533 Gen 2 (2014+)", `[RD/WR/CK]`, OBD mode, ~$75-$280 depending on reseller | **[H]** (TuningTools, DJ Autotech, iobd.io) | **[H]** |
| **Alientech KESS3 / KTAG** | **Yes, but boot-only.** AltTune lists **Boot 1626** and no OBD protocol; ECUFILES says "OBD is not listed". AltTune also notes a **"Bench & Boot activation protocol … $2,248"** one-off Alientech licence | **[H]** ([AltTune](https://alttune.com/tuning/nissan-titan-a17152/), [ECUFILES](https://ecufiles.com/chip-tuning/ecu/hitachi-nec033/)) | **[H]** |
| **MMCFlash** | **Yes** — module **103 Master**, "Nissan Hitachi SH72533/SH72543", with identification, full flash R/W, **EEPROM R/W**, checksum correction, and (advertised, "coming in the next update") the ability to **disable reading services 23/35 and lock JTAG with a password** | **[H]** ([ECUTools 103](https://ecutools.vn/en/103-master-module-nissan-hitachi-sh72533-sh72543/)) | **[H]** |
| **BitBox / BitEdit** | **No listing found** for the Titan VK56VD or for SH72533 Nissan in the catalogues I could reach. **[M]** negative | **[M]** |
| **Autotuner** | Indexes NEC033 under Hitachi with Alientech as the tool; no Titan-specific protocol page found. **[M]** | **[M]** |
| **WinOLS / DAMOS** | WinOLS is the de-facto editor and is what the community uses for map discovery on these ROMs **[H]** ([RomRaider V8 thread](https://www.romraider.com/forum/viewtopic.php?f=64&t=20411) walks through WinOLS + Ghidra + `NissanDefinitions` XML). **No genuine Nissan DAMOS for a 2017 Titan is publicly available — unverified whether one exists at all.** | **[H]** / **unverified** |

**Important honest negative:** **UpRev, EcuTek and HP Tuners all cover this vehicle; BitBox and Autotuner do not clearly do so.** The brief asked for exactly this distinction and the answer is that the "big three" tuner suites cover the Titan while several chip-tuning-tool vendors do not.

**(d) The legitimate OEM path**

- **CONSULT-III plus R2R** via Nissan/Infiniti TechInfo: subscription tiers, J2534 device required, **ECU programming back to 1999**, and — critically for this vehicle — the **2017 Titan reprogram bulletins are written entirely around C-III plus** and require a **dealer User Name and Password entered on the CONSULT PC** before the flash will start. **[H]** ([NTB17-016e](https://static.nhtsa.gov/odi/tsbs/2017/MC-10126441-9999.pdf): "Before reprogramming will start, you will be required to enter your User Name and Password"). **[H]** for the TechInfo mechanics ([nissan-techinfo.com](https://www.nissan-techinfo.com/?tab=subscriptions)).
- **NERS** (Nissan ECU Reprogramming Software): MY1999-2019, ~$350 licence plus ~$50 per calibration; explicitly **cannot** do diagnostics, live data, service functions or **keys/immobilizer** — "NERS is a tool EXCLUSIVELY for writing factory calibration files". **[H]** ([CarMasters topic 74425](https://carmasters.org/topic/74425-nissan-ners-03xx-04xx-ecu-reprogramming-files-operation-manual/); [PCMHacking t=7714](https://pcmhacking.net/forums/viewtopic.php?t=7714)).
- **Concrete citable TSBs for this exact vehicle** — use these to establish that a given truck's ROM may not match its build:
  - **NTB17-016b/e** (Apr-Nov 2017, class AT17-001): 2017 Armada/Titan/Titan XD, VK56VD, "shift shock, lack of power, and/or RPM fluctuates" → reprogram ECM **and** TCM. **[H]**
  - **PC731 / NTB20-030** (Apr 2020): 2016-2017 **Titan XD diesel** ECM emissions recall — inspect and reprogram. **[H]**
  - **PD126 / NTB24-060** (Jan 2025): 2017 **Titan XD diesel** — **replace** the ECM with blank reman `2371M-EZ40A-RE`, program to `23710-EZ46D`, save and rewrite injector codes, engine serial and VIN. **[H]** — a perfect worked example of the save-program-restore cycle, and a reminder that **the diesel's ECM swap needs injector coding that the gasoline unit does not**.

### 2.4 Does OBD flashing actually work on this ECU? The sources disagree, and that matters

This is a genuine, unresolved conflict in the public record and I will not paper over it:

| Position | Source | Confidence |
|---|---|---|
| **Boot/bench only.** "Kess3 Protocols: **Boot 1626**". "**OBD is not listed** for the Hitachi NEC033." AltTune: "Clonable: Yes. **Must bench read.**" | [AltTune](https://alttune.com/tuning/nissan-titan-a17152/), [ECUFILES](https://ecufiles.com/chip-tuning/ecu/hitachi-nec033/) | **[H]** that these catalogues say so |
| **OBD works.** PCMflash module 27 lists "Connection type: **OBD Mode**" with `[RD/WR/CK]` for "EFI SH72533 Gen 2 (2014+)" | [DJ Autotech](https://dj-autotech.com/en_US/products/pcmflash-module-27), [iobd.io](https://iobd.io/pcmflash-module-27) | **[H]** that the vendor says so |
| **OBD works.** HP Tuners and UpRev both flash this vehicle through the OBD port with their own interfaces (UpRev ships a **Tactrix** adapter; HP Tuners uses MPVI) | [UpRev beta package](https://www.uprev.com/shop/2016-vk56vd-uprev-performance-tuning-package-public-beta/), [HP Tuners](https://www.hptuners.com/vehicles/) | **[H]** |

**Resolution attempt:** the most likely explanation is that **Alientech's KESS3 simply has no OBD protocol for this ECU while other vendors do** — KESS3 boot-only is a statement about KESS3, not about the ECU. That reading is consistent with everything: PCMflash, HP Tuners and UpRev all flash over OBD; Alientech requires boot. **[M]** — this is my inference from the pattern, not a sourced statement. What is **not** in doubt is that the ECU **does** expose a boot-mode path (AltTune and MMCFlash both use it), which is what matters for recovery.

### 2.5 Checksum layout

**Publicly documented for the SH705x Nissan family; unverified for the `7254332` ROM.** The RomRaider list records the Titan row's checksum class as **`0x7`** with **`alt, alt2, RM160`** — i.e. the same layered scheme as the newer SH7058 ROMs, including a **RIPEMD-160** member, but with a **different class number (`0x7`)** from the `0x2`/`0x1000`/`0x2000` classes of the older parts. **[H]** for the metadata.

The scheme itself, from [nissanecu.miraheze.org/wiki/Checksums](https://nissanecu.miraheze.org/wiki/Checksums) (documented on SH7055/SH7058 ROMs):

1. **`ck_std`** — two `u32` slots, `sumt` (32-bit sum of every `u32` excluding those slots) and `xort` (XOR of the same). **Verified continuously at runtime.** **[H]** on the documented family.
2. **`ck_alt`** — same algorithm over a sub-region described by the RAMF struct; words stored just after IVT2. **Also continuously verified.** **[H]**.
3. **`ck_alt2`** — present on ROMs that also carry RIPEMD-160; area `&ECUREC` → end of ROM, skipping four words. **[M]** — the wiki flags this as under-documented.
4. **`SUM16`** — two 16-bit sums over two areas in "recent CAN-type ROMs". **[H]** for the two worked ROMs it documents (`9HA7D` 7058, `1A30D` 7059); **unverified** whether the Titan's `0x7` class uses SUM16 at all.
5. **RIPEMD-160** — embedded in some newer ROMs. **The Titan row explicitly records `RM160`**, so it applies here. **[M]** for the family, **[H]** for the Titan row carrying it.

**The `0x7` class is a catalogue convention, not an algorithm ID — and no public code implements it.** This is now a **verified negative with a mechanism**, not an open question. **[H]**

- RomRaider's `ChecksumFactory` maps a definition's **`type` string** (`std`/`alt`/`alt2`/`copy`/`motronic*`/`E38PCM`/`bytexor`) to a Java class. **There is no numeric registry at all**, so `0x7` is a label the RomRaider ROM list uses, not a number any tool consumes.
- The Titan-era checksum needs a **RIPEMD-160 ROM self-test**, and the best public implementation, `nissutils`, only **detects** it — it searches for the magic constants `0x67452301` / `0x98BADCFE`, sets a `has_rm160` flag, and **never computes it**.
- `nulz-org/vq` does ship a correct `ripemd160()`, but for **RAM-kernel framing on SH7058/7059**, not the ROM self-test.
- The nissanecu wiki's own `## RIPEMD-160` section is still literally **"TODO"**.

**Practical consequence:** there is no public tool that will validate a Titan ROM's RIPEMD-160 self-test. Use a vendor tool that claims `[CK]` for SH72533 (PCMflash module 27, MMCFlash 103) and verify against your own known-good read — do not hand-correct a `0x7`-class file with open-source tooling, because the piece that would check your work does not exist publicly. **[H]**

**Practical consequence:** the fact that the Titan's class is `0x7` and includes `RM160` means you should **not** assume a Frontier-era checksum tool will validate a Titan ROM. Use a tool that explicitly claims checksum correction for SH72533 (PCMflash module 27 `[CK]`, MMCFlash 103 "checksum correction"). **[H]** for the tool claims, **[M]** for the recommendation.

### 2.6 "Base file" conventions, summarised

1. Key on **ECUID** (`EZ11D`), not model year and not badge. **[H]**
2. Keep **half-ton and XD files strictly separate** — different programmed P/N families. **[H]**
3. Keep **gasoline and diesel** strictly separate — different manufacturers, different everything. **[H]**
4. Expect **2,097,152 B** for a full read, and check whether your tool also read the 32 KB EEPROM. **[M]**
5. `.hpt` ≠ `.bin`; vendor containers are not interchangeable. **[H]**

### 2.7 Licence and legal constraints, stated plainly

- **Nissan's calibration files are licensed, not sold.** TechInfo grants 24-hour download access tied to an account, and the 2017 Titan's own reprogram procedure requires a **dealer username and password** to proceed. **[H]** (NTB17-016e; [TechInfo](https://www.nissan-techinfo.com/?ecu=ciiip&tab=ecu)).
- **Community archives restrict redistribution.** RomRaider's stock-ROM thread carries an explicit ban on uploads "for commercial projects". **[H]** ([t=11098 p.18](https://www.romraider.com/forum/viewtopic.php?f=65&start=255&t=11098)).
- **Paid file shops operate in a grey zone** with "motorsport/export" framing on their own pages. **[M]** for the framing, **[H]** that the disclaimers exist (auto-remap's page states "All sales are final" and "check HW, SW against your own read").
- **In the US the sharp edge is emissions law, not copyright.** Reflashing an emissions-certified ECM is regulated under the Clean Air Act (42 U.S.C. §7522); "off-road use only" language does not change that for a registered road vehicle. **§1201 DMCA** is the relevant anti-circumvention statute and **§117** the interoperability/repair carve-out; I am not asserting how either applies to a given act, and this is not legal advice. **[M]**
- **Ranked legitimate paths:** (1) read your own vehicle with an owned tool; (2) buy the calibration from TechInfo and flash with C-III plus R2R or NERS; (3) buy a vendor stock file with a licence and a return-to-stock (UpRev, HP Tuners, EcuTek); (4) buy a shop stock file only to repair or clone a module you own.

---

## 3. Communication protocols

### 3.1 The diagnostic generations on this truck

| Generation | Physical | Speed / framing | On a 2017 Titan? | Confidence |
|---|---|---|---|---|
| **Consult-I / DDL1** | Legacy 14-pin, 3-wire | 9600 baud, 153.6 kHz clock | **Not used.** The FSM's DDL1 row describes a **Tx/Rx pair used only for trouble diagnosis**, with CAN carrying control — a different thing from the 1989-2000 DDL1 bus | **[H]** ([2017 Titan LAN.pdf](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/LAN.pdf), "DIAG ON CAN" table) |
| **Consult-II / DDL2** | **K-LINE** on J1962 pin 7 | 10,400 bps KWP2000 | **Present in the FSM's DDL table but described as diagnosis-only**, with CAN doing control. **The gasoline ECM's 152-terminal table has no K-LINE terminal** — I searched all 109 populated rows and found none | **[H]** for the table row and the absence; **[M]** for "therefore no K-line on the gasoline ECM" |
| **Consult-III plus / Diag on CAN** | **ISO 15765-4 on CAN-H/CAN-L, J1962 pins 6/14** | **500 kbps, 11-bit** | **This is the primary path** | **[H]** — see §3.2 |

### 3.2 The CAN bus itself: one bus on gasoline, a gateway on diesel **[CORRECTED]**

**A 2017 gasoline Titan has ONE CAN bus and no gateway module.** The gateway belongs to the **Cummins diesel**. This section previously described the diesel network as if it were the gasoline truck's, which was wrong — see the correction note at the end of §3.2.

What the FSM's CAN specification chart shows, and the split is decisive:

| | **Chart A** | **Chart B** |
|---|---|---|
| Engine | **Cummins Diesel** | **VK56VD** |
| CAN system types | 1 – 22 | 23 – 34 |
| `CAN gateway` row present? | **Yes** (in both control-unit tables) | **No** |
| Circuit 2 / circuit 3 split? | Yes — diagnostic halves of **one** sub-bus, not two networks | **No** |
| `CAN communication circuit 2` procedures? | Yes | **No** |

**[H]** — [2017 Titan FSM LAN](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/LAN.pdf), SPECIFICATION CHART A (LAN-69) and SPECIFICATION CHART B (LAN-72). Every "CAN GATEWAY SYSTEM" page in the manual is titled "WITH Cummins 5.0L", and the SEC legend binds the gateway to code `[V4]` = "WITH CAN GATEWAY SYSTEM AND CUMMINS 5.0L".

**What a gasoline truck actually has [H]:**

- **One CAN bus.** Members: **ECM** (terminator), ABS actuator and electric unit, TCM, steering angle sensor, air bag diagnosis sensor unit, AV control unit, low tire pressure warning control unit, transfer control unit, **IPDM E/R**, driver seat control unit, combination meter, **TCU**, A/C auto amp., **BCM** (terminator), and the **data link connector**.
- **An optional ITS circuit** on ADAS-equipped trucks, behind the **ADAS control unit** — a different gateway, in a different place. Which units sit on it varies by equipment (side radars, and per type also around-view, differential lock and sonar).

**Two consequences that matter:**

1. **The DLC is on the one bus, alongside the ECM — there is no gateway between them.** OBD diagnostics reach the ECM directly, and an OBD tap at pins 6/14 is a direct powertrain-bus tap. **[H]**
2. **On the diesel there is genuinely a gateway, and it sits in the middle of one body sub-bus, terminating both of its own ends** (108-132 Ω at 4/10 and at 6/12 — two 120 Ω resistors in series, measured from between them). The FSM's "circuit 2" and "circuit 3" labels are diagnostic halves of that one sub-bus, not separate networks: the circuit-2 procedure is a **continuity** test expecting "Existed" across 4-6 and 10-12, which only makes sense if they are the same conductor. If you are working on an XD diesel, the diesel network applies; on a VK56VD it does not. **[H]**

**On the "gateway blocks the OBD port" folklore — resolved.** A 2021 r/CarHacking thread about a **2009** Titan has a commenter saying "I know newer Titans have a gateway module that sits behind the center console. I was unable to see any CAN data at the OBD port there, but tapped into the output of the gateway." **[M]** ([r/CarHacking oeoloi](https://www.reddit.com/r/CarHacking/comments/oeoloi/not_getting_any_data_from_can/)). **On a gasoline 2017 A61 there is no gateway module at all**, so nothing can block the port; if you see nothing at 6/14, suspect the DLC branch line (which fails silently), the ignition state, or a wiring fault. The 2021 comment most likely refers to the **diesel** truck, which genuinely has a gateway. **[H]** for the topology; **[M]** for the diagnosis of the forum report. Full detail in `2017-titan-vk56-can-protocols.md` §2.3.

> **Correction note.** This section has been wrong twice and both errors came from reading diesel diagrams as if they were gasoline ones. The network schematic originally cited here (`JSMIA2507GB`) is the **Cummins** diagram. The tell is in the FSM's own structure: it publishes **two** CAN specification charts, Chart A for the Cummins (types 1-22, with a `CAN gateway` row and circuit 2/3 splits) and Chart B for the VK56VD (types 23-34, no gateway row, no circuit 2). **Before reading any network diagram out of this manual, confirm which engine it is drawn for.** **[H]**

### 3.3 CAN addresses: the confirmed 11-bit ID set

**No public raw CAN capture of a 2017 Titan exists that I could find.** **[H]** for the negative — I checked the rusefi OEM-Docs Nissan folder (which has the Frontier log but no Titan log), the opendbc `nissan_2017.dbc` (tested on an **X-Trail**, not a Titan), ElDominio/CANBUSlogs, and mitchdetailed's log repo.

What *is* confirmed for the Titan:

- **11-bit, 500 kbps, `7E0` request → `7E8` response** for the engine ECM. **[H]** — the OBDb/Pelican Titan parameter set lists every engine parameter as "Module `7E0 → 7E8` Engine" ([pelican.clutch.engineering/cars/nissan/titan/parameters](https://pelican.clutch.engineering/cars/nissan/titan/parameters)), which is only possible if the ECM answers on 11-bit `7E8`.
- **Service 22 DIDs confirmed on a Titan**, e.g. `22 12 01` → RPM (`val × 12.5`), `22 11 01` → coolant temp (`val − 50`), `22 11 17` → calculated load, `22 11 1F` → oil temp, `22 11 2D`, `22 11 2E`, `22 13 0A`, `22 13 0C`. **[H]** for the DID list; note Pelican marks many of them **"Tester needed for … 2013 to 2017"**, i.e. **the 2017 model year is specifically flagged as unconfirmed** for several DIDs. **[H]** — that is an honest negative worth carrying forward.
- **A public 11-bit ID set does exist for Nissan's 2017-era platform generally** (`nissan_2017.dbc`): `0x284` (644) Speed_1, `0x285` (645) WheelspeedRear, `0x300` (768) STEER_TORQUE, `0x1CB` (459), `0x174` (372) with a 4-bit counter at bit 32, `0x176` (374) with a counter at bit 48/51, `0x1CC` (460), `0x002` SteeringWheel (angle at bit 0, 16-bit signed, factor −0.1), `0x180` (384) "Maybe_PowerInfo", `0x29A` (666) WheelspeedFront, `0x353` (851) SPEED_RELATED. **[H]** for the DBC content ([gitea rusefi/opendbc commit](https://gitea.interbiznw.com/rusefi/opendbc/commit/e1955ba06e3308dbbfb4bcda78d0e6495bc9ff7e.diff)); **but this DBC was "Tested on a Nissan X-Trail 2017"** **[H]** (commit message), so **applying it to a Titan is [L]** — same-era Nissan, different vehicle.
- **Cross-check against the 2017 Frontier capture** (which I parsed for the companion report): the Frontier's confirmed set includes `0x002`, `0x372`, `0x374`, `0x384`, `0x644`, `0x645` at 500 kbps / 11-bit. **The overlap with `nissan_2017.dbc` is real** (`0x002`, `0x372`, `0x374`, `0x384`, `0x644`, `0x645` all appear in both), which strongly suggests Nissan reused these IDs across 2017 platforms. **[M]** for the Titan by extension — **this is an inference from a sibling vehicle, not a Titan capture.**

**What this means practically:** if you tap a 2017 Titan's OBD port and see `0x644`/`0x645` at ~50 Hz carrying wheel-speed-shaped data, and `0x384` at ~100 Hz, you are almost certainly looking at the same Nissan platform ID map. **[M]**

### 3.4 The reflash/bootloader protocol over OBD

**Two layers, and on this ECU the second one is materially different from the Frontier's.**

**Layer 1 — the diagnostic service set.** The K-line/SH705x Nissan service tree (documented on the nissanecu wiki's [C2_14230 page](https://nissanecu.miraheze.org/wiki/C2_14230)) is SID `09` ReadVIN, `11` ResetECU, `14` ClearDTC, `17` ReadDTC, `1A` ReadECUId, `21`/`22` read-by-local-id / read-by-identifier, **`27` SecurityAccess**, `30`/`31`/`32`/`33` IOControl and routines, **`34` RequestDownload**, **`36` TransferData**, **`37` RequestTransferExit**, `3B` WriteDataByLocalId, `3E` TesterPresent, `81`/`82` Start/StopCommunication, `AC` RequestDynamicallyDefinedLocalId, and the manufacturer-specific **`BF` RAM jump**. **[H]** for the documented family; **[M]** for applicability to the 2017 Titan.

The classic Nissan reflash sequence is: `27` unlock → `34 80` RequestDownload → `36` TransferData (RAM kernel, encrypted) → `37` checksum → `BF` RAM jump → kernel runs from RAM and does unprotect/erase/write in 128-byte chunks. **[H]** ([nisprog command reference](https://deepwiki.com/fenugrec/nisprog/3.1-command-reference)).

**Layer 2 — the SH72533's own programming modes.** This is where the Titan diverges from the Frontier, and it is **silicon-documented**:

| Mode | MDD | MDC | MDB | MDA | What it does |
|---|---|---|---|---|---|
| Mode 0 | 0 | 0 | 0 | 0 | **MCU single-chip** (normal run) |
| Mode 1 | 0 | 0 | **1** | **0** | **Boot mode** — SCI programming of **both** user MAT and user boot MAT, with automatic bit-rate adjustment |
| Mode 2 | 0 | 0 | **0** | **1** | **User program mode** — program user MAT over any interface; reachable **from single-chip mode just by changing MDA** |
| Mode 3 | 0 | 0 | **1** | **1** | **User boot mode** — run your own boot program from user-boot MAT; needs a reset |

**[H]** — SH72533 manual §3, Table 3.2 and §23.4. Notes: "Pins MDC and MDD should always be driven to a level of 0"; boot mode uses **`PJ6/RxD_A`** and **`PJ5/TxD_A`** for the host link; `ASEMD` high selects ASE (emulator) mode and **must be driven low when no emulator is attached**.

**Three practical differences from the Frontier's SH7058, all [H]:**

1. **There is no `FWE` pin and no `MD0/MD1/MD2` triple.** The SH7058 uses MD2/MD1/MD0/FWE; the SH72533 uses **MDA/MDB/MDC/MDD** plus `ASEMD`. A bench harness written for a Frontier will not drive a Titan correctly.
2. **Programming is FCU-command based, not "download the on-chip program" based.** The SH72533 manual describes a **flash control unit (FCU)** that executes commands issued over the peripheral bus, with registers `FCMDR` (FCU Command), `FPROTR` (Flash Protect), `FENTRYR` (P/E mode entry), `FCUAREA`, `FCPSR`. **[H]** (§23.3). The SH7058's `FKEY` key-code-register model is a different design.
3. **User program mode is reachable without a reset** on the SH72533 ("A transition from MCU mode 0 to this mode is enabled simply by changing the level on the MDA pin") **[H]** — which is the kind of thing that makes an in-circuit bench tool possible.

**Bench/boot in practice (physical access required):** AltTune's "Boot 1626" and MMCFlash 103 both do it, and both require opening the unit. **The specific test-pad layout of a BED440 board is unverified** — no public photo or pinout of a BED440 PCB exists that I could find. The nissanecu wiki's boot-mode pad map (WDT/MD1/SCI1_TX/SCI1_RX/nRES, 19200 bps handshake, `0x00` echo then `0x55` → `0xE6`) is **SH705x-specific and must not be applied to this part** **[H]** for the wiki content, **[H]** that it does not describe MDA/MDB pins.

### 3.5 UDS

- **Legislated diagnostics** are ISO 15765-4 / SAE J1979 on 11-bit CAN. **[H]** (§3.3).
- **Enhanced diagnostics** on this generation are "UDS-like": `22` ReadDataByIdentifier with manufacturer DIDs in the `0x11xx`-`0x13xx` range, confirmed live on a Titan by Pelican's dataset. **[H]**
- **Whether the 2017 Titan ECM is strict ISO 14229 UDS or KWP-style SIDs over CAN is unverified.** The tool vendors put the SH72533 in the "Gen 2" bucket and PCMflash has a *separate* "UDS" module (59) for the **RH850** generation, which implies the SH72533 is **not** the UDS one. **[M]** — inference from the module split.
- **Nissan's Mode 23 story is the most useful community fact here.** On SH7058/SH7059, `23` ReadMemoryByAddress needs **no security access at all** for ROM reads; only Nissan's manufacturer-specific **Mode 35** (calibration read) requires it. dschultz, who wrote a working reader: "there is no area of the ROM that requires security access to read… The only read method that requires security access is Nissan's manufacturer specific mode 35." **[H]** ([RomRaider Nissan CAN Logging t=18098 p.2](https://www.romraider.com/forum/viewtopic.php?f=65&start=30&t=18098)). **Unverified whether the SH72533 behaves the same** — the same thread notes the SH72533 (in a VR30DDTT) needed its `23` handler modified for memory-address logging but still needed no security. **[M]**

### 3.6 Pinouts and baud rates

**ECU-side, 2017 Titan VK56VD gasoline, from the factory "ECM Terminals and Reference Value" table [H] for the numbers:**

| Function | Terminal | Wire colour | Note |
|---|---|---|---|
| **CAN-H** (powertrain, circuit 1) | **124** | L (blue) | "CAN communication line (CAN-H)" |
| **CAN-L** (powertrain, circuit 1) | **123** | P (purple) | "CAN communication line (CAN-L)" |
| **CAN-H** ("ENG communication line") | **138** | W (white) | A **second** CAN pair — see note below |
| **CAN-L** ("ENG communication line") | **137** | R/W (red/white) | ditto |
| **LIN** | **86** | L/G | "LIN communication" |
| Ignition switch input | **133** | W | 0 V off / battery on |
| ECM power supply (main) | **145** | W | drops to 0 V a few seconds after key-off |
| ECM power supply (back-up) | **120** | L | battery at all times |
| ECM relay self shut-off | **88** | L/LG | ECM drives its own relay |
| **ECM ground** | **152** | B | plus **147**, **149**; and **10**, **50**, **55** are also grounds |
| Fuel pump relay | **93** | GR | |
| Throttle control motor relay | **99** | V/R | |
| Throttle motor power supply | **111** | O | battery voltage with key on |
| Injector driver power supply | **1**, **2**, **6**, **51**, **56** | R / SB / R / P / V | multiple feeds |
| Ignition signals 1-8 | **91, 92, 95, 104** (1-4) and **94, 101, 102, 105** (5-8) | | |
| Injectors 1-8 | **3, 8** (8 & 5 LO), **4, 9** (3 & 2 LO), **5, 7** (2 & 3 HI), **…** | | paired HI/LO naming in the FSM is odd; treat as-is |

**[H]** for each row (2017 Titan FSM EC-114…EC-131).

**The two CAN pairs are a real and important finding.** The FSM labels **123/124** "CAN communication line" and **137/138** "**ENG** communication line", and the LAN termination-check procedure uses **123/124** ("Gasoline engine models … E16 … Terminal No. 123 / 124 … Resistance approx. 108-132 Ω"). **[H]** ([LAN.pdf](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/LAN.pdf)). **What 137/138 connects to is not stated in the EC section** — the same manual's DTC procedure for the VVEL control module shows "`E16` … **137** … `F84` 24 … **138** … `F84` 11" **[H]**, i.e. **137/138 runs to the VVEL control module**. That is a **private CAN link between the ECM and the VVEL module**, not the vehicle bus. **This is a genuinely Titan-specific architectural feature** (the VK56VD has VVEL; the VQ40DE does not) and it is worth knowing before you assume a 4-wire CAN harness is redundant.

**Bench-minimum harness (synthesis, not a vendor diagram):** +12 V to **120** (back-up) and **145** (main) and **133** (ignition), ground to **152** and **147**/**149**, CAN-H to **124**, CAN-L to **123**. **[M]** — this is a synthesis of the pin table, not a published bench diagram. Note the r/CarHacking bench-test comment that these ECUs may need a **wake-up CAN message** before they broadcast. **[M]**

**Baud rates, consolidated:** CAN **500 kbps** and **11-bit** are **[M] for the Titan specifically** — the Titan FSM describes topology, termination and DTCs but never states either parameter in the text I could extract, and no Titan capture exists. They are **[H]** for the platform (the 2017 Frontier capture is a 500000 bps / all-11-bit listen-only log of the same generation, and Nissan light-duty CAN is 500 kbps per the cross-manufacturer reference). SH72533 boot-mode SCI auto-adjusts its bit rate to the host **[H]**; LIN at terminal 86 with rate unverified. **A gasoline truck's DLC carries one CAN pair, 6/14.** The second pair on pins 12/13 (54-66 Ω) is **diesel-only**.

### 3.7 NATS / IVIS traffic: ECM ↔ BCM ↔ IPDM E/R

**The Titan's immobilizer is called IVIS (NATS) in Nissan's own text, and its architecture is BCM-centric with a *mandatory* initialisation step that the Frontier does not have.** This is the single biggest functional difference between the two trucks in this report.

**Architecture [H]** (2017 Titan FSM SEC section):

- Components: **Intelligent Key** (which carries **two** IDs — "Intelligent Key ID and **IVIS (NATS) ID**"), **NATS antenna amp.** behind the push-button ignition switch, **BCM**, **ECM**, **IPDM E/R**, security indicator in the combination meter, and a **dongle unit**.
- Key↔vehicle: **RF**. "When Intelligent Key backside is contacted to push-button ignition switch, BCM starts NVIS (NATS) ID verification between BCM and Intelligent Key (transponder built-in) via NATS antenna amp." **[H]**
- BCM↔ECM: **CAN**. "When the ignition switch is turned ON, **BCM performs ID verification between BCM and ECM**. If the ID verification result is OK, ECM can start engine." **[H]**
- **Key capacity: up to 4** Intelligent Keys (the Frontier allows 5). **[H]** — "Up to 4 Intelligent Keys can be registered (including the standard ignition key)". That is a real, checkable difference.
- **IPDM E/R** is on the same CAN and is the power/relay distributor (it turns the ignition relay, starter control relay, and starter relay on request from the BCM). It is **not** an immobilizer participant. **[H]**
- **Dongle unit:** "BCM performs ID verification between BCM and **dongle unit**. When verification result is OK, BCM permits cranking." Failure sets **B2196 DONGLE NG**. **[H]** — the dongle is a separate physical module on the BCM harness (connector **M19**). This matches the "RHD European vehicles get a dongle" note in the Frontier material, but here it is **in the US Titan's own FSM**, so it is not an EU-only feature on this platform. **[H]**

**The ECM replacement procedure — and why it differs from the Frontier [H]:**

The Titan FSM has an explicit **"ADDITIONAL SERVICE WHEN REPLACING CONTROL UNIT — ECM"** section stating: "Performing the following procedure can automatically activate recommunication of ECM and BCM, **but only when the ECM is replaced with a new one**. *New one means an ECM that has never been energized on-board. (In this step, initialization procedure by CONSULT is **not** necessary)". The procedure: install ECM → contact a **registered** Intelligent Key to the push-button → ignition ON → **hold ≥5 seconds** → OFF → check it starts. **[H]** ([SEC.pdf](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/SEC.pdf), "ADDITIONAL SERVICE WHEN REPLACING CONTROL UNIT").

**But** the EC section's ECM-replacement workflow (EC-194) also lists, as a mandatory post-replacement step: "**PERFORM INITIALIZATION OF IVIS (NATS) SYSTEM AND REGISTRATION OF ALL IVIS (NATS) IGNITION KEY IDS** — Refer to SEC-67". **[H]** ([EC.pdf EC-194](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/EC.pdf)).

**These two statements are in tension and I will not resolve them by guessing.** The most defensible reading is that the **5-second auto-pair covers the ECM↔BCM recommunication only**, while **full IVIS initialisation and key re-registration is still required** in the general case (and always for a **used** ECM). **[M]** — this is my reconciliation of two OEM statements that do not explicitly reconcile themselves. **The safe procedure is: assume full CONSULT Immobilizer initialisation is required, and treat the 5-second function as a shortcut that may work on a virgin ECM.** **[M]**

**Diagnostic signatures of a pairing failure [H]:**

| DTC | Meaning | Notes |
|---|---|---|
| **P1610** | **LOCK MODE** | "ECM forcibly switches to the mode that inhibits engine start, when engine start operation is performed **5 times or more** while communication between ECM and BCM is not normal." Fail-safe: inhibits cranking |
| **P1611** | ID DISCORD, IMMU-ECM | |
| **P1612** | CHAIN OF ECM-IMMU | |
| **P1615** | DIFFERENCE OF KEY | |
| **B2192** | ID DISCORD, IMMU-ECM (BCM side) | |
| **B2193** | CHAIN OF ECM-IMMU (BCM side) | |
| **B2195** | **ANTI-SCANNING** | "ID verification between BCM and ECM that is out of the specified specification is detected"; fail-safe "Inhibits engine cranking". The FSM's own first remedy is to check for **unspecified accessory parts related to engine start** |
| **B2196** | DONGLE NG | BCM↔dongle verification failed |
| **B2198** | NATS ANTENNA AMP. | |

**[H]** for all rows ([SEC.pdf](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/SEC.pdf), DTC index and individual DTC pages).

**`P1610` and `B2195` are the two that matter for repair work.** `P1610` is a **lockout that engages after five failed start attempts** — so a technician who tries to start a mis-paired truck five times creates a new problem. `B2195` is an **anti-scanning** function, which is Nissan's term for detecting ID-verification attempts that do not look like a legitimate key — i.e. this generation **does** have active anti-tamper logic at the BCM↔ECM boundary, documented at the DTC level. **The frames that carry it are still not published.** **[H]** for the DTCs, **unverified** for the CAN payloads.

**Nissan's own warning, quoted because it is the clearest statement of the security model:** "**If ECM other than genuine part is installed, the engine cannot be started.**" **[H]** (SEC.pdf, NVIS System Description).

---

## 4. Key pairs on the MCU

The phrase "key pair" means four different things here. Taken one at a time.

### 4.1 Consult security access (SID 27 seed/key) — documented for the family, unverified for this ROM

**Handshake** (ISO 14230 SID 27 shape; the same SID exists in the CAN-era service set) **[H]** for the family:

```
tester → 27 01                       (RequestSeed)
ECU    → 67 01 S3 S2 S1 S0           (32-bit pseudo-random seed)
tester → 27 02 K3 K2 K1 K0           (SendKey, 32-bit)
ECU    → 67 02                       (positive) | 7F 27 xx (negative)
```

- **Algorithm 1, `NPT_DDL2` / `genkey1(seed, scode)`** — a **32-bit "scrambling code" hardcoded in the ECU firmware**, split into 16-bit halves and run through two helper transforms with a register swap. Published test vector: `seed=0xF811D1E2, scode=0xb4395810 → key=0x55AA6699`. **[H]** ([nis_algo1.c](https://github.com/fenugrec/nissutils/blob/master/cli_utils/nis_algo1.c)).
- **Algorithm 2, `KLINE_AT` / `genkey2(seed)`** — no scode; derives an iteration count and table index from selected seed bits and runs a shift/XOR loop over a **16-entry key table** (`0x14FA3579, 0x27CD3964, 0x1777FE32, …`). **[H]** ([nis_backend.c](https://github.com/fenugrec/nisprog/blob/500553bf/nis_backend.c)).
- **Where the scode lives:** not at a fixed offset — found by locating the code that writes the computed key to a known RAM slot (`0xFFFF8408` on the ROMs fenugrec examined). **[M]**
- **How Nissan's own J2534 tool gets it:** fenugrec reverse-engineered the J2534 software and found it **loads the scode out of the `.dat` calibration file**, rather than deriving it. His conclusion: "all ECU firmware revisions within a family (probably related to part #) use the same scode." **[H]** for the observation, **[M]** for the generalisation ([RomRaider SID27 thread](https://www.romraider.com/forum/viewtopic.php?f=65&t=10897)).
- **Manufacturer-specific negative response codes** the ECU can return: `0x92` low system voltage, `0x93` additional charge condition, `0x94` **engine running**, `0x95` electrical loads active. **[H]** ([nisprog security access doc](https://deepwiki.com/fenugrec/nisprog/7.1.1-nissan-security-access)). These are useful diagnostics when an unlock fails for a non-obvious reason.
- **Three keys per ROM:** one SID27 key and **two** SID36 keys — key 1 decrypts the RAM kernel, key 2 is stored but only used by the factory reflash path. **[H]** ([Firmware RE](https://nissanecu.miraheze.org/wiki/Firmware_re)).

**Applicability to the 2017 Titan: partially answered, and the one thing that did turn up is weak.** All of the published *algorithm* work is on **SH7055/SH7058 K-line ROMs (2001-2010)**. But `nissutils` does carry a keyset entry for **this exact ECUID**:

| Field | Value | Confidence |
|---|---|---|
| `s27k` (SID 27 key) | `0xE7D29AFF` | **[M]** — a literal constant in the source, added 2020-10-26 |
| `s36k1`, `s36k2` (SID 36 keys) | `0xC5C38441` | **[L]** — **the author's own note says "unsure"** |
| `FID7254332.ROMsize` | `2048*1024U` | **[M]** — marked "tentative", `.ktype = NPK_UNK` (no kernel), Ghidra loader commented out |

**So a public keyset for `EZ11D` exists, but the SID 36 pair is flagged unsure by the person who wrote it and the kernel is unimplemented.** Treat `s27k` as a candidate worth testing against your own unit and the SID 36 keys as unverified. **[M]** / **[L]** as marked. Assume the **shape** carries over (SID 27 seed/key with a ROM-resident scode, plus SID 36 payload crypto) — that is the only way the commercial `[RD/WR/CK]` claims are plausible — but **do not assume the algorithm choice or the key table beyond the entry above.** **[M]** for shape.

**Does the CAN-era Titan differ from the D40 V6?** **Yes, in at least two documented ways, and unknown in the most important one. [H]/[M]:**

- **Documented difference:** the D40's published path is SID `27` over **K-line**; the Titan's is over **CAN**. The service layer differs even if the crypto does not. **[H]**
- **Documented difference:** `nisprog`'s key recovery (`gk`) works by **scanning ECU RAM** via SID `AC` for a 32-bit value matching a known-keyset database. **[H]** ([command reference](https://deepwiki.com/fenugrec/nisprog/3.1-command-reference)). Whether SID `AC` and the RAM layout survive into the SH72533 generation is **unverified**.
- **Undocumented:** whether the scode is still ROM-resident rather than, say, derived per-VIN. **Unverified.**

### 4.2 IVIS/NATS ECM↔BCM pairing — behaviour documented, frames not public

Covered in §3.7. Restated for the "key pair" question:

- The pairing is **BCM-centric**: the BCM holds the IDs and tells the ECM "start allowed". **[H]**
- **New vs used ECM:** a **virgin** ECM can auto-pair via the 5-second function; a **used** ECM requires CONSULT Immobilizer initialisation. **[M]** — see the §3.7 reconciliation.
- **Anti-scanning (B2195) exists on this generation** and is documented at DTC level, which is more than the Frontier material has. **[H]**
- **What needs physical access:** IVIS registration does **not** — it is an OBD/CAN + CONSULT operation. Physical access is needed only for (a) reading BCM-stored immobilizer data off the board when the OEM path is unavailable, and (b) any ECM EEPROM work. **[M]**
- **The CAN identifiers and payloads of the BCM↔ECM ID-verification exchange are not published.** **Unverified.**

### 4.3 MCU read-out protection — the honest answer for this part

**There is no read-out fuse and no HSM on the SH72533. Protection is mode-pin and register based, exactly as on the SH7058 — but the register set is different.** **[H]** for the architecture; **unverified** for the specific register values Nissan programs.

What the datasheet establishes:

- **Protection is three-layered, and none of it is a permanent fuse:** **hardware** (mode pins), **software** (the `FPROTR` Flash Protect register and the FCU's command-acceptance conditions), and **error** protection (the FCU suspends on abnormality). **[H]** (manual §23.8, §24.7).
- **Flash P/E is gated by the FCU**, which only accepts commands under specific conditions (§23.6.2 "Conditions for FCU Command Acceptance"). **[H]**
- **`FENTRYR` (Flash P/E Mode Entry Register)** must be set before the FCU will enter program/erase mode. **[H]**
- **There is no `SDIDR`/`IDCODE`-gated read-out on this part** — I searched the full manual text for `SDIDR`, `IDCODE`, "Device ID" and "read protection" and found **no such mechanism**. The JTAG interface has an **SDID** (ID Register) but it is an identification register, not an access gate. **[H]** for the absence; **[M]** for the conclusion "therefore JTAG is not ID-locked by default" — MMCFlash's advertised feature list implies the opposite is *achievable*, because it offers "**disable reading (services 23 and 35, as well as extended authorization) and lock JTAG with a password**". **[H]** that the tool advertises it ([ECUTools 103](https://ecutools.vn/en/103-master-module-nissan-hitachi-sh72533-sh72543/)); **unverified** whether that is a Nissan factory setting, a tuner-applied setting, or a feature of the tool's own firmware.

**The correct statement, stated carefully:** *"There is no read-out fuse on this silicon. Access is gated by mode pins, by the FCU's command-acceptance conditions, and by whatever the OEM firmware does at the service layer. A bench tool with physical access can read the flash; nothing remotely can."* **[H]** for the silicon half; **[M]** for the OEM-firmware half.

**And the caveat that matters for repair:** on the SH705x parts, **entering boot mode erases the ROM**, so "reading via boot mode" is not automatically non-destructive. **[H]** for the SH705x family ([Bootmode](https://nissanecu.miraheze.org/wiki/Bootmode)). **Whether the SH72533's boot mode is destructive in the same way is unverified** — the manual describes boot mode as supporting both programming and erasing of both MATs without saying it force-erases on entry **[H]**, so the SH705x warning **may not transfer**. Do not assume either way; read the tool's documentation for the specific boot protocol (KESS3 1626, MMCFlash 103) before connecting.

### 4.4 Documented crypto or rolling-key scheme

- **In the ECU's own protocol:** the only published crypto is the "01" algorithm (`fwd_01`/`rev_01`) of §4.1 — a lightweight reversible transform keyed by a 32-bit scode, **not** a modern block cipher. **RIPEMD-160** appears for **integrity** in newer ROMs (and the Titan's checksum class includes `RM160`), but its role is hashing, not authentication. **[M]**
- **In the immobilizer:** the key↔vehicle link is RF with a transponder ID; the BCM↔ECM link is CAN with an ID-verification exchange. **No public source describes the CAN payload or any rolling-code construction for the BCM↔ECM pair.** **Unverified.** Claims of "rolling codes" in Nissan immobilizers come from locksmith vendor pages and refer to the **key/BCM** side with fuzzy year boundaries **[L]**.
- **On the silicon:** the SH72533 has **no HSM, no AES engine, no secure boot**. The generation boundary is clean and citable: **SH725x-class = no hardware root of trust; RH850-class (e.g. R7F701216, "ICU-S+IFS") = one.** **[H]** ([Renesas R7F701216](https://www.renesas.com/en/products/rh850-e1m-s2/part-details/r7f701216eabg-ac0)).
- **Answering the brief's question directly: no, the Titan does not use an RH850 with an HSM.** It uses an SH72533. **That materially *simplifies* the security picture relative to what the brief anticipated** — there is no signed-firmware chain to defeat, and no hardware root of trust to attack. What protects this ECU is the **service-layer seed/key** and the **physical access requirement**, not silicon. **[H]**

### 4.5 What requires physical access — summary

| Task | OBD/CAN only? | Physical access? | Legitimate route |
|---|---|---|---|
| Read DTCs, live data | Yes | No | Any scan tool / CONSULT |
| Read/write calibration (tune) | **Yes per HP Tuners / UpRev / PCMflash; NO per Alientech KESS3 (boot only)** | Depends on tool | Owned tool + owned vehicle |
| Full flash read incl. boot MAT | Usually bench/boot | **Yes** | Bench tool (KESS3 1626, MMCFlash 103) |
| Read/write the 32 KB data EEPROM | Bench | **Yes** | MMCFlash 103 |
| Recover a bricked ECU | No | **Yes** | Boot mode |
| IVIS key registration | Yes | No | CONSULT Immobilizer mode (dealer / licensed locksmith) |
| IVIS on a **used** ECM | Yes | No | CONSULT Immobilizer initialisation |
| IVIS on a **virgin** ECM | Yes | No | 5-second auto-pair (may still need full init — §3.7) |
| Extract scode / keyset | From a dump | Indirectly | RE research on your own unit |

---

## 5. What I could not verify (explicit gaps)

1. **Whether `BED440-300 A1` and `BED440-310 A1` are different hardware revisions or the same board.** Both are claimed to interchange with `23703-EZ32x`. No source explains the difference.
2. **Whether `NEC027-098` or `NEC033` is the correct family marking for a 2017 Titan 5.6.** Two independent tuning catalogues say NEC033; a salvage listing says NEC027-098. Both could be right (different build dates) or one could be wrong.
3. **The exact per-connector terminal split** (`E16` vs `F78` vs `F79`). The FSM gives the connector names and the 152-terminal range but never prints a split table. My reconstruction is **[M]**.
4. **The SH72533 package on a BED440 board** (pin count / QFP vs BGA). The part is offered as `R5F72533KFPU`; nobody has photographed the board publicly.
5. **The byte size of any actual 2017 Titan dump.** 2,097,152 B is derived from the datasheet, tool specs and a `nissutils` entry marked "tentative" — not observed. **A systematic GitHub code sweep has now been run and found no Titan ROM at all**: zero hits for `7Z2DDALN42`; `EZ11D` appears only as a keyset-table row and a code comment; `7254332`/`S7254332` only in the `nissutils` FID profile and PCMflash/kiviTuner compatibility lists; and the only 2,097,152-byte Nissan image on GitHub is a 2006 Qashqai 2.0i — the wrong vehicle. **Verified negative, with the queries recorded.**
6. **Whether the Titan's tool reads include the 32 KB data EEPROM.** Only MMCFlash advertises EEPROM R/W separately; nobody states what a Titan "full read" contains.
7. **Whether OBD flashing genuinely works on this ECU or only boot.** PCMflash/HP Tuners/UpRev say yes; Alientech and ECUFILES say boot-only. My reading (KESS3 limitation, not ECU limitation) is **[M]**.
8. **The SID 27 algorithm, scode and keyset for the 2017 Titan's SH72533.** All published work is on SH7055/SH7058 K-line ROMs.
9. **Whether the `7254332` ROM uses the same `LOADER`/`FID`/`IVT2`/`NHU 0xF8` layout** the nissanecu wiki documents for SH705x. No Titan ROM has been publicly analysed.
10. **The CAN identifiers and payloads of the IVIS BCM↔ECM ID-verification exchange**, and the mapping of any Titan broadcast IDs to modules.
11. **A public raw CAN capture of a 2017 Titan.** None found. The `nissan_2017.dbc` set is from an **X-Trail**.
12. **What the diesel's CAN gateway actually does to frames** — filter, rate-limit, translate, or merely repeat. Its pin assignments (4/10 for one bus, 6/12 for another) are documented, but its behaviour is not. **Irrelevant to a VK56VD truck, which has no gateway** (see §3.2).
13. **What terminals 137/138 ("ENG communication line") connect to beyond the VVEL control module**, and whether they carry anything else.
14. **Whether a genuine Nissan DAMOS/A2L exists for any 2017 Titan calibration.**
15. **The `EZ20x`-`EZ23x` family's XD-exclusivity** — implied by NTB17-016e's column layout, not stated.
16. **ECU Connections** — registration-walled, so I could not search it at all.
17. **Any public BED440 PCB photo, test-pad map, or bench pinout.**
18. **Whether the SH72533 boot mode is destructive on entry** the way the SH705x boot mode is.
19. **A 2017 Titan XD-specific vs half-ton-specific CAN or calibration difference beyond the part numbers** — i.e. whether the two calibrations differ in bus behaviour, not just in flash content.

---

## 6. Source list (primary, with what each supports)

**OEM / regulatory**
1. [Nissan press release, 11 Feb 2016 — half-ton TITAN details](https://usa.nissannews.com/en-US/releases/nissan-releases-details-of-upcoming-all-new-half-ton-titan-pickup-at-chicago-auto-show) — "do not share any common chassis components … even the lug nuts are different"; wheelbases; engine/transmission; engine availability table.
2. [2017 Titan XD press kit](https://usa.nissannews.com/en-US/releases/us-2017-nissan-titan-xd-press-kit) — XD frame derived from Nissan Commercial Vehicles, 151.6 in wheelbase, AAM axles.
3. [NTB17-016b (oemdtc mirror)](https://oemdtc.com/tsb/10109256/) — the 2017 Titan/Titan XD/Armada VK56VD ECM part-number Table A; C-III plus procedure; the username/password requirement.
4. [NTB17-016e (NHTSA PDF)](https://static.nhtsa.gov/odi/tsbs/2017/MC-10126441-9999.pdf) — the fuller Table A, splitting 2016 XD (`EZ20x`-`EZ23x`, `EZ48A`-`EZ59A`) from 2017 Titan/Titan XD (`EZ01x`-`EZ39x`).
5. [2017 Titan A61 FSM — EC section](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/EC.pdf) — the 152-terminal ECM reference table (CAN 123/124, ENG CAN 137/138, grounds, power), EC-194 ECM replacement workflow including the mandatory IVIS initialisation, "blank ECM is 23703-×××××".
6. [2017 Titan A61 FSM — LAN section](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/LAN.pdf) — **SPECIFICATION CHART A (Cummins, types 1-22, with a `CAN gateway` row) vs CHART B (VK56VD, types 23-34, no gateway row)** — the split that proves a gasoline truck has no gateway; the diesel's two-circuit schematic; the termination checks (ECM 124/123 and BCM 60/59 at 108-132 Ω, DLC 6/14 at 54-66 Ω); the "ECM and BCM have a termination circuit" note; the DDL1/DDL2/Diag-on-CAN table.
7. [2017 Titan A61 FSM — SEC section](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/SEC.pdf) — IVIS/NATS description, 4-key limit, dongle unit, the ECM recommunicating function, P1610/P1611/P1612/P1615/B2192/B2193/B2195/B2196/B2198.
8. [LAN section index (jdmfsm)](https://jdmfsm.info/Auto/Japan/Nissan/Titan/A61%20Titan%20(2016-2017)/2017%20Titan%20A61%20Service%20Manual%20USDM%20(SM17EA0A61U0)/site/s/46.html) — the CAN GATEWAY subsection pagination. Note that the gateway section exists in the manual but is **Cummins-only**; its presence is not evidence that a gasoline truck has one.
9. [Nissan parts — 23703-EZ32B](https://parts.nissanusa.com/parts/nissan-engine-control-module-ecm-23703ez32b) — blank ECM, "5.6L, 2017-21. Nv full size Van. 5.6l. All. TITAN.", supersedes EZ32A.
10. [Nissan parts — 23703-9FT0A](https://parts.nissanusa.com/parts/nissan-engine-control-module-ecm-237039ft0a) — blank ECM from 10/2017.
11. [Nissan parts — 2017 Titan XD control modules](https://parts.nissanusa.com/v/2017/nissan/titan-xd/engine--control-modules) — the **diesel** ECM `2371M-EZ40A` / `2371M-EZ40A-RE`, proving the diesel is a separate part.
12. [Nissan parts — 2017 Titan control modules](https://parts.nissanusa.com/v/2017/nissan/titan/engine--control-modules) — the gasoline blank `23703-EZ32B` and the VVEL control module `23751-EZ31A`.
13. [PC731 / NTB20-030](https://static.nhtsa.gov/odi/tsbs/2020/MC-10174724-0001.pdf) and [NTB19-011a](https://static.nhtsa.gov/odi/tsbs/2020/MC-10172240-0001.pdf) — diesel XD ECM part numbers `EZ41x`-`EZ47x`, `9FT9A`, `9FU5C`; the save/reprogram/restore pattern.
14. [PD126 / NTB24-060](https://static.nhtsa.gov/odi/tsbs/2025/MC-11014070-0001.pdf) — diesel XD ECM **replacement** campaign: blank reman `2371M-EZ40A-RE`, program to `23710-EZ46D`, injector codes + engine serial + VIN save/restore.
15. [Nissan TechInfo subscriptions](https://www.nissan-techinfo.com/?tab=subscriptions) / [ECU data files](https://www.nissan-techinfo.com/?ecu=ciiip&tab=ecu) — C-III plus R2R tiers, J2534 requirement, programming back to 1999, 24-hour file access.

**Silicon**
16. [SH72533 User's Manual: Hardware, REJ09B0401EJ0300 Rev 3.00](https://www.renesas.com/en/document/mah/sh72533-users-manual-hardware) — 2.0 MB user MAT + 32 KB user boot MAT, 32 KB data EEPROM with its own enable registers, FCU command model (`FCMDR`, `FPROTR`, `FENTRYR`, `FCUAREA`), MDA/MDB/MDC/MDD + `ASEMD` mode table, boot-mode `PJ6/RxD_A` / `PJ5/TxD_A`, RCAN-TL1 (2 ch, Bosch 2.0B, TTCAN L1), JTAG SDIR/SDID/SDBPR/SDBSR, part numbers R5F72533KFPU/DKFPU.
17. [R7F701216 (RH850/E1M-S2) product page](https://www.renesas.com/en/products/rh850-e1m-s2/part-details/r7f701216eabg-ac0) — the "ICU-S+IFS" security generation boundary; the contrast case for §4.4.
18. [PCMflash module 59 description](https://eobd.ru/pcmflash-module-59) — "Renault/Nissan UDS … 1.2L Hitachi BEM548 UDS (R7F701216/4MB) … Hitachi BED511", the RH850/UDS generation that this ECU is **not**.

**Reverse-engineering (community, high quality)**
19. [nissanecu.miraheze.org — Firmware RE](https://nissanecu.miraheze.org/wiki/Firmware_re) — the "01" algorithm, three keys per ROM, SID tree, IVT/FID/LOADER layout, `NHU 0xF8` signature.
20. [nissanecu.miraheze.org — Checksums](https://nissanecu.miraheze.org/wiki/Checksums) — `ck_std`, `ck_alt`, `ck_alt2`, SUM16, RIPEMD-160 TODO, with worked 7058/7059 address tables.
21. [nissanecu.miraheze.org — C2_14230](https://nissanecu.miraheze.org/wiki/C2_14230) — the full SID list, 27/34/36/37 sub-functions, `7F 37 91`, `BF` RAM jump.
22. [nissanecu.miraheze.org — Bootmode](https://nissanecu.miraheze.org/wiki/Bootmode) — the SH705x pad map and 19200 bps handshake; **and the warning that boot mode erases the ROM** on that family.
23. [nisprog — nis_backend.c](https://github.com/fenugrec/nisprog/blob/500553bf/nis_backend.c) and [nissutils — nis_algo1.c](https://github.com/fenugrec/nissutils/blob/master/cli_utils/nis_algo1.c) — both key algorithms, the 16-entry key table, the published test vector.
24. [nisprog — Nissan Security Access](https://deepwiki.com/fenugrec/nisprog/7.1.1-nissan-security-access) — the SID 27 flow, the two algorithms, the manufacturer NRCs `0x92`-`0x95`, and the `get_ecuid` → `autoselect_keyset` → `sid27_unlock` → `34/36/37` → `sidBF` sequence.
25. [nisprog — command reference](https://deepwiki.com/fenugrec/nisprog/3.1-command-reference) — the `gk` RAM-scan key recovery via SID `AC`, `runkernel`, `flblock`.
26. [RomRaider — SID 27 thread](https://www.romraider.com/forum/viewtopic.php?f=65&t=10897) — seed/key handshake, scode at `0xFFFF8408`, and the finding that Nissan's `.dat` carries the scode.
27. [RomRaider — Nissan CAN Logging, t=18098 p.2](https://www.romraider.com/forum/viewtopic.php?f=65&start=30&t=18098) — Mode 23 needs no security access on SH7058/7059; only Mode 35 does; the SH72533 `23`-handler caveat.

**Titan-specific identifiers and files**
28. [RomRaider — Nissan stock ROM list, t=11098](https://www.romraider.com/forum/viewtopic.php?f=65&t=11098) — **the Titan A61 row**: ECUID `EZ11D`, HWID `7Z2DDALN42`, FID `7254332`, CKS `0x7`, LOADER `0004`, `alt,alt2,RM160`, "NAM AT 2WD"; also the A60 VK56DE row (`ZJ05B`, `705823`); also the "HWID is not unique" and "no commercial uploads" notes.
29. [PartSouq — Titan ECM diagram (c7ssp, 2WD KC S/BSD)](https://partsouq.com/catalogs/nissan/diagram/titan-c7ssp/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/) — `23703-9FT0A` / `EZ32A` / `EZ32B` blank ECMs with production windows and PNC 22611N.
30. [PartSouq — Titan ECM diagram (c7seh, 4WD CC S)](https://partsouq.com/catalogs/nissan/diagram/titan-c7seh/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/) — `23701-EZ13D/EZ03B/9FT3B/EZ56A/EZ63C` ROM-DATA IDs.
31. [PartSouq — Titan ECM diagram (c7six, 4WD CC SL)](https://partsouq.com/catalogs/nissan/diagram/titan-c7six/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/) — `23701-9FT4B`, `EZ04A`, `EZ04B`.
32. [PartSouq — Titan ECM diagram (c7svd, 2WD LWB)](https://partsouq.com/catalogs/nissan/diagram/titan-c7svd/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/) — `23701-9FT6B` with the explicit `XD` qualifier in its spec string.
33. [PartSouq — Titan ECM diagram (c7sjt, 4WD CC Platinum Reserve)](https://partsouq.com/catalogs/nissan/diagram/titan-c7sjt/engine-electrical-skfeo9/engine-control-module-skfxu1/ecm-vel-dkfxux/) — screws, brackets and the `9FT4B` row.
34. [Medicine Hat Nissan — Titan XD PRO-4X ECM/VEL assembly](https://parts.medicinehatnissan.com/showAssembly.aspx?modelYear=0&ukey_assembly=10717353&ukey_driveline=0&ukey_make=5802&ukey_model=89967&ukey_product=95958769&ukey_trimlevel=170203) — `23703-9FT0A` (7AT) vs `23703-9FV0A` (9AT) vs `23703-EZ32B` (2017), with prices.
35. [auto-remap — Hitachi SH72533 Titan 5.6 405hp ORI file](https://auto-remap.com/original-files/HITACHI/NXXXE556/NXXXE556) — a real SH72533 Titan stock-file listing, `.bin` by e-mail, "original read only", "check HW, SW against your own read".
36. [auto-remap — Nissan Titan ORI index](https://auto-remap.com/original-files/car/nissan/titan/) — 21 Titan files across 8 ECU types; the SH705520N/SH705828N/MEC100/BED501 rows are A60 VK56DE, the SH72533 row is the 2017 VK56VD.
37. [R-Lab — Nissan Titan remaps](https://r-tun.com/en/car/nissan/titan/) — `NITITP0002` "5.6AT 405HP **Gen2 SH7253x** `19FW4E_20Z2DDPMN82`"; `NITITP0001` "**SH7059** `1ZV32A`" (the wrong part, listed as a contrast).
38. [HP Tuners forum — "2017 Nissan Titan", thread 91885](https://forum.hptuners.com/showthread.php?91885-2017-Nissan-Titan=&p=652849) — HPT employee posts `EZ27A.hpt` as "This is a 2017 Titan file"; a user posts `2017 Nissan Titan Stock Base Program.hpt`; a third asks for an XD file and is told the one he has "is showing me as a GAS File".
39. [MHH Auto — "2017 Nissan Titan"](https://mhhauto.com/Thread-2017-Nissan-Titan) — 23 Sep 2025, "Has the **Hitachi bed440 ecm**. What's a good way to clone these ecus so used is plug and play"; no public answer.
40. [Sea Breeze Auto Parts — 2017 Titan NEC027-098](https://seabreezeautoparts.com/products/2017-17-nissan-titan-5-6l-nec027-098-computer-engine-control-ecu-ecm-ebx-module.html) — `NEC027-098` = `BED440-300 A1`.
41. [Sea Breeze Auto Parts — BED440-310 A1](https://seabreezeautoparts.com/products/16-17-nissan-titan-bed440-310-a1-computer-brain-engine-control-ecu-ecm-module.html) — the `BED440-310 A1` marking and its Titan/XD/NV interchange.
42. [Tom's Foreign Auto — NV2500/Titan ECM](https://www.tomsforeign.com/products/ecu-ecm-computer-nissan-nv2500-nv3500-titan-2016-16-2017-17-1364700) — "Part # On Part: **BED440310A1**", OEM `23703EZ32A`/`EZ32B`, donor VIN.
43. [Pete's Auto — 2017 Titan ECM](https://petesauto.net/parts/NISSAN/TITAN/FF0767/2017/ENG.MOTOR_CONT_MOD/4975410) — "BED440310, MAIN ECU", OEM `23703EZ32A`/`EZ32B`, donor VIN.
44. [ECUForum — Hitachi SH725x **Gen1** tuning files](https://ecuforum.ru/topic/10159-proshivki-dlya-avtomobiley-nissan-infiniti-hitachi-sh725h-gen1/) — the 19-version list: QX80/QX56 5.6 on **SH72543**, plus 2.5L fours on SH72531/SH72533. **No Titan row.**
45. [ECUForum — Hitachi SH725x **Gen2** tuning files](https://ecuforum.ru/topic/10160-proshivki-dlya-avtomobiley-nissan-infiniti-hitachi-sh725h-gen2/) — Murano/Pathfinder/Maxima/Qashqai/X-Trail/Quest 3.5 and 2.0 on SH72533. **No Titan row.**
46. [Russian retail — "Titan" SH705822N file](https://xn--23-vlc2a1b.xn--p1ai/product/proshivka-8zhfaun5_1zr34b_sh705822n_st1_e2-dlya-nissan-titan) — an SH7058 file labelled "Titan", i.e. an A60 VK56DE part. The mislabelling case study.
47. [r/CarHacking — "Bench Testing a Nissan ECU"](https://www.reddit.com/r/CarHacking/comments/15gi6t1/bench_testing_a_nissan_ecu/) — a **2019** Titan bench test with a GT100+; one ground suffices; may need a "wake up" CAN message.
48. [r/CarHacking — "Not getting any data from CAN"](https://www.reddit.com/r/CarHacking/comments/oeoloi/not_getting_any_data_from_can/) — the (2009-Titan-context) gateway claim, and the pin-6/14 correction.
49. [OBDb / Pelican — Nissan Titan parameters](https://pelican.clutch.engineering/cars/nissan/titan/parameters) — the Titan's Service 22 DID set on `7E0 → 7E8`, including the "Tester needed for … 2013 to 2017" caveats and the `22 12 01` RPM / `22 11 01` ECT formulas.

**Tool vendors (compatibility and stock-file claims)**
50. [HP Tuners supported vehicles](https://www.hptuners.com/vehicles/) — "05-24 Titan (VK56DE and VK56VD) (2) 4 [credits]"; "16-19 Titan XD 5.0 ISV Cummins (Diesel) (**CM3230**) (2) 4"; "05-18 Armada (VK56DE and VK56VD)"; "10-18 Patrol Y62"; "11-18 NV2500/NV3500 (VK56DE)".
51. [UpRev — VK56VD Gen2 Tuning Suite](https://www.uprev.com/shop/nissan-vk56vd-gen2-tuning-suite) — the full supported-vehicle list with the "(Only 2mb ECU)" gating on QX80 and Patrol, and "400 flash credits per ECU".
52. [UpRev — V3 flash credits](https://www.uprev.com/shop/v3-flasher-ecu-flash-credits-vk56vd) — $400 for 400 credits, one VK56VD ECU.
53. [UpRev — 2016+ VK56VD Performance Tuning Package (public beta)](https://www.uprev.com/shop/2016-vk56vd-uprev-performance-tuning-package-public-beta/) — $750-$1,000, includes a USB licence key and a **Tactrix** OBD-II adapter; the model list spans Titan/Titan XD/Armada/NV2500/NV3500/QX80/Patrol.
54. [TitanTalk — "UpRev 2016-2017 Nissan Titan gasser"](https://www.titantalk.com/threads/uprev-2016-2017-nissan-titan-gasser.383217/) — UpRev's own 2017 announcement: "This will not be license based this will be done **per vin #**"; the $450 tuning pass; "submit a ROM Dump"; dyno of a stock 2017 SV Titan at +20 whp / +20 wtq peak.
55. [TitanTalk — "UpRev Gen 2 2017 Titan custom tune"](https://www.titantalk.com/threads/uprev-gen-2-2017-titan-custom-tune.439791/) — a real 2017 result (339 hp/344 tq stock → 373 hp/369 tq tuned) and the note "the Gen 2 uses an **updated plug assembly**".
56. [TitanTalk — "Hp tuners for nissan!!!!! Vk56vd & vk56de"](https://www.titantalk.com/threads/hp-tuners-for-nissan-vk56vd-vk56de.417539/) — the HPT-vs-UpRev cost comparison from an HPT employee; "4 credits plus their package … $500"; "they cannot tune 04-05 Titans because many are on the older style ECM".
57. [EcuTek — VK56VD (Patrol, Titan, Armada) support page](https://ecutek.atlassian.net/wiki/spaces/SUPPORT/pages/1962147844/VK56VD+Patrol+Titan+Armada) — "2017-2024 Nissan Titan", "2017-2021 Nissan NV2500/3500", the full model list, and "ECU architecture most closely resembles 370Z with added strategies similar to the VR30".
58. [PCMflash module 27 — TuningTools](https://www.tuningtools.com/module-27-nissan-can-bus-2nd-gen-for-pcm-flash) / [DJ Autotech](https://dj-autotech.com/en_US/products/pcmflash-module-27) / [iobd.io](https://iobd.io/pcmflash-module-27) — "Nissan CAN-bus 2nd generation … EFI SH72533 Gen 2 (2014+) … Hitachi SH72533/2MB", `[RD/WR/CK]`, **OBD mode**, bench options (Combibox / Powerbox / Boot cable).
59. [MMCFlash 103 Master — Nissan Hitachi SH72533/SH72543](https://ecutools.vn/en/103-master-module-nissan-hitachi-sh72533-sh72543/) — identification, full flash R/W, **EEPROM R/W**, checksum correction, firmware encryption, and the advertised (future) "disable reading services 23/35 … lock JTAG with a password".
60. [MMCFlash — Nissan Hitachi Petrol Gen2 module](https://ecutools.vn/en/nissan-hitachi-petrol-gen2-module/) — "MCU supported Renesas SH72533 with filesize 2.0Mb", `RD/VR/WR/CS/R/UNLOCK`.
61. [AltTune — Nissan Titan Hitachi NEC033](https://alttune.com/tuning/nissan-titan-a17152/) — "Control unit Hitachi NEC033 ECU; Kess3 Protocols **Boot 1626**; Clonable Yes; Must bench read"; the Bench/Boot activation licence.
62. [ECUFILES — Hitachi NEC033](https://ecufiles.com/chip-tuning/ecu/hitachi-nec033/) — "Nissan Titan 5.6 V8 | H61 2017 | 394 hp"; "**OBD is not listed**"; "Boot: Alientech KESS3".
63. [Caracal Tech — Nissan ECUs](https://caracaltechmotors.com/ecus/nissan) — NEC017/NEC024/NEC027/NEC029/NEC030/NEC033 all mapped to **Hitachi**/Alientech.

**Protocol references and cross-platform CAN**
64. [rusefi/opendbc — `nissan_2017.dbc` (commit e1955ba)](https://gitea.interbiznw.com/rusefi/opendbc/commit/e1955ba06e3308dbbfb4bcda78d0e6495bc9ff7e.diff) — the 2017-era Nissan 11-bit ID set: `0x284` Speed_1, `0x285` WheelspeedRear, `0x300` STEER_TORQUE, `0x174`/`0x176` with 4-bit counters, `0x002` SteeringWheel, `0x180` PowerInfo, `0x29A` WheelspeedFront, `0x353` SPEED_RELATED. **Commit message: "Tested on a Nissan X-Trail 2017."**
65. [rusefi/opendbc — revision a1aa3b7](https://gitea.interbiznw.com/rusefi/opendbc/commit/a1aa3b78f7ae9405fcb42fa8f94aa3dae8acb987.diff) — the corrected SteeringWheel/STEER_TORQUE bit layouts and the added counters.
66. [rusEFI wiki — Nissan 121-pin variations](https://wiki.rusefi.com/Nissan-121-variations/) — the A60 Titan VK56DE 121-pin layout (CAN-L 86, CAN-H 94, K-line 85) and the "2017-era trucks are not 121-pin" distinction.
67. [ISO 15765-4:2005 §6.3](https://testerpresent.com.au/DiagInfo/ISO%2015765-4%202005E.pdf) — the 11-bit vs 29-bit requirement.
68. [Cross-Manufacturer Scan Tool Implementation Reference](https://testerpresent.com.au/DiagInfo/Scan_Tool_Cross_Manufacturer_Implementation_Reference.pdf) — `7DF`/`7E0`/`7E8` 11-bit table; Nissan CAN at 500 kbps; UDS-like enhanced services.
69. [K-Line / ISO 9141 OEM Bus & ECU Addressing Reference](https://testerpresent.com.au/DiagInfo/K-Line%20-%20ISO%209141%20OEM%20Bus%20%26%20ECU%20Addressing%20Reference.pdf) — Consult-I/II/III generations, 10,400 bps, pins 7/15.
70. [Nissan NERS — PCMHacking t=7714](https://pcmhacking.net/forums/viewtopic.php?t=7714) — NERS described as OEM J2534 flashing software, "long as you have the correct calibration to put in flash directory and a compatible j2534 ptd".
71. [NERS 03/04 + files — CarMasters topic 74425](https://carmasters.org/topic/74425-nissan-ners-03xx-04xx-ecu-reprogramming-files-operation-manual/) — NERS scope (1999-2019), J2534 device list, and the explicit limits (no diagnostics, no keys/immobilizer).

---

### Appendix A — the two trucks side by side

| | **2017 Titan half-ton (A61)** | **2017 Titan XD (A61)** |
|---|---|---|
| Chassis | Own chassis, 139.8 in WB (CC), rack-and-pinion, MA210/M226 **[H]** | Commercial-van-derived, 151.6 in WB, recirculating ball, MA235/MA248 **[H]** |
| Gasoline engine | VK56VD 5.6L, 390 hp **[H]** | VK56VD 5.6L **[H]** |
| Gasoline transmission | 7AT RE7R01B **[H]** | 7AT RE7R01B **[H]** |
| Diesel engine | **None** | Cummins 5.0L ISV V8, 2016-2019 **[H]** |
| Diesel transmission | — | Aisin A466ND 6AT **[H]** |
| Gasoline ECM | Hitachi BED440/NEC027/NEC033, SH72533, 2 MB **[H]/[M]** | **Same family** — same blank `23703-EZ32x`/`9FT0A` **[M]**; different programmed `23710-` numbers **[H]** |
| Diesel ECM | — | **Bosch CM3230**, `23710-EZ40A`/`2371M-EZ40A-RE` **[H]** |
| 2017 programmed P/N examples | `23710-EZ10x`-`EZ19x`, `EZ24x`, `EZ01x`-`EZ08x`, `EZ26x`-`EZ39x` **[H]** | Same Table A row plus the XD-qualified `23701-9FT6B` spec **[H]/[M]** |
| CAN | **One bus, no gateway**; ECM + BCM termination; DLC on that bus **[H]** | **Same — one bus, no gateway** (the gateway is diesel-only, and this is the gasoline ECM row) **[H]** |
| Immobilizer | IVIS (NATS), BCM-centric, 4 keys max, dongle unit, anti-scanning (B2195) **[H]** | Presumed same **[L]** |
| Bench tool | KESS3 Boot 1626 / MMCFlash 103 / PCMflash 27 (OBD claimed) **[H]** | Presumed same **[L]** |
