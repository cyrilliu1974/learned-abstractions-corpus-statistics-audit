# Experiment code

## Purpose

This directory contains the runners and helper modules behind the paper's
bilinear, Stitch, DreamCoder-trace, bridge, cost-model, and coverage results.

## Contents

- `causal.py` - shared environments, dictionary mining, evaluation, and null
  constructions for the bilinear/search experiments.
- `stats_helpers.py` - small statistical helpers, including Wilson intervals.
- `split_overlap_sensitivity.py` - post-hoc split-overlap sensitivity analysis
  reading stored per-split shares.
- `run_round19.py` to `run_round25.py` - bilinear dictionary, marginal-matching,
  and graded-null experiments.
- `run_round26.py` and `run_round27_stitch.py` - Stitch weak-null and external
  validity experiments.
- `run_round27.py` and `run_round28.py` - definition-robustness, stronger
  learner, decomposition, and grid checks.
- `run_round29.py` - planted-effect calibration and occurrence-matched L2c.
- `run_round30.py` - most-frequent-first L2f baseline.
- `run_round31.py` - main 40-split Stitch table.
- `run_round32.py` - DreamCoder public-trace audit.
- `run_round33.py` - bridge cross-corpus check and uniform-cost check.
- `run_round34.py` - structural-coverage diagnostic from stored results.
- `run_round35.py` - saving-ranked L2s baseline vs L2f on the same 160 splits
  (post-paper, repository-only).
- `run_round36.py` - greedy ceilings and symbol-bottleneck M1 MVP.
- `run_round37.py` - slot-matched M2 kill test with ceiling guardrail.

## How to run

Run scripts from the parent `reproduce/` directory:

```bash
cd reproduce
python3 src/run_round34.py
```

Install `numpy` and `stitch-core==0.1.29` from
[`../requirements.txt`](../requirements.txt) for runners that need them.
External corpora are not redistributed. Set `CORPORA_DIR` or place corpus JSON
files in `reproduce/data/corpora/`. DreamCoder trace runners take a benches
directory argument; see each script's module docstring.

Reruns may overwrite files in [`../results/`](../results/README.md). Preserve
stored evidence with version control or a copy before rerunning.

## Translation and provenance

Comments, docstrings, and user-facing strings are in English. Some were
translated for public release; logic, identifiers, JSON keys, filenames, and
numeric constants were not intentionally changed. Corpus paths were made
configurable through `CORPORA_DIR` so the public code does not depend on a
private workstation layout.

## Where to go next

- Stored outputs: [`../results/README.md`](../results/README.md)
- Frozen criteria: [`../preregistrations/README.md`](../preregistrations/README.md)
- Headline verification: [`../verify_headline_results.py`](../verify_headline_results.py)
