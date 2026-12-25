# Preregistrations and hash records

## Purpose

This directory preserves the frozen criteria, amendments, pilot reports, and
hash records for Rounds 26-33 and 35. These files show which thresholds and verdict
rules were fixed before the corresponding formal runs and where declared
deviations occurred.

## Contents

- `ROUND26_PREREG.md` to `ROUND33_PREREG.md` - English translations of the
  preregistrations, including amendments and implementation reports where the
  originals recorded them.
- `ROUND26_HASH.txt` to `ROUND33_HASH.txt` - recorded hash values for the
  original pre-translation files and, where applicable, runner files.
- `ROUND35_PREREG.md` and `ROUND35_HASH.txt` - saving-ranked L2s baseline
  criteria (post-paper, repository-only).
- `ROUND36_PREREG.md` / `ROUND37_PREREG.md` and hash records - symbol-
  bottleneck M1 and slot-matched M2 kill criteria incl. ceiling guardrail
  (post-paper, repository-only; originals already in English).

## Translation and hashes

The public preregistrations are English translations. Numbers, thresholds,
seed ranges, verdict rules, caveats, and deviations were preserved, but the
translated text is not byte-identical to the originals. Therefore the recorded
hashes document provenance and will not match hashes computed over the
translated Markdown files. Do not treat that mismatch as a failed
preregistration check; it is the expected consequence of translation.

## How this relates to the paper

The paper's negative verdicts depend on these frozen criteria: calibration
failure, DreamCoder magnitude non-replication, definition-robustness failure,
and incomplete cross-corpus checks are reported against the rules recorded
here rather than thresholds chosen after seeing results.

## Where to go next

- Round narratives: [`../../process/reports/README.md`](../../process/reports/README.md)
- Stored outcomes: [`../results/README.md`](../results/README.md)
- Multiple-comparisons accounting: [`../ledgers/README.md`](../ledgers/README.md)
