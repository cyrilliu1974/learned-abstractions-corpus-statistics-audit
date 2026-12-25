# Round 37 preregistration: slot-matched M2 kill test (iteration 762)

Frozen before execution 2026-12-25. User authorized: run the same-slot
fair comparison, then publish rounds 36-37 (expert expectations vs
results) to the public GitHub repository in English. Paper text is not
changed (user ruling: supplementary experiments go to the public repo
at most).

## Question
Round 36 compared unconstrained symbol selection (hier recovery 0.575)
against slot-matched L2f (0.416); that gap is confounded by freedom
from slot matching and is not same-caliber evidence. M2 binds symbol
selection, L2f, random-symbol placebo, and a greedy ceiling to the
same size slots.

## Protocol (identical to round 36 unless stated)
- Domains nuts-bolts + dials; seeds 102100-102111 (12/domain); K=10;
  candidate pool run_round30.candidates(train); denominator orig and
  learned_total from round31_749, verified by recomputation.
- Slot matching: the exact selection procedure of L2f
  (run_round35.select_library, verbatim from run_round30.l2f_library):
  slots carry learned arity and target leaf count; staged tolerance
  |leaves-target| <= 2, then <= 4, then unbounded, then unbounded
  without the occurrence-overlap check; L2c fallback for unfilled
  slots. Only the candidate ordering differs between conditions.
- L2f: candidates in frequency order (reproduction gate: recovery
  must equal stored round31_749 recovery_l2f per seed).
- Learned symbols (frozen): same Stage A as round 36
  (|Sigma|=8, m=2, cap=6 bits; k-means stamps on standardized
  [log count, leaves, arity, log distinct programs] and
  [leaves, arity]); Stage B selector score = sum of stamp values
  (mean standardized train utility of carriers); candidates ordered
  by score descending, seeded tie-break, then slot selection.
  Selector never sees count/shape/body beyond stamps.
- Random placebo: permute learned stamp pairs across candidates
  (identical marginals), 5 draws/seed, same ordering + slot selection.
- Greedy ceiling (same slots): fill slots in learned order; for each
  slot, among eligible candidates (arity match; tolerance stage
  <=2 if any eligible, else <=4, else unbounded; occurrence-overlap
  check as in slot selection while possible), shortlist top-50 by
  utility score, pick the one minimizing train total cost with the
  already-chosen library; tie-break body string. This is a
  same-constraint ceiling estimate, not a proven optimum.
- Void checks V1-V5 as round 36, computed and reported.

## Decision rules (fixed, incl. ceiling guardrail)
1. Measure the same-slot greedy ceiling first.
   Usable space = hier ceiling recovery - hier L2f recovery.
2. If usable space < 0.10: the kill line does not apply (even perfect
   selection cannot pass). Report symbol capture share =
   (hier symbol - hier L2f) / usable space; verdict
   INCONCLUSIVE-BY-SPACE (cannot kill). No M3 either way without
   new user ruling.
3. If usable space >= 0.10: M2 PASS iff hier symbol - hier L2f
   >= 0.10 AND both domains directionally positive
   (per-domain symbol mean > L2f mean). Otherwise M2 FAIL: stop the
   symbol-bottleneck line, write as negative result; no M3, no
   capacity sweep, no cross-corpus sharing.
4. Results reported regardless of outcome. 60% is not a target.
   Round 36 unconstrained numbers are never presented as
   same-caliber comparisons.
