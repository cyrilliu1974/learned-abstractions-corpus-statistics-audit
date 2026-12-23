# Round 35 preregistration: L2s saving-ranked baseline (iteration 760, 2026-12-23)

Background: the L2f (most-frequent-first) hierarchical recovery is 41.4%
(`round31_749`, 40 splits x 4 corpora), inside the pre-declared "mixed"
band. The stepwise plan is to add one baseline capability at a time and
measure how much recovery increases, to clarify where the residual share
comes from. This round adds only the first capability: ranking by saving.
The 60% figure is neither a target nor a criterion; the result is reported
whatever its value. Positioning remains workshop/arXiv. This is a new round;
it does not revise the Round 31 verdict or the paper's headline number
(whether it enters the paper is a separate decision; it was ultimately
published in this repository only).

## The single change: L2s ranking

Candidate generation is verbatim identical to L2f (same shape groups,
variable subsets of size at most 3, most frequent fixed-value pattern per
group, count >= 2, deduplication keeping the largest count). Only the
ranking key changes:

- L2f: `(-count, -leaves, body)`
- L2s: `(-score, -count, -leaves, body)`, where
  `score = count x saving - tool_cost`
  - `tool_cost = body_cost(fragment)` (Stitch cost model: leaf 100,
    application 1; as in `run_round26.body_cost`)
  - `saving = body_cost(fragment) - 100 x arity - (100 + arity)`, the amount
    saved each time a call replaces an occurrence: the fixed-part cost minus
    the call head (100) and application nodes (arity). Parameter-subtree
    costs appear on both sides and are excluded. Example: `(r #0)` has
    body_cost 201 and arity 1, so saving = 0, consistent with the bridge
    diagnostic.

The retention rule after ranking is unchanged: at most 100 candidates per
(arity, leaves) group. Everything else is identical to L2f: library size
equals the number of learned abstractions (10); slot matching (same arity,
leaf-count tolerance stage 2 -> 4 -> unlimited -> unlimited without overlap
check); overlap rule (reject above 0.5); relaxation counting; L2c fallback
when no candidate exists (rng seed `seed x 777 + 1` as before); endpoint is
held-out total description length including library cost.

## Execution specification (identical to round31_749)

Four corpora (nuts-bolts, furniture, wheels, dials), seeds 102100-102139
(40 per corpus, 160 splits total), train 150 / held-out 100, compress
iterations = 10, max_arity = 3, threads = 1, stitch-core 0.1.29. Corpus
files `cogsci_<name>.json`; SHA256 values verified before execution against
the Round 30 table on all four corpora (checked identical on 2026-12-23).
Recovery = (original total - null total) / (original total - learned
total), per split; per-corpus means; the hierarchical mean is the mean of
the four corpus means (as in Round 31).

## Reproduction gate (before any verdict)

Within the same execution, recompute L2f and compare all 160 splits against
`results/round31_749.json` on original length, learned total, learned
abstraction bodies/arities, and L2f total; all must match exactly (recovery
difference < 1e-12). Any mismatch means no verdict is issued, the mismatches
are declared, and L2s values are reported descriptively only.

Equivalence check (pilot, seed 102000, nuts-bolts, excluded from the formal
verdict): this round's `candidates(rank='f')` must match
`run_round30.candidates` item by item, and selection over the rank-'f'
candidates must pick the same bodies as `run_round30.l2f_library`. The pilot
checks code only; it does not tune criteria.

## Criteria (frozen, single primary endpoint)

Primary endpoint: hierarchical recovery difference
delta = hier(L2s) - hier(L2f) in percentage points, together with the
number of corpora whose mean recovery rises (corpus-mean L2s > L2f).

- Large improvement: delta > 10 pp and at least three corpora rise.
- Limited: delta <= 5 pp.
- Moderate: anything else (5 pp < delta <= 10 pp, or delta > 10 pp with
  fewer than three corpora rising).

Secondary (descriptive, does not change the verdict): per-corpus recovery
and delta, per-corpus paired-difference bootstrap 95% CIs (seed as unit,
4000 resamples, as in `boot_ci`), relaxation stage counts, fallback slots,
panic counts, and the count/score distribution of fragments selected by L2s.

## Declarations

Results are written to `results/round35_760.json`, the report to
`ROUND35_REPORT.md`, and the README log is updated. Negative results are
reported as-is; no same-round variants are added in response to the result
(layered composition, whole-set pairing, and within-corpus classification
are later rounds, each with its own preregistration).

## Translation note

This is an English translation of the original preregistration. Numbers,
thresholds, seed ranges, and verdict rules are preserved; the recorded hash
in `ROUND35_HASH.txt` refers to the pre-translation original (and the
original runner) and will not match this translated text.
