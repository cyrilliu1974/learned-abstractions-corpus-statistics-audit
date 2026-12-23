> Translator's note: English translation prepared for public release; the recorded hash refers to the original pre-translation file and will not match the translated text.

# Round 33 Preregistration: Three-Line Validation (Iterations 755–758, 2026-12-22)

Based on External review's opinion, the research question moves up one level: no longer asking "can the ruler accurately measure the contribution of search", but "across different systems and different datasets, how much of the learned abstractions can be explained by corpus statistics, and how much cannot". Criteria are frozen before execution; negative results go into the main text; positioning is not upgraded in advance. The ruler itself may have systematic bias, so all three lines are indispensable: cross-system, cross-dataset, and an independent measurement method.

## 755 Feasibility (pilot report)

- Third learner babble (POPL 2023, e-graph anti-unification): Rust implementation; this machine has no cargo/rustc, and the official artifact needs the Rust toolchain and submodules; infeasible, honestly reported; do not pass off a home-written imitation as an independent system. LILO requires an LLM API (this project has a no-LLM policy), infeasibility reported. The cross-system line therefore uses the two existing systems (Stitch cumulative library / held-out, DreamCoder traces per-iteration inventions, with the different estimands already reported) plus the bilinear mined dictionary (home-built, only as a third-environment comparison, not called an independent system) for an ordering-consistency synthesis; no pretend-independent system is added.
- Cross-dataset: the four unused domains in Stitch's official data/cogsci, bridge/castle/city/house (250 programs each; zipball mlb2251/stitch 350804b, JSON data only). These four domains were excluded in rounds 26/27 because stitch rewrite exploded/timed out, as reported; this round instead measures with the custom syntactic matcher from round 32 (pilot median difference vs stitch rewrite 0), threads=4. Pilot (seed 105000, excluded from the formal run): the four domains' compress took 3.9–21.1s, all yielding 10 abstractions; no recovery was computed and no thresholds were tuned.
- Independent measurement: uniform AST cost (1 per node, replacing leaf100/app1/lam1) + the same matcher reselecting rewrites under the new cost; compare ordering and magnitude with the primary measurement. Semantic equivalence (e-graph/equational theory) requires the babble toolchain, infeasibility reported; uniform cost is cost-model independence, not semantic equivalence, bound reported.

## 756 Cross-dataset (primary experiment)

Four new domains bridge/castle/city/house, 12 seeds per domain (105100–105111), 150 train / 100 held-out, Stitch iterations=10, max_arity=3. Nulls carried over: L1 random body (20 draws), L2c occurrence-count-matched sampling of real fragments (20 draws), L2f most-frequent-first (deterministic, using the learned count/arity/target size, not a fully independent control, reported). Measurement: round 32 syntactic matcher + leaf100/app1/lam1, same instrument for learned and null. recovery=(C0−CN)/(C0−CL); only seeds with gain>0 enter recovery (exclusions reported).

Frozen criterion (both must hold to call it cross-dataset replication):
(a) Ordering: aggregate recovery L1 < L2c < L2f in at least 3/4 domains;
(b) Magnitude: hierarchical (mean of the four domains' aggregates) L2f recovery ∈ [0.10, 0.60].
If either fails → does not replicate / different pattern, reported as is.
Secondary (descriptive): per-domain recovery means/CIs (bootstrap over seeds, split overlap descriptive only), relaxation/fallback, gain distribution.

## 757 Independent measurement + cross-system ordering synthesis

Independent measurement: all 756 seeds recomputed under uniform AST cost for learned/L1/L2c/L2f recovery (L1/L2c same seeds and same draws; only cost and rewrite selection change). Frozen criterion: (a) ordering L1<L2c<L2f preserved in at least 3/4 domains; (b) hierarchical L2f recovery differs from the primary measurement by ≤0.15. Both holding is called robustness of the conclusion to the cost model; otherwise cost-model dependence is reported.
Cross-system synthesis (descriptive, no new thresholds): ordering and magnitude placed side by side for the four old Stitch domains (749), the four new Stitch domains (756), the five DreamCoder domains (752), and bilinear (joint-matched collapse 66–86%), with estimand differences made explicit; do not average numbers from different estimands into a single claim.

## 758 Synthesis

Report ROUND33_REPORT.md; paper synchronization according to the results and the claim ceiling (measurable on average, not determinable per case; the calibration FAIL does not disappear); endpoint added to the multiple-comparisons ledger; full + incremental zip; push to GitHub. Top-venue bar (External review): holds across different systems, different datasets, and a changed measurement method + a falsifiable mechanistic explanation; this round at most fills in the evidence strength for the first three; do not claim top-venue readiness has been reached.
