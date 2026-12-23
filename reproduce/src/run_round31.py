#!/usr/bin/env python3
"""Round31 stage 749: narrow path - L2c draws 5->40, L2f domain CIs.
Prereg ROUND31_PREREG.md. Run from project root:
  python3 src/run_round31.py pilot   (seed 102000, excluded)
  python3 src/run_round31.py 749
Corpora in $CORPORA_DIR/cogsci_<name>.json (default: data/corpora), SHA256 checked vs round30 record.
stitch-core==0.1.29. L2c/L2f constructions verbatim from round29/30."""
import sys, os, json, random, statistics, hashlib, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_round26 as r26
import stitch_core
from run_round29 import l2c_library, total, boot_ci, subtrees, is_num
from run_round30 import l2f_library, SHA

L2C_DRAWS = 40

def l2c_pool(train):
    pool = []
    for prog in train:
        for s in subtrees(r26.parse(prog), []):
            if isinstance(s, list) and s and isinstance(s[0], str) and not is_num(s[0]):
                pool.append(s)
    by_leaves = {}
    for s in pool:
        by_leaves.setdefault(len(r26.leaves(s)), []).append(s)
    return by_leaves

def l2c_library_cached(learned, by_leaves, rng, relax_counts):
    """Equivalent to run_round29.l2c_library with pool prebuilt once per
    seed (same candidate order, same rng consumption). Declared in prereg."""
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
        frag = json.loads(json.dumps(rng.choice(cand)))
        leaf_paths = []
        def walk(t, path):
            if isinstance(t, list):
                for i, x in enumerate(t):
                    if i == 0 and path == ():
                        continue
                    walk(x, path + (i,))
            else:
                leaf_paths.append(path)
        walk(frag, ())
        if a.arity > 0 and leaf_paths:
            chosen = sorted(rng.sample(leaf_paths, min(a.arity, len(leaf_paths))), key=leaf_paths.index)
            for j, path in enumerate(chosen):
                node = frag
                for i in path[:-1]:
                    node = node[i]
                node[path[-1]] = f"#{a.arity-1-j}"
            if a.arity > len(chosen):
                frag = frag + [f"#{j}" for j in range(len(chosen), a.arity)]
        out.append(stitch_core.Abstraction(a.name, r26.show(frag), a.arity))
    return out

def one(args):
    name, seed = args
    progs = json.load(open(os.path.join(os.environ.get('CORPORA_DIR', 'data/corpora'), f'cogsci_{name}.json')))
    rng = random.Random(seed)
    idx = list(range(len(progs))); rng.shuffle(idx)
    train = [progs[i] for i in idx[:150]]; held = [progs[i] for i in idx[150:]]
    res = stitch_core.compress(train, iterations=10, max_arity=3, threads=1)
    learned = res.abstractions
    l_total, orig, _, _ = r26.total_cost(held, learned)
    gain_abs = orig - l_total
    lib, info = l2f_library(learned, train, random.Random(seed * 777 + 1))
    f_total, f_pan = total(held, lib, orig)
    relax, l2c_totals, panics = {}, [], 0
    by_leaves = l2c_pool(train)
    for draw in range(L2C_DRAWS):
        for attempt in range(20):
            l2c = l2c_library_cached(learned, by_leaves,
                              random.Random(seed*100000 + draw*20 + attempt), relax)
            t, pan = total(held, l2c, orig)
            if not pan:
                break
            panics += 1
        l2c_totals.append(t)
    l2c_mean = statistics.mean(l2c_totals)
    # per-draw recovery spread (descriptive)
    l2c_rec_draws = [(orig - t) / gain_abs if gain_abs else None for t in l2c_totals]
    row = {'seed': seed, 'orig': orig, 'learned_total': l_total,
           'n_abstractions': len(learned),
           'abstractions': [{'name': a.name, 'arity': a.arity, 'body': a.body}
                            for a in learned],
           'gain': gain_abs / orig,
           'l2f_total': f_total, 'l2f_panic': f_pan,
           'recovery_l2f': (orig - f_total) / gain_abs if gain_abs else None,
           'l2c_totals': l2c_totals, 'l2c_mean': l2c_mean, 'l2c_panics': panics,
           'l2c_draws': L2C_DRAWS,
           'recovery_l2c_draws': l2c_rec_draws,
           'recovery_l2c': (orig - l2c_mean) / gain_abs if gain_abs else None,
           'collapse_l2c': (orig - l2c_mean) / gain_abs if gain_abs else None,
           'l2c_relax_counts': {str(k): v for k, v in relax.items()},
           'l2f_info': info}
    print('749', name, seed, 'gain', round(row['gain'], 3),
          'rec_l2f', None if row['recovery_l2f'] is None else round(row['recovery_l2f'], 3),
          'rec_l2c40', None if row['recovery_l2c'] is None else round(row['recovery_l2c'], 3),
          'fb', info['l2c_fallback_slots'], flush=True)
    return row

def overlap_pairs(domains, key):
    pairs = {}
    for a, b in itertools.combinations(sorted(domains), 2):
        lo_a, hi_a = domains[a][key]['ci95']
        lo_b, hi_b = domains[b][key]['ci95']
        pairs[f'{a} vs {b}'] = bool(lo_a <= hi_b and lo_b <= hi_a)
    return pairs

def stage749(seeds):
    for name, sha in SHA.items():
        raw = open(os.path.join(os.environ.get('CORPORA_DIR', 'data/corpora'), f'cogsci_{name}.json'), 'rb').read()
        assert hashlib.sha256(raw).hexdigest() == sha, f'SHA mismatch {name}'
    from multiprocessing import Pool
    domains = {}
    for name in SHA:
        with Pool(4) as pool:
            per_seed = pool.map(one, [(name, s) for s in seeds])
        summ = {'sha256': SHA[name], 'per_seed': per_seed, 'l2c_draws': L2C_DRAWS}
        for key in ('gain', 'recovery_l2f', 'recovery_l2c'):
            vals = [r[key] for r in per_seed if r[key] is not None]
            summ[key] = {'mean': statistics.mean(vals),
                         'sd': statistics.stdev(vals) if len(vals) > 1 else 0.0,
                         'ci95': boot_ci(vals, seed=777)}
        # selection share = 1 - recovery_l2f (CI flipped)
        lo, hi = summ['recovery_l2f']['ci95']
        summ['selection_share_l2f'] = {'mean': 1 - summ['recovery_l2f']['mean'],
                                       'ci95': [1 - hi, 1 - lo]}
        summ['l2f_panics'] = sum(r['l2f_panic'] for r in per_seed)
        summ['l2c_panics'] = sum(r['l2c_panics'] for r in per_seed)
        summ['fallback_slots'] = sum(r['l2f_info']['l2c_fallback_slots'] for r in per_seed)
        domains[name] = summ
        print('749 domain', name,
              'rec_l2f', round(summ['recovery_l2f']['mean'], 3),
              [round(x, 3) for x in summ['recovery_l2f']['ci95']],
              'rec_l2c40', round(summ['recovery_l2c']['mean'], 3),
              [round(x, 3) for x in summ['recovery_l2c']['ci95']], flush=True)
    pairs_l2f = overlap_pairs(domains, 'recovery_l2f')
    pairs_l2c = overlap_pairs(domains, 'recovery_l2c')
    hier_l2f = statistics.mean([domains[n]['recovery_l2f']['mean'] for n in domains])
    hier_l2c = statistics.mean([domains[n]['recovery_l2c']['mean'] for n in domains])
    separated = not any(pairs_l2f.values())
    verdict = ('DOMAIN EFFECT: all pairwise L2f recovery CIs non-overlapping; '
               'selection share is a function of domain'
               if separated else
               'NOT SEPARATED: at least one pairwise L2f recovery CI overlap; '
               'domain effect not separated')
    return {'domains': domains, 'hier_recovery_l2f': hier_l2f,
            'hier_recovery_l2c': hier_l2c,
            'pairwise_overlap_l2f': pairs_l2f,
            'pairwise_overlap_l2c': pairs_l2c,
            'verdict': verdict}

if __name__ == '__main__':
    if sys.argv[1] == 'pilot':
        import time; t0 = time.time()
        r = one(('nuts-bolts', 102000))
        print('pilot secs', round(time.time() - t0, 1),
              'rec_l2f', r['recovery_l2f'], 'rec_l2c40', r['recovery_l2c'],
              'info', r['l2f_info']['n_candidates'], r['l2f_info']['relax'],
              r['l2f_info']['l2c_fallback_slots'], 'panics', r['l2c_panics'])
    else:
        res = stage749(list(range(102100, 102140)))
        json.dump(res, open('results/round31_749.json', 'w'),
                  ensure_ascii=False, indent=1)
        print('749 DONE', res['verdict'],
              'hier_l2f', round(res['hier_recovery_l2f'], 4),
              'hier_l2c', round(res['hier_recovery_l2c'], 4))
        print('overlap_l2f', res['pairwise_overlap_l2f'])
        print('overlap_l2c', res['pairwise_overlap_l2c'])
