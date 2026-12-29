# Frontier / Navara D40 VQ40DE ECU — top findings and best sources

2017 Nissan Frontier D40 (US/CA) and the Navara D40 (rest of world), VQ40DE 4.0L V6.
Full report: docs/2017-frontier-vq40de-ecu.md

REVISION 2 — re-searched under the Navara name. Two findings changed and one
of my own earlier inferences was wrong. Changed items are marked [REVISED].

## Top 5 findings

1. ECU identity, US only. Nissan blank assembly is 23703-9BM0A (production
   2016-09 to 2017-08); the programmed units in 2017 trucks are 23710-9BG0A
   through 23710-9BG5C (ECUIDs 9BG2A, 9BG2B, 9BG4B, 9BG5A/B/C on AT; 9BG3A/B/C
   on MT). Hitachi-made. Sticker markings seen in the wild: NEC022-010 / -012 /
   -019 paired with hardware number BEM3B3-300A1. [REVISED] The 9BG family is
   US/Canada-only. It is not the Navara series and appears nowhere outside
   North America.

2. [REVISED] The part-number series is completely different outside the US.
   Navara D40 V6 uses 23710-ECxx (2005 to about 2010: EC05A, EC07E, EC470,
   EC505, EC51A, EC570; ECUIDs 1EC420, 1EC470, 1EC51A, 1EC570) and then
   23710-5Xxx (about 2010-2015: 5X03A; ECUID 5X14A). The Hitachi marking also
   changes by generation: 2005-2011 V6 D40s are MEC80-450 / MEC80-020 B1 /
   MEC80-030 / MEC80-060, not NEC022. UpRev's own ROM matrix lists Navara
   VQ40DE rows (EC420, EC47B, EC51A, 5X14A) as a separate set from the
   Frontier's 9BG/9BN rows, which is the cleanest proof the two are disjoint.
   There is no 2371M- series; I found none anywhere and have recorded it as
   non-existent rather than guessed.

3. [REVISED] A public free VQ40DE D40 stock ROM does exist — the Frontier-only
   search missed it entirely. RomRaider topic t=22909, posted 23 Dec 2026: an
   Australian Navara D40 VQ40DE manual, ECU 23710-EC570 / 1EC570, "Renesas
   SH7058 (1MB ROM dump)", stock ROM attached to the post. This also settles
   the die question for the family as SH7058/1MB. Still no 9BGx binary
   anywhere, and that is now explained rather than mysterious: 2017 V6 D40s
   were not sold outside North America, so no non-US archive could ever hold
   one.

4. [REVISED] My earlier SH7059 inference was wrong and is withdrawn. I had
   read 19BG2B/19BN2B in a SH7059 supported-software list as evidence the 2017
   V6 was a 1.5MB part. That list sits under a diesel heading on the source
   page, and 19BG0B00000 is confirmed as the software number of a Hitachi
   NEC032 on a 2.5 QR25DE Frontier. The 19BG prefix carries no information
   about the V6 die. Revised position: the V6 D40 family is SH7058 (1MB) on
   the strength of the 1EC570 owner's own statement and two 1,048,576-byte
   Navara V6 stock files; the 2017-specific unit is still unverified but is
   more likely SH7058 than SH7059.

5. Protocol and NATS differ by model year, not by market. The 2005-2011
   MEC80-era D40 is a CONSULT-II vehicle (the European manual is CONSULT-II
   throughout, with a NATS program card AEN04A-1 and "NATS V.5.0"); the 2016+
   US unit is CONSULT-III plus / ISO 15765-4 at 500 kbps, 11-bit, 7E0/7E8. The
   CAN physical layer is 500 kbps 11-bit in every market — what differs is
   payload semantics: a navaraforum engine swap documents that Navara and
   Frontier differ in the engine-speed and accelerator-pedal CAN messages,
   enough to throw U1000/U1001 across five modules. NATS architecture is the
   same worldwide (key to antenna amp to BCM to ECM over CAN, 5 keys max, and
   the 5-second virgin-ECM auto-pair works on EU trucks too), but the EU path
   needs CONSULT-II plus the NATS card, RHD European cars may carry an extra
   NATS dongle, and Australian non-ST-X D40s may have no NATS at all.

## What did not change

The 128-terminal three-connector layout (F73/F57/E55), the checksum scheme
(ck_std / ck_alt / ck_alt2 / SUM16), the SID 27 seed-key algorithm and the
finding that Nissan's own .dat ships the scode, the absence of any MCU
read-out fuse on SH7058/SH7059, the absence of an HSM on this generation,
and the legitimate access path (TechInfo CONSULT-III plus R2R at $55/day with
programming back to 1999, NERS at about $350 plus about $50 per calibration,
or an owned tool's stock file). EcuTek still does not cover any D40 V6 after
2008.

## 5 most useful sources

1. https://www.romraider.com/forum/viewtopic.php?f=65&t=22909
   NEW AND MOST IMPORTANT. The free public VQ40DE D40 stock ROM: 2008 AU
   Navara D40, 23710-EC570 / 1EC570, SH7058, 1MB, ROM attached. The single
   source that both delivers a base file and settles the die question.

2. https://nissanecu.miraheze.org/wiki/Checksums
   The checksum layout (ck_std, ck_alt, ck_alt2, SUM16 with a worked 7058/7059
   address table). Best single page for why an edited file will not start.

3. https://nissanecu.miraheze.org/wiki/Firmware_re
   The "01" crypto algorithm, three keys per ROM, IVT/FID/LOADER structure,
   the NHU 0xF8 boot signature. Deepest public Nissan ECU internals reference.

4. https://static.nhtsa.gov/odi/tsbs/2018/MC-10133206-9999.pdf
   NTB18-027. The authoritative list of 23710-9BGx part numbers for the 2017
   Frontier VQ40DE, plus the official reprogram procedure. Free and citable.

5. https://github.com/rusefi/rusefi_documentation/blob/master/OEM-Docs/Nissan/2017-Nissan-Frontier-VQ40DE-ECM-pinout.md
   Full 128-terminal pinout for this exact vehicle, transcribed from a Mitchell
   diagram, with a companion 500 kbps CAN capture in the same folder. CAN-H
   114, CAN-L 113, K-line 104, IGNSW 109, grounds, BATT.

Runners-up: the 2005 Navara D40 European service manual BL and EC sections at
jdmfsm.info (EU NATS description, CONSULT-II generation, the 5-second virgin-ECM
auto-pair), PartsWorld NZ's salvage records which gave the EC and 5X part-number
series with real chassis numbers, PartSouq's NAVARA SPA/SPN/THI catalogues for
the structural split, and https://www.uprev.com/support/ whose ROM matrix is the
cleanest single proof that Navara and Frontier V6 calibrations are disjoint sets.
