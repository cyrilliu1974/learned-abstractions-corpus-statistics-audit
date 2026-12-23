#!/usr/bin/env python3
"""Round 22 (2026-12-21, iterations 710-713), continuing the attack:
sparsity-matched control / alternative measures to c / usage selection when
grammar does not contain the solution.
Literature positioning: library-learning dictionary transfer depends on shared
subexpressions; the round21 matrix PASS has sparsity confounding
(form cost 3.2 vs random 6.97), coverage c fails across families
(Spearman -0.265), and usage selection always picks grammar.
710 sparsity-matched control: round21 matrix 9-pair dictionaries (frozen in
 707), fresh seeds 76000-76039, dict_bias vs
 3 sparsity-matched random dictionaries (stratified sampling by (form,
 nonunit), same size, same usage) vs 3 plain random.
 Primary endpoint: specificity (against sparsity-matched) >=0.20 with CI lower
 bound >0 in all 3 multi-source cells = PASS (content, not a sparsity prior);
 mean specificity against sparsity-matched <0.10 = FAIL (sparsity explains
 it); otherwise MIDDLE.
711 cheap-measure freeze: fresh mining seeds, 76200 block (slack +1/+2, 20
 bias each), target pilot solutions, 76400 block.
 Measures: c coverage; JS = Jensen-Shannon distance between the source form
 distribution and the target solution form distribution (measure = -JS);
 marginal benefit = least-squares residual of greedily selecting k forms,
 dictionary vs the mean of 3 sparsity-matched random sets,
 measure = -log10(resid_dict/resid_sparse). Measures for 45 pairs are frozen
 before 712 runs.
712 transfer: 45 pairs, fresh seeds 77000-77039, dict vs 3 sparsity-matched
 random sets, same usage.
 Primary endpoint: marginal-benefit measure Spearman(measure, specificity)
 >=0.70 and > c's Spearman = PASS as an alternative measure;
 secondary: JS measure Spearman, multi-source mean specificity, number of
 actual PASS pairs (specificity>=0.20 and CI>0).
713 usage selection when grammar does not contain the solution: cells (h3full
 k5 budgets 4000/8000, grammar ternary k5 space proven empty;
 h4truncated k7 budget 8000; h4full k9 grammar alphabet {-1,1} budget 8000).
 Probe with 20 seeds in the 78000 block to select the best of
 grammar/bias/free; formal validation on 40 fresh seeds in the 78100 block.
 PASS iff discriminating cells (best - second-best >=0.15) >=3, hits >=2/3,
 and non-grammar selections among discriminating cells >=2
 (guarding against an always-grammar constant strategy). Seeds 76000-78999
 fresh. Negative results go in the main text.
Prior accounting: symmetric forms / top 40 / weight x10 / task distribution as
in round21; sparsity stratification and the greedy residual are this round's
measurement design."""
import sys, os, random, json, statistics, math
from collections import Counter
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_round21 import run_cell, task_data, mine, spearman, POLY_CAND
from run_round19 import make_pool, FULL4
from run_round20 import boot_lo

def sparse_matched(name, dict_idx, seed):
    prods, OUT, form, nonunit, T = task_data(name)
    rng = random.Random(seed); used = set(); out = []
    strata = {}
    for i in range(len(prods)):
        strata.setdefault((form[i], nonunit[i]), []).append(i)
    for d in dict_idx:
        key = (form[d], nonunit[d])
        cand = [i for i in strata.get(key, []) if i not in used]
        if not cand:  # nearest form cost stratum
            keys = sorted(strata, key=lambda kk: abs(kk[0]-key[0]) + abs(kk[1]-key[1]))
            for kk in keys:
                cand = [i for i in strata[kk] if i not in used]
                if cand: break
        pick = rng.choice(cand); used.add(pick); out.append(pick)
    return out

def spec_cell(name, k, seeds, budget, dict_idx, rand_dicts):
    cell, _ = run_cell(name, k, seeds, budget, 'dict_bias', dict_idx)
    rcs = [run_cell(name, k, seeds, budget, 'random_dict_bias', rd)[0] for rd in rand_dicts]
    rand_rate = statistics.mean([c['rate'] for c in rcs])
    rand_ps = [round(statistics.mean([c['per_seed'][i] for c in rcs])) for i in range(len(list(seeds)))]
    spec = cell['rate'] - rand_rate
    return cell['rate'], rand_rate, spec, boot_lo(cell['per_seed'], rand_ps)

def stage710():
    s = json.load(open('results/round21_707.json'))
    pairs = [p for p in s['pairs'] if p['family'] == 'matrix']
    out = []
    for pi, p in enumerate(pairs):
        X = p['test']; seeds = range(76000, 76040)
        sparse = [sparse_matched(X, p['dict_idx'], 9300 + pi*10 + r) for r in range(3)]
        P = len(task_data(X)[0])
        plain = [random.Random(9400 + pi*10 + r).sample(range(P), 40) for r in range(3)]
        dr, sr, spec_s, lo_s = spec_cell(X, p['k_ref'], seeds, p['budget'], p['dict_idx'], sparse)
        _, pr, spec_p, lo_p = spec_cell(X, p['k_ref'], seeds, p['budget'], p['dict_idx'], plain)
        form = task_data(X)[2]
        out.append({'source': p['source'], 'test': X, 'multi': p['multi'],
                    'dict_rate': dr, 'sparse_rate': sr, 'plain_rate': pr,
                    'spec_sparse': spec_s, 'ci_lo_sparse': lo_s,
                    'spec_plain': spec_p, 'ci_lo_plain': lo_p,
                    'dict_form_cost': float(np.mean(form[p['dict_idx']])),
                    'sparse_form_cost': float(np.mean([np.mean(form[sd]) for sd in sparse]))})
        print('710', p['source'], '->', X, 'dict', dr, 'sparse', round(sr,3),
              'spec_s', round(spec_s,3), 'spec_p', round(spec_p,3), flush=True)
    multi = [o for o in out if o['multi']]
    mean_s = statistics.mean([o['spec_sparse'] for o in out])
    verdict = ('PASS content beyond sparsity' if all(o['spec_sparse'] >= 0.20 and o['ci_lo_sparse'] > 0 for o in multi)
               else 'FAIL sparsity explains' if mean_s < 0.10 else 'MIDDLE')
    return {'pairs': out, 'mean_spec_sparse': mean_s,
            'mean_spec_plain': statistics.mean([o['spec_plain'] for o in out]),
            'verdict': verdict}

def greedy_resid(name, dict_idx, k):
    prods, OUT, form, nonunit, T = task_data(name)
    sel = []
    for _ in range(k):
        best, best_r = None, None
        for d in dict_idx:
            if d in sel: continue
            A = OUT[sel + [d]].T
            coef, *_ = np.linalg.lstsq(A, T, rcond=None)
            r = float(((A @ coef - T)**2).sum())
            if best_r is None or r < best_r: best, best_r = d, r
        sel.append(best)
    A = OUT[sel].T
    coef, *_ = np.linalg.lstsq(A, T, rcond=None)
    return float(((A @ coef - T)**2).sum())

def js_measure(src_counter, tgt_counter, P):
    p = np.zeros(P); q = np.zeros(P)
    for i, c in src_counter.items(): p[i] = c
    for i, c in tgt_counter.items(): q[i] = c
    if p.sum() == 0 or q.sum() == 0: return 0.0
    p /= p.sum(); q /= q.sum(); m = 0.5*(p+q)
    def kl(a, b):
        mask = a > 0
        return float((a[mask] * np.log2(a[mask]/b[mask])).sum())
    return -math.sqrt(max(0.0, 0.5*kl(p, m) + 0.5*kl(q, m)))

def stage711():
    tasks = json.load(open('results/round21_706.json'))['tasks']
    counters = {}; mining = {}
    for i, name in enumerate(tasks):
        cnt, ns, nodes = mine(name, tasks[name]['k_ref'], 76200 + i*100)
        counters[name] = cnt
        mining[name] = {'n_solutions': ns, 'mining_nodes': nodes,
                        'dictionary_idx': [x for x, _ in cnt.most_common(40)]}
        print('711 mined', name, ns, flush=True)
    sol_union = {}; sol_counter = {}
    for i, name in enumerate(tasks):
        cell, res = run_cell(name, tasks[name]['k_ref'], range(76400+i*100, 76440+i*100), 8000, 'bias')
        u = set(); cnt = Counter()
        for ok, n, sol in res:
            if ok and sol: u.update(sol); cnt.update(set(sol))
        sol_union[name] = sorted(u); sol_counter[name] = cnt
        print('711 sol', name, len(u), cell['rate'], flush=True)
    pairs = []
    for fam in ('poly', 'matrix'):
        names = [n for n in tasks if tasks[n]['family'] == fam]
        for X in names:
            sources = [(S, counters[S]) for S in names if S != X]
            multi = Counter()
            for S in names:
                if S != X: multi.update(counters[S])
            sources.append(('multi:' + '+'.join(s for s in names if s != X), multi))
            for S, cnt in sources:
                Dlist = [x for x, _ in cnt.most_common(40)]
                D, Sol = set(Dlist), set(sol_union[X])
                P = len(task_data(X)[0]); k = tasks[X]['k_ref']
                c = len(D & Sol) / max(1, len(Sol))
                sparse = [sparse_matched(X, Dlist, 9500 + len(pairs)*10 + r) for r in range(3)]
                rd = greedy_resid(X, Dlist, k)
                rs = statistics.mean([greedy_resid(X, sd, k) for sd in sparse])
                marg = -math.log10((rd + 1e-12) / (rs + 1e-12))
                pairs.append({'source': S, 'test': X, 'family': fam, 'dict_idx': Dlist,
                              'c_coverage': c, 'js_measure': js_measure(cnt, sol_counter[X], P),
                              'marginal_measure': marg, 'greedy_resid_dict': rd,
                              'greedy_resid_sparse': rs,
                              'budget': tasks[X]['budget'], 'k_ref': k,
                              'multi': S.startswith('multi')})
                print('711 pair', S, '->', X, 'c', round(c,3), 'marg', round(marg,3), flush=True)
    return {'mining': mining, 'sol_union': sol_union, 'pairs': pairs,
            'verdict': 'MEASURES FROZEN before migration'}

def stage712():
    s = json.load(open('results/round22_711.json')); out = []
    for pi, p in enumerate(s['pairs']):
        X = p['test']; seeds = range(77000, 77040)
        sparse = [sparse_matched(X, p['dict_idx'], 9600 + pi*10 + r) for r in range(3)]
        dr, sr, spec, lo = spec_cell(X, p['k_ref'], seeds, p['budget'], p['dict_idx'], sparse)
        out.append({kk: vv for kk, vv in p.items() if kk != 'dict_idx'} | {
            'dict_rate': dr, 'sparse_rate': sr, 'specificity': spec, 'ci_lo': lo,
            'actual_pass': bool(spec >= 0.20 and lo > 0)})
        print('712', p['source'], '->', X, 'spec', round(spec,3), flush=True)
    sp_m = spearman([o['marginal_measure'] for o in out], [o['specificity'] for o in out])
    sp_c = spearman([o['c_coverage'] for o in out], [o['specificity'] for o in out])
    sp_j = spearman([o['js_measure'] for o in out], [o['specificity'] for o in out])
    verdict = ('PASS marginal measure' if sp_m is not None and sp_m >= 0.70 and (sp_c is None or sp_m > sp_c)
               else 'FAIL marginal measure')
    return {'pairs': out, 'spearman_marginal': sp_m, 'spearman_c': sp_c,
            'spearman_js': sp_j, 'n_actual_pass': sum(o['actual_pass'] for o in out),
            'multi_mean_spec': statistics.mean([o['specificity'] for o in out if o['multi']]),
            'single_mean_spec': statistics.mean([o['specificity'] for o in out if not o['multi']]),
            'verdict': verdict}

# 713 generic evo
def evo2(args):
    h, k, seed, budget, mode, target_name, grammar_alpha = args
    alpha = grammar_alpha if mode == 'grammar' else FULL4
    prods, OUT, form, nonunit = make_pool(h, alpha)
    if target_name == 'full':
        T = np.array([[1.0 if i+j == t else 0 for t in range(2*h-1)]
                      for i in range(h) for j in range(h)])
    else:  # truncated h=4
        T = np.zeros((16, 4))
        for i in range(4):
            for j in range(4):
                if i+j < 4: T[i*4+j, i+j] = 1.0
    P = len(prods); rng = np.random.default_rng(seed); popn, elite = 40, 8; cum = None
    if mode == 'bias':
        w = np.exp(-nonunit); cum = np.cumsum(w/w.sum())
    def samp(n):
        return np.searchsorted(cum, rng.random(n)) if cum is not None else rng.integers(0, P, n)
    def fitbatch(pop):
        A = np.transpose(OUT[pop], (0, 2, 1))
        G = np.matmul(np.transpose(A, (0, 2, 1)), A)
        B = np.matmul(np.transpose(A, (0, 2, 1)),
                      np.broadcast_to(T, (len(pop), OUT.shape[1], T.shape[1])))
        coef = np.matmul(np.linalg.pinv(G), B); R = np.matmul(A, coef) - T
        resid = (R**2).sum(axis=(1, 2))
        return 100*resid + form[pop].sum(axis=1), resid
    pop = samp(popn*k).reshape(popn, k); fit, resid = fitbatch(pop); nodes = popn
    while True:
        if (resid < 1e-9).any(): return 1
        if nodes >= budget: return 0
        elites = pop[np.argsort(fit)[:elite]]
        children = elites[rng.integers(0, elite, popn-elite)].copy()
        for i in range(len(children)):
            for _ in range(int(rng.choice([1, 1, 2]))):
                children[i, rng.integers(0, k)] = samp(1)[0]
        pop = np.vstack([elites, children]); fit, resid = fitbatch(pop); nodes += popn

def rate2(h, k, seeds, budget, mode, target_name, grammar_alpha):
    args = [(h, k, s, budget, mode, target_name, grammar_alpha) for s in seeds]
    with Pool(4) as p: res = p.map(evo2, args)
    return statistics.mean(res)

def stage713():
    cells_def = [('h3full', 3, 5, 4000, 'full', (-1, 0, 1)),
                 ('h3full', 3, 5, 8000, 'full', (-1, 0, 1)),
                 ('h4truncated', 4, 7, 8000, 'truncated', (-1, 0, 1)),
                 ('h4full_nozero', 4, 9, 8000, 'full', (-1, 1))]
    cells = []
    for name, h, k, budget, tgt, ga in cells_def:
        probe = {m: rate2(h, k, range(78000, 78020), budget, m, tgt, ga)
                 for m in ('grammar', 'bias', 'free')}
        chosen = max(probe, key=probe.get)
        formal = {m: rate2(h, k, range(78100, 78140), budget, m, tgt, ga)
                  for m in ('grammar', 'bias', 'free')}
        best = max(formal, key=formal.get)
        srt = sorted(formal.values(), reverse=True)
        disc = bool(srt[0] - srt[1] >= 0.15)
        cells.append({'task': name, 'k': k, 'budget': budget, 'probe': probe,
                      'chosen': chosen, 'formal': formal, 'best': best,
                      'discriminative': disc, 'hit': bool(chosen == best)})
        print('713', name, budget, probe, chosen, formal, best, disc, flush=True)
    d = [c for c in cells if c['discriminative']]
    verdict = ('PASS usage selection grammar-excluded'
               if len(d) >= 3 and sum(c['hit'] for c in d) >= math.ceil(2*len(d)/3)
               and sum(c['chosen'] != 'grammar' for c in d) >= 2
               else 'FAIL/INDETERMINATE usage selection grammar-excluded')
    return {'cells': cells, 'n_discriminative': len(d),
            'n_hit_discriminative': sum(c['hit'] for c in d), 'verdict': verdict}

if __name__ == '__main__':
    stage = sys.argv[1]
    fn = {'710': stage710, '711': stage711, '712': stage712, '713': stage713}[stage]
    res = fn()
    json.dump(res, open(f'results/round22_{stage}.json', 'w'), ensure_ascii=False, indent=1, default=str)
    print(stage, 'DONE', res['verdict'])
