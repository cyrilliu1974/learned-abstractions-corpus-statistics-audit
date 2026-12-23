#!/usr/bin/env python3
"""Round29 stages 742-743. Prereg ROUND29_PREREG.md. Run from project root.
742: python3 src/run_round29.py 742
743: python3 src/run_round29.py 743  (stitch-core==0.1.29)"""
import sys, os, json, random, statistics, math, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

def boot_ci(vals, seed=999, n=4000):
    rng = random.Random(seed); m = len(vals)
    means = sorted(statistics.mean(vals[rng.randrange(m)] for _ in range(m)) for _ in range(n))
    return [means[int(0.025*n)], means[int(0.975*n)]]

def regress(xs, ys):
    x = np.array(xs, float); y = np.array(ys, float)
    slope, intercept = np.polyfit(x, y, 1)
    pred = slope*x + intercept
    ss_res = float(((y-pred)**2).sum()); ss_tot = float(((y-y.mean())**2).sum())
    r2 = 1 - ss_res/ss_tot if ss_tot > 0 else None
    return float(slope), float(intercept), r2

# ---------- 742 bilinear implanted-effect calibration ----------
def stage742():
    from run_round21 import task_data
    from run_round22 import sparse_matched
    from run_round23 import run_w, dict_weights, multi_dicts
    md = multi_dicts(); seeds = list(range(98100, 98140))
    alphas = [0, 0.25, 0.5, 0.75, 1.0]
    rows = []
    for ti, (name, p) in enumerate(md.items()):
        D = list(p['dict_idx'])
        # 12 sparse null reference dicts
        sparse_dicts = [sparse_matched(name, D, 41000 + ti*100 + r) for r in range(12)]
        sparse_rates = [run_w(name, p['k_ref'], seeds, p['budget'],
                              dict_weights(name, sd))['rate'] for sd in sparse_dicts]
        ref = statistics.mean(sparse_rates)
        row = {'task': name, 'sparse_rates': sparse_rates, 'sparse_ref_rate': ref,
               'alpha_rates': {}, 'alpha_content': {}}
        for ai, alpha in enumerate(alphas):
            if alpha == 1.0:
                rates = [run_w(name, p['k_ref'], seeds, p['budget'],
                               dict_weights(name, D))['rate']]
            else:
                rates = []
                nkeep = int(round(alpha*40))
                for draw in range(5):
                    rng = random.Random(42000 + ti*1000 + ai*100 + draw)
                    keep = rng.sample(D, nkeep) if nkeep else []
                    rest = [d for d in D if d not in keep]
                    for attempt in range(50):
                        repl = sparse_matched(name, rest, 43000 + ti*10000 + ai*1000 + draw*50 + attempt)
                        if not (set(repl) & set(keep)) and len(set(repl)) == len(rest):
                            break
                    implanted = keep + repl
                    rates.append(run_w(name, p['k_ref'], seeds, p['budget'],
                                       dict_weights(name, implanted))['rate'])
            row['alpha_rates'][str(alpha)] = rates
            row['alpha_content'][str(alpha)] = statistics.mean(rates) - ref
        rows.append(row)
        print('742', name, {a: round(row['alpha_content'][a], 3) for a in row['alpha_content']},
              'ref', round(ref, 3), flush=True)
    content = {a: statistics.mean([r['alpha_content'][str(a)] for r in rows]) for a in alphas}
    est = {a: (content[a]/content[1.0] if content[1.0] else None) for a in alphas}
    slope, intercept, r2 = regress(alphas, [est[a] for a in alphas])
    raw_slope, _, raw_r2 = regress(alphas, [content[a] for a in alphas])
    # false positives: 108 pure-null dicts, leave-one-out spec
    fp_specs = []
    for r in rows:
        sr = r['sparse_rates']
        for i in range(len(sr)):
            others = [sr[j] for j in range(len(sr)) if j != i]
            fp_specs.append(sr[i] - statistics.mean(others))
    fp_rate = statistics.mean([1 if s > 0.10 else 0 for s in fp_specs])
    noise_sd = float(np.std(fp_specs, ddof=1))
    noise_p90 = float(np.percentile([abs(s) for s in fp_specs], 90))
    per_task_sd = {r['task']: float(np.std(
        [r['sparse_rates'][i] - statistics.mean([r['sparse_rates'][j] for j in range(12) if j != i])
         for i in range(12)], ddof=1)) for r in rows}
    verdict = ('PASS calibration slope/R2/FP'
               if 0.7 <= slope <= 1.3 and r2 is not None and r2 >= 0.8 and fp_rate <= 0.05
               else 'FAIL calibration (descriptive only, workshop, no eval-track chase)')
    return {'rows': rows, 'content_hier': {str(k): v for k, v in content.items()},
            'est_normalized': {str(k): v for k, v in est.items()},
            'slope': slope, 'intercept': intercept, 'r2': r2,
            'raw_slope': raw_slope, 'raw_r2': raw_r2,
            'fp_specs': fp_specs, 'fp_rate_gt_0.10': fp_rate, 'n_null_dicts': len(fp_specs),
            'noise_sd': noise_sd, 'noise_abs_p90': noise_p90, 'per_task_noise_sd': per_task_sd,
            'verdict': verdict}

def subtrees(t, out):
    if isinstance(t, list):
        out.append(t)
        for x in t[1:]:
            subtrees(x, out)
    return out

def is_num(tok):
    try:
        float(tok); return True
    except Exception:
        return False

def l2c_library(learned, train, rng, relax_counts):
    import run_round26 as r26
    import stitch_core
    # occurrence pool: every subtree occurrence in train
    pool = []
    for prog in train:
        for s in subtrees(r26.parse(prog), []):
            if isinstance(s, list) and s and isinstance(s[0], str) and not is_num(s[0]):
                pool.append(s)
    by_leaves = {}
    for s in pool:
        by_leaves.setdefault(len(r26.leaves(s)), []).append(s)
    out = []
    for a in learned:
        target = len(r26.leaves(r26.parse(a.body)))
        cand = []
        for tol in (2, 4, 10**9):
            cand = [s for L, ss in by_leaves.items() if abs(L-target) <= tol for s in ss]
            if cand:
                relax_counts[tol if tol < 10**9 else 'all'] = \
                    relax_counts.get(tol if tol < 10**9 else 'all', 0) + 1
                break
        frag = json.loads(json.dumps(rng.choice(cand)))  # deep copy
        # replace arity non-head leaf positions with #i
        leaf_paths = []
        def walk(t, path):
            if isinstance(t, list):
                for i, x in enumerate(t):
                    if i == 0 and path == ():
                        continue  # keep root head primitive
                    walk(x, path + (i,))
            else:
                leaf_paths.append(path)
        walk(frag, ())
        if a.arity > 0 and leaf_paths:
            chosen = sorted(rng.sample(leaf_paths, min(a.arity, len(leaf_paths))), key=leaf_paths.index)
            # if fewer positions than arity, extra #i appended via wrapping handled by reuse
            for j, path in enumerate(chosen):
                node = frag
                for i in path[:-1]:
                    node = node[i]
                node[path[-1]] = f"#{a.arity-1-j}"  # Stitch convention: metavars descending first-appearance
            # ensure every #i appears: if arity > chosen, wrap extra args
            if a.arity > len(chosen):
                frag = frag + [f"#{j}" for j in range(len(chosen), a.arity)]
        out.append(stitch_core.Abstraction(a.name, r26.show(frag), a.arity))
    return out

def total(held, abstractions, orig):
    import run_round26 as r26
    try:
        t, _, _, _ = r26.total_cost(held, abstractions)
        return t, 0
    except Exception:
        return orig + sum(r26.body_cost(r26.parse(a.body)) for a in abstractions), 1

def stitch_one(args):
    import run_round26 as r26
    import stitch_core
    name, seed = args
    progs = json.load(open(os.path.join(os.environ.get('CORPORA_DIR', 'data/corpora'), f'cogsci_{name}.json')))
    rng = random.Random(seed)
    idx = list(range(len(progs))); rng.shuffle(idx)
    train = [progs[i] for i in idx[:150]]; held = [progs[i] for i in idx[150:]]
    res = stitch_core.compress(train, iterations=10, max_arity=3, threads=1)
    learned = res.abstractions
    l_total, orig, _, _ = r26.total_cost(held, learned)
    relax = {}
    l2c_totals, panics = [], 0
    l2c_libs = []
    for draw in range(5):
        for attempt in range(20):
            lib = l2c_library(learned, train,
                              random.Random(seed*1000 + draw*20 + attempt), relax)
            t, pan = total(held, lib, orig)
            if not pan:
                break
            panics += 1
        l2c_libs.append(lib); l2c_totals.append(t)
    row = {'seed': seed, 'orig': orig, 'learned_total': l_total,
           'n_abstractions': len(learned),
           'abstractions': [{'name': a.name, 'arity': a.arity, 'body': a.body} for a in learned],
           'l2c_totals': l2c_totals, 'l2c_mean': statistics.mean(l2c_totals),
           'panics': panics, 'relax_counts': {str(k): v for k, v in relax.items()}}
    row['gain'] = (orig - l_total)/orig
    row['spec_l2c'] = (row['l2c_mean'] - l_total)/orig
    row['collapse_l2c'] = 1 - row['spec_l2c']/row['gain'] if row['gain'] else None
    # implant arm
    K = len(learned)
    for alpha in (0.25, 0.5, 0.75):
        totals = []
        for draw in range(3):
            drng = random.Random(seed*10000 + int(alpha*100)*10 + draw)
            nkeep = int(math.ceil(alpha*K))
            keep_idx = set(drng.sample(range(K), nkeep)) if K else set()
            base_lib = l2c_libs[draw % len(l2c_libs)]
            lib = [learned[i] if i in keep_idx else base_lib[i] for i in range(K)]
            t, pan = total(held, lib, orig); panics += pan
            totals.append(t)
        row[f'implant_{alpha}_totals'] = totals
        row[f'content_{alpha}'] = (row['l2c_mean'] - statistics.mean(totals))/orig
    row['content_1'] = row['spec_l2c']
    row['content_0'] = 0.0
    print('743', name, seed, 'gain', round(row['gain'], 3),
          'spec_l2c', round(row['spec_l2c'], 3),
          'collapse', None if row['collapse_l2c'] is None else round(row['collapse_l2c'], 3),
          flush=True)
    return row

# ---------- 743 Stitch L2c + implant arm ----------
def stage743():
    import run_round26 as r26
    import stitch_core
    from multiprocessing import Pool

    domains = {}
    for name in ('nuts-bolts', 'furniture', 'wheels', 'dials'):
        txt = open(os.path.join(os.environ.get('CORPORA_DIR', 'data/corpora'), f'cogsci_{name}.json')).read()
        # sha of canonical re-dump not comparable; recompute from api decode stored earlier:
        with Pool(4) as pool:
            per_seed = pool.map(stitch_one, [(name, s) for s in range(99100, 99140)])
        summ = {'n_programs': 250, 'per_seed': per_seed}
        for key in ('gain', 'spec_l2c', 'collapse_l2c',
                    'content_0.25', 'content_0.5', 'content_0.75', 'content_1'):
            vals = [r[key] for r in per_seed if r[key] is not None]
            summ[key] = {'mean': statistics.mean(vals), 'ci95': boot_ci(vals, seed=777)}
        summ['panics_total'] = sum(r['panics'] for r in per_seed)
        domains[name] = summ
        json.dump({'domains': domains}, open(f'results/round29_743_partial_{name}.json','w'), indent=1)
        print('743 domain', name, 'collapse', round(summ['collapse_l2c']['mean'], 3),
              'spec', round(summ['spec_l2c']['mean'], 3), flush=True)
    hier_collapse = statistics.mean([domains[n]['collapse_l2c']['mean'] for n in domains])
    alphas = [0, 0.25, 0.5, 0.75, 1.0]
    content = {a: statistics.mean([domains[n]['content_1' if a==1.0 else f'content_{a}']['mean'] if a else 0.0
                                   for n in domains]) for a in alphas}
    est = {a: (content[a]/content[1.0] if content[1.0] else None) for a in alphas}
    slope, intercept, r2 = regress(alphas, [est[a] for a in alphas])
    interp = ('COLLAPSE>=50% value mostly frequent fragments, claim rewrite'
              if hier_collapse >= 0.50 else
              'COLLAPSE<=20% selection load-bearing, external validity holds'
              if hier_collapse <= 0.20 else 'MIXED collapse 20-50%')
    return {'domains': domains, 'hier_collapse_l2c': hier_collapse,
            'content_hier': {str(k): v for k, v in content.items()},
            'est_normalized': {str(k): v for k, v in est.items()},
            'implant_slope': slope, 'implant_intercept': intercept, 'implant_r2': r2,
            'interpretation': interp, 'verdict': interp}

if __name__ == '__main__':
    stage = sys.argv[1]
    fn = {'742': stage742, '743': stage743}[stage]
    res = fn()
    json.dump(res, open(f'results/round29_{stage}.json', 'w'), ensure_ascii=False, indent=1)
    print(stage, 'DONE', res['verdict'])
