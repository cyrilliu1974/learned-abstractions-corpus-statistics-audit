# Stored results

## Purpose

This directory contains structured per-split, per-seed, and aggregate results
used by the paper. Keeping stored results separate from reruns lets readers
verify headline numbers without downloading corpora or repeating expensive
experiments.

## Key files

- `round31_749.json` - main Stitch table: 40 splits per corpus, L2c and L2f
  recovery, residual shares, abstractions, and corpus hashes.
- `round30_746.json` - earlier L2f run superseded for the headline estimate by
  the 40-split Round 31 result.
- `round29_743.json` - occurrence-matched L2c and related Stitch results.
- `round29_742.json` - planted-effect calibration; false-positive rate 13.9%
  against the frozen 5% bound.
- `round32_752.json` and `round32_753.json` - DreamCoder public-trace audit.
  These are in-sample trace results and must not be pooled with held-out
  Stitch estimates.
- `round33_756b.json` - completed bridge cross-corpus result.
- `round33_757.json` - paired 12-seed cost-model robustness subsample.
- `round34_759.json` - structural-coverage diagnostic, including bridge
  candidate-pool and fallback rates.
- `round35_760.json` - saving-ranked L2s baseline on the same 160 splits as
  Round 31 (hierarchical 42.9% vs L2f 41.4%, verdict limited; post-paper,
  repository-only, not a headline estimate).
- `round36_761.json` - greedy ceilings and symbol-bottleneck M1 (unconstrained
  arms; not same-caliber vs slot-matched L2f; repository-only).
- `round37_762.json` - slot-matched M2 kill test (symbol 46.0% vs L2f 41.6%,
  usable space 18.5 pp, verdict M2 FAIL; repository-only).
- `round24_*.json`, `round27_*.json`, and `round28_*.json` - bilinear
  graded-null, definition-robustness, decomposition, and grid results.
- `round19_*.json` to `round25_*.json` - dependency and intermediate results
  needed by the bilinear runners.
- `round26_stitch_*.json` - earlier Stitch weak-null results by corpus.

## VOID and superseded material

- `round33_756.json` is **VOID**: a matcher-instrument run retained only so
  the audit trail is complete. Do not cite it as evidence.
- Earlier recovery estimates superseded by Round 31 are retained for process
  transparency. The headline L2f estimate is 41.4% from `round31_749.json`,
  not the paired-subsample or earlier-round values.

## Verification

From the repository root:

```bash
python3 reproduce/verify_headline_results.py
```

## Where to go next

- Runners that produced these files: [`../src/README.md`](../src/README.md)
- Frozen criteria and deviations:
  [`../preregistrations/README.md`](../preregistrations/README.md)
- Narrative interpretation: [`../../process/reports/README.md`](../../process/reports/README.md)
