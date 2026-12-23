> Translation note: English translation of the original round report. Numbers, verdicts, caveats, and file references are preserved; private-review provenance has been genericized where present.

# Round 34 Report: Structural Coverage Diagnosis (Iteration 759, 2026-12-22)

## Plain-language conclusion

The diagnostic table prompted by external review is done, and **structural support mismatch holds, but for the opposite reason from the earlier guess**: bridge's learned abstractions are not larger, deeper, or higher-level than those of the old four domains (leaf count 10.1 vs. 11.8-26.4, depth 3.27 vs. 3.07-5.44, arity 1.70 vs. 1.92-2.78); what fails is the candidate pool itself -- bridge has only 4 candidates per seed, versus 120-352 for the old four domains; match rate 20% vs. 100%, fallback 80% vs. 0%. The cause is corpus shape: bridge programs are flat sequences (the head of the top-level node is a list, 250/250), while candidate mining only admits "repeated subtrees with a string head," so sequence nodes can never enter the pool, leaving only small fragments such as (r #0) and (l #0). Programs in the old four domains are nested calls (head C/T), with abundant subtree candidates.

So bridge L2f ~ -0.003 is neither "corpus statistics cannot explain the abstractions" nor "the abstractions are too complex to match"; it is that **this candidate mining loses measurement capability on a flat-sequence representation**. The paper's earlier statement that "learned abstractions are large and higher-order" is contrary to the data and has been corrected. Positioning remains workshop / arXiv; no further experiments are added, and the work wraps up by writing the paper (external-review suggestion and project decision).

## Diagnostic table (stored data, rewrite not rerun)

Sources: old four domains `results/round31_749.json` (40 seeds/domain), bridge `results/round33_756b.json` (6 seeds); corpus shape `data/corpora/cogsci_*.json`. Script `src/run_round34.py`, results `results/round34_759.json`. A post hoc diagnosis (prompted by external review), not a preregistered verdict, changing no prior verdict.

| domain | seeds | candidates/seed | match rate | fallback | relaxed slots | L2f recovery | abstraction leaf count | depth | arity | fn references | selected leaf count |
|---|---|---|---|---|---|---|---|---|---|---|---|
| nuts-bolts | 40 | 120.1 | 100% | 0% | 30.7% | 0.640 | 11.8 | 3.07 | 1.92 | 0.78 | 17.0 |
| furniture | 40 | 313.9 | 100% | 0% | 24.5% | 0.392 | 18.8 | 5.44 | 2.78 | 2.31 | 18.8 |
| wheels | 40 | 236.6 | 100% | 0% | 38.3% | 0.439 | 26.4 | 5.35 | 2.50 | 1.74 | 20.5 |
| dials | 40 | 351.9 | 100% | 0% | 15.8% | 0.184 | 23.1 | 5.28 | 2.03 | 2.02 | 19.3 |
| bridge | 6 | 4.0 | 20% | 80% | 10.0% | -0.003 | 10.1 | 3.27 | 1.70 | 1.77 | 2.0 |

Corpus top-level heads: all C/T nested calls in the old four domains; bridge 250/250 list-head flat sequences. Bridge's selected candidates have mean leaf count 2.0, depth 1.0, and occurrence count about 3411 -- only the highest-frequency small fragments can enter the pool.

## Interpretation

1. **Coverage collapse is clear**: match rate 100% -> 20% and the candidate pool shrinks by a factor of about 30-88, in step with recovery collapsing to -0.003. Within the old four domains the match rate has no variation (all 100%), so the coverage-recovery relation cannot be estimated within-domain; across domains there is only one failure point, bridge, and no causal law is claimed.
2. **The complexity hypothesis does not hold**: bridge abstractions are no higher than the old four domains in leaf count, depth, or arity (mostly lower), and fn references 1.77 lie within the old four domains' range. "The abstractions are too large and high-level to match" is refuted by the data; that interpretive sentence in the paper and the Round 33 report is corrected to candidate-mining / representation mismatch.
3. **Mechanism (descriptive)**: candidate mining (`candidates()`, run_round32) only pools repeated subtrees whose "head is a string"; in a flat sequence, the top-level and middle structures have list heads and never enter the pool. The structural support mismatch is therefore a **representation-level** mismatch, not abstraction complexity beyond the reach of corpus statistics. A fix (sequence-fragment mining) would be a new baseline design; it is not done in this round, and no verdict is changed after the fact.
4. The claim ceiling is unchanged: measurable on average, not decidable case by case; the calibration FAIL does not disappear; top-venue qualification has not been obtained. The next step is to wrap up by writing the paper, with no new experiment lines opened.

## Files

- Script `src/run_round34.py`; results `results/round34_759.json`
- The bridge-mechanism sentence in the threats section of paper `paper/main.tex` corrected, with coverage numbers added
- Incremental zip (zip only)
