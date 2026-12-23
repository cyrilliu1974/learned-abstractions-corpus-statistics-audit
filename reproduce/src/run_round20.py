#!/usr/bin/env python3
"""Round 20 (2026-12-21, iterations 703-705), predictive validation of the
transfer condition map, criteria frozen before execution.
Core: when symbols are indispensable depends on how the search method uses
them; the claim is revised to a conditional transfer map.
703 cheap measures + prediction freeze: 7 tasks (polynomial
 full/truncated/cyclic/negacyclic k9/8/5/9; matrix mat222/mat222T/mat222R k7,
 asymmetric-form u(x)v ternary pool, removal of the u=v prior accounted).
 Dictionary: mine source at slack +1/+2 with bias, 20 seeds each (61000 block,
 budget 8000), top 40 by frequency, weight x10.
 Cheap measures: target pilot solutions (bias, 40 seeds, 61100 block, 8000),
  union of forms Sol; c=|D and Sol|/|Sol|; J=|D and Sol|/|D|;
  enrichment=J/(|Sol|/pool size); free/grammar pilot (20 seeds, 61200 block,
  budget ladder selecting the smallest tier with free>=0.10, cap 8000).
  C1 c>=0.30; C2 enrichment>=3; C3 free in [0.05,0.50]; C4 usage=bias fixed
  and declared; C5 grammar rate, C6 mining nodes, C7 additive components +
  exact verifier (true by construction) reported alongside, not as hard
  thresholds.
  Predict PASS iff C1 and C2 and C3. Predictions for 18 pairs (12 polynomial +
  6 matrix) are written into the 703 JSON before 704 runs.
  Similarity baseline: target-tensor cosine>=0.5 predicts PASS (computed within
  matrix/polynomial families; no cross-family pairing).
704 transfer: 40 fresh seeds, 62000 block, dict_bias vs 3 random dictionaries
 of the same usage and size; actual PASS iff specificity>=0.20 and the paired
 bootstrap CI lower bound >0.
  Single primary endpoint: prediction accuracy >=0.80 and > majority-class
  baseline and > similarity baseline; counterexamples (predicted FAIL) >=4
  pairs.
705 B strong baseline: full/cyclic/mat222, same budget, same seeds, 63000
 block, 40 seeds, grammar/free/anneal/dict_bias (source = first source
 predicted PASS in 703, otherwise the alphabetically first different-task
 source).
  Cost per success = sum(nodes)/sum(successes); total cost = mining/m + cost
  per success, reporting m=1/4/8; PASS if dict total cost (m=4) <= 0.8*best
  baseline on >=2/3 of tasks.
Seeds 61000-63999 confirmed fresh by grep. Negative results go in the main
text. Prior accounting: symmetric forms (polynomial) / ternary pool (matrix) /
 top-40 truncation / weight x10 / k_ref upper bounds are not certificates.
 Known limitation: pairings overlap 701/702, and condition thresholds follow
 external review suggestions without tuning on this round's data; predictions
 are frozen before this round's transfer."""
import sys, os, random, json, statistics, math, itertools, hashlib
from multiprocessing import Pool
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_round19 import target_matrix, make_pool, FULL4
from stats_helpers import wilson

POLY = {'full': 9, 'truncated': 8, 'cyclic': 5, 'negacyclic': 9}
MAT = {'mat222': 7, 'mat222T': 7, 'mat222R': 7}
TASKS = {**POLY, **MAT}

def mat_target(name):
    T = np.zeros((16, 4))
    for i in range(2):
        for j in range(2):
            for t in range(2):
                if name == 'mat222':   a, b = (i, t), (t, j)
                elif name == 'mat222T': a, b = (t, i), (t, j)
                else:                   a, b = (t, i), (j, t)
                T[(a[0]*2+a[1])*4 + (b[0]*2+b[1]), i*2+j] = 1.0
    return T

def mat_pool():
    vs = []
    for v in itertools.product((-1, 0, 1), repeat=4):
        if any(v) and next(x for x in v if x) > 0: vs.append(v)
    prods = [(u, v) for u in vs for v in vs]
    OUT = np.array([[u[i]*v[j] for i in range(4) for j in range(4)]
                    for u, v in prods], float)
    form = np.array([2*max(0, sum(1 for x in u if x)-1) +
                     2*max(0, sum(1 for x in v if x)-1) for u, v in prods], float)
    return prods, OUT, form, np.zeros(len(prods))

_CACHE = {}
def task_data(name, grammar=False):
    key = (name, grammar)
    if key not in _CACHE:
        if name in POLY:
            alpha = (-1, 0, 1) if grammar else FULL4
            prods, OUT, form, nonunit = make_pool(4, alpha)
            T = target_matrix(name)
            # grammar pool indices differ; only used without dict
            _CACHE[key] = (prods, OUT, form, nonunit, T)
        else:
            prods, OUT, form, nonunit = mat_pool()
            _CACHE[key] = (prods, OUT, form, nonunit, mat_target(name))
    return _CACHE[key]

def evo(args):
    name, k, seed, budget, mode, dict_idx = args
    prods, OUT, form, nonunit, T = task_data(name, mode == 'grammar')
    P = len(prods); rng = np.random.default_rng(seed); popn, elite = 40, 8
    cum = None
    if mode == 'bias':
        w = np.exp(-nonunit); cum = np.cumsum(w/w.sum())
    elif mode in ('dict_bias', 'random_dict_bias'):
        w = np.ones(P)
        if len(dict_idx): w[list(dict_idx)] *= 10.0
        cum = np.cumsum(w/w.sum())
    def samp(n):
        return np.searchsorted(cum, rng.random(n)) if cum is not None \
            else rng.integers(0, P, n)
    def fitbatch(pop):
        A = np.transpose(OUT[pop], (0, 2, 1))
        G = np.matmul(np.transpose(A, (0, 2, 1)), A)
        B = np.matmul(np.transpose(A, (0, 2, 1)),
                      np.broadcast_to(T, (len(pop), OUT.shape[1], T.shape[1])))
        coef = np.matmul(np.linalg.pinv(G), B)
        R = np.matmul(A, coef) - T
        resid = (R**2).sum(axis=(1, 2))
        return 100*resid + form[pop].sum(axis=1), resid
    if mode == 'anneal':
        cur = samp(k); fit, resid = fitbatch(cur[None, :])
        curfit, nodes = float(fit[0]), 1
        if resid[0] < 1e-9: return True, nodes, [int(x) for x in cur]
        while nodes < budget:
            cand = cur.copy()
            for _ in range(int(rng.choice([1, 1, 2]))):
                cand[rng.integers(0, k)] = samp(1)[0]
            f2, r2 = fitbatch(cand[None, :]); nodes += 1
            temp = 2.0*(1-nodes/budget) + 0.01
            if f2[0] <= curfit or rng.random() < math.exp(-(f2[0]-curfit)/temp):
                cur, curfit = cand, float(f2[0])
                if r2[0] < 1e-9: return True, nodes, [int(x) for x in cur]
        return False, budget, None
    pop = samp(popn*k).reshape(popn, k)
    fit, resid = fitbatch(pop); nodes = popn
    while True:
        for i in range(popn):
            if resid[i] < 1e-9: return True, nodes, [int(x) for x in pop[i]]
        if nodes >= budget: return False, budget, None
        elites = pop[np.argsort(fit)[:elite]]
        children = elites[rng.integers(0, elite, popn-elite)].copy()
        for i in range(len(children)):
            for _ in range(int(rng.choice([1, 1, 2]))):
                children[i, rng.integers(0, k)] = samp(1)[0]
        pop = np.vstack([elites, children])
        fit, resid = fitbatch(pop); nodes += popn

def run_cell(name, k, seeds, budget, mode='free', dict_idx=()):
    args = [(name, k, s, budget, mode, tuple(dict_idx)) for s in seeds]
    with Pool(4) as p: res = p.map(evo, args)
    rows = [(int(ok), n) for ok, n, sol in res]
    return {'rate': sum(o for o, _ in rows)/len(rows),
            'ci': wilson(sum(o for o, _ in rows), len(rows)),
            'per_seed': [o for o, _ in rows],
            'nodes_per_seed': [n for o, n in rows],
            'sols': [sol for ok, n, sol in res if ok]}, res

def mine(name, seed0):
    cnt = Counter(); ns = 0; nodes = 0
    for dk in (1, 2):
        cell, res = run_cell(name, TASKS[name]+dk, range(seed0, seed0+20), 8000, 'bias')
        nodes += sum(cell['nodes_per_seed'])
        for ok, n, sol in res:
            if ok and sol: ns += 1; cnt.update(set(sol))
    return [i for i, c in cnt.most_common(40)], ns, nodes

def cosine(a, b):
    a, b = a.ravel(), b.ravel()
    return float(a @ b / (np.linalg.norm(a)*np.linalg.norm(b)))

def stage703():
    dicts, mining, pilot, sol_union = {}, {}, {}, {}
    for i, name in enumerate(TASKS):
        d, ns, nodes = mine(name, 61000+i*100)
        dicts[name] = d; mining[name] = {'n_solutions': ns, 'mining_nodes': nodes,
                                         'dictionary_idx': d}
        print('703 mined', name, len(d), ns, flush=True)
    for i, name in enumerate(TASKS):
        cell, res = run_cell(name, TASKS[name], range(61100+i*100, 61140+i*100),
                             8000, 'bias')
        u = set()
        for ok, n, sol in res:
            if ok and sol: u.update(sol)
        sol_union[name] = sorted(u)
        ladder = {}
        for budget in (1000, 2000, 4000, 8000):
            c, _ = run_cell(name, TASKS[name], range(61200+i*100, 61220+i*100),
                            budget, 'free')
            ladder[budget] = c['rate']
        chosen = next((b for b in (1000, 2000, 4000, 8000) if ladder[b] >= 0.10), 8000)
        g, _ = run_cell(name, TASKS[name], range(61200+i*100, 61220+i*100),
                        chosen, 'grammar')
        pilot[name] = {'budget': chosen, 'free_rate': ladder[chosen],
                       'free_ladder': ladder, 'grammar_rate': g['rate'],
                       'pilot_bias_rate': cell['rate'], 'sol_union_size': len(u)}
        print('703 pilot', name, pilot[name], flush=True)
    pairs = []
    for fam in (POLY, MAT):
        for S in fam:
            for X in fam:
                if S == X: continue
                D, Sol = set(dicts[S]), set(sol_union[X])
                P = len(task_data(X)[0])
                c = len(D & Sol)/max(1, len(Sol)); J = len(D & Sol)/max(1, len(D))
                enrich = J/(len(Sol)/P) if Sol else 0.0
                cos = cosine(task_data(S)[4], task_data(X)[4]) \
                    if task_data(S)[4].shape == task_data(X)[4].shape else 0.0
                pred = bool(c >= 0.30 and enrich >= 3 and
                            0.05 <= pilot[X]['free_rate'] <= 0.50)
                pairs.append({'source': S, 'test': X, 'family':
                              'poly' if S in POLY else 'matrix',
                              'c_coverage': c, 'J': J, 'enrichment': enrich,
                              'free_rate': pilot[X]['free_rate'],
                              'grammar_rate': pilot[X]['grammar_rate'],
                              'budget': pilot[X]['budget'], 'cosine': cos,
                              'similarity_pred_pass': bool(cos >= 0.5),
                              'pred_pass': pred,
                              'mining_nodes': mining[S]['mining_nodes']})
                print('703 pair', S, X, 'c', round(c, 3), 'enr', round(enrich, 1),
                      'pred', pred, flush=True)
    return {'dicts': dicts, 'mining': mining, 'pilot': pilot,
            'sol_union': sol_union, 'pairs': pairs,
            'n_pred_pass': sum(p['pred_pass'] for p in pairs),
            'n_pred_fail': sum(not p['pred_pass'] for p in pairs),
            'verdict': 'PREDICTIONS FROZEN before migration',
            'note': 'C4 bias fixed; C5 grammar/C6 mining reported; C7 holds by construction'}

def boot_lo(a, b, seed=11):
    a, b = np.array(a, float), np.array(b, float)
    rng = np.random.default_rng(seed)
    d = [a[rng.integers(0, len(a), len(a))].mean() -
         b[rng.integers(0, len(b), len(b))].mean() for _ in range(4000)]
    return float(np.percentile(d, 2.5))

def stage704():
    s703 = json.load(open('results/round20_703.json'))
    pairs = s703['pairs']; dicts = s703['dicts']
    rand_cache = {}
    out = []
    for p in pairs:
        X, S = p['test'], p['source']
        if X not in rand_cache:
            P = len(task_data(X)[0])
            rand_cache[X] = [random.Random(9100+r).sample(range(P), 40)
                             for r in range(3)]
        seeds = range(62000, 62040)
        cell, _ = run_cell(X, TASKS[X], seeds, p['budget'], 'dict_bias', dicts[S])
        rcs = [run_cell(X, TASKS[X], seeds, p['budget'], 'random_dict_bias', rd)[0]
               for rd in rand_cache[X]]
        rand_rate = statistics.mean([c['rate'] for c in rcs])
        rand_ps = [round(statistics.mean([c['per_seed'][i] for c in rcs]))
                   for i in range(40)]
        spec = cell['rate'] - rand_rate
        lo = boot_lo(cell['per_seed'], rand_ps)
        actual = bool(spec >= 0.20 and lo > 0)
        out.append({**p, 'dict_rate': cell['rate'], 'random_rate': rand_rate,
                    'specificity': spec, 'ci_lo': lo, 'actual_pass': actual,
                    'correct': bool(actual == p['pred_pass']),
                    'similarity_correct': bool(actual == p['similarity_pred_pass'])})
        print('704', S, X, 'spec', round(spec, 3), 'actual', actual,
              'pred', p['pred_pass'], flush=True)
    acc = statistics.mean([o['correct'] for o in out])
    sim_acc = statistics.mean([o['similarity_correct'] for o in out])
    n_pass = sum(o['actual_pass'] for o in out)
    maj = max(n_pass, len(out)-n_pass)/len(out)
    n_pred_fail = sum(not o['pred_pass'] for o in out)
    verdict = ('PASS predictive condition map' if acc >= 0.80 and acc > maj
               and acc > sim_acc and n_pred_fail >= 4 else
               'FAIL predictive condition map')
    return {'pairs': out, 'accuracy': acc, 'similarity_accuracy': sim_acc,
            'majority_accuracy': maj, 'n_actual_pass': n_pass,
            'n_pred_fail': n_pred_fail, 'verdict': verdict}

def stage705():
    s703 = json.load(open('results/round20_703.json'))
    dicts = s703['dicts']; pilot = s703['pilot']
    out = []
    for X in ('full', 'cyclic', 'mat222'):
        cands = [p for p in s703['pairs'] if p['test'] == X]
        src = next((p['source'] for p in cands if p['pred_pass']),
                   sorted(p['source'] for p in cands)[0])
        budget = pilot[X]['budget']; seeds = range(63000, 63040)
        cells = {}
        for mode, didx in [('grammar', ()), ('free', ()), ('anneal', ()),
                           ('dict_bias', dicts[src])]:
            cell, _ = run_cell(X, TASKS[X], seeds, budget, mode, didx)
            succ = sum(cell['per_seed'])
            cells[mode] = {'rate': cell['rate'],
                           'cost_per_success': (sum(cell['nodes_per_seed'])/succ
                                                if succ else None)}
            print('705', X, mode, cell['rate'], flush=True)
        mining = s703['mining'][src]['mining_nodes']
        _bases = [v['cost_per_success'] for k, v in cells.items()
                  if k != 'dict_bias' and v['cost_per_success']]
        base = min(_bases) if _bases else None  # fix for the 705 first-run mat222 all-zero crash; verdict unchanged
        dc = cells['dict_bias']['cost_per_success']
        totals = {f'm{m}': (mining/m + dc if dc else None) for m in (1, 4, 8)}
        out.append({'test': X, 'dict_source': src, 'budget': budget,
                    'cells': cells, 'mining_nodes': mining,
                    'best_baseline_cost': base, 'dict_totals': totals,
                    'pass_m4': bool(totals['m4'] and base and totals['m4'] <= 0.8*base)})
    verdict = ('PASS B strong baseline' if sum(o['pass_m4'] for o in out) >= 2
               else 'FAIL B strong baseline')
    return {'tasks': out, 'verdict': verdict}

if __name__ == '__main__':
    stage = sys.argv[1]
    fn = {'703': stage703, '704': stage704, '705': stage705}[stage]
    res = fn()
    json.dump(res, open(f'results/round20_{stage}.json', 'w'),
              ensure_ascii=False, indent=1, default=str)
    print(stage, 'DONE', res['verdict'])
