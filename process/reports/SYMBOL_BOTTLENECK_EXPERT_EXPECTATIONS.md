# Opening the AI's head: expert expectations vs. outcomes (rounds 36-37)

Repository-only record, not part of the paper. Iterations 761-762,
2026-12-24 to 2026-12-25. Reports:
[ROUND36_REPORT.md](ROUND36_REPORT.md),
[ROUND37_REPORT.md](ROUND37_REPORT.md).

## The question

The audit paper is an account book: it measures how much of a learned
library's compression gain corpus statistics already explain (L2f
recovers 41.4%), but it does not open the learner's head and explain
why the residual arises. The follow-up idea was to use AI-mother-tongue
style compressed semantic symbols as that opening tool: force selection
to pass through a small set of self-grown symbols, then read the
selection logic off the symbol traces, with statistics aggregating the
residual.

Three expert opinions were obtained before running anything. They are
summarized here as expectations, then scored against the results.

## Expert 6 (proposer): symbols on the decision path

Design: mine candidate fragments ("cards"); the system stamps each
card with a few invented symbols; the selector sees only stamps,
current toolbox stamps, and remaining slots, never the original card;
reward is real held-out compression. Record full selection
trajectories; infer logic from stamp combinations (which stamps are
picked together, which are avoided as redundant, how domains differ);
intervene by masking a stamp, swapping stamps, or forcing a first
pick. Minimum version: nuts-bolts vs. dials, asking whether symbols
can select a near-Stitch toolbox, predict the unexplained residual,
and respond to interventions as predicted.

Expectation: if all three hold, the result is a checkable causal
chain - symbols compress cards, selection follows symbols, stamp
combinations cause a better toolbox - not just another account book.

## Expert 1 (critic): tautology and discretization

Predictions, stated before the runs:

1. "Symbols are on the decision path" is guaranteed by design, not an
   experimental result. Masking or swapping stamps must change
   selections when stamps are the only input; that proves the model
   used its input, not that stamps captured extra logic. Same trap as
   hint = oracle.
2. The bottleneck may block exactly what needs explaining: the
   residual likely comes from pairwise relations between cards
   (overlap, redundancy, conditional usefulness), which a few stamps
   per card cannot carry. Stamps will degenerate into a discretization
   of size and frequency - the marginal/form priors the audit already
   measured.
3. Single-symbol stories are unsafe at the measured calibration noise
   (per-dictionary SD about 0.12, false-positive rate 13.9%); humans
   invent stories from such traces.
4. Number check: the quoted nuts-bolts 64% / dials 18% contrast does
   not appear in the L2c run (0.384 / 0.224); verify the source before
   building a two-domain contrast on it. (Verified: the numbers are
   L2f from the 40-split main run, not L2c; the contrast stands.)
5. As an independent top-venue paper the probability is low; as a case
   inside the audit it is worth more. Run cheap ceilings first
   (L2f and true-marginal-gain greedy): if they eat most of the
   residual, the question is already answered.

## Expert 2 (designer): kill criteria or another account book

Position: the bottleneck design is the only one aimed at a positive,
per-case-decidable result, but three holes must be fixed or it
degenerates into another account book:

1. Separate symbol learning from symbol use: learn stamps with a fixed
   selector, freeze them, then learn the selector; random-symbol
   placebo of the same dimension. If frozen learned stamps still win,
   stamps carry weight; if the gap vanishes, the selector was
   compensating.
2. Quantify bottleneck width: alphabet size and stamps per card fix an
   information cap in bits that must be clearly below card description
   cost; report symbol entropy/utilisation; collapse voids the run.
3. Every intervention needs an equal-cost random placebo; judge the
   target drop against the random drop, not whether performance drops.

Preregistered kill criteria: M1 learned-frozen minus random-symbol
recovery >= 0.15; M2 symbols explain at least 0.10 additional residual
beyond L2f; M3 target-intervention drop exceeds random-placebo drop in
both domains. M1+M2+M3 could support a top venue; M1 alone is a
workshop-grade negative; M1 failing reverse-confirms symbols as
labels. Kill M1 first; it is the cheapest gate.

## What was run

Round 36 (iteration 761): cheap ceilings first, then M1, two domains x
12 seeds, K=10. Greedy true-marginal selection inside the candidate
pool recovered 0.685 hierarchically (held-out oracle 0.689), so most
of the residual is better within-pool selection plus pool/layering
limits (about 31% is Stitch tools not in the pool). Learned frozen
symbols recovered 0.575 vs. random placebo 0.340: M1 delta 0.235,
formal PASS, though dials alone (0.123) missed 0.15. Declared
confound: greedy/learned were unconstrained while L2f (0.416) was
slot-matched, so those numbers are not same-caliber. The learned
stamps cluster on frequency and size by construction.

Round 37 (iteration 762): the decisive slot-matched M2 test, with a
ceiling guardrail frozen in advance (if the same-slot greedy ceiling
exceeds L2f by less than 0.10, the kill line does not apply and the
verdict is inconclusive-by-space). Usable space was 0.185, so the
kill line applied. Symbol selection recovered 0.460 vs. L2f 0.416
(delta +0.044 < 0.10) and lost outright on nuts-bolts
(-0.085) while winning on dials (+0.173); random stamps recovered
0.424, so symbols beat their own placebo by only +0.037 with both
per-domain intervals covering zero. Verdict: **M2 FAIL**; the line
stops, no M3, no capacity sweep, no cross-corpus sharing.

## Scorecard

- Expert 1: predictions held. The masking effect is design-guaranteed;
  stamps degenerated to frequency x size discretization; the residual
  is mostly within-pool selection and pool limits, which few stamps
  cannot carry. The cheap ceilings answered most of the question.
- Expert 2: the kill-test architecture is what made the negative
  result decidable rather than arguable; M1 formally passed and M2
  cleanly failed under the frozen rules, exactly the branch structure
  specified in advance.
- Expert 6: the mechanism was implemented - symbols genuinely sat on
  the decision path and full traces exist - but opening the head
  revealed the account book rewritten in symbols: the traces encode
  frequency and size, not a newly discovered selection logic.

Bottom line: compression symbols did not open the AI's head in this
setting. They relabeled statistics the audit had already measured.
That negative result strengthens, rather than extends, the paper's
warning: **compression is an outcome, not an attribution** - and a
symbol bottleneck does not by itself turn an outcome into an
attribution.
