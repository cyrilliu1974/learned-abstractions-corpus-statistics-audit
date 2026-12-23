# Round 28 Preregistration: External review Gap Table Items 4-7 + Expert Diagnostic Package (iterations 735-740, 2026-12-22)

> Translator's note: English translation prepared for public release; the recorded hash refers to the original pre-translation file and will not match the translated text.

User ruling: items 1-3 are done; continue to completion, then obtain external review in one go.
Criteria frozen before execution; negative results go into the main text; ask reviewers only how to continue / positioning, not whether to wrap up.
Seeds 95000-97999 entirely fresh (grep-confirmed); pilot: grid single seed 97000 timing
(6.4s) only checks feasibility, excluded from the formal verdict, thresholds not tuned.

## 735 Preregistration freeze + 738 Predictor freeze
This file + runner hashes go into ROUND28_HASH.txt. 738 a priori predictor (using only the pool and dictionary,
without looking at 736 results): per-task form_gap = expected form cost of a plain-random dictionary - mean form cost of the
mined dictionary (analytic expectation, pool mean); predicted collapse-share ranking =
form_gap ranking. Frozen and written into results/round28_735_predictor.json before running 736.

## 736 Gap 4 Definition robustness (alternative null definitions; does the conclusion change?)
9 tasks (round22_711 multi-source dictionary, k_ref/budget same as 721/730), entirely fresh seeds
95000-95039, same-seed conditions: dict / plain random 3 sets (L1) / sparse original definition
(form,nonunit) stratified 3 sets (L2) / sparse_altA form-only stratified 3 sets /
sparse_altB nonunit-only stratified 3 sets / perm original definition coordinate permutation 3 sets (L3) /
perm_alt coordinate cyclic shift (not random shuffle, fixed shift=1; matrix-family u/v shifted together)
3 sets (shift directions shift 1/2/3). 3 samples per level, 40 seeds.
Primary endpoint: collapse share under each alternative definition, (spec_plain-spec_alt)/spec_plain (hierarchical mean).
Verdict PASS robust iff both altA and altB collapse shares >=0.40 (original definition in 730 was 66%)
and |spec_perm_alt - spec_perm| <=0.10; if any fails, FAIL and report item by item,
conclusion rewritten as definition-sensitive. Per-task table goes into JSON.

## 737 Gap 5 Stronger learner (compression-style mining; does content contribution grow?)
Entirely fresh mining seed range 96000: for each task, collect solution sets with bias-search slack +1/+2, 20 seeds each
(same mine design); merge solution sets from multiple sources (other tasks in the same family), then build two dictionaries:
freq40 (top 40 by frequency, same as original method) and mdl40 (greedy maximum coverage: at each step pick the one maximizing
"number of appearances in uncovered solutions"; after coverage that solution's weight goes to zero; 40 items;
compression/combinatorial selection, declared as this round's design, not Stitch itself).
Formal seeds 96100-96139, 9 tasks dict_freq / dict_mdl / sparse matched random
(stratified against each dictionary respectively, 3 sets), same usage x10.
Primary endpoint: spec_sparse(mdl) hierarchical mean and task bootstrap CI.
Verdict: content contribution has grown iff spec_sparse(mdl) >=0.20 and CI lower bound >0
(review stopping condition: in that case the conclusion is rewritten as "frequency mining is mostly prior, compression-style has content");
if not reached, conclusion unchanged (a stronger learner in this environment still does not make content load-bearing), reported per task.
Secondary: mdl vs freq rate difference, dictionary overlap rate.

## 738 Gap 6 Explanatory decomposition (marginal distribution + content, a priori prediction)
Decomposition identity: spec_plain = (sparse_rate-plain_rate) [marginal-distribution component]
+ (dict_rate-sparse_rate) [content component], computed per task using 736 same-seed data.
A priori prediction test: 735 frozen form_gap ranking vs 736 per-task collapse share
(spec_plain-spec_sparse)/spec_plain (tasks with spec_plain<=0.05 declared excluded,
effective task count reported as-is), Spearman.
Verdict PASS explanation iff effective tasks >=6 and Spearman >=0.70; otherwise FAIL,
decomposition is descriptive only, no predictive claim. Secondary: linear correlation between marginal component and form_gap.

## 739 Gap 7 Third-environment positive example (grid; does the protocol recognize genuine load-bearing?)
GridEnv (causal.py, lambda=0.5, coevolve pop40/gen60/batch24 same as phase3/4),
formal seeds 97100-97139 (40), four same-seed conditions:
mined (frequency/gain-mined coevolution) / random_marg (L2 marginal-preserving random admission coevolution) /
random_unif (L1 uniform random admission coevolution) / permuted (L3: mined paired dictionary
move coordinate axes swapped + sign flipped, then frozen, policy re-coevolved; formation asymmetry declared).
Endpoint: held-out 96 tasks (seed 2000+seed task stream) paired (w,tokens) mean cost
(lower is better); spec_X = cost_X - cost_mined; collapse share
(spec_unif-spec_marg)/spec_unif.
Verdict PASS recognizes genuine load-bearing iff spec_marg mean >0 and paired bootstrap CI lower bound >0
and collapse share <0.50; FAIL iff spec_marg CI includes 0 or collapse >=0.50;
otherwise MIDDLE. Historical grid SG was large but ability confounding was not separated; this round uses formation-symmetric
random-admission as the main verdict, L3 secondary only.

## 740 Synthesis + external-review diagnostic package
ROUND28_REPORT.md, paper/README/boundary rules synchronized, EXPERT_INQUIRY_ROUND28.md
(background + question set, asking only how to continue / positioning, not whether to wrap up; two reviewers answer the same questions independently),
full + incremental zip, push. Claim ceiling: protocol + boundaries; do not claim a top venue.
