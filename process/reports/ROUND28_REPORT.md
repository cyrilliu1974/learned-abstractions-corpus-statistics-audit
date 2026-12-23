> Translation note: English translation of the original round report. Numbers, verdicts, caveats, and file references are preserved; private-review provenance has been genericized where present.

# Round 28: External-Review Gap Items 4-7 plus Review Package (Iterations 735-740)

Plain-language conclusion: **Gap items 4-7 are done: two FAILs, one no-rewrite, and one negative result; the protocol's claim narrows but is more honest.** Definition robustness FAILs (matching a single marginal is insufficient; collapse appears only under joint matching); a stronger learner does not make content load-bearing; the a priori prediction in the explanatory decomposition FAILs; in the third environment, grid, content is not load-bearing (the historical large specificity is an artifact of formation asymmetry). The positive examples remain only Stitch/LOGO program synthesis. Positioning: an evaluations track / strong workshop could be attempted; no top-venue claim is made. A review package has been prepared (EXPERT_INQUIRY_ROUND28.md).

## 736 Gap 4: Definition robustness FAIL

9 tasks, entirely new seeds 95000-95039, 3 draws per level. Hierarchical spec: plain 0.288, sparse under the original definition (form,nonunit) 0.041 (collapse 85.9%), altA form only 0.151 (collapse 47.6%), altB nonunit only 0.173 (collapse 39.9%, 0.1 percentage points short of the 40% threshold), perm 0.057, perm_alt cyclic shift 0.057 (difference 0). Verdict FAIL, definition sensitive (criteria not changed, threshold not adjusted). By family: for the poly family, nonunit is the key marginal (altA barely collapses on full/cyclic/trunc_le5); for the matrix family, form is the key marginal (altB spec 0.46-0.50). Correct formulation: the protocol specification must match all known marginals jointly; matching a single marginal leaves spurious content in the other family. The coordinate-permutation definition is robust (spec identical under the two definitions).

## 737 Gap 5: Stronger learner -- content does not grow

Greedy maximum-coverage MDL-style selection (declared not to be Stitch itself) versus frequency mining; entirely new mining segment 96000, formal segment 96100-96139. spec_sparse(mdl) -0.019 CI[-0.106,0.056], not reaching the rewrite threshold of >=0.20 with CI>0; the mdl rate is 0.125 lower than freq (coverage selection is clearly worse for the matrix family), overlap about 0.4; freq spec_sparse this round is -0.029 (sensitive to mining seed, declared). Conclusion unchanged: in this environment, a stronger selector does not make content load-bearing; this does not rule out the genuine load-bearing content of a Stitch-level compression learner in program synthesis (already shown in 725-733).

## 738 Gap 6: Explanatory decomposition -- prediction FAIL

The decomposition identity holds task by task (marginal component + content component = spec_plain); the marginal component is mostly positive, the content component is mostly <=0 for poly and 0.09-0.15 for matrix. The a priori frozen predictor, form_gap ranking versus collapse share, has Spearman -0.31 (8 valid tasks; trunc_le4 with spec_plain=0 excluded): FAIL. The Pearson correlation of 0.78 between form_gap and the marginal component is a secondary descriptive correlation. The decomposition is descriptive only, with no predictive claim; form_gap is in essence close to a family indicator (poly~1.7, matrix~4.3), declared.

## 739 Gap 7: Third environment, grid -- FAIL (negative result goes in the main text)

GridEnv lambda=0.5, 40 seeds 97100-97139, held-out mean cost: mined 19.688, random_marg 19.299, random_unif 24.322, permuted 20.567. spec_marg -0.389 CI[-1.213,0.477] (includes 0 and is negative), spec_unif 4.634 CI[3.05,6.37], collapse share 108%, spec_perm 0.879 CI[0.285,1.52] (L3 formation asymmetry, secondary). Verdict FAIL: under formation-symmetric random admission, grid dictionary content is not load-bearing, and the benefit is entirely in the marginal distribution; the historical large grid specificity (SG_m +9.25) should be read as an artifact of formation asymmetry / capability confounding, downgraded and declared. The protocol correctly identifies the spurious benefit here; the genuinely load-bearing positive examples remain only program synthesis (Stitch/LOGO collapse <2%).

## Relation to the main axis

Gap items 1-7 are all done: the protocol can distinguish genuine from spurious (Stitch genuine; bilinear/grid spurious), but the definition must jointly match all marginals, the explanatory prediction does not hold, and a stronger learner does not rewrite the conclusion. Claim ceiling: an attribution protocol plus boundary characterization; whether an evaluations-track attempt stands is left to external review (EXPERT_INQUIRY_ROUND28.md, asking only how to continue / positioning).
