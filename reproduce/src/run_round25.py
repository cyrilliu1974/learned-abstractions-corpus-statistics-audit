#!/usr/bin/env python3
"""Round 25 (2026-12-21, iterations 722-724), continuing to pursue external
validity / obscure problems / total cost, criteria frozen.
722 obscure problem h5cyclic: k in {7,8,9}, fresh seeds 89000-89039, budget
 20000,
 evo combined prior (a0.5,b1.5) vs anneal single chain with the same prior and
 the same fitness vs evo free.
 Primary endpoint: at k=8, anneal or evo combined rate >=0.50 => PASS, the
 obscure problem is reachable;
 k=9 all <0.10 and k=8 <0.50 => FAIL; otherwise MIDDLE. The k lower bound is
 declared not a certificate.
723 prior vs grammar total cost: 6 poly tasks, fresh seeds 89500-89539, task
 budgets as in round21,
 grammar ternary hard constraint vs combined prior vs dict_bias, cost per
 success = sum(nodes)/sum(successes).
 Primary endpoint: combined cost <= grammar on >=4/6 tasks => PASS, the prior
 beats the hard constraint on cost;
 <=2/6 FAIL; otherwise MIDDLE. Grammar is expected to win on tasks where the
 grammar pool contains the solution; report item by item.
724 graded-null external validity (addition-chain): coevolve lam=0.5, 20 fresh
 seeds 90000-90019,
 conditions mined / random_unif (plain) / random_marg (marginal-matched) /
 frozen empty dictionary.
 Primary endpoint: mean_cost ladder mined<random_marg<random_unif and
 mined<empty dictionary
  => PASS, graded-null replication across environments; any reversal is FAIL,
  reported item by item. Paired-difference CI by bootstrap.
Seeds 89000-90999 fresh. Negative results go in the main text."""
import sys, os, json, statistics, math, random
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_round19 import make_pool
from run_round24 import h5_target
from run_round23 import run_w, dict_weights, multi_dicts
from run_round21 import task_data
from causal import AddChainEnv, coevolve

def evo_anneal_h5(args):
    k, seed, budget, mode = args
    prods, OUT, form, nonunit = make_pool(5, (-2, -1, 0, 1, 2))
    T = h5_target('cyclic'); P = len(prods)
    rng = np.random.default_rng(seed)
    w = np.ones(P) if mode == 'free' else np.exp(-0.5*form - 1.5*nonunit)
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
    if mode == 'anneal':
        cur = samp(k); fit, resid = fitbatch(cur[None, :])
        curfit, nodes = float(fit[0]), 1
        if resid[0] < 1e-9: return 1
        while nodes < budget:
            cand = cur.copy()
            for _ in range(int(rng.choice([1, 1, 2]))):
                cand[rng.integers(0, k)] = samp(1)[0]
            f2, r2 = fitbatch(cand[None, :]); nodes += 1
            temp = 2.0*(1-nodes/budget) + 0.01
            if f2[0] <= curfit or rng.random() < math.exp(-(f2[0]-curfit)/temp):
                cur, curfit = cand, float(f2[0])
                if r2[0] < 1e-9: return 1
        return 0
    popn, elite = 40, 8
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

def stage722():
    rows = []
    for k in (7, 8, 9):
        row = {'k': k}
        for mode in ('combined', 'anneal', 'free'):
            args = [(k, s, 20000, mode) for s in range(89000, 89040)]
            with Pool(4) as p: res = p.map(evo_anneal_h5, args)
            row[mode] = statistics.mean(res)
        rows.append(row); print('722', row, flush=True)
    k8 = rows[1]; k9 = rows[2]
    verdict = ('PASS cold h5cyclic reachable' if max(k8['combined'], k8['anneal']) >= 0.50
               else 'FAIL cold h5cyclic' if max(k9.values()) < 0.10 and max(k8['combined'], k8['anneal']) < 0.50
               else 'MIDDLE cold h5cyclic')
    return {'rows': rows, 'verdict': verdict}

def evo_nodes(args):
    name, k, seed, budget, mode = args
    if mode == 'grammar':
        prods, OUT, form, nonunit, T = task_data(name, grammar=True)
        w = np.ones(len(prods))
    else:
        prods, OUT, form, nonunit, T = task_data(name)
        w = np.exp(-0.5*form - 1.5*nonunit) if mode == 'combined' else None
    P = len(prods); rng = np.random.default_rng(seed); popn, elite = 40, 8
    cum = np.cumsum(w/w.sum()) if w is not None else None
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
        if (resid < 1e-9).any(): return 1, nodes
        if nodes >= budget: return 0, budget
        elites = pop[np.argsort(fit)[:elite]]
        children = elites[rng.integers(0, elite, popn-elite)].copy()
        for i in range(len(children)):
            for _ in range(int(rng.choice([1, 1, 2]))):
                children[i, rng.integers(0, k)] = samp(1)[0]
        pop = np.vstack([elites, children]); fit, resid = fitbatch(pop); nodes += popn

def stage723():
    md = multi_dicts(); rows = []; wins = 0
    for name, p in md.items():
        if name.startswith('mat'): continue
        row = {'task': name}
        for mode in ('grammar', 'combined'):
            args = [(name, p['k_ref'], s, p['budget'], mode) for s in range(89500, 89540)]
            with Pool(4) as pool: res = pool.map(evo_nodes, args)
            succ = sum(r[0] for r in res)
            row[mode + '_rate'] = succ/40
            row[mode + '_cost'] = sum(r[1] for r in res)/succ if succ else None
        cell = run_w(name, p['k_ref'], range(89500, 89540), p['budget'],
                     dict_weights(name, p['dict_idx']))
        succ = sum(cell['per_seed'])
        row['dict_rate'] = cell['rate']
        row['dict_cost'] = sum(cell['nodes'])/succ if succ else None
        win = bool(row['combined_cost'] is not None and
                   (row['grammar_cost'] is None or row['combined_cost'] <= row['grammar_cost']))
        row['combined_win'] = win; wins += win
        rows.append(row); print('723', row, flush=True)
    verdict = ('PASS prior cost beats grammar' if wins >= 4
               else 'FAIL prior cost beats grammar' if wins <= 2 else 'MIDDLE prior cost')
    return {'rows': rows, 'combined_wins': wins, 'verdict': verdict}

def coevolve_one(args):
    cond, seed = args
    env = AddChainEnv()
    if cond == 'empty':
        r = coevolve(env, 0.5, seed=seed, frozen_tokens=[])
    elif cond == 'mined':
        r = coevolve(env, 0.5, seed=seed, admission='mined')
    else:
        r = coevolve(env, 0.5, seed=seed, admission=cond)
    return cond, seed, r['train_eval']['mean_cost'], r['train_eval']['success']

def stage724():
    conds = ['mined', 'random_marg', 'random_unif', 'empty']
    args = [(c, s) for c in conds for s in range(90000, 90020)]
    with Pool(4) as p: res = p.map(coevolve_one, args)
    out = {}
    for c in conds:
        costs = [r[2] for r in res if r[0] == c]
        out[c] = {'mean_cost': statistics.mean(costs), 'costs': costs,
                  'success': statistics.mean([r[3] for r in res if r[0] == c])}
        print('724', c, out[c]['mean_cost'], flush=True)
    verdict = ('PASS graded null addchain'
               if out['mined']['mean_cost'] < out['random_marg']['mean_cost']
               < out['random_unif']['mean_cost']
               and out['mined']['mean_cost'] < out['empty']['mean_cost']
               else 'FAIL graded null addchain')
    return {'conditions': out, 'verdict': verdict}

if __name__ == '__main__':
    stage = sys.argv[1]
    fn = {'722': stage722, '723': stage723, '724': stage724}[stage]
    res = fn()
    json.dump(res, open(f'results/round25_{stage}.json', 'w'), ensure_ascii=False, indent=1, default=str)
    print(stage, 'DONE', res['verdict'])
