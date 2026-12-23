#!/usr/bin/env python3
"""Round28 stages 735-739. Prereg ROUND28_PREREG.md. Run from project root."""
import sys, os, json, random, statistics, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from collections import Counter
from multiprocessing import Pool
from run_round21 import task_data, run_cell, spearman, POLY_CAND
from run_round22 import sparse_matched
from run_round23 import run_w, dict_weights, multi_dicts, permuted_dict
from run_round27 import boot_ci

def stratified(name, dict_idx, seed, keyfn):
    prods, OUT, form, nonunit, T = task_data(name)
    rng = random.Random(seed); used = set(); out = []
    strata = {}
    for i in range(len(prods)):
        strata.setdefault(keyfn(form[i], nonunit[i]), []).append(i)
    for d in dict_idx:
        key = keyfn(form[d], nonunit[d])
        cand = [i for i in strata.get(key, []) if i not in used]
        if not cand:
            keys = sorted(strata, key=lambda kk: sum(abs(a-b) for a, b in zip(
                kk if isinstance(kk, tuple) else (kk,), key if isinstance(key, tuple) else (key,))))
            for kk in keys:
                cand = [i for i in strata[kk] if i not in used]
                if cand: break
        pick = rng.choice(cand); used.add(pick); out.append(pick)
    return out

def perm_shift(name, dict_idx, shift):
    prods, OUT, form, nonunit, T = task_data(name)
    out = []
    if name in POLY_CAND:
        perm = [(i + shift) % 4 for i in range(4)]
        index = {}
        for i, u in enumerate(prods):
            key = tuple(u[a]*u[b] for a in range(4) for b in range(4))
            index.setdefault(key, i)
        for d in dict_idx:
            u = prods[d]; v = tuple(u[perm[i]] for i in range(4))
            key = tuple(v[a]*v[b] for a in range(4) for b in range(4))
            out.append(index[key])
    else:
        perm = [(i + shift) % 4 for i in range(4)]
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

def mean_cell(name, k, seeds, budget, dicts):
    cs = [run_w(name, k, seeds, budget, dict_weights(name, d)) for d in dicts]
    ps = [statistics.mean([c['per_seed'][i] for c in cs]) for i in range(len(list(seeds)))]
    return statistics.mean([c['rate'] for c in cs]), ps

def stage735():
    md = multi_dicts(); pred = {}
    for name, p in md.items():
        prods, OUT, form, nonunit, T = task_data(name)
        gap = float(np.mean(form) - np.mean(form[p['dict_idx']]))
        pred[name] = {'form_gap': gap, 'pool_mean_form': float(np.mean(form)),
                      'dict_mean_form': float(np.mean(form[p['dict_idx']]))}
        print('735', name, round(gap, 3), flush=True)
    return {'predictor': pred, 'verdict': 'PREDICTOR FROZEN before 736'}

def stage736():
    md = multi_dicts(); rows = []
    for name, p in md.items():
        seeds = list(range(95000, 95040))
        prods, OUT, form, nonunit, T = task_data(name); P = len(prods)
        cell = run_w(name, p['k_ref'], seeds, p['budget'], dict_weights(name, p['dict_idx']))
        conds = {
            'plain': [random.Random(31000+r).sample(range(P), 40) for r in range(3)],
            'sparse': [sparse_matched(name, p['dict_idx'], 31100+r) for r in range(3)],
            'sparse_altA_formonly': [stratified(name, p['dict_idx'], 31200+r, lambda f, n: f) for r in range(3)],
            'sparse_altB_nonunitonly': [stratified(name, p['dict_idx'], 31300+r, lambda f, n: n) for r in range(3)],
            'perm': [permuted_dict(name, p['dict_idx'], 31400+r) for r in range(3)],
            'perm_alt_shift': [perm_shift(name, p['dict_idx'], s) for s in (1, 2, 3)],
        }
        row = {'task': name, 'dict_rate': cell['rate'], 'dict_per_seed': cell['per_seed']}
        for label, dicts in conds.items():
            rate, ps = mean_cell(name, p['k_ref'], seeds, p['budget'], dicts)
            diffs = [cell['per_seed'][i] - ps[i] for i in range(40)]
            row[label+'_rate'] = rate; row[label+'_per_seed'] = ps
            row['spec_'+label] = statistics.mean(diffs)
            row['spec_'+label+'_ci95'] = boot_ci(diffs)
        rows.append(row)
        print('736', name, {k: round(row[k], 3) for k in row if k.startswith('spec_') and 'ci' not in k}, flush=True)
    hier = {}
    for label in ('plain', 'sparse', 'sparse_altA_formonly', 'sparse_altB_nonunitonly', 'perm', 'perm_alt_shift'):
        vals = [r['spec_'+label] for r in rows]
        hier[label] = {'mean': statistics.mean(vals), 'task_bootstrap_ci95': boot_ci(vals, seed=555)}
    sp = hier['plain']['mean']
    collapse = {lab: (sp - hier[lab]['mean'])/sp if sp else None
                for lab in ('sparse', 'sparse_altA_formonly', 'sparse_altB_nonunitonly')}
    perm_diff = abs(hier['perm_alt_shift']['mean'] - hier['perm']['mean'])
    verdict = ('PASS definition robustness'
               if collapse['sparse_altA_formonly'] >= 0.40 and collapse['sparse_altB_nonunitonly'] >= 0.40
               and perm_diff <= 0.10 else 'FAIL definition sensitive')
    return {'rows': rows, 'hierarchical': hier, 'collapse_fraction': collapse,
            'perm_alt_abs_diff': perm_diff, 'verdict': verdict}

def mine_sols(name, kref, seed0):
    sols = []
    for dk in (1, 2):
        cell, res = run_cell(name, kref+dk, range(seed0, seed0+20), 8000, 'bias')
        for ok, n, sol in res:
            if ok and sol: sols.append(sorted(set(sol)))
    return sols

def stage737():
    tasks = json.load(open('results/round21_706.json'))['tasks']
    sols_by = {}
    for i, name in enumerate(tasks):
        sols_by[name] = mine_sols(name, tasks[name]['k_ref'], 96000 + i*100)
        print('737 mined', name, len(sols_by[name]), flush=True)
    rows = []
    for name, p in tasks.items():
        fam = [n for n in tasks if tasks[n]['family'] == p['family'] and n != name]
        sols = [s for n in fam for s in sols_by[n]]
        cnt = Counter(x for s in sols for x in s)
        freq40 = [x for x, _ in cnt.most_common(40)]
        # greedy max-coverage (MDL-style compression selection)
        uncovered = [set(s) for s in sols]; mdl40 = []
        cand = set(cnt)
        for _ in range(40):
            if not cand: break
            best = max(cand, key=lambda x: sum(1 for s in uncovered if x in s))
            mdl40.append(best); cand.discard(best)
            uncovered = [s for s in uncovered if best not in s]
        seeds = list(range(96100, 96140))
        row = {'task': name, 'n_source_sols': len(sols),
               'overlap_freq_mdl': len(set(freq40) & set(mdl40))/40}
        for label, D in (('freq', freq40), ('mdl', mdl40)):
            cell = run_w(name, p['k_ref'], seeds, p['budget'], dict_weights(name, D))
            sparse = [sparse_matched(name, D, 32100+r) for r in range(3)]
            srate, sps = mean_cell(name, p['k_ref'], seeds, p['budget'], sparse)
            diffs = [cell['per_seed'][i] - sps[i] for i in range(40)]
            row[label+'_rate'] = cell['rate']; row[label+'_sparse_rate'] = srate
            row['spec_sparse_'+label] = statistics.mean(diffs)
            row['spec_sparse_'+label+'_ci95'] = boot_ci(diffs)
            row[label+'_dict_idx'] = D
        rows.append(row)
        print('737', name, round(row['freq_rate'], 3), round(row['mdl_rate'], 3),
              round(row['spec_sparse_freq'], 3), round(row['spec_sparse_mdl'], 3), flush=True)
    vals = [r['spec_sparse_mdl'] for r in rows]
    hier = {'mean': statistics.mean(vals), 'task_bootstrap_ci95': boot_ci(vals, seed=555)}
    verdict = ('CONTENT LARGER stronger learner spec>=0.20 CI>0'
               if hier['mean'] >= 0.20 and hier['task_bootstrap_ci95'][0] > 0
               else 'UNCHANGED stronger learner content still not load-bearing')
    return {'rows': rows, 'hier_spec_sparse_mdl': hier,
            'mean_spec_sparse_freq': statistics.mean([r['spec_sparse_freq'] for r in rows]),
            'mean_mdl_minus_freq_rate': statistics.mean([r['mdl_rate']-r['freq_rate'] for r in rows]),
            'verdict': verdict}

def stage738():
    pred = json.load(open('results/round28_735.json'))['predictor']
    s736 = json.load(open('results/round28_736.json'))
    rows = []
    for r in s736['rows']:
        name = r['task']
        marginal = r['sparse_rate'] - r['plain_rate']
        content = r['dict_rate'] - r['sparse_rate']
        collapse = ((r['spec_plain'] - r['spec_sparse'])/r['spec_plain']
                    if r['spec_plain'] > 0.05 else None)
        rows.append({'task': name, 'form_gap': pred[name]['form_gap'],
                     'spec_plain': r['spec_plain'], 'marginal_component': marginal,
                     'content_component': content,
                     'decomp_sum': marginal + content, 'collapse_fraction': collapse})
        print('738', name, round(pred[name]['form_gap'], 3),
              None if collapse is None else round(collapse, 3), flush=True)
    eff = [r for r in rows if r['collapse_fraction'] is not None]
    sp = spearman([r['form_gap'] for r in eff], [r['collapse_fraction'] for r in eff]) if len(eff) >= 3 else None
    # linear corr marginal vs form_gap (all tasks)
    x = np.array([r['form_gap'] for r in rows]); y = np.array([r['marginal_component'] for r in rows])
    lin = float(np.corrcoef(x, y)[0, 1]) if x.std() and y.std() else None
    verdict = ('PASS explanation decomposition predictive'
               if len(eff) >= 6 and sp is not None and sp >= 0.70
               else 'FAIL explanation decomposition predictive (descriptive only)')
    return {'rows': rows, 'n_effective': len(eff), 'spearman_formgap_collapse': sp,
            'pearson_formgap_marginal': lin, 'verdict': verdict}

def grid_one(args):
    seed, admission = args
    from causal import GridEnv, coevolve, evaluate
    env = GridEnv()
    held = env.tasks(random.Random(2000+seed), 96)
    if admission == 'permuted':
        base = coevolve(env, 0.5, seed=seed, admission='mined')
        def perm_mv(mv): return (mv[1], mv[0])  # axis swap
        toks = [tuple(perm_mv(m) for m in t) for t in base['tokens_paired']]
        r = coevolve(env, 0.5, seed=seed, frozen_tokens=toks)
        ev = evaluate(env, r['w_paired'], held, toks, 0.5)
        return seed, admission, ev['mean_cost'], ev['success'], len(toks)
    r = coevolve(env, 0.5, seed=seed, admission=admission)
    ev = evaluate(env, r['w_paired'], held, r['tokens_paired'], 0.5)
    return seed, admission, ev['mean_cost'], ev['success'], len(r['tokens_paired'])

def stage739():
    seeds = list(range(97100, 97140))
    conds = ['mined', 'random_marg', 'random_unif', 'permuted']
    args = [(s, c) for c in conds for s in seeds]
    with Pool(4) as p: res = p.map(grid_one, args)
    out = {}
    for c in conds:
        rows = sorted([r for r in res if r[1] == c])
        out[c] = {'costs': [r[2] for r in rows], 'mean_cost': statistics.mean([r[2] for r in rows]),
                  'mean_success': statistics.mean([r[3] for r in rows]),
                  'mean_n_tokens': statistics.mean([r[4] for r in rows])}
        print('739', c, round(out[c]['mean_cost'], 3), round(out[c]['mean_success'], 3), flush=True)
    specs = {}
    for c in ('random_marg', 'random_unif', 'permuted'):
        diffs = [out[c]['costs'][i] - out['mined']['costs'][i] for i in range(40)]
        specs[c] = {'spec_mean': statistics.mean(diffs), 'ci95': boot_ci(diffs), 'diffs': diffs}
    su, sm = specs['random_unif']['spec_mean'], specs['random_marg']['spec_mean']
    collapse = (su - sm)/su if su else None
    verdict = ('PASS protocol recognizes content load-bearing (grid)'
               if sm > 0 and specs['random_marg']['ci95'][0] > 0 and collapse is not None and collapse < 0.50
               else 'FAIL protocol grid content' if specs['random_marg']['ci95'][0] <= 0 or (collapse is not None and collapse >= 0.50)
               else 'MIDDLE protocol grid')
    return {'conditions': out, 'specs': specs, 'collapse_fraction': collapse, 'verdict': verdict}

if __name__ == '__main__':
    stage = sys.argv[1]
    fn = {'735': stage735, '736': stage736, '737': stage737,
          '738': stage738, '739': stage739}[stage]
    res = fn()
    json.dump(res, open(f'results/round28_{stage}.json', 'w'), ensure_ascii=False, indent=1)
    print(stage, 'DONE', res['verdict'])
