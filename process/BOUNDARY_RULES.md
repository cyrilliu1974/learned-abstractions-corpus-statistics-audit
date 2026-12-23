# When Do Symbols Help Search: Boundary Rules (review of iterations 1-682, 2026-12-21)

## Framework-abolition note (2026-12-21, project decision)

**The original paper framework is abolished**: the framework centred on "AI
autonomously develops mathematical algorithms (matching / surpassing human
records) / when AI's own symbols are indispensable / efficiency advantages,"
in light of evidence from 724 iterations, the academic-value audit
(`ACADEMIC_VALUE_AUDIT.md`), and external review feedback, is formally
abolished, retained only as historical motivation, and must no longer serve as
title, contribution, or claim.

**New axis (replacement framework)**: the graded matched-null protocol (plain
random -> sparsity-matched -> coordinate permutation) + a catalogue of
evaluation-trap cases + simple-prior comparisons. Core results: about 76% of
dictionary benefit disappears at the sparsity-matched level, content share is
always a minority at 0.05-0.26, and usage determines symbol value;
positioning is workshop / arXiv, with external validity missing for a main
venue.
**The Stitch external-validity strengthening step was pending a project
decision** (run one round or wrap up directly); it was not to start before
that decision.
**Rounds 30-31 update (745-750)**: the collapse is written as a 66-86% range;
the protocol detects at the hierarchy-average level at roughly >=0.075 and
cannot adjudicate individual dictionaries (false-positive rate 13.9%); the
Stitch selection share is a function of domain, 36.0-81.6% by domain (749, CIs
pairwise non-overlapping; 746 gives 36.5-81.3%, and size-relaxed matching
gives 17.2-38.8% for 746 and 15.8-38.2% for 749), and the single 59% figure
is no longer used. Experiments have stopped.
The historical content below is retained undeleted; where it conflicts with
this note, this note governs.

---

Plain-language master rule: symbols are not inherently useful or useless.
Whether they can be used depends on three things: whether the problem has
shared structure, how the symbols enter the search, and whether the dictionary
construction cost can be amortized.

## Conditions under which they help
1. Communication has a price / the budget is limited (lambda>0 or K finite) and
   the task is compressible: dictionaries emerge spontaneously and collapse
   when removed (332-542; addchain SG_rand_marg lambda=0.5 +0.318, lambda=1.2
   +0.666, 613-618). At lambda=0 the usage rate is exactly 0.0.
2. Curriculum amortization across tasks: a small-problem dictionary + placement
   prior jointly make a large problem reachable (G1 0.99, G2 0.86 vs 0.00,
   624-626); under correct placement the dictionary content's independent share
   is 0.88 vs 0.00 (636).
3. Symbols as a soft bias when the grammar excludes the solution: coeff bias
   0.70 is best (680); align bias 0.80 vs grammar 0.00 (650).
4. Hard constraint is fastest when the grammar pool contains the solution and
   the pool is small: h=4 grammar 0.95 / 960 nodes (682).
5. When alignment rules are inducible, zero-shot substitution for the
   environment direction (Z1 632-638, 645 re-judged 0.92 vs 0.93).

## Conditions under which they do not help / are harmful
1. Single-task dictionary construction cost cannot be recovered: adding the AES
   dictionary costs 11.65 extra gates (675); all four candidate problems are
   not load-bearing (677-678).
2. Dictionaries delay discovery during search: discovery rate 0.875 vs 1.000,
   first arrival 20.0 vs 6.2 generations (616-618). The benefit is
   post-discovery compression, not search acceleration.
3. Content share is always a minority (share 0.05-0.26, 619-623): form /
   existence dominates, and content specificity is about one tenth.
4. Symbols forced into a greedy matching interface block better matchings
   (675-678); sort was not adopted (543-612), and grid content failed the
   symmetric null.
5. Usage scheduling gives no gain: dynamic - fixed = -0.025 (681). A fixed best
   usage is enough.
6. Token shape FAILs across families, and the planning PASS is an identity
   (649-653): expressiveness facts, not discoveries.

## Usage-mode rules
- M0 post-hoc compression is never load-bearing; M1 macro-actions guard against
  identities; whether M2 soft bias is load-bearing is an empirical question;
  M3/M4 are insufficiently tested.
- The best usage is predicted in direction by the solution density of the
  grammar pool (680 vs 682): pool contains the solution -> grammar, pool
  excludes the solution -> bias, budget in between.
- Red line: a FAIL under a single usage must not be reported as symbols being
  useless / indispensable (680-682 ledger re-split).

## Problem-type characteristics (problem-selection filter)
Test first: (1) Is shared-subexpression density high? (2) Can the dictionary
be amortized across tasks? (3) What is the solution density of the grammar
pool? (4) Is removal collapse greater than for a random dictionary?
If most of the four are no, do not attack (the AES lesson). Popular problems
for calibration, obscure problems for testing results; screen for load-bearing
potential before attacking a problem.

## Rounds 15-18 supplement (iterations 688-699, 2026-12-21)
6. The effective-space calibration law does not cross families (688 MAE 0.279,
   691 with margin 0.216): the score lacks task difficulty; keep single-task
   calibration.
7. Dictionary specificity is a function of family / slack / source diversity:
   h4 slack2 multi-source 0.325/0.475 (692/694, single-source 0.075); h3
   slack0 specificity 0.083 with form effects dominating (698 dict-free 0.250);
   h5 slack2 floor is all zeros and search cannot reach it (697). A single-cell
   PASS is not upgraded to method level.
8. Random-dictionary sampling variation is of the same order as specificity
   (698, three samples 0.20-0.55): controls must be sampled repeatedly; a
   single-sample CI underestimates uncertainty.
9. Mining-cost accounting differs 500-fold between the two conventions (upper
   bound 800k vs measured 1600, from ceiling problems): amortization
   conclusions flip with the convention, so report both; with fewer than 5
   actually reused problem types, do not claim amortizability.
10. Best usage flips across families (699: h4 grammar best, h3 grammar all
    zeros and bias best); the usage-selection problem is real, and supplying
    discriminating tasks is the bottleneck; 696's formal PASS is downgraded
    (same family, three budgets).
11. Cross-function dictionary specificity is real but not strong enough
    (701/702, two samples 0.169/0.183, CI lower bound >0, 0.053/0.060 after
    ablation): most of the benefit is form-overlap coverage with the test
    solution, and the excess is small. The grammar human prior at the same
    budget, 0.875-1.0, far beats dictionary bias. Track A did not PASS; wrap up
    at workshop level.
12. Predictive validation of the transfer condition map (703-705): C1 coverage /
    C2 enrichment / C3 difficulty window predict 18 pairs with accuracy 0.889,
    a formal PASS, but only 1 pair is predicted PASS, the 6 matrix pairs are
    floor counterexamples, and within the polynomial family 0.833 equals the
    majority-class baseline; discriminative power does not exceed a naive
    predictor, so this is downgraded. Track B strong baseline FAIL: dictionary
    total cost (m=4) is far above the grammar human prior; do not claim an
    efficiency advantage.
13. Matrix-family multi-source dictionaries PASS in all cells (708: 9/9
    specificity 0.35-0.60, multi-source 0.567-0.600; the k7 floor is slack,
    k8/9 are reachable), supplying a second-family replication; but coverage c
    fails across families (accuracy 0.533, Spearman -0.265), so the condition
    measurement is refuted while the condition itself is not. Dictionary
    sparsity confounding (form cost 3.2 vs random 6.97) is not excluded; a
    sparsity-matched control is required. Usage selection 709 is a formal PASS,
    downgraded (always selecting grammar).
14. The sparsity-matched control refutes content attribution (710: matrix
    specificity against plain random 0.440, against sparsity-matched only
    0.087 left, and none of the 3 multi-source cells reaches the threshold):
    mined-dictionary benefit is mainly a sparse-form prior, and cross-task
    content transfer is unproven; 712 poly against sparsity-matched averages
    -0.001, matrix 0.137. The marginal-benefit measure's Spearman 0.515 beats
    c at -0.046 / JS at -0.185 but is below the 0.70 threshold, making it a
    candidate shared-component measure. 713: when grammar does not contain the
    solution, selecting bias is directionally right, but discriminating cell 1
    is INDETERMINATE; best usage is determined by whether the pool contains
    the solution.
15. The sparsity prior can be operationalized (714: exp(-form) averages 0.581,
    beating the multi-source dictionary at 0.408, sparse_matched at 0.330, and
    bias at 0.444); but cyclic at lambda>=0.5 is all zeros while bias(nonunit)
    is 0.875, so form sparsity and the coefficient alphabet are two priors and
    two dimensions are needed.
16. Marginal-benefit prediction is refuted (715: accuracy 0.800 < majority
    class 0.978, actual PASS 1/45, Spearman 0.099; 712's 0.515 does not
    replicate), and the measure is downgraded to unverified.
17. Bidirectional discrimination in usage selection (716: 8 of 8 cells hit,
    bias in 5 cells / grammar in 3, always selecting either one fails); a
    probe-rate selector, not a feature selector.
18. Content specificity against coordinate permutation is 0.167 (717, CI lower
    bound 0.086, matrix 0.35-0.42, poly mostly <=0.12): an alignment effect
    exists but does not reach 0.20, and the no-mining prior is stronger.
19. The two-dimensional prior exp(-0.5form-1.5nonunit) averages 0.803, twice
    the dictionary's 0.403 (718); h5 extrapolation combined 0.369 > bias 0.331
    > sparse 0.244 > free 0.119 (719, weak in magnitude, h5cyclic floor). The
    prior is a human soft grammar, not a learned symbol.
20. Feature-based usage selection PASSes (720: grammar-pool greedy k-form
    residual <1e-9 selects grammar, otherwise bias, hitting 13 of 13
    discriminating cells); downgraded for constructed criterion + ceiling
    cells.
21. The graded null ladder collapses monotonically (721: plain 0.333 ->
    sparse 0.079 -> perm 0.073, dict 0.428 < prior 0.558): 76% of dictionary
    benefit disappears at the sparsity-matched level.
22. Obscure h5cyclic k7-9 is all zeros (722; prior / annealing do not rescue
    the floor); combined cost beats grammar in only 1/6 (723; a hard pool
    containing the solution is cost-optimal, and dict cost is worst).
23. The graded null replicates across environments (724 addition-chain: mined
    12.122 < marg 12.866 < unif 14.267); external validity is limited to a
    self-built second environment.

## Round 27 domain map
Program-synthesis dictionaries are genuinely load-bearing, with collapse <2%,
and are worth developing; addition chains are intermediate; bilinear collapse
of 66-76% is not worth it.

## Round 28 boundary update (735-739)
24. Definition robustness FAILs (736): joint (form, nonunit) matching collapse
    is 85.9%, while single margins give form-only 47.6% / nonunit-only 39.9%
    (threshold 40%); the key margin differs by family (poly = nonunit, matrix
    = form), so the protocol must match all known margins. The
    coordinate-permutation definition is robust (shift / shuffle spec both
    0.057).
25. A stronger learner does not rewrite the result (737): greedy-cover
    MDL-style spec_sparse -0.019, CI [-0.106, 0.056], with a low rate for freq
    at 0.125; content is still not load-bearing in this environment.
26. Explanatory-decomposition prediction FAILs (738): form_gap ranking vs
    collapse Spearman -0.31; the decomposition is descriptive only. The
    marginal component's Pearson 0.78 is secondary.
27. Grid content is not load-bearing (739): formation-symmetric spec_marg
    -0.389 with CI containing 0, collapse 108%; the historical large grid
    specificity is downgraded to a formation-asymmetry artifact. Genuinely
    load-bearing content remains only in program synthesis.

## Round 29 boundary update (741-743)
28. Implant calibration FAILs (742): slope 1.11 / R-squared 0.85 pass, but the
    false-positive rate over 108 pure nulls is 13.9% > 5%, noise SD 0.12,
    |spec| p90 0.20. The protocol supports hierarchy-average description only;
    per-case adjudication is unreliable; per the stopping condition, workshop
    level, no pursuit of an evaluation track.
29. Stitch L2c collapse of 26.8% is mixed (743): common fragments account for
    about 27% of the gain and selection for about 73%; the content share is
    revised down from 99% to 73%, and 729 is relabelled a consistency check.
    The implanted arm has slope 0.99 / R-squared 0.96.
