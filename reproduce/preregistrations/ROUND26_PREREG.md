# Round 26 Preregistration: Applying the Graded Matched Null to Stitch (external validity, 2026-12-21)

> Translator's note: English translation prepared for public release; the recorded hash refers to the original pre-translation file and will not match the translated text.

## Question
Can the graded-null ladder from the in-house environment (plain random -> form/sparsity matching -> coordinate/label permutation,
with about 76% of the dictionary benefit disappearing at the matching level) be replicated on an existing library-learning system,
Stitch (POPL 2023, mlb2251/stitch), plus a public benchmark corpus?
Target positioning: only if external validity holds can an evaluation track / strong workshop be attempted; if it does not hold, honestly write
"holds in the in-house environment, does not hold externally" and close with a workshop. No further same-family iterations.

## System and data (frozen)
- System: PyPI `stitch-core` Python bindings (`compress`/`rewrite`),
  official example already run successfully (fn_0 (#0 #0 #0)).
- Corpus: public benchmark in the Stitch repo `data/cogsci/` (Wong et al. 2022),
  data files obtained via the GitHub connector `get_file_contents` (repo code not executed):
  main corpus `nuts-bolts.json` (250 programs); secondary replication `furniture.json`,
  `wheels.json`, `house.json` (250 each). SHA recorded in the results JSON.
- Split: seeds 91000-91039 (40 seeds, grep-confirmed before execution as not used for the main verdict;
  the 19100 range is old iterations, a different range); for each seed, shuffle then train 150 / held-out 100.

## Learned library (frozen)
`compress(train, iterations=10, max_arity=3, threads=1)`, K<=10.
Held-out rewritten with `rewrite(heldout, abstractions)` in the same order (abstractions that do not compress
are automatically not applied by the backend).

## Three-level null (same K, same usage, same rewrite order; 5 samples per seed per level, averaged)
Translation rationale: in the in-house environment, "sparse matching" = matching form statistics, and "coordinate permutation" = preserving shape
while shuffling content identity; the abstraction counterparts are as follows. fn_j hierarchical references are treated as structure and left unchanged.
- L1 plain random: same arity; body leaf count sampled from the learned library's leaf-count distribution;
  random tree structure; leaf labels sampled by train primitive frequency; each #i appears at least once.
- L2 form matching: preserve the learned body's exact tree shape, arity, #i positions and counts,
  and leaf count; primitive leaves iid resampled by train frequency (numeric leaves resample numeric tokens).
- L3 label permutation: preserve exact tree shape and #i positions; primitive labels permuted by a global bijection
  (random permutation within the vocabulary, fn_j unchanged), preserving the label-frequency multiset.

## Endpoint (single primary endpoint)
Held-out total description length = rewrite final_cost + library body cost
(Stitch cost model: leaf 100, application 1, lam 1; expansion pricing includes the library).
Specificity_l = (null_l total length - learned total length) / held-out original cost; positive = learned is better.
For each seed, first average the 5 null samples, then compute specificity; CI is bootstrap over the 40 seeds.

## Criteria (frozen)
- PASS (external validity holds): on the main corpus, mean specificity at all three levels >0 and bootstrap
  95% CI lower bound >0; ladder monotone spec_L1 >= spec_L2 >= spec_L3 (means);
  at least 2/3 of the secondary corpora have a monotone ladder.
- MIDDLE: learned beats all three null levels (CI lower bound >0) but the ladder is not monotone, or secondary replication is insufficient.
- FAIL: mean specificity at any level <=0 or CI includes 0 (content has no specific contribution under that level's control),
  or Stitch/corpus unavailable.
- Collapse share (spec_L1-spec_L2)/spec_L1 is reported only, with no threshold (to avoid picking numbers after the fact).
- Both outcomes close the line: collapse replicated = protocol claim upgraded; still large after L2 = Stitch content is genuinely load-bearing,
  written in contrast with the in-house result. Stop after this round; no additional same-family iterations.

## Honesty boundaries
- L1 leaf-count-distribution matching makes L1 stronger than pure random (conservative direction, declared).
- Null abstractions have no variable_types (learned ones may); if the backend therefore refuses
  rewriting, declare this as a limitation.
- Pilot only verifies the pipeline does not crash (seed range 90000, not the main verdict); thresholds are not tuned.
- Corpus acquisition method and SHA, and the stitch-core version, are written into the results JSON.
