> Translator's note: English translation prepared for public release; the recorded hash refers to the original pre-translation file and will not match the translated text.

# Round 32 Preregistration: DreamCoder External Validation (Iterations 751–754, 2026-12-22)

Based on External review's opinion: apply the graded null protocol to an independent existing system, DreamCoder, to test whether the phenomenon "weak nulls overestimate, corpus-statistics baselines recover a substantial minority, a residual remains" holds only in Stitch + CogSci.
Criteria are frozen before execution; negative results go into the main text; positioning is not upgraded in advance; successful external validation only earns eligibility to aim for a top venue, not a guarantee.

## 751 Feasibility and data source (pilot report)

The official system ellisk42/ec (master zipball SHA256 535f9b7e…cf79): Python + OCaml solver + Rust compressor + PyTorch recognition; official_experiments are 64–96 CPU, per-task enumeration timeout 720–3600s, 20 iterations. This machine has no OCaml/Rust/PyTorch toolchain (1.5 shared CPU), and the downloaded content triggered an execution-risk check, so its code must not be executed; a full rerun of official DreamCoder is infeasible, honestly reported, no forcing it.

Alternative that is still "someone else's system": the DreamCoder experiment traces published in mlb2251/compression_benchmark (main 3bb7ea1fe318bcee24791678344a6401ae1daa94, zipball SHA256 b685c6fe…1302): 27 runs, 6 domains (list/logo/text/towers/physics 5–6 runs each, origami 1 run), 177 benches. Each bench is a snapshot of one compression iteration: frontiers (topK programs per task) + the inventions newly learned in that iteration (new productions in info.new_grammar). Only JSON data is parsed; that repo's code is not executed. The learner is the DreamCoder compressor and the corpus is the programs synthesized by its wake search; this is not a rerun by this project, and not Stitch with a swapped dataset.

Pilot (before criteria were frozen, feasibility only): stitch_core 0.1.29 from_dreamcoder conversion program; Abstraction.from_dreamcoder has a bug (the variable_types line), so the conversion was replicated using its public utilities, fixing the # numbering direction (reversed for arity≥2) and nested # inline expansion, reported. Stitch rewrite panicked on DC higher-order inventions in 91/177 benches, so a custom syntactic matcher was written instead (partial-application prefix matching, same cost model leaf100/app1/lam1); compared against stitch rewrite on the 86 non-panicking benches: gain difference median 0, mean 0.16pp, p90 0.41pp. The pilot only looked at the learned gain distribution (task-min gain median 1.17%, 33/177 ≤0); no null recovery was computed and no thresholds were tuned.

## 752 Compression attribution (primary experiment)

Unit: bench. Primary domains list/logo/text/towers/physics; origami (1 run) descriptive only. Learned = the new inventions of that iteration; corpus = frontier programs (stitch format). Cost: task-min total description length (shortest frontier program per task, the DC objective) + library body cost (counted once). recovery = (C0−CN)/(C0−CL); only benches with CL gain>0 enter recovery (excluded count reported; when gain≤0 the ratio is unstable). Null construction carried over from rounds 26/29/30: L1 random body, L2 shape-matched, L3 global label permutation, L2c occurrence-count-matched sampling of real fragments, L2f most-frequent-first (using the learned count/arity/target size, not a fully independent control, reported). L1/L2/L3/L2c 20 draws per bench, L2f deterministic, 1. Seed 103000+bench index*100+draw. The same matcher measures learned and null (instrument consistency; syntactic matching underestimates the DC refactoring gain, reported as a bound).

Primary endpoint (single): hierarchical L2f recovery (mean of the five domains' domain aggregate recoveries; aggregate = Σ null gain / Σ learned gain, gain-weighted, avoiding ratio explosions from small-gain benches).
Amendment report (after the pilot, before formal 752): among the five pilot benches, text gain 0.08% made bench recovery −222 and physics −2.87, so mean-of-ratios is unusable; changed to aggregate as the primary endpoint, bench recovery mean/median demoted to secondary descriptive. Criterion values unchanged.
Frozen criterion: hierarchical L2f recovery ∈ [0.10, 0.60] and hierarchical L2f recovery − hierarchical L1 recovery ≥ 0.05 → the phenomenon replicates in the DreamCoder traces (weak null recovers near zero, corpus statistics recover a substantial minority, residual share 40–90%). If either fails → does not replicate / different pattern, reported as is.
Secondary (descriptive): per-domain L1/L2/L3/L2c/L2f recovery, run-level means, bench bootstrap CI (benches within the same run are not independent; CI is descriptive only, not population inference), relaxation/fallback counts.

Limitations reported in advance: invention selection used the same corpus (in-sample, no held-out programs in the traces); the selection share is the residual share relative to L2f, not a causal effect of search; content only in the residual-specificity sense.

## 753 Downstream benefit and calibration comparison

Downstream (what is measurable within the traces): library removal cost = learned gain (increase in task-min total length when the library is removed); task coverage = proportion of tasks whose min-cost improves (learned vs L2f vs no library); MDL proxy = mean per-task min-cost reduction. Solve rate and search cost: the traces have no IO task definitions and the official solver cannot be executed (see 751), so these are not measurable, honestly reported; do not pass off a proxy as the real thing. Calibration: pure-null pseudo-learned (an L2c library as a fake library) gain>0 proportion and gain distribution versus learned; proportion by which learned gain collapses on a label-permuted corpus (planted comparison).

## 754 Synthesis

Report ROUND32_REPORT.md; whether to synchronize the paper depends on the results and the claim ceiling (measurable on average, not determinable per case; the calibration FAIL does not disappear because of external replication); this round's endpoint added to the multiple-comparisons ledger; full + incremental zip; push to GitHub.
