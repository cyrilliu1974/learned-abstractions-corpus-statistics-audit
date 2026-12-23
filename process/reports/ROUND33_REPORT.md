> Translation note: English translation of the original round report. Numbers, verdicts, caveats, and file references are preserved; private-review provenance has been genericized where present.

# Round 33 Report: Three-Line Validation (Iterations 755-758, 2026-12-22)

## Plain-language conclusion (this first)

All three lines prompted by external review were tried, and the result is **one holds, two do not**; top-venue qualification is still not obtained, and positioning remains workshop / arXiv.

- **Independent measurement (changing the cost model): holds.** Changing pricing from leaf=100 to 1 per node, the ordering is preserved in 3/4 of the four old domains and hierarchical L2f recovery goes 0.420 -> 0.426, barely moving. The phenomenon is not an artifact of leaf pricing.
- **Cross-dataset (four new domains): does not hold / incomplete.** Bridge was measured in full: learned gain 76%, but L2c/L2f recovery is about -0.3% (the spurious boxes all lose money, and most L2f slots fall back to L2c). Stitch rewriting for castle/city/house exploded and timed out, declared incomplete. The frozen criteria (>=3/4 domains ordered plus hierarchical L2f in [0.10,0.60]) were not met.
- **Cross-system (third learner): infeasible.** babble requires a Rust toolchain (no cargo locally), and LILO requires an LLM API (no-LLM policy). No in-house imitation is passed off as an independent system. For the existing two systems, the ordering agrees and the magnitude does not (Round 32).

So the "shoe padding" is still there in the old four domains under a different ruler, but in tower-type new domains the most-common-fragment baseline cannot even measure the shoe -- the learned abstractions are too large and too high-level, and the corpus-fragment baseline simply cannot match them. The boundary of the phenomenon is narrower than originally thought.

## 755 Feasibility and deviation declarations

Preregistration ROUND33_PREREG.md (hash ROUND33_HASH.txt), criteria frozen first. Deviations declared item by item:

1. Pilot seed 105000 actually computed recovery (the preregistration said it was not computed); the seed is excluded and the criteria were not changed.
2. The first run of 756 used the round32 syntactic matcher to measure Stitch's high-level abstractions; the instrument was invalid: house learned gain was matcher 0.024 vs. stitch rewrite 0.875. That run (results/round33_756.json, hierarchical L2f 1.39) is **void**, retained, and not used as evidence; it was rerun with stitch_core.rewrite under the same seeds / same construction / same criteria.
3. Seeds 12 -> 6/domain (compute); castle/city/house rewriting exploded at >8 minutes for a single seed, declared incomplete; only bridge's 6 seeds are complete.
4. 757 was instead executed on the old four domains (the new domains were incomplete), 12 seeds/domain, same splits / same abstractions (the first 12 seeds of 749), with the primary cost recomputed paired in the same run; the criterion values are unchanged (ordering >=3/4, hierarchical difference <=0.15).

## 756 Cross-dataset results

Bridge (6 seeds, stitch rewrite): mean gain 0.760, aggregate recovery L1 -0.010, L2c -0.003, L2f -0.003 (L2f=L2c, slot fallback). L1: 20/20 draws panicked and took the fallback (orig+lib). The ordering L1<L2c holds but L2c<L2f does not (equal), and the magnitude is far below [0.10,0.60]. Castle/city/house incomplete. Verdict: **NOT REPLICATED / INCOMPLETE**; goalposts not moved. Interpretation: tower-domain programs are flat sequences, the learned abstractions are large and high-level (nested fn_), the corpus-fragment pool contains only small fragments, and L2f candidates cannot match the slots; baseline recovery near zero does not mean a selection share of 100% -- it means the baseline construction fails in this domain. This pattern is entirely different from the old four domains (fragment baseline recovery 41%).

## 757 Independent-measurement results

Old four domains, 12 seeds/domain, uniform AST cost (stitch rewrite cost kwargs all 1) versus primary cost, paired recomputation: hierarchical aggregate recovery under primary cost L1 -0.019, L2c 0.262, L2f 0.420; under uniform cost L1 0.012, L2c 0.269, L2f 0.426. Ordering preserved in 3/4 domains (dials has L2c>L2f under both costs), hierarchical difference 0.006 <=0.15. Verdict: **ROBUST to cost model**. Boundary: this is cost-model independence, not a semantic-equivalence measurement (which would require the babble toolchain, declared infeasible).

## 758 Cross-system synthesis and positioning

The ordering agrees across systems: Stitch old four domains (L1~0<L2c 0.27<L2f 0.42), DreamCoder traces (-2.90<-0.64<0.70), bilinear (joint-matching collapse 66-86%). The magnitude does not transfer: DC 0.70, bridge -0.003, old four domains 0.42. The differing estimands are stated explicitly and are not averaged into a single claim. Top-venue threshold (four external-review items): cross-system ordering yes, magnitude no; cross-dataset not established; changed measurement method holds (at the cost-model level); no mechanistic explanation proposed. Positioning remains workshop / arXiv, the claim ceiling is unchanged (measurable on average, not decidable case by case; the calibration FAIL does not disappear). This round's results are synchronized into the paper's threats section, and the wording "post-hoc" in the DreamCoder passage is corrected (it was in fact preregistered).

## Files

- Preregistration ROUND33_PREREG.md, hash ROUND33_HASH.txt
- Runner src/run_round33.py; results results/round33_756.json (void instrument run, retained), round33_756b.json (bridge corrected run), round33_757.json; corpora data/corpora/ (official JSON, SHA in the results files)
- Full + incremental zip (zip only)

> Correction (Round 34 diagnosis, 2026-12-22): the statement above that "the learned abstractions are too large and too high-level, and the corpus-fragment baseline cannot match them" is contrary to the data -- bridge abstractions are no higher than the old four domains in leaf count / depth / arity; the failure mechanism is a mismatch between the flat-sequence representation and candidate mining (candidates 4 vs. 120-352, match rate 20% vs. 100%). See ROUND34_REPORT.md.
