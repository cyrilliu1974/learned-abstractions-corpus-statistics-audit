# Paper

## Purpose

This directory contains the named paper source and compiled PDF for
*Can Corpus Statistics Explain Learned Abstractions? How Much, and Where the
Explanation Breaks Down*.

## Contents

- `main.tex` - complete paper source, including appendices and Data
  Availability.
- `main.pdf` - compiled paper.
- `refs.bib` - bibliography database.
- `figures/` - summary figure used by the paper; see
  [`figures/README.md`](figures/README.md).

## How it relates to the repository

The paper is the claim-bearing document. Stored results and code that support
its numbers are in [`../reproduce/`](../reproduce/README.md). The sequence of
withdrawn claims and failed controls behind the final framing is curated in
[`../process/`](../process/README.md).

## Where to go next

- To verify headline numbers from stored results, run
  `python3 reproduce/verify_headline_results.py` from the repository root.
- To inspect experiment code and data, go to
  [`../reproduce/`](../reproduce/README.md).
- To understand why the original research goal changed, start with the
  [failure map](../README.md#failure-map).
