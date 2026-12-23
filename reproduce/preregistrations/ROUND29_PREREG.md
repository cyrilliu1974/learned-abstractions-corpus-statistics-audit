# Round 29 Preregistration: External review Revised Version (iterations 741-744, 2026-12-22)

> Translator's note: English translation prepared for public release; the recorded hash refers to the original pre-translation file and will not match the translated text.

User ruling: after answering, start the next round. External review revised-version order: (1) bilinear implant-effect calibration
+ noise floor; (2) Stitch L2c occurrence-count matched null + implant arm. Criteria frozen before execution;
negative results go into the main text; if calibration fails, declare workshop and do not pursue the evaluation track. One round only; thresholds are not reset.
Seeds: bilinear formal 98100-98139, Stitch 99100-99139 (grep-confirmed entirely fresh).
Pilot: timing cells before 98100 (range 98000, one full / one truncated dict cell each) and Stitch
single-seed compress timing (99000); only checks feasibility, excluded from the formal verdict, thresholds not tuned.
Corpus: mlb2251/stitch data/cogsci four domains, data files obtained via the GitHub API
(repo code not executed); SHA256 matches all four domains recorded in round27. stitch-core 0.1.29.

## 741 Preregistration freeze
This file + runner hashes go into ROUND29_HASH.txt before running 742/743.

## 742 Bilinear implant-effect calibration (is the ruler accurate?)
9 tasks (round22_711 multi-source dictionary, 40 forms, k_ref/budget same as 721/730/736),
formal seeds 98100-98139, same seeds, same usage x10.
Implant dictionary D(alpha), alpha in {0,.25,.5,.75,1}: retain alpha*40 mined forms (retained subset randomly
chosen per sample), the rest replaced by (form,nonunit) jointly stratified sparse-matched random forms
(sparse_matched stratified against the replaced subset; if overlapping the retained set, redraw until non-overlapping, size 40).
alpha=1 is the original dictionary (deterministic, 1 sample); alpha<1, 5 samples per task per alpha.
Sparse null reference: 12 sets of sparse_matched dictionaries per task (>=10 samples, review requirement),
same-seed rate mean as the reference rate.
Content-component estimate content(alpha) = hierarchical mean (9 tasks, samples averaged first) of
[rate(D(alpha)) - sparse reference rate]. Normalized estimate est(alpha) = content(alpha)/content(1)
(alpha=1 is identically 1, declared; what is tested is linear recovery at intermediate alpha and near-zero at alpha=0).
Primary endpoint: slope and R^2 of linear regression of est on alpha (5 points).
Verdict PASS calibration iff slope in [0.7,1.3] and R^2>=0.8 and false-positive rate <=0.05;
if any fails, FAIL, protocol downgraded to descriptive comparison, declare workshop and do not pursue the evaluation track.
False positives: 108 pure-null dictionaries (9 tasks x 12 sparse samples), per-dictionary
spec = rate - mean rate of the other 11 sets for the same task; declare "content" iff spec>0.10
(review-specified noise-floor magnitude, frozen a priori); false-positive rate = declared proportion.
Noise floor: SD of the 108 spec values and 90th percentile of |spec|, per-task SD reported alongside.
Secondary: per-task content(alpha) curves, unnormalized slope, alpha=0 content.

## 743 Stitch L2c + implant arm (external-validity stress test)
Four domains nuts-bolts/furniture/wheels/dials, seeds 99100-99139 (40),
train150/held100, compress iterations=10 max_arity=3 threads=1,
endpoint held-out total description length (including library cost, same as round26/27).
L2c occurrence-count matched null (Expert revision 1): each learned abstraction corresponds to one fragment,
sampled uniformly by train-corpus subtree "occurrence count" (frequent fragments naturally sampled more often =
occurrence-count matching), constraints: root head is a non-numeric primitive, leaf count differs from the corresponding abstraction
by <=2 (if no candidate, relax to <=4; if still none, whole pool; counts declared each time); after drawing a fragment,
randomly choose arity non-head leaf positions (probability of reusing the same #i at multiple positions is not separately set;
each #i appears at least once) and replace with #0..#(arity-1); arity=0, no replacement.
No selection by compression benefit. 5 L2c samples per seed.
Implant arm D(alpha), alpha in {.25,.5,.75}: retain ceil(alpha*K) learned abstractions
(retained set chosen randomly), the rest replaced by same-position L2c fragments; 3 samples per alpha per seed.
alpha=0 is L2c, alpha=1 is learned. fn_j references left unchanged (declared: if a replaced item is referenced by
another abstraction, the reference points to the replaced body, same convention as round26 L1-L3).
Primary endpoint (single): L2c collapse share = 1 - spec_L2c/gain_learned,
spec_L2c = (L2c total length - learned total length)/original cost, gain = (original - learned)/original,
four-domain hierarchical mean (domain as unit) + per-domain reporting.
Preregistered interpretation (no PASS/FAIL set, review rule): collapse >=50% -> most of Stitch's value
comes from picking common fragments, claim rewritten overall; <=20% -> selection itself is load-bearing, external validity holds;
intermediate mixed results written as-is.
Secondary: implant est(alpha) = content(alpha)/content(1) (content = (L2c total length - D(alpha) total length)
/original, hierarchical mean) regression slope/R^2 on alpha; panic counts (redraw cap 20,
same convention as round26, declared); L2c's own gain.

## 744 Synthesis
ROUND29_REPORT.md, paper/README/boundary rules synchronized, full + incremental zip, push.
Claim ceiling per 742/743 results: if calibration FAILs, declare workshop and do not pursue the evaluation track;
do not claim a top venue, do not write "why AI has not developed its own dictionary" as a claim.
