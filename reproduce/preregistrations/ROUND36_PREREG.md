# Round 36 preregistration: upper bounds + symbol-bottleneck M1 MVP (iteration 761)

Frozen before execution 2026-12-24. Source design: expert6 original,
expert2 three holes/M1-M3, expert1 critique (tautology, pairwise relations,
743 number check), uploaded PREREG_SYMBOL_BOTTLENECK.md +
bottleneck_width.py (self-check 16/16, sha256 62236938...).

## Number-source check (expert1 point 3)
L2f nuts-bolts 0.640 / dials 0.184 / hier 0.414 are round31_749
(40 splits/domain), NOT 743 (L2c: nuts-bolts ~0.384, dials ~0.224,
mean 0.268). Domain contrast stands on 749.

## Candidate schemes (broad list, cheapest-kill order)
1. Upper bounds first (expert1): L2f (stored), greedy true-marginal-gain
   on train, greedy oracle on held-out (cheating ceiling). If greedy-train
   already eats most residual, symbol line is moot.
2. M1 MVP (expert2): learned-frozen symbols vs random-symbol placebo.
3. Anchors: frequency-only top-10, shape-only symbols (expert1:
   symbols may just discretize size/frequency).
4. Deferred unless M1 passes: M2 beyond-L2f, M3 interventions,
   capacity sweep, cross-corpus symbol sharing, end-to-end ablation,
   layered composition. Not run in this round.

## Protocol
- Domains nuts-bolts + dials; seeds 102100-102111 (12/domain, subset of
  749 splits); denominator orig/learned_total from round31_749, verified
  by recomputing held total with stored abstractions.
- Candidate pool: run_round30.candidates(train), identical to L2f pool.
- K=10 library, cost leaf100/app1/lam1, library cost charged once
  (r26.total_cost via run_round29.total).
- Greedy-train / greedy-held: 10 steps, each step argmin total on
  train / held respectively over all remaining candidates (unconstrained
  arity/size; stronger than slot-matched L2f), tie-break body string.
- Symbols: |Sigma|=8, m=2, cap=6 bits. Stage A learned phi: deterministic
  k-means (quantile init, 50 Lloyd iters) stamp A on standardized
  [log count, leaves, arity, log distinct programs], stamp B on
  [leaves, arity]. Freeze phi. Stage B selector sees only stamps:
  stamp value = mean standardized candidate utility
  (utility = count*saving - body_cost, run_round35.score) of train
  candidates carrying it; score = sum of stamp values; pick top-10,
  seeded random tie-break, no duplicate body. Selector never sees
  count/shape/body.
- Random placebo: permute learned stamp pairs across candidates
  (identical marginals/cluster sizes), 5 draws/seed, same selector.
- Frequency-only: top-10 by count. Shape-only: stamps from
  (arity, leaves-octile) mapped to 8 symbols x2, same selector.
- Void V1-V5 per uploaded prereg, computed and reported.

## Decision rules (fixed)
- Upper-bound reading: greedy-train hier recovery >= 0.80 => residual
  mostly selection-within-pool; symbol explanation unnecessary.
  Greedy-held < 0.80 => pool itself cannot reach learned library;
  residual is at least partly pool/layering, not selection.
- M1: hier (2-domain mean) learned - random >= 0.15 => PASS, else FAIL
  and stop (no M2/M3). M1 PASS alone does NOT claim beyond-frequency;
  compare learned vs frequency-only/shape-only descriptively.
- Results reported regardless of outcome. Local only, no push.

## Amendment 2026-12-24 (before any dials result seen; nuts-bolts full-pool
greedy seen: train 0.856 / held 0.861)
Full-pool greedy on dials (342 candidates x 10 steps x 2 corpora) is
compute-infeasible in session. Greedy shortlist = top-50 candidates by
utility score, true marginal gain within shortlist, both domains rerun.
This weakens the upper bound slightly; if shortlist greedy is already
high the reading stands, if low it is a lower bound on greedy.
