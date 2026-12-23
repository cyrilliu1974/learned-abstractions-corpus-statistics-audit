> Translation note: English translation of the original round report. Numbers, verdicts, caveats, and file references are preserved; private-review provenance has been genericized where present.

# Round 31 Report: One Narrow-Path Round, Then Wrap Up (Iterations 748-750, 2026-12-22)

## Plain-language conclusion (this first)

The accounting method is still the same one sentence: **it can distinguish averages, but cannot distinguish whether a single small box is genuine; the Stitch positive example cannot prove the ruler is accurate.** This round did not change that sentence; it only unpacked the previous round's single number, "59%":

"How much better is Stitch picking its own puzzle pieces than simply picking the most common pieces?" **It differs by domain, and the differences are separable** (the error ranges of the four domains are pairwise non-overlapping, judged by the criteria frozen in advance). The value of picking its own (the selection share) runs from about 36% for nuts-bolts to about 82% for dials; 59% is only the average over the four domains and is no longer used as a single claim.

Experiments stop here. The next step is only writing the paper and submitting to a workshop / arXiv; no new environments, no new learners, no protocol redesign.

## 749 Results (the only experiment)

Design follows ROUND31_PREREG.md (hash ROUND31_HASH.txt): four domains, nuts-bolts / furniture / wheels / dials, entirely new seeds 102100-102139 (40/domain), train150/held100, endpoint held-out total description length (including library cost). L2c: 40 draws per seed (raised from 5 draws); L2f is a deterministic library, with the seed split as the replication unit (40/domain). Per-seed recovery = (original - null)/(original - learned); CIs are seed-bootstrap 95% (4000 resamples).

### L2f (most-common-first baseline) recovery and selection share

| domain | recovery | 95% CI | selection share 1-recovery | 95% CI |
|---|---|---|---|---|
| nuts-bolts | 64.0% | [62.4, 65.7] | 36.0% | [34.3, 37.6] |
| furniture | 39.2% | [39.1, 39.3] | 60.8% | [60.7, 60.9] |
| wheels | 43.9% | [41.2, 46.4] | 56.1% | [53.6, 58.8] |
| dials | 18.4% | [17.4, 19.5] | 81.6% | [80.5, 82.6] |
| hierarchical mean | 41.4% | -- | 58.6% | -- |

**Verdict (frozen criteria): the four domains' CIs are non-overlapping in all six pairs -> "the selection share is a function of domain" holds.** Consistent with 746 (63.5/39.4/42.5/18.7%, hierarchical 41.0%).

### L2c (occurrence-count matched, 40 draws) recovery

| domain | recovery | 95% CI |
|---|---|---|
| nuts-bolts | 37.7% | [37.2, 38.2] |
| furniture | 19.8% | [19.3, 20.3] |
| wheels | 26.2% | [25.0, 27.4] |
| dials | 22.3% | [21.6, 23.0] |
| hierarchical mean | 26.5% | -- |

Secondary description: the L2c CIs for the four domains are also pairwise non-overlapping. The hierarchical 26.5% is consistent with 743's 26.8% and 746's same-seed paired 26.3%. Terminology unified (2026-12-22, after external review): this L2c quantity uses the same formula as recovery in the paper, (C0-C_L2c)/(C0-C_L), and the old name collapse is abolished; the word collapse is reserved for the bilinear specificity ratio. The collapse_l2c field in the results JSON is value-for-value identical to recovery_l2c; the raw data were not changed. Panic 0, fallback slots 0 (in all four domains).

## Rewriting 59% (750)

- The paper abstract, main text, README, and boundary rules no longer use a single 59% as a claim; they are rewritten as hierarchical recovery (746: 41.0%; 749: 41.4%) plus the per-domain selection-share range (746: 36.5-81.3%; 749: 36.0-81.6%).
- Size-matching relaxation noted, with the two executions recorded separately (not interchangeable): for 749 (this round's main table, seeds 102100-102139), slots with leaf-count difference >2 are nuts-bolts 30.8% (123/400), furniture 24.5% (98/400), wheels 38.2% (153/400), dials 15.8% (63/400), recomputed from the per-seed relax counts in results/round31_749.json; for 746 (previous round, seeds 101100-101139) they are 31.5% (126/400), 23.0% (92/400), 38.8% (155/400), 17.2% (69/400), recomputed from results/round30_746.json (the old wheels figure of 38.7% was a rounding error; 155/400=38.75% should be 38.8%; the 38.7% cited in the preregistration document ROUND31_PREREG.md is frozen original text and is not retroactively changed). The selection share is therefore not a pure selection effect; it includes a component from imperfect matching, and the per-domain differences are also affected by this -- what holds for the domain effect is "the measured share varies by domain," not "a domain law for pure selection value."
- This round's endpoint added to the multiple-comparisons ledger; total iterations 750.

## Deviation declarations

The first run of 749 was aborted because rebuilding the occurrence pool for every L2c draw was too slow (nuts-bolts completed, furniture only a few seeds; no results file produced and no verdict made). Changed to an equivalent implementation: the pool is built once per seed, with candidate order and rng consumption character-for-character identical; equivalence verification on the furniture pilot seed 102000 with 5 draws showed the old and new library bodies and relax counts identical item by item, and the pilot result unchanged. Criteria, seeds, and draw counts unchanged; runner hash updated (see the declaration section of ROUND31_PREREG.md and ROUND31_HASH.txt); the formal seeds were rerun across all domains. Pilot seed 102000 is excluded from the formal verdict.

## Relation to the research main axis

The main axis is unchanged: the graded matched-null accounting method, measurable on average and not decidable case by case (pure spurious-box false alarms 13.9%), positioned at workshop / arXiv. This round's contribution is changing the Stitch cell from a single average to per-domain reporting, and measuring the error ranges with 40 draws / 40 splits to the point where the four domains can be separated; no claim that the ruler is calibrated, no pursuit of the evaluations track, no top-venue claim. The original goal (AI developing mathematical algorithms on its own) remains abolished, historical motivation only.

## Files

- Preregistration ROUND31_PREREG.md, hash ROUND31_HASH.txt
- Runner src/run_round31.py, results results/round31_749.json
- Paper paper/main.tex synchronized (structural check; no TeX locally, not compiled, declared)
- Full + incremental zip (zip only; incremental contains only this round's additions)
