# Round 36 report: upper bounds + symbol-bottleneck M1 MVP (iteration 761)

Preregistration: ROUND36_PREREG.md (incl. shortlist amendment). Repository-only, not part of the paper.
Domains nuts-bolts/dials, 12 seeds each (102100-102111), K=10.
Number check: L2f 0.640/0.184 from round31_749, not 743 (L2c).

| condition | nuts-bolts | dials | hier (2-domain) |
|---|---|---|---|
| L2f (slot-matched, stored) | 0.650 | 0.183 | 0.416 |
| greedy true-marginal (train, top-50 shortlist) | 0.855 | 0.516 | 0.685 |
| greedy oracle (held, cheating ceiling) | 0.861 | 0.517 | 0.689 |
| frequency-only top-10 | 0.402 | 0.132 | 0.267 |
| learned symbols, frozen (M1 T1) | 0.732 | 0.417 | 0.575 |
| random symbols placebo x5 (C1) | 0.386 | 0.295 | 0.340 |
| shape-only symbols (C4) | 0.532 | 0.348 | 0.440 |

M1 delta hier = 0.235 >= 0.15: **M1 PASS** (nuts-bolts 0.346
CI[0.291,0.401]; dials 0.123 CI[0.080,0.168], below 0.15 alone).
Void: V1 none (cap 6 bits < median card bits), H=2.95 bits,
unused 0, V5 freq overlap 0.28/0.18. No voids.

## Reading (weakest form)
1. **Upper bound eats most of the residual.** Greedy true-marginal
   selection within the same candidate pool reaches 0.685 hier vs
   L2f 0.416; held-oracle only 0.689, so train-greedy generalizes.
   Remaining ~31% is pool/layering (Stitch bodies not in pool),
   not selection. Expert1's cheap test largely answers the question:
   residual is mostly "better selection within pool + pool limits",
   not evidence of symbol logic.
2. **Constraint confound (declared):** greedy/learned/freq/shape are
   unconstrained K=10; L2f is slot-matched to learned size profile.
   Part of their advantage is freedom from slot matching. Comparisons
   to L2f are not apples-to-apples; M2 must be slot-matched.
3. **M1 PASS is formal, not beyond-frequency proof.** Learned phi
   clusters on log-count/leaves/arity and selector trains on utility;
   symbols encode frequency/size combination by construction
   (expert1's discretization prediction). Learned > freq-only (0.267)
   and > shape-only (0.440) shows the combination matters, akin to
   L2s utility ranking, not a discovered logic. Random placebo 0.340
   is high because the pool itself is strong.
4. Dials remains hard: greedy ceiling 0.517, learned 0.417.

## Remaining / next
- Slot-matched greedy + slot-matched learned-symbol (true M2 test,
  delta over L2f >= 0.10) is the decisive next step; without it no
  beyond-L2f claim.
- Then M3 placebo interventions, capacity sweep, cross-corpus sharing.
- Top-venue claim: not supported by M1 alone; upper-bound result
  weakens the symbol-necessity story and strengthens audit paper.
