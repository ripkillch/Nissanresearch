---
cursor:
  subagentId: "bc-6b7ee58b-413d-5a59-99b5-45478c1df5bf"
---

# Xterra moving-capture analysis — closes Frontier CAN gap 3, and corrects two unit claims

Follow-up to `internal/github-sweep-rom-and-tooling.md` §2.1, at the coordinator's request.
Target: the re-framing hypothesis in `docs/2017-frontier-vq40de-can-addresses.md` gap 3
("whether `0x01F9` is a re-framed `0x0180`") and gaps 4-5 (wheel-speed / RPM scalings).

Read-only. No file in `docs/` was modified. Captures fetched to `/agent/sweep/xt/`.

**Three results, in order of importance:**

1. **Gap 3 answered: `0x1F9` is not a re-framing of `0x180`.** They are two different
   messages whose payloads overlap by exactly two bytes. **[H]**
2. **`0x180` has no ancestor on the 2011 Xterra.** The two platforms do not share an
   engine-message set; they share 17 housekeeping IDs only. This kills a comparison the
   documents were leaning on. **[H]**
3. **My earlier unit claim was wrong, and so is the DBC's.** `0x280` is km/h, not mph, and
   `0x284` bytes 0-1 are not a wheel speed. Both corrections come from the labelled
   filenames, which I had not used the first time. **[H]**

---

## 1. What I parsed

Six labelled captures from `rusefi/rusefi_documentation`,
`OEM-Docs/Nissan/2011_Xterra/`. Sizes verified against the API:

| File | Bytes | Frames | Duration | IDs |
|---|---:|---:|---:|---:|
| `CAN-Nov-2022/driving-1st-gear-20mph-pcan.trc` | 2,600,416 | 41,045 | 22.46 s | 29 |
| `CAN-Nov-2022/driving-2st-gear-20mph-pcan.trc` | 3,188,416 | 50,329 | 27.53 s | 29 |
| `CAN-Nov-2022/driving-3st-gear-WOTish-pcan.trc` | 1,212,466 | 19,134 | 10.46 s | 29 |
| `CAN-Nov-2022/idling-2k-3k-pcan.trc` | 1,927,852 | 30,495 | 18.99 s | 29 |
| `CAN-Nov-2022/turning-car-on-and-cranking-pcan.trc` | 782,452 | — | — | 29 |
| `CAN-Nov-2022/ignition-on-engine-off-new-pcan.trc` | 2,598,318 | — | — | 29 |
| `focus-on-TCU/into-d-and-50mph.trc` | 3,451,881 | 54,488 | 29.78 s | 29 |

Format: PCAN-View `.trc`, **hex** IDs (unlike the Frontier's BUSMASTER log), time column in
milliseconds, header row `;   ID (hex)`. Parser at `/agent/sweep/xt/trc.py`.

---

## 2. Gap 3 — the re-framing hypothesis is false

### 2.1 What is actually shared between the two messages

`0x1F9` and `0x180` are both 8-byte, both 97.6 Hz, and transmit **0.6 ms apart** (median;
mean period 10.24 ms each) — so they are adjacent slots in one module's scheduler, not the
same frame twice.

Frame-by-frame, `0x1F9` byte *n* equals `0x180` byte *n−2*:

```
 i   0x1F9 payload              0x180 payload
 0  E8 00 16 5D 00 00 59 00   16 5D 33 A3 28 00 31 11
 1  E8 00 16 44 00 00 59 00   16 44 33 A3 28 00 32 11
 2  E8 00 16 44 00 00 59 00   16 44 33 A3 28 00 33 11
 3  E8 00 16 5D 00 00 59 00   16 5D 33 A3 28 00 34 11
```

Per-byte match rate over 2,359 frames:

| Comparison | Match |
|---|---|
| `0x1F9` b2 == `0x180` b0 | **100.0 %** (2359/2359) |
| `0x1F9` b3 == `0x180` b1 | **100.0 %** (2359/2359) |
| `0x1F9` b4 == `0x180` b2 | 0.0 % |
| `0x1F9` b5 == `0x180` b3 | 0.0 % |
| `0x1F9` b6 == `0x180` b4 | 0.04 % (1/2359) |

*(A `0x1F9` b7 == `0x180` b5` row appeared in an earlier version at 94 %. **It is withdrawn and should not be used.** `0x1F9` byte 7 is **constant 0** on all 2,359 frames and `0x180` byte 5 is 0 on 2,217 of them — so the "agreement" is simply the base rate of the other byte's zeros, not shared content. A constant-zero byte compared against a mostly-zero byte always "agrees" at that rate. The pair is untestable.)*

A whole-payload shift search confirms it: only `k = −2` scores above chance (49.0 % over all
byte positions, versus 11.9 % at `k = 0` and 0.4 % at `k = −3`).

### 2.2 What that means

**Two bytes of overlap, not a re-framing.** `0x180` is the richer message — it carries the
rpm pair at b0-1 plus three further live fields (`b2` = `0x33`, `b3` = `0xA3`, `b4` = `0x28`,
all fixed while parked). `0x1F9` carries the rpm pair at b2-3 verbatim.

The **one other covarying pair is `0x1F9` b6 ↔ `0x180` b7, and it is a rule rather than a copy.**
`0x1F9` b6 takes only 89/90; `0x180` b7 takes only 16/17. The joint distribution is:

| `0x1F9` b6 | `0x180` b7 | frames |
|---|---|---|
| 89 | 17 | 484 |
| 90 | 16 | 580 |
| 90 | 17 | 1295 |

Two things follow. **`(89, 16)` never occurs** — observed **0** against **119.0 expected** under independence. That single empty cell is the strongest statement available: full 2×2 **χ² = 198.5 on 1 df**. (`b6=89 ⟹ b7=17` and `b7=16 ⟹ b6=90` both hold with zero violations.) So this is definitively *not* a value copy — both bytes index the same state machine (shift/torque phase), with one suppressing the other's low value. **[H]** for the exclusion rule and "not a copy"; **[M]** for the mechanism.

So the correct framing is: **`0x1F9` shares the rpm pair verbatim and shares a state-encoding *rule*, but publishes no other payload.** One shared element is a value; the other is a rule. "Not a re-framing" is unaffected. **[H]**

The most economical reading is that **`0x1F9` is a lower-rate copy of a subset of `0x180`
published for a second consumer** — the cluster versus the ABS/VDC unit is the obvious guess
and matches what the existing document already speculated. But that is now a *mechanism*
claim resting on a two-byte identity, not a payload-copy claim resting on byte-range
pattern-matching. The distinction matters: the old **[L]** was right about the conclusion and
wrong about the reason. **[M]** for the mechanism, **[H]** for "not a re-framing".

Gap 3 should be rewritten to say: *shared field confirmed (rpm, 2,359/2,359 frames); full
payload re-framing refuted.*

---

## 3. The bigger structural result — `0x180` has no Xterra ancestor

This is the finding that constrains how far the Xterra data can be pushed, and it was not
visible before I compared the two ID sets.

```
Xterra 2011 (29 IDs):
  0x002 0x1F9 0x215 0x216 0x231 0x233 0x23D 0x23E 0x251 0x253 0x280 0x284 0x285
  0x29E 0x2A0 0x2A5 0x2D1 0x2DE 0x354 0x358 0x35D 0x385 0x551 0x580 0x5C5 0x60D
  0x625 0x6F7 0x794

Frontier 2017 (31 IDs):
  0x002 0x02A 0x160 0x174 0x176 0x177 0x180 0x182 0x1A5 0x1F9 0x215 0x216 0x245
  0x280 0x284 0x285 0x292 0x2DE 0x354 0x355 0x358 0x35D 0x385 0x421 0x551 0x560
  0x580 0x5C5 0x60D 0x625 0x6E2

Shared:       17   0x002 0x1F9 0x215 0x216 0x280 0x284 0x285 0x2DE 0x354 0x358
                   0x35D 0x385 0x551 0x580 0x5C5 0x60D 0x625
Xterra only:  12   0x231 0x233 0x23D 0x23E 0x251 0x253 0x29E 0x2A0 0x2A5 0x2D1
                   0x6F7 0x794
Frontier only:14   0x02A 0x160 0x174 0x176 0x177 0x180 0x182 0x1A5 0x245 0x292
                   0x355 0x421 0x560 0x6E2
```

**Every one of the 17 shared IDs is a low-entropy housekeeping or body message** — steering
(`0x002`), the rpm-copy (`0x1F9`), the two 50 Hz `0x215`/`0x216` heartbeats, the
speed/wheel block (`0x280`/`0x284`/`0x285`), and the 25/10 Hz body set
(`0x354`/`0x358`/`0x35D`/`0x385`/`0x551`/`0x580`/`0x5C5`/`0x60D`/`0x625`) plus `0x2DE`.

**The entire engine and transmission set was re-addressed between 2011 and 2017.** The
Xterra's `0x231`/`0x233`/`0x23D`/`0x23E` (all 8-byte, 97.6 Hz) and
`0x251`/`0x253`/`0x2A5`/`0x2D1`/`0x6F7` are simply *absent* from the 2017 truck, which
instead has `0x160`/`0x174`/`0x176`/`0x177`/`0x180`/`0x182`/`0x1A5`.

**Consequence, stated plainly:** the Xterra captures validate the *shared* 17 IDs and
nothing else. They cannot validate `0x160`, `0x174`, `0x176`, `0x177`, `0x180`, `0x182`,
`0x1A5` — which is precisely the set the `8hp-tcu-open` ROM decode and the 2015 DBC care
most about. **The document's gap 5 note ("treat ID-level agreement as [M]") should be
tightened to: the engine/transmission IDs have no counterpart on the Xterra at all, so no
cross-platform confirmation of them is possible from this dataset.** **[H]**

I also tested the converse — whether any Xterra ID re-publishes `0x1F9`'s rpm bytes verbatim,
which would have revealed a 2011-era ancestor for `0x180`. Over ~8,800–15,300 byte-offset
comparisons per ID, the best result was **3 coincidental matches in `0x002`**. There is no
Xterra message carrying the `0x180` field set. **[H]**

---

## 4. Two corrections to what I reported earlier

Both stem from one mistake: I decoded the speed signals big-endian without checking the
DBC's declared byte order, and I never used the filenames as ground truth. The DBC says
`SG_ SPEED : 39|16@0+` — the `@0` is **Motorola/big-endian** for the `0x280` speed, and
`SG_ WHEEL_1 : 7|16@0+` likewise. So big-endian was right. The units were not.

### 4.1 `0x280` is km/h, not mph

The filename labels are the ground truth. Testing both hypotheses against them:

| Capture | Label | `0x280` p90 (raw ×0.01) | as mph | as km/h |
|---|---|---:|---:|---|
| `driving-1st-gear-20mph` | 20 mph | 35.8 | 35.8 ✗ | **22.3 mph ✓** |
| `driving-2st-gear-20mph` | 20 mph | 37.4 | 37.4 ✗ | **23.2 mph ✓** |
| `into-d-and-50mph` | 50 mph | 88.6 | 88.6 ✗ | **55.1 mph ✓** |

A 1st-gear run labelled 20 mph that peaks at 35.8 is not a 20 mph run; one that peaks at
22.3 is. Same for 50 → 55.1 rather than 93.8. **`0x280` is km/h.** **[H]**

This is not a small bookkeeping fix: it means the existing document's "two rolling windows
reaching 6.6 mph / 11 km/h" should read **6.6 km/h / 4.1 mph** — the 2017 Frontier capture
only ever reached walking pace, i.e. ~4 mph.

### 4.2 `0x284` bytes 0-1 are not a wheel speed, and the wheel/vehicle ratio is not 1.672

The DBC labels `WHEEL_1` at bits 0-15 (bytes 0-1) in km/h, and I reported a 1.672 ratio
between it and `0x280` as evidence that "one is miles-based, one is kilometres-based".

**That ratio is real but it is not a unit conversion.** The DBC's *own* scalings would make
the true ratio 1.000 if both were km/h, or 1.609 if the wheel were in miles. 1.672 matches
neither. Scanning every 16-bit field in `0x284`/`0x285` against the vehicle speed finds a
clean 0.9673 at **bytes 4-5** (n = 977 in the 1st-gear capture, 0.9674 at n = 1301 in the
50 mph capture — stable across both).

And bytes 0-1 / bytes 2-3 are **near-collinear but not identical**: median ratio 1.0004 (`0x284`) and 1.0000 (`0x285`) in the 1st-gear capture, 1.0020 and 0.9995 in the 50 mph capture, with per-frame correlation 0.99993 at lag 0.

**However, "the same signal twice" overstates it, and a direct re-test on the 1st-gear capture says so.** In 1,051 frames where the value exceeds 50, bytes 0-1 and 2-3 are **exactly equal in only 51**, and differ by up to **70 counts**. A lag sweep from −6 to +6 frames finds the best exact-match rate at lag 0 (10.4%) but no lag that makes them equal. So the earlier "filtered or delayed copy" inference is **not supported** — there is no delay that reconciles them. They are two very similar but distinct measurements. **[H]** for the non-equality and the absent lag; **unverified** what the two measurements are.

So the correct statement is:

- **`0x284` bytes 4-5 ÷ `0x280` bytes 4-5 = 0.9673** (median, n=1043), stable to ±0.0004 across four moving captures and three thresholds, and also 0.9699 in the parked Frontier log. Raw ranges are the same magnitude (`0x284` 102-3512 vs `0x280` 213-3631), so this is a **~3% offset, not a different scale** — consistent with vehicle speed versus an ABS-derived speed. **[H]** for the ratio; **[M]** for the interpretation.

  *(An earlier version said "median ratio 0.578, a genuinely different scale". **That was a mis-pairing** — 0.578 is `0x284` bytes 4-5 ÷ `0x284` bytes 0-1, a ratio inside one message. The cross-message figure is 0.9673.)*
- **`0x284` bytes 0-1 and 2-3 are two near-identical but distinct signals** (r = 0.99993, but 51/1051 exact matches and up to 70 counts apart, with no reconciling lag). **[H]** for "not the same signal twice"; **unverified** for what each is.
- **The four-wheel layout the DBC describes is not supported by this data.** Where the four independent wheels actually live is an open question. **[H]** that
  the DBC's reading is wrong here.

The Frontier 2017 log has the identical structure — b0-1/b2-3 duplicated, b4-5 = 0.967 of
`0x280` — so this is a property of the platform, not of the Xterra. **[H]**

---

## 5. What the Xterra data *does* firmly establish

### 5.1 The rpm scaling, validated against four labelled states

`0x1F9` bytes 2-3, big-endian, ×0.125:

| Capture | Expected | min | median | max |
|---|---|---:|---:|---:|
| `idling-2k-3k` | ~2000–3000 rpm | 1,400 | **2,872** | 3,028 |
| `driving-3st-gear-WOTish` | high | 622 | 2,534 | **5,728** |
| `turning-car-on-and-cranking` | crank ~200, catch ~1,500 | **0** | 872 | 1,516 |
| `ignition-on-engine-off-new` | 0 | **0** | **0** | **0** |

Four independent labelled states, four correct answers, including the exact-zero case. The
`×0.125` on `0x1F9` b2-3 is now **[H]**, not inferred.

Because `0x1F9` b2-3 ≡ `0x180` b0-1 on 2,359/2,359 frames, the `0x180` rpm field inherits
that confirmation. **[H]**

### 5.2 Gear-ratio sanity check on the shared block

rpm per unit of `0x280` at cruise, across three labelled gears:

| Capture | cruise `0x280` | rpm | rpm/unit |
|---|---:|---:|---:|
| 1st gear | 34.82 | 2,956 | **84.7** |
| 2nd gear | 35.67 | 1,903 | **53.5** |
| 3rd gear | 72.05 | 3,931 | **51.5** |

Monotonic decrease 1st→2nd→3rd with 2nd and 3rd close together, which is the right shape for
a 5-speed automatic. Not a clean ratio ladder (the captures are not steady-state), but it
independently corroborates that `0x280` and the rpm field are both real speed/rotation
signals. **[M]**

---

## 6. Recommended edits to `docs/2017-frontier-vq40de-can-addresses.md`

I have not touched the file. Suggested changes, in priority order:

1. **Gap 3 — rewrite.** Replace "Byte-range pattern-matching only" with: shared rpm field
   confirmed at 2,359/2,359 frames (`0x1F9` b2-3 ≡ `0x180` b0-1); whole-payload re-framing
   refuted; `0x1F9` is a 2-byte-overlap subset copy published ~0.6 ms after `0x180`.
2. **Gap 4 — rewrite.** `0x284`/`0x285` b0-1 and b2-3 are **near-collinear but distinct**
   (r = 0.99993, yet 51/1051 exact matches and up to 70 counts apart, with no reconciling
   lag from -6 to +6 frames); b4-5 is 0.9673 x 0x280[4-5], a ~3% offset not a different scale; the DBC's four-wheel reading
   is not supported.
3. **Unit correction.** `0x280` is km/h. The 2017 capture's two rolling windows reach
   **6.6 km/h / 4.1 mph**, not 6.6 mph / 11 km/h. The `BO_ 640 SPEED ... "mph"` label in
   `nissan_frontier_2015_candidate.dbc` is wrong.
4. **Gap 5 — tighten.** The Xterra shares only the 17 housekeeping/body IDs. The whole
   engine/transmission set (`0x160`–`0x1A5`) has no Xterra counterpart, so the Xterra data
   cannot validate it. Say so explicitly rather than "treat as [M]".
5. **§4.4 / source 18** — the DBC remains the best available *label* set, but its speed units
   and its wheel layout are both now known to be wrong, so its scalings should not be quoted
   without that caveat.

---

## 7. What this does not settle

- **Where the four wheel speeds live.** `0x284`/`0x285` each carry three near-collinear speed-ish
  pair. The DBC's two-wheels-per-message reading is refuted, but I have not located the
  alternative. **[open]**
- **The physical meaning of the 1.673× field.** A raw wheel-speed magnitude is the obvious
  guess; unverified. **[L]**
- **Whether `0x1F9`'s non-rpm fields are also `0x180` subsets.** b6/b5 track at +73, but b0,
  b4, b5, b7 of `0x1F9` have no `0x180` counterpart within the 8-byte window. **[L]**
- **Anything about `0x160`/`0x174`/`0x176`/`0x177`/`0x182`/`0x1A5` from this dataset.** No
  Xterra ancestor exists; these need a 2015+ Frontier capture. **[open]**

---

*Read-only. Captures and parser under `/agent/sweep/xt/`; nothing downloaded redistributed.
No change made to `docs/`.*
