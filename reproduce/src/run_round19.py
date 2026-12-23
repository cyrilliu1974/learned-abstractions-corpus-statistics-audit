#!/usr/bin/env python3
"""Round 19 (2026-12-21, iterations 700-708, cap 9), review tracks A+B+C,
criteria frozen before execution.
Core: when symbols are indispensable depends on how the search method uses
them. If A fails, wrap up at workshop level; do not chase a top venue.
Step 0 (700): replaceable targets full/truncated/cyclic/negacyclic (h=4, form
  pool unchanged, dictionary indices reused across targets); store each seed's
  solution sol / dictionary / nodes in JSON.
  k_ref candidates full9/truncated8/cyclic5/negacyclic8 (external
  hill-climbing upper bounds, not certificates, declared; cyclic5 theory
  2h-3=5). Pilot seeds 51000-51019 titration: budget ladder
  [1000,2000,4000,8000,20000] free rates; select the smallest budget with
  free>=0.10; selected free in [0.05,0.50]. The full candidate list includes
  excluded ones.
  At the same time, probe existence at k_ref-1 with free/bias, 20 seeds each,
  budget 20000 (not a certificate).
A (701-702): cross-function transfer + leakage ablation. Source S != test X,
  12 cells + diagonal upper bound.
  Dictionary: mine S at k_ref+1,+2 with bias, 20 seeds each (51100 block),
  top-40 forms by frequency, bias weight x10.
  Conditions: dict_bias(S) / random_dict_bias (3 random sets of 40, same
  usage, same size) / free / oracle_dict (mined from X's own solutions) /
  dict_ablate (S with Sol(X) forms removed). Sol(X): union of successful
  solution forms collected from X free with independent seeds in the 51300
  block. Test on 40 fresh seeds 51200-51239, budget = the 700 titration value.
  Single primary endpoint: mean specificity over eligible cells,
  dict-random (mean of 3 sets).
  PASS if mean >=0.20, cluster-bootstrap lower bound >0, and >= half the cells
  >=0.10; ablation specificity >=0.10 is required to count as beyond the
  answer family; mean <0.05 or ablation <0.05 stops the top-venue pursuit and
  wraps up at workshop level.
  Secondary: Spearman(specificity, overlap rate J) >=0.7 (>=8 cells).
B (703-704, run only if A PASSes): strong-baseline total cost. Same budget,
  same seeds, 51400 block: grammar ternary / free / standard annealing /
  dict_bias. Cost per success = sum(nodes)/sum(successes);
  C = mining/m + cost per success, reporting both m=1 and m*=4. PASS if on
  >=3 targets dict C <= 0.8*best baseline.
  Region (ii) tasks where the ternary pool has no solution but the full pool
  does: report honestly if none are found.
C (705-706, run only if A PASSes): matrix-multiplication family <2,2,2>k7 /
  <2,2,3>k11 (rank verified and declared), asymmetric forms removing the u=v
  prior, zero-padding embedding accounted. Conditions / endpoint / thresholds
  as in A.
Seeds in the 51000-51699 block confirmed fresh by grep. Parallel, 4 cores.
Negative results go in the main text. Redesign quota 0.
Human-prior accounting: symmetric forms / alphabet / top-40 truncation /
weight x10 / embedding map / mode list."""
import sys, os, random, json, statistics, math, itertools
from multiprocessing import Pool
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stats_helpers import wilson

FULL4 = tuple(range(-4, 5))
TARGETS = {'full': 9, 'truncated': 8, 'cyclic': 5, 'negacyclic': 8}

def target_matrix(name, h=4):
    if name == 'full':
        return np.array([[1.0 if i+j == t else 0.0 for t in range(2*h-1)]
                         for i in range(h) for j in range(h)])
    T = np.zeros((h*h, h))
    for i in range(h):
        for j in range(h):
            if name == 'truncated':
                if i+j < h: T[i*h+j, i+j] = 1.0
            elif name == 'cyclic':
                T[i*h+j, (i+j) % h] = 1.0
            elif name == 'negacyclic':
                T[i*h+j, (i+j) % h] = 1.0 if i+j < h else -1.0
    return T

def make_pool(h, alpha):
    vs = [v for v in itertools.product(alpha, repeat=h) if any(v)]
    seen = {}; prods = []
    for u in vs:
        key = tuple(u[i]*u[j] for i in range(h) for j in range(h))
        if key not in seen:
            seen[key] = len(prods); prods.append(u)
    OUT = np.array([[float(u[i]*u[j]) for i in range(h) for j in range(h)]
                    for u in prods])
    form = np.array([2*max(0, sum(1 for x in u if x)-1) for u in prods], float)
    nonunit = np.array([2*sum(1 for x in u if abs(x) > 1) for u in prods], float)
    return prods, OUT, form, nonunit

_POOLS = {}
def pool(h, alpha):
    if (h, alpha) not in _POOLS: _POOLS[(h, alpha)] = make_pool(h, alpha)
    return _POOLS[(h, alpha)]

def evo(args):
    target, k, seed, budget, mode, dict_idx = args
    alpha = (-1, 0, 1) if mode == 'grammar' else FULL4
    prods, OUT, form, nonunit = pool(4, alpha)
    T = target_matrix(target)
    P = len(prods); rng = np.random.default_rng(seed); popn, elite = 40, 8
    cum = None
    if mode == 'bias':
        w = np.exp(-nonunit); cum = np.cumsum(w/w.sum())
    elif mode in ('dict_bias', 'random_dict_bias', 'oracle_bias', 'ablate_bias'):
        w = np.ones(P)
        if len(dict_idx): w[list(dict_idx)] *= 10.0
        cum = np.cumsum(w/w.sum())
    def samp(n):
        if cum is not None: return np.searchsorted(cum, rng.random(n))
        return rng.integers(0, P, n)
    def fitbatch(pop):
        A = np.transpose(OUT[pop], (0, 2, 1))          # pop x 16 x k
        G = np.matmul(np.transpose(A, (0, 2, 1)), A)   # pop x k x k
        B = np.matmul(np.transpose(A, (0, 2, 1)),
                      np.broadcast_to(T, (len(pop), 16, T.shape[1])))
        coef = np.matmul(np.linalg.pinv(G), B)
        R = np.matmul(A, coef) - T
        resid = (R**2).sum(axis=(1, 2))
        return 100*resid + form[pop].sum(axis=1), resid
    if mode == 'anneal':
        # single-chain annealing, same fitness, budget=nodes evaluated
        cur = samp(k); fit, resid = fitbatch(cur[None, :])
        curfit, nodes, best_resid = float(fit[0]), 1, float(resid[0])
        if resid[0] < 1e-9: return True, nodes, 0.0, [int(x) for x in cur]
        while nodes < budget:
            cand = cur.copy()
            for _ in range(int(rng.choice([1, 1, 2]))):
                cand[rng.integers(0, k)] = samp(1)[0]
            f2, r2 = fitbatch(cand[None, :]); nodes += 1
            best_resid = min(best_resid, float(r2[0]))
            temp = 2.0 * (1 - nodes/budget) + 0.01
            if f2[0] <= curfit or rng.random() < math.exp(-(f2[0]-curfit)/temp):
                cur, curfit = cand, float(f2[0])
                if r2[0] < 1e-9:
                    return True, nodes, 0.0, [int(x) for x in cur]
        return False, budget, best_resid, None
    pop = samp(popn*k).reshape(popn, k)
    fit, resid = fitbatch(pop); nodes = popn; best_resid = float(resid.min())
    while True:
        best_resid = min(best_resid, float(resid.min()))
        for i in range(popn):
            if resid[i] < 1e-9:
                return True, nodes, 0.0, [int(x) for x in pop[i]]
        if nodes >= budget:
            return False, budget, best_resid, None
        order = np.argsort(fit)[:elite]
        elites = pop[order]
        children = elites[rng.integers(0, elite, popn-elite)].copy()
        for i in range(len(children)):
            for _ in range(int(rng.choice([1, 1, 2]))):
                children[i, rng.integers(0, k)] = samp(1)[0]
        pop = np.vstack([elites, children])
        fit, resid = fitbatch(pop); nodes += popn

def run_cell(target, k, seeds, budget, mode='free', dict_idx=()):
    args = [(target, k, s, budget, mode, tuple(dict_idx)) for s in seeds]
    with Pool(4) as p: res = p.map(evo, args)
    rows = [(int(ok), n) for ok, n, br, sol in res]
    succ = [n for o, n in rows if o]
    cell = {'rate': sum(o for o, _ in rows)/len(rows),
            'ci': wilson(sum(o for o, _ in rows), len(rows)),
            'per_seed': [o for o, _ in rows],
            'nodes_per_seed': [n for o, n in rows],
            'nodes_median_first_exact': statistics.median(succ) if succ else None,
            'sols': [sol for ok, n, br, sol in res if ok]}
    return cell, res

def stage700():
    ladder = [1000, 2000, 4000, 8000, 20000]
    out = {}
    for target, kref in TARGETS.items():
        rates = {}
        for budget in ladder:
            cell, _ = run_cell(target, kref, range(51000, 51020), budget, 'free')
            rates[budget] = cell['rate']
            print('700', target, kref, budget, cell['rate'], flush=True)
        chosen = next((b for b in ladder if rates[b] >= 0.10), None)
        elig = chosen is not None and 0.05 <= rates[chosen] <= 0.50
        probe = {}
        for mode in ('free', 'bias', 'grammar'):
            cell, _ = run_cell(target, kref-1, range(51000, 51020), 20000, mode)
            probe[mode] = cell['rate']
            print('700 k-1', target, kref-1, mode, cell['rate'], flush=True)
        out[target] = {'k_ref': kref, 'free_rates_by_budget': rates,
                       'chosen_budget': chosen, 'eligible': elig,
                       'k_minus1_probe_rates_20k': probe}
    return {'targets': out,
            'verdict': 'STEP0 titration done; eligible=' +
                       str([t for t in out if out[t]['eligible']]),
            'note': 'k_ref reference hill-climb upper bounds, not certificates; '
                    'all candidates listed incl excluded'}

def mine_dict(target, kref, seed0):
    cnt = Counter(); n_succ = 0; nodes_used = 0; sols = []
    for dk in (1, 2):
        cell, res = run_cell(target, kref+dk, range(seed0, seed0+20), 20000, 'bias')
        nodes_used += sum(cell['nodes_per_seed'])
        for ok, n, br, sol in res:
            if ok and sol:
                n_succ += 1; cnt.update(set(sol)); sols.append(sol)
    dictionary = [idx for idx, c in cnt.most_common(40)]
    return dictionary, n_succ, nodes_used, sols

def boot_ci_lo(a, b, seed=7):
    a = np.array(a, float); b = np.array(b, float)
    rng = np.random.default_rng(seed)
    diffs = [a[rng.integers(0, len(a), len(a))].mean() -
             b[rng.integers(0, len(b), len(b))].mean() for _ in range(4000)]
    return float(np.percentile(diffs, 2.5))

def stage701():
    step0 = json.load(open('results/round19_700.json'))['targets']
    dicts = {}; mining = {}
    for i, (target, kref) in enumerate(TARGETS.items()):
        d, ns, nodes, sols = mine_dict(target, kref, 51100 + i*100)
        dicts[target] = d
        mining[target] = {'n_solutions': ns, 'actual_nodes': nodes,
                          'dictionary_idx': d, 'sols': sols}
        print('701 mined', target, len(d), 'from', ns, flush=True)
    # Sol(X) independent free solutions
    sol_union = {}
    for i, (target, kref) in enumerate(TARGETS.items()):
        cell, res = run_cell(target, kref, range(51300+i*100, 51300+i*100+40),
                             20000, 'free')
        u = set()
        for ok, n, br, sol in res:
            if ok and sol: u.update(sol)
        sol_union[target] = sorted(u)
        print('701 Sol', target, len(u), 'rate', cell['rate'], flush=True)
    P = len(pool(4, FULL4)[0])
    random_dicts = [random.Random(9000+r).sample(range(P), 40) for r in range(3)]
    cells = []
    for X, kref in TARGETS.items():
        if not step0[X]['eligible']:
            cells.append({'test': X, 'excluded_not_eligible': True}); continue
        budget = step0[X]['chosen_budget']
        seeds = range(51200, 51240)
        base = {}
        for mode, didx in [('free', ()), ('oracle_bias', dicts[X])]:
            cell, _ = run_cell(X, kref, seeds, budget, mode, didx)
            base[mode] = cell
            print('701', X, mode, cell['rate'], flush=True)
        rand_cells = []
        for rd in random_dicts:
            cell, _ = run_cell(X, kref, seeds, budget, 'random_dict_bias', rd)
            rand_cells.append(cell)
        rand_rate = statistics.mean([c['rate'] for c in rand_cells])
        rand_perseed = [statistics.mean([c['per_seed'][i] for c in rand_cells])
                        for i in range(40)]
        for S in TARGETS:
            if S == X: continue
            d = dicts[S]
            cell, _ = run_cell(X, kref, seeds, budget, 'dict_bias', d)
            ablated = [x for x in d if x not in set(sol_union[X])]
            acell, _ = run_cell(X, kref, seeds, budget, 'ablate_bias', ablated)
            J = len(set(d) & set(sol_union[X])) / max(1, len(d))
            cells.append({'source': S, 'test': X, 'k': kref, 'budget': budget,
                          'dict_rate': cell['rate'], 'dict_per_seed': cell['per_seed'],
                          'dict_nodes': cell['nodes_per_seed'],
                          'random_rate_mean3': rand_rate,
                          'random_rates': [c['rate'] for c in rand_cells],
                          'free_rate': base['free']['rate'],
                          'oracle_rate': base['oracle_bias']['rate'],
                          'ablate_rate': acell['rate'], 'ablate_size': len(ablated),
                          'specificity': cell['rate'] - rand_rate,
                          'ablate_specificity': acell['rate'] - rand_rate,
                          'overlap_J': J,
                          'ci_lo_paired_vs_random_mean':
                              boot_ci_lo(cell['per_seed'],
                                         [round(x) for x in rand_perseed])})
            print('701', S, '->', X, 'dict', cell['rate'], 'rand', round(rand_rate, 3),
                  'abl', acell['rate'], 'J', round(J, 3), flush=True)
    good = [c for c in cells if 'specificity' in c]
    specs = [c['specificity'] for c in good]
    abls = [c['ablate_specificity'] for c in good]
    mean_spec = statistics.mean(specs) if specs else None
    mean_abl = statistics.mean(abls) if abls else None
    # cluster bootstrap over cells
    rng = np.random.default_rng(3)
    boots = [statistics.mean([specs[i] for i in rng.integers(0, len(specs), len(specs))])
             for _ in range(4000)] if specs else [0]
    ci_lo = float(np.percentile(boots, 2.5))
    frac = sum(1 for s in specs if s >= 0.10)/len(specs) if specs else 0
    from stats_helpers import spearman
    rho = spearman([c['overlap_J'] for c in good], specs) if len(good) >= 8 else None
    if mean_spec is not None and mean_spec >= 0.20 and ci_lo > 0 and frac >= 0.5 \
            and mean_abl >= 0.10:
        verdict = 'PASS A cross-function transfer + ablation'
    elif (mean_spec is not None and mean_spec < 0.05) or \
            (mean_abl is not None and mean_abl < 0.05):
        verdict = 'FAIL A stop top-venue chase, close as workshop'
    else:
        verdict = 'MIDDLE A not upgraded'
    return {'mining': mining, 'sol_union': sol_union, 'cells': cells,
            'mean_specificity': mean_spec, 'mean_ablate_specificity': mean_abl,
            'cluster_bootstrap_ci_lo': ci_lo, 'frac_cells_ge_010': frac,
            'spearman_specificity_vs_J': rho, 'verdict': verdict,
            'note': 'dictionary indices shared across targets (same form pool); '
                    'human priors ledgered'}

if __name__ == '__main__':
    stage = sys.argv[1]
    fn = {'700': stage700, '701': stage701}[stage]
    res = fn()
    json.dump(res, open(f'results/round19_{stage}.json', 'w'),
              ensure_ascii=False, indent=1, default=str)
    print(stage, 'DONE', res['verdict'])
