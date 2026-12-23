> Translation note: English translation of the original round report. Numbers, verdicts, caveats, and file references are preserved; private-review provenance has been genericized where present.

# Round 32 Report: DreamCoder External Validation (Iterations 751-754, 2026-12-22)

## Plain-language conclusion (this first)

The direction prompted by external review was carried out, and the result is **half replicated, half not**; judged by the criteria frozen in advance: **not replicated**.

The ordering replicates clearly: the weaker the spurious box, the less it recovers, even losing money (L1 aggregate recovery -2.90, L2c -0.64, L2f +0.70), so "weak baselines overestimate the learning contribution" also holds for DreamCoder. But the residual share does not replicate: the most-common-first baseline recovers 70.1% in aggregate, exceeding the frozen band's upper limit of 60%, and in the list domain it even recovers 205% (the spurious box saves more than DreamCoder's new inventions that round). The Stitch pattern -- "recovery is a substantial minority, residual 36-82%" -- does not hold for DreamCoder's per-round incremental inventions.

So for the phenomenon this ruler measures, the ordering is general and the magnitude is not. Top-venue qualification is not thereby obtained; the paper's positioning remains workshop / arXiv, and this negative result is written into the threats section.

## 751 Feasibility

A full rerun of official DreamCoder (ellisk42/ec) is infeasible: it requires an OCaml + Rust + PyTorch toolchain, official experiments of 64-96 CPUs, and 720-3600s per task; there is no toolchain locally, and the downloaded content triggered an execution-risk check and must not be executed. Public traces were used instead (mlb2251/compression_benchmark, main 3bb7ea1...): 27 runs, 6 domains, 177 benches; the learner is the DreamCoder compressor itself, the corpus is its wake-search synthesized programs, and only JSON was parsed. Pilot declarations are in ROUND32_PREREG.md (matcher versus stitch rewrite, median difference 0; the aggregate correction was declared before the formal run).

## 752 Compression attribution results

Unit: bench; learned = that iteration's new inventions; task-min total description length + library cost. Benches with gain>0 enter recovery: list 48/59, logo 12/12, text 53/66, towers 16/18, physics 14/18 (origami 1/4, descriptive only).

Aggregate recovery (gain-weighted):

| domain | L1 | L2c | L2f | mean learned gain |
|---|---|---|---|---|
| list | -2.10 | -0.44 | 2.05 | 2.9% |
| logo | -1.39 | -0.12 | 0.33 | 9.5% |
| text | -3.37 | -1.14 | 0.97 | 2.0% |
| towers | -1.61 | -0.16 | 1.15 | 12.0% |
| physics | -6.04 | -1.32 | -0.99 | 2.0% |
| hierarchical | -2.90 | -0.64 | 0.70 | -- |

Verdict (frozen criteria): hierarchical L2f 0.701 not in [0.10, 0.60] -> **NOT REPLICATED** (L2f-L1 >= 0.05 holds). Secondary: bench recovery medians L1 -2.72, L2c -0.69, L2f 0.26; mean-of-ratios is unusable because of small-gain explosions (52.5).

Interpretation (goalposts not moved): each round's incremental inventions have small gain to begin with (median 1.17%), are constrained by refactoring search and a structural penalty, and are learned for future tasks; L2f, picking the most common fragments for the same number of slots, can save more on that round's corpus. The Stitch estimand is 10 cumulative abstractions against a held-out corpus; the two are not the same quantity. Physics L2f -0.99 further shows that the per-domain pattern is entirely different. Limitations: in-sample (invention selection used the same corpus), the syntactic matcher underestimates refactoring gain, L2f is not a fully independent control, and the selection share is not a causal effect.

## 753 Downstream and calibration

Measurable downstream quantities: library-removal cost = learned gain (domain means list 1.9%, logo 9.5%, text 0.7%, towers 9.8%, physics 1.1%, all benches including gain<=0); task coverage learned vs. L2f: list 0.16/0.22, logo 0.69/0.63, text 0.18/0.23, towers 0.37/0.41, physics 0.20/0.31 -- L2f covers no fewer tasks than learned in four domains. Solve rate and search cost are not measurable (the traces have no IO tasks, and the official solver is not executable), declared honestly; no proxy is passed off as a substitute.

Calibration: pure-null pseudo-learned gain is negative on average (-1.4% to -3.6%), with gain>0 in 15-28% of cases -- a spurious library occasionally also "has gain," so per-case verdicts are unreliable, consistent with the 742 calibration FAIL. On label-permuted corpora, learned gain turns negative in all domains (-4.9% to -14.4%); the direction of content specificity holds.

## 754 Synthesis and positioning

This round's result is added to the paper's threats section (second-system traces audit; ordering replicated, magnitude not replicated). Positioning remains workshop / arXiv; the claim ceiling is unchanged (measurable on average, not decidable case by case). If another attempt is made next, the estimand of a cumulative library against held-out tasks requires a runnable second system (such as babble) or the compute and authorization for a full DreamCoder rerun -- not more seeds.

## Files

- Preregistration ROUND32_PREREG.md, hash ROUND32_HASH.txt
- Runner src/run_round32.py, results results/round32_752.json, results/round32_753.json (each bench includes data SHA256)
- Full + incremental zip (zip only; incremental contains only this round's additions plus synchronized files)
