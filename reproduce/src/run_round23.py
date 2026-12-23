#!/usr/bin/env python3
"""Round 23 (2026-12-21, iterations 714-717), continuing to pursue top-venue-grade
evidence, criteria frozen before execution.
Literature: DreamCoder/Stitch/LILO dictionary transfer depends on shared
subexpressions (known); this round's novelty is causal accounting: whether a
sparsity prior can replicate dictionary benefit without mining, whether the
marginal-benefit measure can predict in advance, and supplying discriminating
cells for usage selection.
714 formalizing the sparsity prior: 9 tasks (round21 k_ref/budget), fresh
 seeds 80000-80039.
 Modes: sparse_lambda weights exp(-lambda*form), lambda in {0,.25,.5,1,1.5};
 dict_bias = round22_711 multi-source dictionary x10; sparse_matched = 3
 sparsity-matched random sets x10; bias/free.
 Primary endpoint: the global best lambda (highest mean rate over the 9 tasks)
 has mean rate >= dict mean rate -0.05
  and >= sparse_matched mean rate -0.05 => PASS, the sparsity prior reaches
  dictionary level without mining;
  if dict - best_lambda >=0.15 => FAIL, content exceeds the sparsity prior;
  otherwise MIDDLE.
 Secondary: per-task best-lambda distribution, lambda-success-rate curve,
 effective pool entropy.
715 marginal-benefit calibrated prediction: fresh mining in the 81000 block,
 pilot in the 81200 block; after freezing measures for 45 pairs, transfer on
 fresh seeds 82000-82039, dict vs 3 sparsity-matched random sets (same design
 as 712).
 Prediction rule frozen using 712 as the calibration set: min(marginal,0.5)
 >=0.5 predicts PASS (712 accuracy 0.822,
  8 pairs predicted / 4 actual, calibration source declared; tested here with
  new mining and new seeds).
 Primary endpoint: accuracy >=0.80 and > majority class and predicted PASS >=4
 and counterexamples >=4 => PASS for the predictor;
 Spearman(min(marg,0.5), specificity) >=0.70 is secondary. Actual PASS =
 specificity>=0.20 and CI lower bound >0.
716 supplying discriminating cells for usage selection: 12 cells where grammar
 does not contain the solution / weak cells (h3full k5, h4truncated k7,
 h4full alphabet {-1,1} k9, h4negacyclic k9 ternary grammar; budgets
 2000/4000/8000).
 Probe with 20 seeds in the 83000 block to select grammar/bias/free; formal
 runs on 40 fresh seeds in the 83100 block.
 PASS iff discriminating cells (best - second-best >=0.15) >=4, hits >=3/4 of
 discriminating cells, and non-grammar selections >=2.
717 coordinate-permutation control (the strongest content-vs-sparsity
 control): round22_711 multi-source dictionaries, 9 tasks,
 fresh seeds 84000-84039, dict vs 3 coordinate-permuted dictionaries (same
 form/nonunit distribution, alignment destroyed;
 matrix family permutes the u/v coordinate axes) vs sparse_matched.
 Primary endpoint: dict - permutation mean specificity >=0.20 and CI lower
 bound >0 => PASS, content exceeds sparsity;
  <0.10 => FAIL, sparsity/distribution explains it; otherwise MIDDLE.
Seeds 80000-84999 fresh. Negative results go in the main text. Prior accounting
as in round22; the lambda scan / permutation are this round's design."""
import sys, os, random, json, statistics, math, itertools
from collections import Counter
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_round21 import task_data, mine, spearman, POLY_CAND
from run_round22 import sparse_matched, greedy_resid
from run_round20 import boot_lo
from run_round19 import make_pool, FULL4

def evo_w(args):
    name, k, seed, budget, weights = args
    prods, OUT, form, nonunit, T = task_data(name)
    P = len(prods); rng = np.random.default_rng(seed); popn, elite = 40, 8
    w = np.array(weights, float); cum = np.cumsum(w / w.sum())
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
        if (resid < 1e-9).any(): return 1, nodes
        if nodes >= budget: return 0, budget
        elites = pop[np.argsort(fit)[:elite]]
        children = elites[rng.integers(0, elite, popn-elite)].copy()
        for i in range(len(children)):
            for _ in range(int(rng.choice([1, 1, 2]))):
                children[i, rng.integers(0, k)] = samp(1)[0]
        pop = np.vstack([elites, children]); fit, resid = fitbatch(pop); nodes += popn

def run_w(name, k, seeds, budget, weights):
    args = [(name, k, s, budget, tuple(weights)) for s in seeds]
    with Pool(4) as p: res = p.map(evo_w, args)
    return {'rate': statistics.mean([r[0] for r in res]),
            'per_seed': [r[0] for r in res], 'nodes': [r[1] for r in res]}

def dict_weights(name, dict_idx, mult=10.0):
    P = len(task_data(name)[0]); w = np.ones(P)
    if len(dict_idx): w[list(dict_idx)] *= mult
    return w

def multi_dicts():
    s = json.load(open('results/round22_711.json'))
    return {p['test']: p for p in s['pairs'] if p['multi']}

def stage714():
    md = multi_dicts(); rows = []
    for name, p in md.items():
        prods, OUT, form, nonunit, T = task_data(name)
        row = {'task': name, 'k_ref': p['k_ref'], 'budget': p['budget']}
        for lam in (0, .25, .5, 1, 1.5):
            w = np.exp(-lam * form)
            c = run_w(name, p['k_ref'], range(80000, 80040), p['budget'], w)
            row[f'lambda_{lam}'] = c['rate']
            q = w / w.sum(); row[f'effpool_{lam}'] = float(np.exp(-(q*np.log(q+1e-300)).sum()))
        row['dict'] = run_w(name, p['k_ref'], range(80000, 80040), p['budget'],
                            dict_weights(name, p['dict_idx']))['rate']
        sparse = [sparse_matched(name, p['dict_idx'], 9700+r) for r in range(3)]
        row['sparse_matched'] = statistics.mean([
            run_w(name, p['k_ref'], range(80000, 80040), p['budget'],
                  dict_weights(name, sd))['rate'] for sd in sparse])
        row['bias'] = run_w(name, p['k_ref'], range(80000, 80040), p['budget'],
                            np.exp(-nonunit))['rate']
        rows.append(row); print('714', row, flush=True)
    means = {lam: statistics.mean([r[f'lambda_{lam}'] for r in rows])
             for lam in (0, .25, .5, 1, 1.5)}
    best_lam = max(means, key=means.get)
    dict_m = statistics.mean([r['dict'] for r in rows])
    sparse_m = statistics.mean([r['sparse_matched'] for r in rows])
    verdict = ('PASS sparsity prior without mining'
               if means[best_lam] >= dict_m - 0.05 and means[best_lam] >= sparse_m - 0.05
               else 'FAIL content beyond sparsity prior' if dict_m - means[best_lam] >= 0.15
               else 'MIDDLE')
    return {'rows': rows, 'lambda_means': {str(k): v for k, v in means.items()},
            'best_lambda': best_lam, 'dict_mean': dict_m, 'sparse_mean': sparse_m,
            'bias_mean': statistics.mean([r['bias'] for r in rows]), 'verdict': verdict}

def stage715():
    tasks = json.load(open('results/round21_706.json'))['tasks']
    counters = {}
    for i, name in enumerate(tasks):
        cnt, ns, nodes = mine(name, tasks[name]['k_ref'], 81000 + i*100)
        counters[name] = cnt; print('715 mined', name, ns, flush=True)
    pairs = []
    for fam in ('poly', 'matrix'):
        names = [n for n in tasks if tasks[n]['family'] == fam]
        for X in names:
            sources = [(S, counters[S]) for S in names if S != X]
            multi = Counter()
            for S in names:
                if S != X: multi.update(counters[S])
            sources.append(('multi', multi))
            for S, cnt in sources:
                Dlist = [x for x, _ in cnt.most_common(40)]
                k = tasks[X]['k_ref']
                sparse = [sparse_matched(X, Dlist, 9800 + len(pairs)*10 + r) for r in range(3)]
                rd = greedy_resid(X, Dlist, k)
                rs = statistics.mean([greedy_resid(X, sd, k) for sd in sparse])
                marg = -math.log10((rd + 1e-12) / (rs + 1e-12))
                pairs.append({'source': S, 'test': X, 'family': fam, 'dict_idx': Dlist,
                              'marginal_measure': marg, 'marg_capped': min(marg, 0.5),
                              'pred_pass': bool(min(marg, 0.5) >= 0.5),
                              'budget': tasks[X]['budget'], 'k_ref': k,
                              'multi': S == 'multi'})
    json.dump({'pairs': pairs, 'verdict': 'PREDICTIONS FROZEN'},
              open('results/round23_715_frozen.json', 'w'), ensure_ascii=False, indent=1)
    print('715 predictions frozen', sum(p['pred_pass'] for p in pairs), flush=True)
    out = []
    for pi, p in enumerate(pairs):
        X = p['test']; seeds = range(82000, 82040)
        cell = run_w(X, p['k_ref'], seeds, p['budget'], dict_weights(X, p['dict_idx']))
        sparse = [sparse_matched(X, p['dict_idx'], 9900 + pi*10 + r) for r in range(3)]
        rcs = [run_w(X, p['k_ref'], seeds, p['budget'], dict_weights(X, sd)) for sd in sparse]
        rand_rate = statistics.mean([c['rate'] for c in rcs])
        rand_ps = [round(statistics.mean([c['per_seed'][i] for c in rcs])) for i in range(40)]
        spec = cell['rate'] - rand_rate; lo = boot_lo(cell['per_seed'], rand_ps)
        actual = bool(spec >= 0.20 and lo > 0)
        out.append({kk: vv for kk, vv in p.items() if kk != 'dict_idx'} | {
            'dict_rate': cell['rate'], 'sparse_rate': rand_rate, 'specificity': spec,
            'ci_lo': lo, 'actual_pass': actual, 'correct': bool(actual == p['pred_pass'])})
        print('715', p['source'], '->', X, 'marg', round(p['marg_capped'], 3),
              'spec', round(spec, 3), 'pred', p['pred_pass'], 'actual', actual, flush=True)
    acc = statistics.mean([o['correct'] for o in out])
    npass = sum(o['actual_pass'] for o in out)
    maj = max(npass, len(out)-npass) / len(out)
    npred = sum(o['pred_pass'] for o in out)
    sp = spearman([o['marg_capped'] for o in out], [o['specificity'] for o in out])
    verdict = ('PASS predictive marginal measure'
               if acc >= 0.80 and acc > maj and npred >= 4 and len(out)-npred >= 4
               else 'FAIL predictive marginal measure')
    return {'pairs': out, 'accuracy': acc, 'majority_accuracy': maj,
            'n_actual_pass': npass, 'n_pred_pass': npred, 'spearman_marg_capped': sp,
            'verdict': verdict}

# 716 generic poly evo (grammar alphabets)
def evo_g(args):
    h, k, seed, budget, mode, target_name, grammar_alpha = args
    alpha = grammar_alpha if mode == 'grammar' else FULL4
    prods, OUT, form, nonunit = make_pool(h, alpha)
    if target_name == 'full':
        T = np.array([[1.0 if i+j == t else 0 for t in range(2*h-1)]
                      for i in range(h) for j in range(h)])
    elif target_name == 'truncated':
        T = np.zeros((16, 4))
        for i in range(4):
            for j in range(4):
                if i+j < 4: T[i*4+j, i+j] = 1.0
    else:
        T = np.zeros((16, 4))
        for i in range(4):
            for j in range(4):
                T[i*4+j, (i+j) % 4] = 1.0 if i+j < 4 else -1.0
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

def rate_g(h, k, seeds, budget, mode, tgt, ga):
    args = [(h, k, s, budget, mode, tgt, ga) for s in seeds]
    with Pool(4) as p: res = p.map(evo_g, args)
    return statistics.mean(res)

def stage716():
    bases = [('h3full', 3, 5, 'full', (-1, 0, 1)),
             ('h4truncated', 4, 7, 'truncated', (-1, 0, 1)),
             ('h4full_nozero', 4, 9, 'full', (-1, 1)),
             ('h4negacyclic', 4, 9, 'negacyclic', (-1, 0, 1))]
    cells = []
    for name, h, k, tgt, ga in bases:
        for budget in (2000, 4000, 8000):
            probe = {m: rate_g(h, k, range(83000, 83020), budget, m, tgt, ga)
                     for m in ('grammar', 'bias', 'free')}
            chosen = max(probe, key=probe.get)
            formal = {m: rate_g(h, k, range(83100, 83140), budget, m, tgt, ga)
                      for m in ('grammar', 'bias', 'free')}
            best = max(formal, key=formal.get)
            srt = sorted(formal.values(), reverse=True)
            disc = bool(srt[0] - srt[1] >= 0.15)
            cells.append({'task': name, 'k': k, 'budget': budget, 'probe': probe,
                          'chosen': chosen, 'formal': formal, 'best': best,
                          'discriminative': disc, 'hit': bool(chosen == best)})
            print('716', name, budget, probe, chosen, formal, best, disc, flush=True)
    d = [c for c in cells if c['discriminative']]
    verdict = ('PASS usage selection supply'
               if len(d) >= 4 and sum(c['hit'] for c in d) >= math.ceil(3*len(d)/4)
               and sum(c['chosen'] != 'grammar' for c in d) >= 2
               else 'FAIL/INDETERMINATE usage selection supply')
    return {'cells': cells, 'n_discriminative': len(d),
            'n_hit_discriminative': sum(c['hit'] for c in d), 'verdict': verdict}

def permuted_dict(name, dict_idx, seed):
    prods, OUT, form, nonunit, T = task_data(name)
    rng = random.Random(seed); out = []
    if name in POLY_CAND:
        perm = list(range(4)); rng.shuffle(perm)
        index = {}
        for i, u in enumerate(prods):
            key = tuple(u[a]*u[b] for a in range(4) for b in range(4))
            index.setdefault(key, i)
        for d in dict_idx:
            u = prods[d]; v = tuple(u[perm[i]] for i in range(4))
            key = tuple(v[a]*v[b] for a in range(4) for b in range(4))
            out.append(index[key])
    else:
        perm = list(range(4)); rng.shuffle(perm)
        index = {p: i for i, p in enumerate(prods)}
        def canon(v):
            v = list(v)
            for x in v:
                if x:
                    if x < 0: v = [-y for y in v]
                    break
            return tuple(v)
        for d in dict_idx:
            u, v = prods[d]
            out.append(index[(canon([u[perm[i]] for i in range(4)]),
                              canon([v[perm[i]] for i in range(4)]))])
    return sorted(set(out))

def stage717():
    md = multi_dicts(); rows = []; all_dict = []; all_perm = []
    for name, p in md.items():
        seeds = range(84000, 84040)
        cell = run_w(name, p['k_ref'], seeds, p['budget'], dict_weights(name, p['dict_idx']))
        perms = [permuted_dict(name, p['dict_idx'], 10000+r) for r in range(3)]
        pcs = [run_w(name, p['k_ref'], seeds, p['budget'], dict_weights(name, pd))
               for pd in perms]
        perm_rate = statistics.mean([c['rate'] for c in pcs])
        perm_ps = [round(statistics.mean([c['per_seed'][i] for c in pcs])) for i in range(40)]
        spec = cell['rate'] - perm_rate; lo = boot_lo(cell['per_seed'], perm_ps)
        rows.append({'task': name, 'dict_rate': cell['rate'], 'perm_rate': perm_rate,
                     'spec_perm': spec, 'ci_lo': lo, 'perm_sizes': [len(x) for x in perms]})
        all_dict += cell['per_seed']; all_perm += perm_ps
        print('717', name, cell['rate'], round(perm_rate, 3), round(spec, 3), flush=True)
    mean_spec = statistics.mean([r['spec_perm'] for r in rows])
    lo = boot_lo(all_dict, all_perm)
    verdict = ('PASS content beyond sparsity' if mean_spec >= 0.20 and lo > 0
               else 'FAIL sparsity/distribution explains' if mean_spec < 0.10 else 'MIDDLE')
    return {'rows': rows, 'mean_spec_perm': mean_spec, 'pooled_ci_lo': lo, 'verdict': verdict}

if __name__ == '__main__':
    stage = sys.argv[1]
    fn = {'714': stage714, '715': stage715, '716': stage716, '717': stage717}[stage]
    res = fn()
    json.dump(res, open(f'results/round23_{stage}.json', 'w'), ensure_ascii=False, indent=1, default=str)
    print(stage, 'DONE', res['verdict'])
