# Iteration summary

This is a concise English timeline of the research process. It summarizes
major turning points rather than reproducing every iteration record. Detailed
evidence is in the round reports, preregistrations, ledgers, and stored
results.

| Stage | Question pursued | Outcome that changed the axis |
|---|---|---|
| Original goal | Can AI develop its own mathematical representations, operators, or algorithms? | Not achieved. Learned structures were largely rediscoveries of known forms, and dictionary content was consistently a minority component. |
| Dictionary necessity tests | When does a learned symbol dictionary causally matter? | Necessity depended on communication price, task structure, and how symbols were used; it was not an intrinsic property of the dictionary. |
| Stronger nulls | How much apparent dictionary value survives matched controls? | Form, sparsity, frequency, and marginal matching removed much of the apparent effect. Weak nulls overstated learned content. |
| Academic-value audit | What contribution remains after the original framing fails? | The autonomous-mathematics framing was withdrawn. The surviving contribution became graded-null auditing of learned libraries. |
| Stitch external validity | Does the audit distinguish real library content in an established system? | Weak nulls recovered approximately nothing, while corpus-derived baselines recovered a substantial minority. |
| Calibration | Can the audit certify individual dictionaries? | No. Planted-effect calibration produced a 13.9% false-positive rate against a frozen 5% bound. |
| Most-frequent-first baseline | How much gain is available from frequent fragments alone? | L2f recovered 41.4% hierarchically; residual share varied from 36.0% to 81.6% by corpus and was not pure selection. |
| DreamCoder traces | Does the pattern replicate across systems? | Ordering recurred; magnitude did not. Aggregate L2f recovery was about 70.1%, outside the frozen 10-60% band. |
| Bridge boundary | When does corpus-statistics explanation lose its grip? | The fragment miner produced only four candidates, with 20% matched and 80% fallback slots. Near-zero recovery was measurement breakdown. |
| Saving-ranked baseline | Is most-frequent-first ranking why L2f recovers only about four tenths? | No. L2s recovered 42.9% vs 41.4% (+1.48 pp, limited); ranking is not the main reason. Repository-only, not in the paper. |
| Symbol bottleneck | Can self-grown symbols on the decision path explain the residual? | No. Slot-matched M2 failed (+4.4 pp vs frozen 10 pp line, domains disagree); symbols encode frequency x size. Repository-only, not in the paper. |
| Final framing | What should readers take away? | Compression is an outcome, not an attribution. Report corpus-derived baselines per corpus, together with coverage diagnostics. |

## Evidence links

- [Academic value audit](ACADEMIC_VALUE_AUDIT.md)
- [Boundary rules](BOUNDARY_RULES.md)
- [Round reports](reports/README.md)
- [Preregistrations](../reproduce/preregistrations/README.md)
- [Stored results](../reproduce/results/README.md)
- [Multiple-comparisons ledger](../reproduce/ledgers/MULTIPLE_COMPARISONS_LEDGER.md)
