# Round 35 report: L2s saving-ranked baseline (iteration 760, 2026-12-23)

Preregistration: `ROUND35_PREREG.md` (hash record `ROUND35_HASH.txt`, frozen
before the run). Exactly one thing changed: candidate fragments are ranked by
"count x saving per use - tool cost" (L2s) instead of by count alone (L2f).
Candidate generation, the library size of 10, slot matching, relaxation,
overlap and fallback rules, and the 160 splits (40 per corpus x 4 corpora,
seeds 102100-102139) are identical to `round31_749`. The 60% figure was not
a target. This round is reported in the public repository only; it is not
part of the paper, whose headline number remains the L2f value of 41.4%.

## Reproduction gate: passed

L2f was recomputed on all 160 splits. Original length, learned total,
learned abstraction bodies/arities, and L2f total matched `round31_749`
exactly on every split (recovery difference < 1e-12, zero mismatches).
A pilot equivalence check (seed 102000, excluded from the verdict) confirmed
that this round's `candidates(rank='f')` reproduces the original candidate
list and that selection picks the same bodies as the original `l2f_library`.
Corpus SHA256 values matched the Round 30 record on all four corpora.

## Result: limited (delta = +1.48 pp, at most 5 pp)

Hierarchical recovery moved from L2f 41.38% to L2s 42.86%, a difference of
+1.48 percentage points, with 2 of 4 corpora rising. Under the frozen
criteria the verdict is **limited**: not a large improvement, not moderate.

| Corpus | L2f | L2s | Delta (pp) | Paired 95% CI for delta (pp) | Splits up/down/tied |
|---|---|---|---|---|---|
| nuts-bolts | 64.02% | 66.59% | +2.57 | [-0.09, +5.23] | 19/16/5 |
| furniture | 39.20% | 39.08% | -0.12 | [-0.74, +1.03] | 1/38/1 |
| wheels | 43.90% | 41.16% | -2.73 | [-3.94, -1.64] | 5/34/1 |
| dials | 18.42% | 24.61% | +6.19 | [+3.04, +9.40] | 17/20/3 |

Descriptive notes: relaxed-slot counts were nearly identical to L2f
(unlimited-size stage-2 fills: nuts-bolts 117, furniture 58, wheels 92,
dials 52 of 400 slots); fallback and panic counts were zero for both
baselines. The fragment selected for a given slot was the same as L2f in
276-321 of 400 slots per corpus, so the ranking change replaced only about
two to three tenths of the selections. Fragments selected by L2s had lower
mean count than those selected by L2f on all four corpora: less frequent
fragments that save more per use replaced the most frequent ones, with a
small net effect whose sign varied by corpus. Dials rose clearly and wheels
fell clearly (both paired CIs exclude zero); nuts-bolts and furniture were
compatible with zero.

## Relation to the paper's axis

Most-frequent-first ranking is not the main reason L2f recovers only about
four tenths of the learned gain: ranking by saving recovers only about
1.5 pp more, and the residual share (57.1% hierarchically relative to L2s;
33.4-75.4% by corpus) barely moves. The conclusion that direction shows a
pattern while magnitude is not a cross-corpus constant is unchanged; the
mixed signs of the per-corpus deltas again show that baseline strength is a
function of the corpus, not a single constant. This round does not change
the paper's headline number (41.4% remains the L2f figure as reported).
Further stepwise capability additions (layered composition, whole-set
pairing, within-corpus classification) would each need their own
preregistration and were not added here.

## Files

- Preregistration `reproduce/preregistrations/ROUND35_PREREG.md`, hash record
  `reproduce/preregistrations/ROUND35_HASH.txt`
- Runner `reproduce/src/run_round35.py` (pilot / 760 modes)
- Results `reproduce/results/round35_760.json` (per-split recovery,
  reproduction details, selected-fragment count/score, relaxation, fallback
  and panic counts)
- Environment: stitch-core 0.1.29; external corpora are not redistributed
  (see `reproduce/README.md`).
