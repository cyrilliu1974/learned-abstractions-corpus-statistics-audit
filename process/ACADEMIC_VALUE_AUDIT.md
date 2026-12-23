# Academic-Value Audit: What Remains of 724 Iterations After Dropping the Original Goal (2026-12-21)

Plain-language conclusion first: **"Letting AI autonomously develop mathematical
algorithms and match or surpass human records" was not achieved, and on the
available evidence it should be withdrawn as a fantasy goal.** But the 724
iterations are not worthless. What remains is a **negative-result and
boundary-mapping paper about a measurement / attribution protocol**: using graded
null controls, it shows that in these small, exactly verified mathematical
environments, most of the apparent benefit of a mined dictionary is not its
content, but form / sparsity priors and the way it is used; the content residual
is real but small, and it does not beat human priors.
Positioning: defensible for a workshop / arXiv; not currently defensible for a
main (top) venue. The gaps are clear and fillable, but the strengthening step is
"apply the protocol to an existing system," not more iterations in the same
family.

Difference-first framing: the traditional presuppositions are "a dictionary
works = the learned content works," "rediscovery = failure," and "a symbol
exists = it has semantics." This work's measurement position is: a
channel-level observer, pricing after expansion, and graded nulls symmetric in
how they were formed; every verdict is reported together with its price,
observer, and proposer disclosure. The results hold at this measurement
position; at a different measurement position (for example, looking only at
final success rates) the conclusions would differ, and that is exactly what the
paper is about.

## 1. Claim-by-claim verdicts (retain / downgrade / withdraw)

| # | Claim | Verdict | Evidence (weakest formulation) |
|---|---|---|---|
| 1 | AI autonomously develops mathematical algorithms / matches or surpasses human records | **Withdraw** | No new algorithm, no record matched (AES 94 vs 88, h4k9 K3 43 vs 9); it only beat naive baselines |
| 2 | AI's own symbols / its own mathematics | **Withdraw** | Content is an isomorphic rediscovery of human structures; token shape FAILs across families; j merely moved house |
| 3 | Symbols accelerate search | **Withdraw (refuted within this design)** | Dictionary delays discovery, 0.875 vs 1.000, first arrival 20.0 vs 6.2 generations; the benefit is post-discovery compression |
| 4 | Dictionary content has specificity | **Retain (small)** | addchain SG_rand +0.318 / +0.666 survives at two prices; coordinate-permutation residual 0.167; addition-chain mined 12.122 < marg 12.866 |
| 5 | Content share is always a minority | **Retain** | share 0.05-0.26 across proposers / mining / scale, CI upper bound <0.35; 76% of the benefit disappears at the sparsity-matched level (721) |
| 6 | Symbol necessity is a function of price / usage / task structure | **Retain (core)** | At lambda=0 usage is exactly 0; grammar 0.00 vs bias 0.70 (680) and the h4 reversal 0.95 (682); scheduling gives no gain, -0.025 |
| 7 | Graded null ladder (plain random -> sparsity-matched -> coordinate permutation) | **Retain (most portable)** | bilinear 0.333->0.079->0.073 monotone collapse; same-direction replication in a second environment, addition chains (724) |
| 8 | Exogenous-prior ledger + verdict status | **Retain (organizational device)** | Every prior is labelled exogenous / endogenous / failed / untested / procedurally invalid / incomparable; several headline effects changed meaning once the prior was named |
| 9 | Alignment rules are inducible (within the DSL) | **Retain (calibration-grade)** | Z1 20/20 zero-shot extrapolation at n=16/32/64; re-judged induced 0.92 vs env 0.93; DSL atoms and tokens are exogenous |
| 10 | Placement mappings can be learned by evolution | **Withdraw (failure goes in the main text)** | Three rounds 0.01/0.04/0.07; Hamming ladder d0 1.00 -> d>=1 0.00, an exact-match gate |
| 11 | A curriculum dictionary makes large problems reachable | **Downgrade (joint claim)** | G1 0.99 / G2 0.86 vs 0.00, but the placement prior is load-bearing; under correct placement the dictionary's independent share is 0.88 vs 0.00 |
| 12 | Multi-source cross-task dictionary PASS replicates | **Downgrade (same function)** | (4,9) specificity 0.325 / replication 0.475; cross-function 0.169/0.183 did not clear 0.20, about 0.06 after ablation; matrix 9/9 was eaten by sparsity matching (0.440->0.087) |
| 13 | Shared-component conditions predict transfer in advance | **Not established** | Condition-map accuracy 0.889 is a formal PASS, substantively downgraded; coverage c across families Spearman -0.265; marginal-benefit prediction FAIL (0.800 < majority class 0.978) |
| 14 | Usage selection can be learned | **Downgrade (probing / features, not learning)** | 716 bidirectional discrimination 8/8 (probe rates); 720 features 13/13 (constructed criterion + ceiling cells); constant-selection strategies all failing here is genuine progress |
| 15 | A two-dimensional sparsity prior beats the mined dictionary | **Retain (human prior, not a learned symbol)** | exp(-0.5form-1.5nonunit) 0.803 vs dictionary 0.403; h5 extrapolation 0.369 > free 0.119, weak in magnitude; on cost it beats grammar in only 1/6 |
| 16 | Effective-space calibration law extrapolates across families | **Withdraw** | MAE 0.279 / 0.216 with margin; single-task calibration and cross-usage held-out MAE 0.034 are retained |
| 17 | digit set engineering benefit | **Downgrade (about 1%)** | 256/512-bit beats window, 512/1024 is overtaken by wNAF6; not an algorithmic breakthrough |
| 18 | AES / XOR dictionary is load-bearing | **Refutation retained (negative result)** | AES dictionary costs 11.65 extra gates, all four candidates not load-bearing; single-task construction cost cannot be recovered |
| 19 | Phase-diagram boundary is an empirical discovery | **Withdraw** | Determined by the arithmetic 32-24rho; instrument validation |
| 20 | Planning PASS (98.5%) | **Withdraw** | A design identity; incomparable |

## 2. Literature positioning (multi-angle search, 2026-12-21)

Search angles: library-learning reuse audits, causal interventions in emergent
communication, transfer evaluation in program synthesis, bilinear / flip-graph
search priors, matched-null controls.
Verification level: search-result and abstract level, not a systematic
literature review; "not found" does not mean "does not exist."

- **Library learning is an old method, and reuse auditing is already a hot
  counter-line.** DreamCoder / Stitch / LILO established abstraction learning;
  Berlot-Attwell et al. (2024 arXiv:2410.20274; 2025 arXiv:2504.03048; 2026
  EACL long paper) showed that LLM library reuse is extremely rare and that
  gains disappear once compute cost is counted. This work cannot claim "nobody
  has checked symbol content"; the difference lies in a non-LLM executable
  operator dictionary, pricing after expansion, and formation-symmetric graded
  nulls.
- **Causal diagnosis of emergent communication has precedents.** Lowe CIC,
  Kaszyński 2026 positional zeroing, Zhang & Emu channel substitution; PACE
  (arXiv:2409.20120, NeurIPS 2024 / CogSci 2025) already connects library
  learning with emergent communication. This work's difference is an exact
  mathematical verifier + cost accounting + execution indispensability, not the
  connection itself.
- **Transfer evaluation in program synthesis is converging on a consensus.**
  2026 framework literature explicitly argues that compression / reuse
  frequency / overall success rate do not imply forward transfer, and that
  matched placebos, removal tests, and full cost accounting are required. This
  work's graded nulls point in the same direction and occupy a position that
  can enter that conversation; it is not an isolated case. At the same time,
  this means the "protocol" claim must be compared item by item against those
  frameworks, not reported only on its own terms.
- **Bilinear search priors have strong precedents.** AlphaTensor / FunSearch /
  AlphaEvolve show that when humans supply the representation and evaluator,
  machines searching for constructions can surpass records; the flip-graph
  literature shows that sparse / ternary coefficients and structural priors are
  key to search success. This work's two-dimensional prior beating mining is
  consistent with that, and counts as calibration rather than a new discovery;
  the value lies in quantifying "the residual of mined content above the
  prior."
- **Matched nulls are a cross-field methodological trend.** Work such as
  size-matched nulls in mechanistic interpretability likewise shows that most
  ablation damage is a position / form effect, and that content effects can
  only be separated with matched nulls. This work gives a result of the same
  type for operator dictionaries, together with a portable ladder.

Positioning in one sentence: **not a new algorithm and not a new symbol system,
but an attribution measurement of "how much do learned abstractions actually
contribute," with systematic negative results and a boundary map in exactly
verified mathematical environments.** This positioning is publishable in the
post-Berlot-Attwell literature climate, provided claims are written at their
weakest, negative results go in the main text, and the comparison against
existing audits is item by item.

## 3. What academic value remains (ranked by strength)

1. **The graded null ladder as a protocol** (strongest): plain random ->
   sparsity-matched -> coordinate permutation, each level stripping one layer
   of confounding and quantifying the collapse (76% disappears at the sparsity
   level), same direction in two environments. Portable to any dictionary /
   library transfer claim.
2. **Cross-condition robustness of content always being a minority**: share
   0.05-0.26 across proposers, mining mechanisms, scales, and prices; not a
   single-cell number.
3. **Usage as the independent variable**: the same symbol's effect reverses
   across grammar / bias / budget, and the red line "a FAIL under a single
   usage must not be reported as symbols being useless / indispensable" has
   data behind it.
4. **Prior ledger + verdict status**: separating procedurally invalid,
   incomparable, failed, and established, avoiding design identities and empty
   spaces being mistaken for discoveries (the planning PASS, the 680 grammar
   empty space).
5. **Completeness of the negative results**: dictionaries delay discovery,
   AES is harmful, the cross-function ablation residual is small, predictive
   measures fail across families -- these are absent from literature that
   reports only successful cells.
6. **The contrast between inducible alignment and unlearnable placement**: an
   exact-match-gate landscape explanation, zero-shot extrapolation of
   induction within the DSL; a small, clean mechanistic contrast.
7. **The corrections ledger**: AS illegality, phase-diagram arithmetic,
   unreachable thresholds, verdict bugs, and so on, each declared item by
   item -- valuable as an example of research discipline, but not itself a
   scientific claim.

No value / main-text claims to delete: the original-goal narrative, efficiency
advantages, cross-task transfer success, predictive laws, usage selection
having been learned, cross-family calibration laws. These stay as negative
results or appendix material.

## 4. Gaps and minimal strengthening (no more same-family iterations)

Main-venue gaps (consistent across external review): (a) external validity --
the protocol has only been applied to self-built environments; (b) obscure /
non-calibration results -- h5cyclic is all zeros; (c) strong-baseline total
cost -- the dictionary is worst; (d) tasks are small, solutions are known, and
the effective number of structural samples is 1.

Minimal strengthening path (by cost-effectiveness):
1. **Apply the graded nulls to one existing system** (DreamCoder / Stitch
   public tasks, or one of the Berlot-Attwell audit targets): same protocol,
   preregistered, report the ladder collapse. This is the only experiment that
   can upgrade the "protocol" from a self-built environment to a methodological
   contribution.
2. **Systematic literature comparison table**: item-by-item comparison against
   Berlot-Attwell, PACE, and the forward-transfer frameworks (null types, cost
   accounting, reuse definitions), upgrading abstract-level reading to
   full-text.
3. **Rewrite the paper's axis**: title and abstract changed to the attribution
   protocol + boundary results, original-goal narrative deleted, negative
   results in the main text, ledger in the appendix; TeX compilation verified,
   author information completed.
4. If step 1 is not done, fix the positioning at workshop / arXiv, stop chasing
   a main venue, and do not iterate further.

Suggested stopping condition: if strengthening step 1 is done and still shows
no external collapse replication, or existing systems are unavailable, wrap up
as a workshop paper. Continuing same-family iterations (from round 26 on) has
low expected marginal value, because claims in the most recent four rounds have
all been downgraded and the gap is not same-family data volume.

## 5. Formal disposition of the original goal

The original goal, "AI autonomously develops mathematical algorithms (at least
matching human records)": **withdrawn as a research claim, retained as
historical motivation.** Reason: evidence from 724 iterations consistently
shows that under this representation and search, the learned-content share is
small, most of the benefit is priors and usage, and strong baselines are not
beaten; this does not prove the goal impossible in general (AlphaTensor /
AlphaEvolve have already surpassed records within human-supplied
representations), only that this route (mined dictionary + soft bias) is not a
path to that goal. The paper must no longer use the original goal as its title
or contribution; the motivation section may honestly recount the pivot.
