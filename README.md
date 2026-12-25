# Can Corpus Statistics Explain Learned Abstractions?

**How much, and where does the explanation break down?**

This repository contains the paper, stored results, experiment code,
preregistrations, and a curated research-process archive for an audit of
library learning. Its central warning is simple:

> **Compression is an outcome, not an attribution.**

A learned library can compress a corpus better than no library while much of
that gain is already available from frequent fragments of the same corpus.
The experiments ask how much corpus statistics explain, how the answer varies
by corpus, and when a near-zero baseline result instead means that the
measurement instrument has broken down.

## Headline results

- On Stitch over four CogSci corpora, with 40 train/held-out splits per corpus,
  body-perturbation nulls recover none of the learned gain.
- An occurrence-matched corpus baseline (L2c) recovers **26.5%** as a
  hierarchical mean.
- A most-frequent-first corpus baseline (L2f) recovers **41.4%** as a
  hierarchical mean, conditional on the learned library's abstraction count,
  arities, and target sizes.
- The residual relative to L2f ranges from **36.0% to 81.6%** across corpora.
  It is **not a pure selection effect**: 15.8-38.2% of baseline slots required
  relaxed size matching, and the residual also contains baseline mismatch.
- A planted-effect calibration fails its preregistered false-positive bound:
  **13.9% observed versus 5% allowed**. The protocol therefore supports
  aggregate descriptive accounting, not per-dictionary verdicts.
- On the flat-sequence bridge corpus, the fragment miner yields only four
  candidates on average; 20% of slots match and 80% fall back. Near-zero
  recovery there is a **measurement breakdown**, not evidence that the learned
  library is almost entirely irreducible content.
- The original goal of showing AI autonomously developing its own mathematics
  was **not achieved and was withdrawn**. The contribution that survived is an
  audit of how easily compression gains can be over-attributed to learning.

## Quick start

Verify the headline numbers from stored structured results, without rerunning
experiments or downloading corpora:

```bash
python3 reproduce/verify_headline_results.py
```

Read the paper in [`paper/`](paper/README.md), reproduce or inspect the
experiments in [`reproduce/`](reproduce/README.md), and follow the sequence of
failed claims and stronger controls in [`process/`](process/README.md).

## Repository map

| Directory | Purpose | Start here |
|---|---|---|
| [`paper/`](paper/README.md) | Named paper source, PDF, bibliography, and summary figure | [`paper/README.md`](paper/README.md) |
| [`reproduce/`](reproduce/README.md) | Code, stored results, preregistrations, ledgers, and verification | [`reproduce/README.md`](reproduce/README.md) |
| [`process/`](process/README.md) | Curated failure map: audits, round reports, ledgers, and illustrative logs | [`process/README.md`](process/README.md) |

Every subdirectory contains its own `README.md` explaining what is there, why
it matters, and where to go next. [`MANIFEST.sha256`](MANIFEST.sha256) lists
SHA256 hashes for repository files other than the manifest itself.

## Failure map

| Earlier belief or apparent result | Stronger control or check | What survived | Evidence |
|---|---|---|---|
| A learned dictionary's compression gain shows the value of search-selected content | Corpus-derived fragments matched by occurrence or chosen most-frequent-first | Corpus statistics explain a substantial minority: 26.5% for L2c and 41.4% for L2f; a corpus-dependent residual remains | [Round 30 report](process/reports/ROUND30_REPORT.md), [Round 31 report](process/reports/ROUND31_REPORT.md), [main result](reproduce/results/round31_749.json) |
| Weak random or perturbed libraries are fair controls | Graded nulls preserving progressively more corpus structure | Weak nulls recover approximately nothing and therefore overstate how much requires the learner | [Round 26 report](process/reports/ROUND26_REPORT.md), [Round 27 report](process/reports/ROUND27_REPORT.md) |
| Dictionary specificity is mostly learned content | Joint marginal matching in bilinear tasks | Specificity collapses by 66-86% under joint matching; matching only one marginal is not definition-robust | [Round 28 report](process/reports/ROUND28_REPORT.md), [Round 29 report](process/reports/ROUND29_REPORT.md) |
| The audit can certify individual dictionaries | Planted-effect calibration with a frozen 5% false-positive bound | Calibration fails at 13.9%; only aggregate descriptive accounting is supported | [Round 29 report](process/reports/ROUND29_REPORT.md), [calibration result](reproduce/results/round29_742.json) |
| DreamCoder would replicate both ordering and magnitude | Public-trace audit under frozen criteria | Ordering recurs, magnitude does not: aggregate L2f recovery is about 70.1%, outside the 10-60% band; verdict is **not replicated** for magnitude | [Round 32 report](process/reports/ROUND32_REPORT.md), [trace result](reproduce/results/round32_752.json) |
| Bridge near-zero recovery means corpus statistics explain almost nothing | Candidate-pool and coverage diagnostic | Only four candidates, 20% matched slots, and 80% fallback: the baseline cannot represent the corpus structure | [Round 33 report](process/reports/ROUND33_REPORT.md), [Round 34 report](process/reports/ROUND34_REPORT.md), [coverage result](reproduce/results/round34_759.json) |
| L2f recovers only about four tenths because most-frequent-first ranking is naive | Saving-ranked L2s baseline (count x saving per use - tool cost), same 160 splits, frozen criteria, reproduction gate on L2f | Ranking is not the main reason: L2s recovers 42.9% vs 41.4% (+1.48 pp, verdict **limited**); per-corpus signs differ. Reported in this repository only, not in the paper | [Round 35 report](process/reports/ROUND35_REPORT.md), [result](reproduce/results/round35_760.json) |
| Learned symbols on the decision path would open the AI's head and explain the residual | Cheap greedy ceilings, frozen-symbol vs random-placebo M1, then slot-matched M2 kill test with a ceiling guardrail (rounds 36-37, repository-only) | Symbols degenerate to frequency x size discretization: slot-matched symbol selection recovers 46.0% vs L2f 41.6% (+4.4 pp, below the frozen 10 pp line, domains disagree; usable space 18.5 pp so the kill line applied); verdict **M2 FAIL**, line stopped | [Expert expectations vs outcomes](process/reports/SYMBOL_BOTTLENECK_EXPERT_EXPECTATIONS.md), [Round 37 report](process/reports/ROUND37_REPORT.md), [result](reproduce/results/round37_762.json) |
| The project would show AI developing its own mathematics | Academic-value audit after hundreds of iterations and repeated null controls | Original goal withdrawn; the defensible contribution became measurement and attribution auditing | [Academic value audit](process/ACADEMIC_VALUE_AUDIT.md), [boundary rules](process/BOUNDARY_RULES.md) |

## Honest boundaries

1. **Residual is not pure selection.** It is relative to a specified baseline
   and includes relaxed matching and other mismatch.
2. **No per-dictionary verdicts.** Calibration failure bars certifying an
   individual dictionary or library with this protocol.
3. **Bridge is a boundary case.** Its near-zero recovery diagnoses baseline
   coverage failure; it must not be read as near-100% residual content.
4. **DreamCoder is not pooled with Stitch.** The trace audit is in-sample and
   per-iteration, uses a different matcher, and did not replicate magnitude.
5. **The original autonomous-mathematics goal was not achieved.** Process
   documents preserve withdrawn claims so readers can see why the axis moved.
6. **Void and superseded runs are labelled.** They are retained for audit
   completeness and are not evidence for headline claims.

## Data availability

Code, per-split and per-seed stored results, preregistrations, the
multiple-comparisons ledger, and the curated research-process archive are in
this repository. Public CogSci corpora and DreamCoder traces are not
redistributed; the paper and reproduction notes identify their sources and
the hashes recorded with the results.

## Translation note

All public documents and code comments are in English. Documents originally
written in Chinese were translated for this release without changing numbers,
thresholds, verdicts, or caveats. Recorded preregistration hashes refer to the
pre-translation originals and therefore will not match the translated text.
Code comments and user-facing strings were likewise translated; experiment
logic and numeric constants were not intentionally changed.

## License and citation

Repository code and documentation are released under the MIT License; see
[`LICENSE`](LICENSE). Third-party corpora, traces, software, and cited
materials remain under their respective terms and are referenced rather than
redistributed. Citation metadata is in [`CITATION.cff`](CITATION.cff).
