# Reproduction package

## Purpose

This directory contains the code, stored structured results,
preregistrations, and ledgers needed to inspect and verify the paper's
claims. It is separated from the research-process archive so that claim
verification does not require reading the full project history.

## Contents

- `verify_headline_results.py` - checks headline numbers from stored results;
  no corpus download or experiment rerun is required.
- `requirements.txt` - Python packages used by the experiment runners.
- `src/` - experiment and diagnostic code; see [`src/README.md`](src/README.md).
- `results/` - per-split, per-seed, and aggregate structured results; see
  [`results/README.md`](results/README.md).
- `preregistrations/` - translated preregistrations and original hash records;
  see [`preregistrations/README.md`](preregistrations/README.md).
- `ledgers/` - multiple-comparisons and claim-accounting records; see
  [`ledgers/README.md`](ledgers/README.md).

## Verify stored results

From the repository root:

```bash
python3 reproduce/verify_headline_results.py
```

This checks the 41.4% L2f hierarchical recovery, 26.5% L2c recovery,
36.0-81.6% residual range, 13.9% calibration false-positive rate, bridge
coverage breakdown, and the paired cost-model subsample values.

## Rerun experiments

Install dependencies in a Python environment:

```bash
python3 -m pip install -r reproduce/requirements.txt
```

Run experiment scripts from this `reproduce/` directory so relative
`results/` paths resolve as intended. For example:

```bash
cd reproduce
python3 src/run_round34.py
```

Some runners require external public corpora or DreamCoder traces. Those data
are not redistributed here. Place CogSci corpus JSON files in
`data/corpora/` under this directory, or set `CORPORA_DIR` to their location.
Expected names include `cogsci_nuts-bolts.json`, `cogsci_furniture.json`,
`cogsci_wheels.json`, `cogsci_dials.json`, and, for boundary checks,
`cogsci_bridge.json`. Corpus hashes recorded in result files should be checked
before comparing reruns with stored results.

Rerunning a runner may overwrite its stored result file. Copy the repository
or use version control before rerunning if the stored evidence must be kept
unchanged.

## Important labels

- `results/round33_756.json` is a **VOID** matcher-instrument run. It is
  retained for audit completeness and must not be used as evidence.
- DreamCoder trace results are in-sample and must not be pooled with the
  held-out Stitch estimate.
- The residual relative to L2f is not a pure selection effect.
- Calibration failure bars per-dictionary verdicts under this protocol.

## Where to go next

- Code map: [`src/README.md`](src/README.md)
- Result-file map: [`results/README.md`](results/README.md)
- Frozen criteria: [`preregistrations/README.md`](preregistrations/README.md)
- Claim ledger: [`ledgers/README.md`](ledgers/README.md)
- Process archive: [`../process/README.md`](../process/README.md)
