> Translation note: English translation of the original round report. Numbers, verdicts, caveats, and file references are preserved; private-review provenance has been genericized where present.

# Round 26: Applying Graded Matched Nulls to Stitch (External Validity, Iterations 725-727)

Plain-language conclusion: **The protocol can distinguish genuine from spurious benefit on an existing system -- what Stitch learned is genuinely load-bearing, with collapse near zero, in contrast to the 76% collapse in the in-house environment.** The formal verdict under the preregistered criteria is **MIDDLE** (the ladder is not monotone on the secondary corpora, and house was not completed), but substantive external validity holds: the same protocol judges the in-house dictionary as "benefit mostly form prior" and Stitch as "benefit is content"; it is not an instrument that collapses everywhere. Positioning: an evaluations track / strong workshop could be attempted; a top venue still lacks results on obscure problems and a systematic literature comparison, so no top-venue claim is made.

## Design (preregistration ROUND26_PREREG.md, hash ROUND26_HASH.txt)

Stitch (stitch-core 0.1.29) plus the public cogsci corpus (Wong et al. 2022; data files obtained via the GitHub connector, repository code not executed). Each corpus has 250 programs; 40 seeds (91000-91039) split train 150 / held-out 100; learn K=10, max-arity 3. Three null levels, same K and same usage, 5 draws per level: L1 ordinary random, L2 form-matched (exact tree shape plus #i positions, primitives redrawn by frequency), L3 label permutation (shape preserved, primitives permuted by a global bijection). Endpoint: held-out total description length (including library cost, charged expanded); specificity = (null total length - learned total length) / original cost.

## Results

| corpus | learned gain | spec L1 | spec L2 | spec L3 | ladder monotone | collapse share |
|---|---|---|---|---|---|---|
| nuts-bolts (primary) | 0.898 | 0.914 [0.913,0.916] | 0.914 [0.913,0.915] | 0.914 [0.913,0.915] | yes (flat) | 0.05% |
| furniture | 0.783 | 0.794 [0.791,0.796] | 0.785 [0.778,0.791] | 0.794 [0.791,0.797] | no | 1.1% |
| wheels | 0.744 | 0.763 [0.758,0.769] | 0.759 [0.752,0.766] | 0.763 [0.757,0.768] | no | 0.6% |
| house | not completed (timeout, see deviations) | -- | -- | -- | -- | -- |

The three null levels themselves all have gains of about -0.01 to -0.02 (no compression, only library cost paid); L2 occasionally compresses slightly on some seeds (maximum +0.045), making spec_L2 slightly lower and the ladder non-monotone -- this is a form-matched null hitting something by chance, not content collapse. The learned library saves 74-90% of description length on held-out data, and the lower bounds of the specificity CIs are all >0.75.

Contrast with the in-house environment (721): specificity 0.333 -> 0.079 -> 0.073, collapse 76%. Same protocol, same reading: Stitch's content share is nearly all of it; the in-house mined dictionary's content share is a minority. The value of the protocol is precisely that it can separate the two, rather than presupposing collapse.

## Verdict under the criteria (frozen criteria, not changed after the fact)

- Primary corpus: specificity at all three levels >0 with CI lower bounds >0: **holds**; ladder monotone: holds (flat).
- At least 2/3 of the secondary corpora monotone: **does not hold** (furniture and wheels both no; house not completed).
- Verdict **MIDDLE**: learned beats all three null levels, but ladder monotonicity does not hold on the secondary corpora. Substantive reading: the monotonicity failure comes from occasional small L2 compression lowering the middle level slightly, magnitude ~0.01, unlike the 0.25-magnitude collapse in the in-house environment; this is not used to claim PASS, and is declared as above.

## Deviation declarations

1. L1 random bodies were given a validity constraint (root head is a non-numeric primitive, as in learned bodies): metavar-headed random bodies triggered a backend panic (seed 91001 L1 draw0, assertion left (#0 0 #1) right (#1 0 #0)). Panicking draws were redrawn (cap 20, counts included in the results: nuts-bolts 13 in total, the rest 0); the criteria were not changed.
2. For the house corpus, the first seed at threads=1 did not finish in >10 minutes; at threads=4 a single compress test took 4 seconds, but the full 40 seeds (including null rewriting) timed out at 900 seconds with no seed written to disk. House is declared not completed and was not rerun (the verdict was already determined as MIDDLE; rerunning would not change the verdict).
3. The four corpora were rerun in parallel (deterministic under the same seeds; the first run timed out at 900 seconds without writing to disk, its results were voided and rerun, and the numbers are those in the JSON written to disk).
4. L1 leaf-count distribution matching (conservative direction) and nulls without variable_types were declared in the preregistration.

## Relation to the main axis

The original framework has been abolished. The new main axis, the graded matched-null protocol, has obtained an external-validity contrast: content in an existing system is genuinely load-bearing (collapse ~0%), while the benefit of the in-house dictionary is mostly form prior (collapse 76%). The claim is upgraded to "the protocol can distinguish load-bearing content from form prior"; no claim is made about a Stitch efficiency advantage (total cost against a strong baseline was not compared), and no top-venue claim is made. Next step (if continued): a systematic literature comparison table plus rewriting the paper in an evaluations-track version; no further iteration within the same family.

Data: results/round26_stitch_{nuts-bolts,furniture,wheels}.json (including per-seed abstractions, null total lengths, panic counts, corpus SHA256); code src/run_round26.py (requires pip install stitch-core==0.1.29; corpus obtained via connector).
