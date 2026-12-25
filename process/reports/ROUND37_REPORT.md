# Round 37 report: slot-matched M2 kill test (iteration 762)

Prereg: ROUND37_PREREG.md (sha256 in ROUND37_HASH.txt), frozen before
execution 2026-12-25, including the ceiling guardrail. Domains
nuts-bolts/dials, 12 seeds each (102100-102111), K=10, all conditions
bound to the same learned size slots (exact L2f selection procedure;
only candidate ordering differs). L2f reproduction gate: per-seed
recovery identical to stored round31_749 in all 24 splits.

| condition (slot-matched) | nuts-bolts | dials | hier (2-domain) |
|---|---|---|---|
| L2f most-frequent-first | 0.650 | 0.183 | 0.416 |
| learned symbols, frozen | 0.565 | 0.356 | 0.460 |
| random symbols placebo x5 | 0.537 | 0.310 | 0.424 |
| greedy ceiling (same slots) | 0.695 | 0.508 | 0.601 |

Ceiling guardrail: usable space = 0.601 - 0.416 = **0.185 >= 0.10**,
so the kill line applies (the exam had room; this is not a
space-starved non-result).

M2 delta hier = 0.460 - 0.416 = **+0.044 < 0.10**, and domains
disagree in direction: nuts-bolts -0.085 CI[-0.143,-0.025]
(3/12 seeds up), dials +0.173 CI[0.105,0.239] (11/12 up).
**Verdict: M2 FAIL.** Per preregistration the symbol-bottleneck line
stops here: no M3 interventions, no capacity sweep, no cross-corpus
sharing. Symbol capture share of usable space = 0.044/0.185 = 23.7%
(descriptive only; the kill line was the criterion).

Void checks: no voids (cap 6 bits < median card bits, symbol entropy
2.95 bits, unused 0, zero fallback slots in symbol and greedy arms).

## Reading (weakest form)
1. Under identical slot constraints, learned-symbol selection does not
   beat most-frequent-first by the preregistered margin, and it loses
   outright on nuts-bolts. The round-36 unconstrained gap
   (0.575 vs 0.416) was largely freedom from slot matching, as
   declared then; it is not same-caliber evidence and is retired.
2. Learned symbols barely beat their own random placebo under slots:
   hier 0.460 vs 0.424 (+0.037); per domain +0.028 CI[-0.044,0.103]
   and +0.045 CI[-0.018,0.105], both compatible with zero. Even the
   dials win over L2f is mostly shared with random stamps
   (0.310 vs L2f 0.183): on dials, almost any utility-correlated
   reordering of slot filling beats frequency order, so the dials
   delta is not symbol content.
3. The same-slot greedy ceiling (0.601 hier; nuts-bolts 0.695,
   dials 0.508) shows real headroom existed above L2f, concentrated
   in dials (+0.325) rather than nuts-bolts (+0.046). Better
   within-pool selection is available; the learned symbols do not
   capture it beyond frequency x size discretization (expert 1's
   prediction). Remaining gap to 1.0 is pool/layering limits.
4. Expert scorecard: expert 1's predictions held (masking tautology,
   symbols degenerate to frequency/size, residual from pool and
   pairwise selection). Expert 2's kill-test design is what made the
   negative result decidable. Expert 6's mechanism (symbols on the
   decision path) was implemented and traces exist, but the traces
   encode frequency x size, not a new logic.

## Disposition
Negative result, repository-only: rounds 36-37 are published in the
public GitHub repository (English) with expert expectations vs
outcomes; the paper text is unchanged (user ruling 2026-12-25).
Cumulative iterations: 762.
