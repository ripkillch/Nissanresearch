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

*Read-only. No file under `docs/` modified. Working captures and parser under `/agent/sweep/xt/`.*
