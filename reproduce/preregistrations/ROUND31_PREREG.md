> Translator's note: English translation prepared for public release; the recorded hash refers to the original pre-translation file and will not match the translated text.

# Round 31 Preregistration: The Narrow Path — Per-Domain Stitch Reporting + Null Replication-Count Strengthening (Iterations 748–750, 2026-12-22)

Based on EXPERT2_ROUND31_VERIFICATION.md and the narrow path External review agreed to after accepting the audit: the original plan (N1/N2/N6 + Path A) is stopped; run only one round, then wrap up, no further expansion of lines. Criteria are frozen before execution, negative results go into the main text; positioning remains workshop/arXiv, claim ceiling "measurable on average, not determinable per case"; do not claim a top venue, do not pursue the evaluation track.

## 748 Preregistration freeze
This file plus the runner hash go into ROUND31_HASH.txt before 749 is run.
Pilot: seed 102000, single domain (nuts-bolts), only to verify program feasibility and timing; excluded from the formal determination, no threshold tuning; if the pilot reveals an implementation bug, report the fix and update the runner hash; the preregistration and criteria do not change.

## 749 L2c/L2f replication strengthening (the sole experiment, 1 iteration)
Four domains nuts-bolts/furniture/wheels/dials, brand-new seeds 102100–102139 (40/domain, grep-confirmed brand-new before execution), train150/held100, compress iterations=10 max_arity=3 threads=1, endpoint held-out total description length (including library cost, same as rounds 26/27/29/30). Corpus mlb2251/stitch data/cogsci, SHA256 matching all four domains recorded in rounds 27/30 (verified before execution). stitch-core 0.1.29. L2c/L2f construction carried over verbatim from rounds 29/30; definitions unchanged.

Replication count: L2c raised from 5 draws per seed to 40 draws (same construction, panic resampling rule as before: at most 20 attempts per draw, panic counts reported); L2f is a deterministic library, with no sampling replication given train; its replication unit is the seed split (40/domain). Per-seed recovery = (original total length − null total length)/(original total length − learned total length); the per-seed L2c value is the mean over 40 draws. Per-domain means + bootstrap 95% CI (seed as the unit, 4000 resamples, same boot_ci); the hierarchical mean is the mean of the four domains.

Primary endpoint (single): pairwise overlap of the four domains' L2f recovery CIs.
Criterion (frozen): all six pairwise combinations of the four domain CIs non-overlapping → claim "the selection share (1−recovery_L2f) is a function of domain"; any one pair overlapping → honestly report "domain effect not separated", do not claim a domain effect; either way, wrap up.
Secondary (descriptive, does not change the verdict): L2c collapse four-domain CIs and pairwise overlap; hierarchical recovery/collapse; panic and relaxation/fill counts; numerical consistency with the same construction in 743/746.

## 750 Synthesis (paper synchronization + wrap-up)
- 59% rewrite: the hierarchical-mean recovery 41.0% (746) placed alongside this round's result; the selection share written as a per-domain range (746: 36.5–81.3%) with a note of the size-matching relaxation proportion (share of slots with leaf-count difference >2: nuts-bolts 31.5%, furniture 23.0%, wheels 38.7%, dials 17.2%), not a pure selection share; abstract, main text, and README synchronized; no longer claim a single 59%.
- The 749 verdict written into the paper and ROUND31_REPORT.md according to the criterion; this round's endpoint added to the multiple-comparisons ledger; structural check (if no TeX, report that).
- Full + incremental zip, push to GitHub. Wrap up when done: stop new environments, new learners, protocol redesigns; the next step is only writing the paper for workshop/arXiv.

## Implementation-optimization report (after the formal run was aborted, before rerunning, 2026-12-22)
The first run of 749 rebuilt the occurrence pool on every L2c draw and was too slow (the nuts-bolts domain finished; aborted when furniture had only a few seeds done; no results file was produced and no verdict was made); changed to an equivalent implementation: the pool is built once per seed, candidate order and rng consumption verbatim identical. Equivalence verification: furniture pilot seed 102000, 5 draws, old and new library body and relax counts identical item by item. Criteria, seeds, and draw counts unchanged, runner hash updated, formal seeds rerun across all domains.
