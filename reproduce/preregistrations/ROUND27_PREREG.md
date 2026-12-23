# Round 27 Preregistration: A First Two Items + B Domain Exploration (iterations 728-734, 2026-12-21)

> Translator's note: English translation prepared for public release; the recorded hash refers to the original pre-translation file and will not match the translated text.

User ruling: do A's first two items first, then B, without stopping to ask. Criteria frozen before execution; negative results go into the main text.

## 728 Preregistration freeze
This file + runner hashes go into ROUND27_HASH.txt. Pilot (seed 1, local AST failure)
only checks feasibility; thresholds are not tuned and it does not enter the main verdict.

## 729 A1 Re-audit of a published conclusion
Claim: Bowers et al. 2023 (POPL, Stitch) abstractions capture shared corpus
structure, and library quality measured by compressivity is comparable or better.
Re-audit method: the four cogsci domains not used in round26, bridge/castle/city/dials
(public corpus, data files obtained via the GitHub connector, repo code not executed),
entirely fresh seeds 92000-92039, train150/held100, K=10 max-arity3, three-level null
same as round26 (L1 plain random / L2 form matching / L3 label permutation, 5 samples per level).
Primary endpoint: held-out total description length (including library cost), learned gain and spec_L2.
Verdict: conclusion unchanged iff in all four domains gain>0 and spec_L2 CI lower bound>0 and collapse share
(spec_L1-spec_L2)/spec_L1 <0.50; conclusion changed iff in any domain collapse>=0.50 or
spec_L2 CI includes 0; otherwise MIDDLE. Quantified content share = 1 - collapse share.

## 730 A2-721 Per-task CI
Rerun the 721 design (original per-seed data not stored, declared), entirely fresh seeds 93000-93039,
9 tasks dict/plain (3 sets)/sparse (3 sets)/perm (3 sets)/exp(-form), store per-seed.
Per-task spec three-level paired bootstrap 95% CI (seed as unit, nulls first averaged per-seed
over 3 sets); hierarchical mean (task as bootstrap unit). Verdict: collapse claim holds iff
hierarchical spec_plain CI lower bound > spec_sparse mean and the spec_sparse hierarchical CI lower bound
may be positive/negative, reported as-is; per-task monotonicity reported item by item, not covered up by the mean.

## 731 A2-724 Extend to 40 seeds
Existing 90000-90019 (20) + entirely fresh 90020-90039 (20), four conditions same as 724.
Paired differences (mined-marg, marg-unif, mined-empty) bootstrap CI +
Wilcoxon signed-rank (scipy if available, otherwise sign test, declared).
Verdict: ladder holds iff all three difference means <0 and mined-marg CI upper bound <0.

## 732-733 B Domain exploration (criteria first)
Candidate domains (frozen after feasibility check): LOGO program synthesis (logo/train_200, 200 programs,
train120/held80), real Python programs (python/10, 10 large programs, train6/held4,
small n declared), plus control coordinates cogsci (729 results) / bilinear (721 collapse 76%) /
addition chains (724). Entirely fresh seeds 94000-94039, Stitch same settings, three-level null.
A domain is worth developing a dictionary for iff spec_L2>=0.20 and CI lower bound>0 and collapse<0.50 and gain>=0.20;
rejected iff collapse>=0.50 or spec_L2 CI includes 0; otherwise MIDDLE.
Local Python AST corpus is incompatible with Stitch parsing (pilot panic); declared excluded,
not forced. Synthetic domains are not done (design-identity risk).

## 734 Synthesis
Paper/README/boundary rules synchronized, full + incremental zip, push. Claim ceiling: the protocol can distinguish
true from false + domain map; do not claim a top venue, do not claim AI autonomous algorithms are revived.

Deviation declaration (during execution): first run of 729, single-threaded, did not finish the first domain in >8 minutes; changed to same seeds,
same criteria, 4 processes in parallel (compress threads 4->1); endpoint and thresholds unchanged, hash updated.

Deviation declaration 2 (feasibility, criteria unchanged): bridge/castle/city small primitive set
(l/t/h/r) null rewriting match explosion, single seed >120 seconds timeout; python/10 null
rewriting single seed >120 seconds timeout. Four domains declared infeasible and excluded, not rerun to fill in.
A1 changed to nuts-bolts/furniture/wheels/dials, entirely fresh seeds 92000-92039
(dials not previously used; first three domains fresh-seed replication), verdict formula unchanged (all four domains must pass).
B changed to logo (94000-94039) + dials coordinates (729 results) + bilinear/addition-chain
control coordinates; python domain verdict INFEASIBLE, rejection not claimed.
Deviation declaration 3: first run of 729 completed four domains but the results path was wrong and nothing was written to disk (src/results did not exist);
path fixed and rerun with the same seeds, numbers should be deterministically identical; criteria unchanged.
Deviation declaration 4: 730 path-convention fix (run from project root), criteria unchanged.
