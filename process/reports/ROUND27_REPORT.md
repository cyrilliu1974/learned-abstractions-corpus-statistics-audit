> Translation note: English translation of the original round report. Numbers, verdicts, caveats, and file references are preserved; private-review provenance has been genericized where present.

# Round 27: First Two Items of A plus B Domain Exploration (Iterations 728-734)

Plain-language conclusion: **The first two items of A are filled in, and B found domain coordinates where developing a dictionary is worthwhile.** Re-examining the published Stitch conclusion leaves it unchanged (content share about 99%); after per-task CIs for 721, collapse is 66% (originally 76%, revised downward honestly on new seeds); 724 increased to 40 seeds passes all paired tests; the LOGO program-synthesis dictionary is genuinely load-bearing and worth developing, and the Python domain is declared infeasible. Positioning: an evaluations track / strong workshop could be attempted; no top-venue claim is made.

## 729 A1 Re-examining the published conclusion (Bowers et al. 2023, Stitch)

Claim: abstractions capture shared structure, and compressivity measures library quality. Entirely new seeds 92000-92039, four domains, train150/held100, three null levels with 5 draws each.

| domain | gain | spec L1/L2/L3 | spec_L2 CI | collapse |
|---|---|---|---|---|
| nuts-bolts | 0.898 | 0.914/0.913/0.913 | [0.912,0.914] | 0.04% |
| furniture | 0.781 | 0.792/0.784/0.793 | [0.777,0.789] | 1.1% |
| wheels | 0.738 | 0.757/0.754/0.757 | [0.748,0.760] | 0.4% |
| dials (previously unused) | 0.725 | 0.742/0.738/0.741 | [0.732,0.745] | 0.4% |

Verdict **CONCLUSION UNCHANGED**: after adding the protocol, the original conclusion is unchanged, and the content share is quantified at about 99%. The ladder is monotone on average only for nuts-bolts (occasional small L2 compression, magnitude ~0.01). Deviations: for bridge/castle/city, small-primitive null rewriting exploded to >120s for a single seed, declared excluded; the first run of 729 had a path error and wrote nothing to disk, and was rerun with the same seeds.

## 730 A2-721 Per-task CIs (rerun on new seeds 93000-93039; original per-seed data not saved)

Hierarchical-mean spec: plain 0.331 CI[0.172,0.497], sparse 0.112 CI[0.023,0.203], perm 0.081 CI[-0.008,0.170]; collapse share **66%** (721 was 76%; downward revision declared). Per-task monotonicity 7/9; truncated and mat222R are not monotone. For the poly tasks, spec_sparse mostly includes 0 (full -0.017, truncated -0.075, cyclic 0.008); for the three matrix tasks, spec_sparse is 0.20-0.37 with CI lower bounds >0 -- the content residual is concentrated in the matrix family; the per-task table is in the JSON. Verdict PASS (plain CI lower bound > sparse mean).

## 731 A2-724 Increased to 40 seeds

mined 12.138 < random_marg 12.978 < empty 14.015 < random_unif 14.219. Paired difference mined-marg -0.841 CI[-1.076,-0.609] (37/40 negative, sign p~2e-8); marg-unif -1.240 CI[-1.524,-0.968]; mined-empty -1.877 CI[-1.981,-1.775]. Verdict PASS.

## 732-733 B Domain exploration (criteria first)

LOGO (train_200, seeds 94000-94039): gain 0.786, spec 0.824/0.809/0.818, spec_L2 CI[0.798,0.818], collapse 1.8% -> **WORTH DEVELOPING**. Python/10: null rewriting >120s for a single seed -> INFEASIBLE; no claim of rejection is made. Domain map: program synthesis (Stitch cogsci/LOGO) content is genuinely load-bearing, collapse <2%; addition chains are intermediate (content residual about 6-7% of cost); the bilinear mined dictionary collapses 66-76%. The domain where developing a dictionary is worthwhile is program synthesis (strong compression learner + repeated compositional substructure + held-out reuse), not mathematical bilinear problems. If a dictionary is developed next, it should go toward program synthesis, not back to the original goal.

## Relation to the main axis

The protocol makes three discriminations: spurious benefit for the in-house dictionary (collapse 66%), genuine content for an existing system (collapse <2%), and a published conclusion unchanged under re-examination and quantified. The first two items of A (external validity + re-examination + per-task CIs) fill in the evaluations-track threshold; definition robustness, comparison against a stronger learner, and an explanatory decomposition are still missing.
