---
cursor:
  subagentId: "bc-6b7ee58b-413d-5a59-99b5-45478c1df5bf"
---

# Correction: the `0x1F9` b7 / `0x180` b5 "94% match" is a zero-match, not shared content

Follow-up to `internal/xterra-moving-capture-reframing-analysis.md` §2.1 and to the promoted
copy at `docs/xterra-moving-capture-analysis.md` §2.1-§2.2. Two rows of that match table are
wrong, in a way that also retires the "+73 offset" line.

The coordinator caught the offset value. The deeper problem is that **the row should not be
in the shared-field table at all.**

---

## 1. The b7/b5 row measures zero-vs-zero

```
0x1F9 byte 7: constant 0 on all 2,359 frames
0x180 byte 5: 0 on 2,217 frames, nonzero on 142 frames
"match" count: 2,217  ==  exactly the frames where both are 0
```

`0x1F9` b7 never varies. A constant-zero byte compared against a mostly-zero byte will
"agree" at the base rate of the other byte's zeros. The 2,217/2,359 figure is that base
rate, not shared content. It carries no more information than observing that two unrelated
flags are both off most of the time.

**Corrected status: `0x1F9` b7 vs `0x180` b5 is not evidence of anything.** The table row
should be deleted, not amended. **[H]**

## 2. The real shared pair is b6 ↔ b7, and it is a rule, not a value copy

The byte that actually covaries is `0x1F9` b6 (values 89/90) against `0x180` b7 (16/17):

| `0x1F9` b6 | `0x180` b7 | frames |
|---:|---:|---:|
| 89 | 17 | 484 |
| 90 | 16 | 580 |
| 90 | 17 | 1,295 |

Observed agreement is **1,295/2,359 = 54.9 %**. Under independence you would expect
**1,533/2,359 = 65.0 %** for that cell pairing. So the two bytes agree **less often than
chance** — they are not the same value.

What they do obey is a strict structural rule:

- `b6 = 89` ⟹ `b7 = 17`, **always** (484/484)
- `b7 = 16` ⟹ `b6 = 90`, **always** (580/580)
- `(b6 = 89, b7 = 16)` **never occurs** (0/2359)

That is a **mutually-exclusive state encoding across two messages**, not a copied field. The
plausible reading is that both bytes index the same underlying state machine (a shift or
torque phase) and one message reports a state that suppresses the other's low value. **[M]**
for the mechanism, **[H]** for "not a value copy" and for the exclusion rule.

### 2a. The stronger form of the argument — full 2×2, not a one-sided test

The sub-chance framing above is true but understates the case, and it is easy to quote the
wrong expected value. Marginals are `b6 ∈ {89: 484, 90: 1875}` and
`b7 ∈ {16: 580, 17: 1779}`. Full table against independence:

| cell | observed | expected | O−E | (O−E)²/E |
|---|---:|---:|---:|---:|
| (89, 16) | **0** | 119.0 | −119.0 | **119.0** |
| (89, 17) | 484 | 365.0 | +119.0 | 38.8 |
| (90, 16) | 580 | 461.0 | +119.0 | 30.7 |
| (90, 17) | 1,295 | 1,414.0 | −119.0 | 10.0 |

**χ² = 198.5 on 1 df** — overwhelming. Note the reconciliation of two figures that can look
contradictory:

- **1,414** is the independence expectation for cell `(90,17)` *alone*.
- **1,533** is the expectation for `(89,16)+(90,17)` summed, i.e. the "agree" total under the
  89↔16 pairing.

Both are correct; they answer different questions. The headline should be the empty cell:
**`(89,16)` observed 0 against an expectation of 119**, which is the sharpest single statement
of the exclusion rule. **[H]**

The "+73" I originally quoted was `0x1F9` b6 − `0x180` b7, a pair offset I mislabelled as
b6/b5. It is arithmetically correct for that pair but **descriptively meaningless**, because
the two bytes are related by a state rule rather than a constant. Drop it entirely rather
than correcting it to zero — the coordinator's "offset is 0" is right about b7/b5, but b7/b5
is the wrong pair to be discussing.

## 3. Net effect on the conclusion — unchanged

The load-bearing finding survives intact, and is in fact cleaner:

- **`0x1F9` b2-3 ≡ `0x180` b0-1 on 2,359/2,359 frames** — unchanged, this is the shared rpm
  field and the whole basis for "not a re-framing". **[H]**
- Everything else is 0 % except the b6/b7 state rule above.
- So the summary should read: *`0x1F9` shares the rpm pair verbatim with `0x180` and shares a
  state-encoding rule with it, but publishes no other payload.* That is a slightly weaker
  "subset copy" story than the two-byte-overlap framing implied — the second shared element
  is a *rule*, not a *copy* — but "not a re-framing" is unaffected. **[H]**

## 4. Edits needed

The three edits below were applied by the coordinator in `7d45aa5` across four files. One
further refinement is worth making, since the empty-cell figure is now the headline in all
four.

In `docs/xterra-moving-capture-analysis.md` (and the same rule wherever it is quoted):

1. **Done** — the table row `| 0x1F9 b7 == 0x180 b5 | 94.0 % (2217/2359) |` is withdrawn with
   a note, rather than silently deleted. Correct call: a reader who remembers the 94 % should
   find out why it went.
2. **Done** — the b6↔b7 exclusion rule replaced the "+73 offset" sentence.
3. **Suggested refinement:** where the sub-chance argument is quoted, use the empty cell
   rather than the one-sided comparison. **`(89,16)` observed 0, expected 119.0; full 2×2
   χ² = 198.5 on 1 df.** That is both simpler to state and much harder to argue with than
   "1,295 vs 1,533" or "1,295 vs 1,414" — and it removes the risk of quoting one of the two
   different expected values without saying which cell it belongs to.

In `docs/github-sweep-nissan-rom-and-tooling.md` §9.3, the sentence

> "`0x1F9[6]` (89-90) tracks `0x180[7]` (16-17) at a constant offset of +73, a second shared field."

is the same mislabelled pair. It should become: *`0x1F9` b6 and `0x180` b7 obey a mutual
exclusion rule (`89`⟹`17`, `16`⟹`90`, never `89`+`16`; 0 observed against 119 expected),
i.e. a shared state encoding rather than a copied value.*

---

## 5. The `(89,16)` "free validity check" is inverted — retract it

I proposed, and the coordinator promoted into the document, this prediction:

> "`(89,16)` should stay at zero on a 2017 truck, so any D40 capture that produces it is
> immediate evidence the two messages mean something different here than on the Xterra."

**That is backwards, and it cannot be tested the way it is written.** The rule was derived
*from* the 2017 Frontier log, not from the Xterra — so "it should hold on a 2017 truck" is
not a prediction, it is a restatement of the data it came from. It has zero predictive
content for the D40.

Worse, it is **not even applicable to the Xterra**, because the Xterra has no `0x180` at all:

```
frontier2017.log   0x1F9: present   0x180: present   b6/b7 joint {(89,17):484, (90,16):580, (90,17):1295}
driving-1st-gear   0x1F9: present   0x180: ABSENT
```

There is no `0x180` b7 on the 2011 Xterra to pair `0x1F9` b6 against, so the rule cannot be
computed there. The whole 2×2 — and therefore χ² = 198.5 — describes **one vehicle's**
internal consistency, on the 2017 Frontier, in a parked capture.

### 5.1 What the Xterra actually does on that byte

`0x1F9` b6 across every Xterra capture:

| Capture | `0x1F9` b6 |
|---|---|
| `driving-1st-gear-20mph` | 86 (constant) |
| `driving-2st-gear-20mph` | 86 (constant) |
| `driving-3st-gear-WOTish` | 126 (constant) |
| `into-d-and-50mph` | 79 (constant) |
| `idling-2k-3k` | 0 (constant) |
| `turning-car-on-and-cranking` | 0 (constant) |
| `ignition-on-engine-off` | 0 (constant) |

**Constant within every capture, but a different constant in each** — 86, 126, 79, 0. That is
the signature of a *slowly-varying state or mode value* sampled over a short window, not a
per-frame flag. On the Frontier the same byte takes two values (89, 90) because that capture
contains a P→R→N→D selector sweep and two rolling episodes; the Xterra captures are each one
steady manoeuvre, hence one value apiece.

**This is a useful positive finding in its own right:** `0x1F9` b6 is a mode/state byte, and
its value depends on the manoeuvre. **[M]** for the interpretation, **[H]** for the
per-capture constancy and the cross-capture spread.

### 5.2 What the real prediction should be

The falsifiable statement is about the **relationship between the two bytes**, and it needs a
vehicle that publishes both messages:

> On any vehicle that emits **both** `0x1F9` and `0x180` (i.e. 2015-and-later Frontier, and
> the 2017 D40), the combination `(0x1F9 b6 = 89, 0x180 b7 = 16)` should not occur.

That is testable on a D40 capture and it is not a restatement, because it is a claim about a
*second* vehicle. If `(89,16)` appears on the D40, the exclusion rule does not generalise.

But note the honest limit: even a clean result on the D40 only shows the rule holds on two
vehicles of the same platform. And the *interesting* question — whether b6 and b7 are
encoding the same state machine — needs a capture with gear changes and a known selector
position, not just a check that one cell is empty.

### 5.3 Status

- The 2×2 and χ² = 198.5 are **correct**, for the 2017 Frontier log. Keep them.
- The label "free validity check on any new capture" is **wrong** and should come out. It is
  a consistency check on *this* capture, and a cross-vehicle prediction only in the narrower
  form above.
- The claim "should stay at zero on a 2017 truck" should be replaced by the 5.2 wording.

This is the fourth measurement error in the sequence, and it is the same class as the other
three: the arithmetic was right and the *frame* was wrong. I stated a rule derived from the
2017 log as though it were a prediction about the 2017 log. The test-and-expectation style
would have caught it — "on vehicle X, cell Y should be Z" forces you to name which vehicle
the expectation came from.

---

*Read-only. No file under `docs/` modified. Working captures and parser under `/agent/sweep/xt/`.*

---

## 6. The 0.578 ratio is a mis-pairing — `0x284` b4-5 ÷ `0x284` b0-1, not ÷ `0x280`

The coordinator's lag sweep on `0x284` b0-1 vs b2-3 is correct and I accept it: 51/1,051
exact, up to 70 counts apart, no lag in −6…+6 reconciles them. "Same signal twice" and
"filtered or delayed copy" are both dead.

But the accompanying claim that bytes 4-5 sit at "a genuinely different scale" is a
comparison error, not a finding. Reproduced:

```
0x284 b4-5 / 0x284 b0-1 = 0.5785   (n = 1057)   <- the 0.578 figure
0x284 b4-5 / 0x280 b4-5 = 0.9673   (n = 1043)   <- the cross-message ratio
0.9673 / 1.6727         = 0.5783               <- same number, by construction
```

The 0.578 is the ratio of two fields *within* `0x284`, divided by each other, which of course
differs by the 1.673 factor already established for b0-1/b2-3 against vehicle speed. It says
nothing about scale.

### 6.1 The 0.9673 is stable across every capture and every threshold

| capture | min raw = 0 | 50 | 500 |
|---|---|---|---|
| `driving-1st-gear-20mph` | 0.9673 (1043) | 0.9673 | 0.9673 (977) |
| `driving-2st-gear-20mph` | 0.9672 (972) | 0.9672 | 0.9672 (914) |
| `driving-3st-gear-WOTish` | 0.9673 (461) | 0.9673 | 0.9673 (457) |
| `into-d-and-50mph` | 0.9675 (1318) | 0.9675 | 0.9674 (1301) |

It also holds in the **parked** Frontier log — 0.9699 over 350 nonzero frames — because
`0x280` b4-5 does reach nonzero during that capture's two rolling episodes. So unlike the
b0-1/b2-3 claim, this one is *not* vulnerable to the stationary-capture problem.

### 6.2 "A genuinely different scale" is withdrawn

Raw ranges: `0x280` b4-5 spans **213…3631**; `0x284` b4-5 spans **102…3512**. Same magnitude,
~3 % offset. Two speed measurements of the same quantity, consistent with vehicle speed versus
an ABS-derived speed under slightly different tyre/rolling assumptions — which is what the
original **[M]** said. Not a different scale. **[H]** for the 0.9673 and the magnitude match,
**[M]** for the physical reading.

### 6.3 The lesson, stated precisely

This and the b7/b5 error are the *same* error: the wrong pair was compared, and the result was
then narrated as if the right pair had been. In b7/b5, `0x1F9` b6 was compared against `0x180`
b7 and reported as b6/b5. Here, two fields inside one message were divided and reported as a
cross-message ratio. Both were caught by writing down *which two things* were compared — not
by re-checking arithmetic, which was correct both times.

**House style from here:** state every comparison in full as `A[field] ÷ B[field]`, never as
"the ratio". Five measurement errors, all of this shape.

---

*Read-only. No file under `docs/` modified. Working captures and parser under `/agent/sweep/xt/`.*
