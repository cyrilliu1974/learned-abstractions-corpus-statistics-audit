#!/usr/bin/env python3
"""Round 24 (2026-12-21, iterations 718-721), continuing the attack, criteria
frozen before execution.
714: exp(-form) 0.581 beats the dictionary 0.408, but cyclic is all zeros and
 bias(nonunit) is 0.875;
 form sparsity and the coefficient alphabet are two priors. 716 usage
 selection has bidirectional discrimination 8/8 (a probe-rate selector).
718 two-dimensional prior: 9 tasks, fresh seeds 85000-85039, weights
 exp(-a*form-b*nonunit),
 a in {.5,1,1.5}, b in {0,.5,1,1.5}, 12 cells in total, plus dict/bias
 controls on the same seeds.
 Primary endpoint: global best (a,b) mean rate >=0.60 and >=dict+0.15 => PASS
 for the two-dimensional prior;
 secondary: best-cell rate on cyclic, per-task best-cell distribution.
719 extrapolation to a new task family: h=5 poly (full k13/truncated k11/
 cyclic k7/negacyclic k11,
 alphabet {-2..2} symmetric pool, k declared as a slack upper bound, not a
 certificate), fresh seeds 86000-86039, budget 8000.
 Modes: free / bias(nonunit) / sparse(exp(-form)) / combined with the 718 best
 (a,b, frozen after 718 by reading its JSON).
 Primary endpoint: combined mean rate >=free+0.20 and >= each of the bias and
 sparse means => PASS for extrapolation;
 combined<=free+0.05 => FAIL; otherwise MIDDLE.
720 cheap-feature usage selection: 716's 12 cells + new cells (h3full k6,
 h4cyclic k5, h4full k9 ternary,
 budgets 2000/4000/8000, 9 cells), 21 cells in total, formal fresh seeds
 87000-87039.
 Features (without running search): grammar-pool greedy k-form residual gr,
 bias-pool greedy residual br.
 Frozen rule: gr<1e-9 predicts grammar, otherwise bias (free is never
 selected, declared).
 Primary endpoint: discriminating cells >=6, hits >=3/4, and grammar and bias
 each selected >=2 times => PASS for the feature selector.
721 graded-null synthesis: 9 tasks, multi-source dictionaries, fresh seeds
 88000-88039, four controls on the same seeds:
 3 plain random sets / 3 sparse-matched sets / 3 coordinate-permutation sets /
 exp(-form) prior rate.
 Primary endpoint: specificity ladder monotone plain>=sparse>=perm and
 dict-exp(-form)<0
  => PASS, graded-null collapse + prior-beats-dictionary replication; if any
  part fails, FAIL with each part reported.
Seeds 85000-88999 fresh. Negative results go in the main text. Prior accounting
as in round23."""
import sys, os, random, json, statistics, math, itertools
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_round21 import task_data, POLY_CAND
from run_round22 import sparse_matched
from run_round23 import run_w, dict_weights, multi_dicts, permuted_dict
from run_round19 import FULL4
from run_round19 import make_pool

def stage718():
    md = multi_dicts(); rows = []
    grid = [(a, b) for a in (.5, 1, 1.5) for b in (0, .5, 1, 1.5)]
    for name, p in md.items():
        prods, OUT, form, nonunit, T = task_data(name)
        row = {'task': name}
        for a, b in grid:
            row[f'a{a}_b{b}'] = run_w(name, p['k_ref'], range(85000, 85040),
                                       p['budget'], np.exp(-a*form - b*nonunit))['rate']
        row['dict'] = run_w(name, p['k_ref'], range(85000, 85040), p['budget'],
                            dict_weights(name, p['dict_idx']))['rate']
        rows.append(row); print('718', row, flush=True)
    means = {f'a{a}_b{b}': statistics.mean([r[f'a{a}_b{b}'] for r in rows]) for a, b in grid}
    best = max(means, key=means.get)
    ba, bb = [float(x[1:]) for x in best.split('_')]
    dict_m = statistics.mean([r['dict'] for r in rows])
    verdict = ('PASS two-dim prior' if means[best] >= 0.60 and means[best] >= dict_m + 0.15
               else 'FAIL two-dim prior')
    return {'rows': rows, 'grid_means': means, 'best': best, 'best_a': ba, 'best_b': bb,
            'best_mean': means[best], 'dict_mean': dict_m, 'verdict': verdict}

# 719 h5 generic
def h5_target(name):
    h = 5
    if name == 'full':
        return np.array([[1.0 if i+j == t else 0 for t in range(2*h-1)]
                         for i in range(h) for j in range(h)])
    T = np.zeros((h*h, h))
    for i in range(h):
        for j in range(h):
            if name == 'truncated':
                if i+j < h: T[i*h+j, i+j] = 1.0
            elif name == 'cyclic': T[i*h+j, (i+j) % h] = 1.0
            else: T[i*h+j, (i+j) % h] = 1.0 if i+j < h else -1.0
    return T

def evo_h5(args):
    name, k, seed, budget, mode, ba, bb = args
    prods, OUT, form, nonunit = make_pool(5, (-2, -1, 0, 1, 2))
    T = h5_target(name); P = len(prods)
    rng = np.random.default_rng(seed); popn, elite = 40, 8
    if mode == 'free': w = np.ones(P)
    elif mode == 'bias': w = np.exp(-nonunit)
    elif mode == 'sparse': w = np.exp(-form)
    else: w = np.exp(-ba*form - bb*nonunit)
    cum = np.cumsum(w/w.sum())
    def samp(n): return np.searchsorted(cum, rng.random(n))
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

def stage719():
    s = json.load(open('results/round24_718.json')); ba, bb = s['best_a'], s['best_b']
    tasks = {'full': 13, 'truncated': 11, 'cyclic': 7, 'negacyclic': 11}
    rows = []
    for name, k in tasks.items():
        row = {'task': 'h5' + name, 'k': k}
        for mode in ('free', 'bias', 'sparse', 'combined'):
            args = [(name, k, seed, 8000, mode, ba, bb) for seed in range(86000, 86040)]
            with Pool(4) as p: res = p.map(evo_h5, args)
            row[mode] = statistics.mean(res)
        rows.append(row); print('719', row, flush=True)
    means = {m: statistics.mean([r[m] for r in rows]) for m in ('free', 'bias', 'sparse', 'combined')}
    verdict = ('PASS prior extrapolation h5'
               if means['combined'] >= means['free'] + 0.20
               and means['combined'] >= means['bias'] and means['combined'] >= means['sparse']
               else 'FAIL prior extrapolation h5' if means['combined'] <= means['free'] + 0.05
               else 'MIDDLE prior extrapolation h5')
    return {'rows': rows, 'means': means, 'best_a': ba, 'best_b': bb, 'verdict': verdict}

def greedy_resid_pool(h, alpha, T, k):
    prods, OUT, form, nonunit = make_pool(h, alpha)
    sel = []
    for _ in range(min(k, len(prods))):  # deviation: pool<k crash fix 2026-12-21
        best, best_r = None, None
        for d in range(len(prods)):
            if d in sel: continue
            A = OUT[sel + [d]].T
            coef, *_ = np.linalg.lstsq(A, T, rcond=None)
            r = float(((A @ coef - T)**2).sum())
            if best_r is None or r < best_r: best, best_r = d, r
        sel.append(best)
    A = OUT[sel].T
    coef, *_ = np.linalg.lstsq(A, T, rcond=None)
    return float(((A @ coef - T)**2).sum())

def evo720(args):
    h,k,seed,budget,mode,tgt,ga=args
    alpha=ga if mode=='grammar' else FULL4
    prods,OUT,form,nonunit=make_pool(h,alpha)
    if tgt=='full':
        T=np.array([[1.0 if i+j==t else 0 for t in range(2*h-1)] for i in range(h) for j in range(h)])
    elif tgt=='truncated':
        T=np.zeros((16,4))
        for i in range(4):
            for j in range(4):
                if i+j<4: T[i*4+j,i+j]=1.0
    elif tgt=='cyclic':
        T=np.zeros((16,4))
        for i in range(4):
            for j in range(4): T[i*4+j,(i+j)%4]=1.0
    else:
        T=np.zeros((16,4))
        for i in range(4):
            for j in range(4): T[i*4+j,(i+j)%4]=1.0 if i+j<4 else -1.0
    P=len(prods); rng=np.random.default_rng(seed); popn,elite=40,8; cum=None
    if mode=='bias':
        w=np.exp(-nonunit); cum=np.cumsum(w/w.sum())
    def samp(n):
        return np.searchsorted(cum,rng.random(n)) if cum is not None else rng.integers(0,P,n)
    def fitbatch(pop):
        A=np.transpose(OUT[pop],(0,2,1)); G=np.matmul(np.transpose(A,(0,2,1)),A)
        B=np.matmul(np.transpose(A,(0,2,1)),np.broadcast_to(T,(len(pop),OUT.shape[1],T.shape[1])))
        coef=np.matmul(np.linalg.pinv(G),B); R=np.matmul(A,coef)-T
        resid=(R**2).sum(axis=(1,2)); return 100*resid+form[pop].sum(axis=1),resid
    pop=samp(popn*k).reshape(popn,k); fit,resid=fitbatch(pop); nodes=popn
    while True:
        if (resid<1e-9).any(): return 1
        if nodes>=budget: return 0
        elites=pop[np.argsort(fit)[:elite]]
        children=elites[rng.integers(0,elite,popn-elite)].copy()
        for i in range(len(children)):
            for _ in range(int(rng.choice([1,1,2]))):
                children[i,rng.integers(0,k)]=samp(1)[0]
        pop=np.vstack([elites,children]); fit,resid=fitbatch(pop); nodes+=popn

def rate720(h,k,seeds,budget,mode,tgt,ga):
    args=[(h,k,s,budget,mode,tgt,ga) for s in seeds]
    with Pool(4) as p: res=p.map(evo720,args)
    return statistics.mean(res)


def stage720():
    bases = [('h3full', 3, 5, 'full', (-1, 0, 1)),
             ('h4truncated', 4, 7, 'truncated', (-1, 0, 1)),
             ('h4full_nozero', 4, 9, 'full', (-1, 1)),
             ('h4negacyclic', 4, 9, 'negacyclic', (-1, 0, 1)),
             ('h3full_k6', 3, 6, 'full', (-1, 0, 1)),
             ('h4cyclic', 4, 5, 'cyclic', (-1, 0, 1)),
             ('h4full', 4, 9, 'full', (-1, 0, 1))]
    cells = []
    for name, h, k, tgt, ga in bases:
        # target matrix
        if tgt == 'full':
            T = np.array([[1.0 if i+j == t else 0 for t in range(2*h-1)]
                          for i in range(h) for j in range(h)])
        elif tgt == 'truncated':
            T = np.zeros((16, 4))
            for i in range(4):
                for j in range(4):
                    if i+j < 4: T[i*4+j, i+j] = 1.0
        elif tgt == 'cyclic':
            T = np.zeros((16, 4))
            for i in range(4):
                for j in range(4): T[i*4+j, (i+j) % 4] = 1.0
        else:
            T = np.zeros((16, 4))
            for i in range(4):
                for j in range(4):
                    T[i*4+j, (i+j) % 4] = 1.0 if i+j < 4 else -1.0
        gr = greedy_resid_pool(h, ga, T, k)
        chosen = 'grammar' if gr < 1e-9 else 'bias'
        for budget in (2000, 4000, 8000):
            formal = {m: rate720(h, k, range(87500, 87540), budget, m, tgt, ga)  # deviation: fresh seeds after crash
                      for m in ('grammar', 'bias', 'free')}
            best = max(formal, key=formal.get)
            srt = sorted(formal.values(), reverse=True)
            disc = bool(srt[0] - srt[1] >= 0.15)
            cells.append({'task': name, 'k': k, 'budget': budget, 'grammar_greedy_resid': gr,
                          'chosen': chosen, 'formal': formal, 'best': best,
                          'discriminative': disc, 'hit': bool(chosen == best)})
            print('720', name, budget, 'gr', gr, chosen, formal, best, disc, flush=True)
    d = [c for c in cells if c['discriminative']]
    verdict = ('PASS feature usage selector'
               if len(d) >= 6 and sum(c['hit'] for c in d) >= math.ceil(3*len(d)/4)
               and sum(c['chosen'] == 'grammar' for c in d) >= 2
               and sum(c['chosen'] == 'bias' for c in d) >= 2
               else 'FAIL/INDETERMINATE feature usage selector')
    return {'cells': cells, 'n_discriminative': len(d),
            'n_hit_discriminative': sum(c['hit'] for c in d), 'verdict': verdict}

def stage721():
    md = multi_dicts(); rows = []
    for name, p in md.items():
        seeds = range(88000, 88040)
        prods, OUT, form, nonunit, T = task_data(name)
        cell = run_w(name, p['k_ref'], seeds, p['budget'], dict_weights(name, p['dict_idx']))
        P = len(prods)
        plain = [random.Random(11000+r).sample(range(P), 40) for r in range(3)]
        sparse = [sparse_matched(name, p['dict_idx'], 11100+r) for r in range(3)]
        perms = [permuted_dict(name, p['dict_idx'], 11200+r) for r in range(3)]
        def mean_rate(dicts):
            return statistics.mean([run_w(name, p['k_ref'], seeds, p['budget'],
                                          dict_weights(name, d))['rate'] for d in dicts])
        pr, sr, pmr = mean_rate(plain), mean_rate(sparse), mean_rate(perms)
        lam = run_w(name, p['k_ref'], seeds, p['budget'], np.exp(-form))['rate']
        rows.append({'task': name, 'dict': cell['rate'], 'plain': pr, 'sparse': sr,
                     'perm': pmr, 'lambda1': lam,
                     'spec_plain': cell['rate']-pr, 'spec_sparse': cell['rate']-sr,
                     'spec_perm': cell['rate']-pmr, 'dict_minus_lambda': cell['rate']-lam})
        print('721', rows[-1], flush=True)
    m = {k: statistics.mean([r[k] for r in rows])
         for k in ('spec_plain', 'spec_sparse', 'spec_perm', 'dict_minus_lambda', 'dict', 'lambda1')}
    verdict = ('PASS graded null ladder'
               if m['spec_plain'] >= m['spec_sparse'] >= m['spec_perm']
               and m['dict_minus_lambda'] < 0 else 'FAIL graded null ladder')
    return {'rows': rows, 'means': m, 'verdict': verdict}

if __name__ == '__main__':
    stage = sys.argv[1]
    fn = {'718': stage718, '719': stage719, '720': stage720, '721': stage721}[stage]
    res = fn()
    json.dump(res, open(f'results/round24_{stage}.json', 'w'), ensure_ascii=False, indent=1, default=str)
    print(stage, 'DONE', res['verdict'])
