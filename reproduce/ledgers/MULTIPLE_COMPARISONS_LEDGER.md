# Multiple-Comparisons Ledger (Round 31 synthesis, External review Round 29 Q5)

> Translator's note: English translation prepared for public release; the translation preserves all verdicts, numbers, and caveats of the original.

Total iterations 750 (1-744 existing + 745-747 Round 30 + 748 preregistration, 749 narrow-path replication, 750 synthesis).
In the registry `results/iterations.jsonl`, 37 entries have a decision containing PASS;
of these, those later downgraded / withdrawn / reinterpreted (per each round's report and external-review audit) include at least:
648 planning PASS withdrawn (design identity), 652 old planning PASS not comparable,
661 rediscovery downgraded to calibration, 683 prediction law downgraded to single-task calibration, 684 same-task leakage
downgraded, 685/687/696/709 usage-selection formal PASS downgraded, 692/694 cross-task
reinterpreted as same-function cross-slack, 704 condition-map formal PASS substantively downgraded, 708 matrix
9/9 reinterpreted as sparse prior, 719 extrapolation downgraded, 726/729 Stitch near-zero collapse
reinterpreted as consistency check, 730 matrix residual downgraded. Number of times a threshold was modified after seeing results: 0 (all criterion changes were retested with a new preregistration + entirely fresh seeds, and old verdicts were not rewritten;
641 PROC_INVALID, 722 verdict-bug correction, 746 candidate-generation fix after pilot,
749 equivalence optimization are all declared; see each round's report). Declared implementation deviations: see the "Deviation declaration" section of each
ROUND*_REPORT.md, more than 20 in total, none of which changed a criterion.

## Preregistered primary-endpoint table (those with a frozen preregistration/hash)
| Round/iteration | Preregistration/hash file | Primary endpoint | Nature | Verdict |
|---|---|---|---|---|
| G1 624 | G1_PREREG_HASH.txt | Dictionary makes L2 reachable | Confirmatory | PASS (calibration, content = human) |
| G2 625-626 | G2_PREREG_HASH.txt | Dictionary accumulates to L3 | Confirmatory | PASS downgraded (dictionary + placement prior jointly) |
| G3 627-631 | G3_PREREG_HASH.txt etc. | Placement learning / equal budget | Confirmatory | Placement FAIL; equal-budget PASS depending on baseline |
| Expert round 632-638 | EXPERT_ROUND_HASH.txt | Z1 rule induction etc. | Confirmatory | Z1 PASS (within human DSL); LOFO FAIL |
| External review sequence 645-648 | EXPERT2ORDER_HASH.txt | Transfer re-adjudication / atom ladder / planning | Confirmatory | Re-adjudication PASS; S1 FAIL; planning later withdrawn |
| Round 4 649-653 | ROUND4_HASH.txt | E1 / proposer / shape / fair planning | Confirmatory | E1 PASS downgraded; shape FAIL |
| Round 5 654-657 | ROUND5_HASH.txt | Skeleton / Z1+R / h3 efficiency | Confirmatory | Skeleton localized; the rest FAIL |
| Round 6 658-662 | ROUND6_HASH.txt | h3k6/h4 cost | Confirmatory | Beat naive, did not beat human best |
| Round 6b 663-666 | ROUND6B_HASH.txt | h4k9 / evaluation points / annealing | Confirmatory | Did not reach human cost; annealing beat evolution |
| Round 7 667-670 | ROUND7_HASH.txt | Cost scale / AES | Confirmatory | Scale unified; AES 106 vs record 88 |
| Rounds 8-11 671-679 | ROUND8-11_HASH.txt | Pipeline / AES dictionary attribution | Confirmatory | Pipeline PASS; dictionary harmful +11.65 gates |
| Round 12 680-682 | ROUND12_HASH.txt | Usage ladder / scheduling / transfer | Confirmatory | Ladder holds; scheduling no gain; ranking does not transfer |
| Round 13 683-685 | ROUND13_HASH.txt | Prediction law / dictionary ladder / usage selection | Confirmatory | First two PASS calibration; usage selection undecidable |
| Round 14 686-687 | ROUND14_HASH.txt | Second-family replication / usage-selection retest | Confirmatory | FAIL ceiling; undecidable |
| Round 15 688-690 | ROUND15_HASH.txt | Calibration extrapolation / cross-task dictionary | Confirmatory | Extrapolation FAIL; specificity 0.075 MIDDLE |
| Round 16 691-693 | ROUND16_HASH.txt | Multi-source dictionary | Confirmatory | PASS single problem (later reinterpreted as same function) |
| Round 17 694-696 | ROUND17_HASH.txt | Replication / usage selection | Confirmatory | Replication PASS; usage selection downgraded |
| Round 18 697-699 | ROUND18_HASH.txt | Second unseen problem | Confirmatory | FAIL (h3 0.083, h5 floor) |
| Round 19 700-702 | ROUND19_HASH.txt | Cross-function transfer A | Confirmatory | MIDDLE 0.169/0.183, did not PASS |
| Round 20 703-705 | ROUND20_HASH.txt | Condition-map prediction / B baseline | Confirmatory | Formal PASS substantively downgraded; B FAIL |
| Round 21 706-709 | ROUND21_HASH.txt | Matrix-family dictionary / condition map | Confirmatory | Matrix PASS (later reinterpreted as sparse); prediction FAIL |
| Round 22 710-713 | ROUND22_HASH.txt | Sparse matched control | Confirmatory | Specificity 0.440->0.087, content downgraded |
| Round 23 714-717 | ROUND23_HASH.txt | Sparse prior / usage-selection supply | Confirmatory | Prior beat mining; marginal prediction FAIL |
| Round 24 718-721 | ROUND24_HASH.txt | Two-dimensional prior / graded null | Confirmatory | PASS (collapse 76%, later revised to 66-86% range) |
| Round 25 722-724 | ROUND25_HASH.txt | Cold problem / addition-chain graded null | Confirmatory | Cold FAIL; addition chain PASS |
| Round 26 725-727 | ROUND26_PREREG.md | Stitch external validity | Confirmatory | MIDDLE (later reinterpreted as consistency check) |
| Round 27 728-734 | ROUND27_PREREG.md | Re-audit / per-task CI / domains | Confirmatory | Conclusion unchanged (later reinterpreted); CI completed |
| Round 28 735-740 | ROUND28_PREREG.md | Gaps 4-7 | Confirmatory | Definition FAIL; learner did not rewrite; prediction FAIL; grid FAIL |
| Round 29 741-744 | ROUND29_PREREG.md | Implant calibration / L2c | Confirmatory | Calibration FAIL (false positives 13.9%); L2c mixed 26.8% |
| Round 30 745-747 | ROUND30_PREREG.md | L2f most-common-first baseline | Confirmatory | Mixed 41.0%, selection share by domain 36.5-81.3% |
| Round 31 748-750 | ROUND31_PREREG.md / ROUND31_HASH.txt | L2f four-domain CI pairwise overlap (L2c 40 draws secondary) | Confirmatory | All six pairs non-overlapping, selection share is a function of domain (36.0-81.6%); experiments stopped |

The early phase (iterations 1-623) used PROTOCOL*.md frozen designs and was primarily exploratory,
not included in the confirmatory endpoints; its claims have all been downgraded to calibration/history.

## Holm correction for protocol-level claims (4 items, p recomputed from stored data)
1. Stitch selection share >0 (743, spec_L2c positive for 160/160 seeds,
   sign test p~6.8e-49).
2. Addition-chain mined-dictionary cost < marginal-matched random (724, 19/20 pairs,
   p~2.0e-5; 731 extended to 40 seeds in the same direction).
3. Bilinear graded-collapse direction spec_plain > spec_sparse (730,
   9/9 tasks, p~0.0020; 721 was 8/9, p~0.020).
4. Hierarchical content detection (742, mined-dictionary hierarchical content 0.102 exceeds the maximum hierarchical mean of 12
   nulls, 0.075; a descriptive bound, no p-value set,
   per-dictionary false-positive rate 13.9% reported as-is alongside).
Holm procedure (alpha=0.05, m=3 items with p-values): sorted p tested in order against
0.05/3, 0.05/2, 0.05; all three pass. Note: this correction covers only
protocol-level claims, not the exploratory search over 750 iterations; researcher degrees of freedom
are declared through this table and the downgrade list, not covered up by the correction.
| Round 32 751-754 | ROUND32_PREREG.md / ROUND32_HASH.txt | DreamCoder traces hierarchical aggregate L2f recovery band test | Confirmatory | NOT REPLICATED (0.701 outside [0.10,0.60]; ordering replicated) |
| Round 33 755-758 | ROUND33_PREREG.md / ROUND33_HASH.txt | Cross-dataset ordering + magnitude band, uniform-cost robustness | Confirmatory | Cross-dataset NOT REPLICATED/INCOMPLETE (bridge -0.003); uniform cost ROBUST (0.420->0.426) |
| Round 34 759 | Post-hoc diagnostic (External review suggestion, no preregistered criterion) | Structural coverage: match rate / candidate pool / complexity | Descriptive | Bridge coverage collapse (20% vs 100%, candidates 4 vs 120-352); complexity hypothesis falsified, mechanism is representation-level mismatch; does not change prior verdicts |
