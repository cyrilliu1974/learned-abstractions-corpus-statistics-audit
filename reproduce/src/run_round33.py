#!/usr/bin/env python3
"""Round33: three-line validation. Prereg ROUND33_PREREG.md.
756 cross-dataset: Stitch on unused CogSci bridge/castle/city/house.
757 independent measurement: uniform AST cost recompute.
Run from project root: python3 src/run_round33.py 756|757
Null constructions verbatim from round32 (l2c/l2f/candidates) and
round26 make_nulls L1. Measurement: round32 syntactic matcher,
cost model parameterised (stitch leaf100/app1/lam1 vs uniform node1)."""
import sys, os, json, random, statistics, hashlib, copy, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_round26 as r26
import run_round32 as r32
import stitch_core

DOMAINS = ['bridge', 'castle', 'city', 'house']
SEEDS = list(range(105100, 105112))
DRAWS = 20

def cost_stitch(t):
    return r26.body_cost(t)

def cost_uniform(t):
    if isinstance(t, list):
        return 1 + sum(cost_uniform(x) for x in t[1:]) if t else 1
    return 1

def apply_abs(trees, abs_, costfn):
    pat = r26.parse(abs_.body)
    used = 0
    out = []
    for prog in trees:
        ms = []
        for path, caps, sub, extra in r32.all_matches(pat, prog):
            if any(i not in caps for i in range(abs_.arity)):
                continue
            app = [abs_.name] + [caps[i] for i in range(abs_.arity)] + list(extra)
            saving = costfn(sub) - costfn(app)
            if saving > 0:
                ms.append((saving, len(r26.leaves(sub)), path, app))
        ms.sort(key=lambda x: (-x[0], -x[1], x[2]))
        chosen, used_paths = [], []
        for saving, _, path, app in ms:
            if any(path[:len(u)] == u or u[:len(path)] == path for u in used_paths):
                continue
            chosen.append((path, app)); used_paths.append(path)
        used += len(chosen)
        tree = copy.deepcopy(prog)
        for path, app in sorted(chosen, key=lambda x: -len(x[0])):
            if not path:
                tree = app
            else:
                node = tree
                for i in path[:-1]:
                    node = node[i]
                node[path[-1]] = app
        out.append(tree)
    return out, used

def total(programs, abstractions, costfn):
    trees = [r26.parse(p) for p in programs]
    orig = sum(costfn(t) for t in trees)
    used = []
    for a in abstractions:
        trees, u = apply_abs(trees, a, costfn)
        used.append(u)
    final = sum(costfn(t) for t in trees)
    lib = sum(costfn(r26.parse(a.body)) for a in abstractions)
    return {'total': final + lib, 'orig': orig, 'final': final,
            'lib': lib, 'used': used}

def boot_ci(vals, seed=777, n=4000):
    rng = random.Random(seed); m = len(vals)
    means = sorted(statistics.mean(vals[rng.randrange(m)] for _ in range(m))
                   for _ in range(n))
    return [means[int(0.025*n)], means[int(0.975*n)]]

def one_seed(name, seed, costfn, learned=None, train=None, held=None):
    progs = json.load(open(f'data/corpora/cogsci_{name}.json'))
    rng = random.Random(seed)
    idx = list(range(len(progs))); rng.shuffle(idx)
    if train is None:
        train = [progs[i] for i in idx[:150]]
        held = [progs[i] for i in idx[150:]]
    if learned is None:
        res = stitch_core.compress(train, iterations=10, max_arity=3, threads=4)
        learned = res.abstractions
    lt = total(held, learned, costfn)
    orig, gain_abs = lt['orig'], lt['orig'] - lt['total']
    row = {'domain': name, 'seed': seed, 'orig': orig,
           'learned_total': lt['total'], 'gain': gain_abs/orig if orig else None,
           'learned_gain_abs': gain_abs, 'n_abstractions': len(learned),
           'abstractions': [{'name': a.name, 'arity': a.arity, 'body': a.body}
                            for a in learned]}
    if gain_abs <= 0:
        row['excluded_gain_le_0'] = True
        return row, learned, train, held
    freq = r26.prim_pool(train)
    pool = []
    for prog in train:
        for s in r32.subtrees(r26.parse(prog), []):
            if isinstance(s, list) and s and isinstance(s[0], str) and not r32.is_num(s[0]):
                pool.append(s)
    by_leaves = {}
    for s in pool:
        by_leaves.setdefault(len(r26.leaves(s)), []).append(s)
    for key, make in [
        ('l1', lambda rng: r26.make_nulls(learned, freq, rng, 1)),
        ('l2c', lambda rng: r32.l2c_library(learned, train, rng, {}, by_leaves=by_leaves)),
    ]:
        recs = []
        for draw in range(DRAWS):
            rng = random.Random(seed*1000 + (0 if key == 'l1' else 500) + draw)
            nt = total(held, make(rng), costfn)
            recs.append((orig - nt['total'])/gain_abs)
        row[f'recovery_{key}_draws'] = recs
        row[f'recovery_{key}'] = statistics.mean(recs)
        row[f'null_gain_abs_{key}'] = statistics.mean(recs)*gain_abs
    lib, info = r32.l2f_library(learned, train, random.Random(seed*1000+999))
    ft = total(held, lib, costfn)
    row['recovery_l2f'] = (orig - ft['total'])/gain_abs
    row['null_gain_abs_l2f'] = orig - ft['total']
    row['l2f_total'] = ft['total']
    row['l2f_info'] = info
    return row, learned, train, held

def summarise(rows):
    domains = {}
    for dom in DOMAINS:
        rs = [r for r in rows if r['domain'] == dom and 'recovery_l2f' in r]
        excl = [r for r in rows if r['domain'] == dom and 'recovery_l2f' not in r]
        summ = {'n_seeds': len(rs)+len(excl), 'n_included': len(rs),
                'n_excluded_gain_le_0': len(excl)}
        for key in ('gain', 'recovery_l1', 'recovery_l2c', 'recovery_l2f'):
            vals = [r[key] for r in rs]
            if vals:
                summ[key] = {'mean': statistics.mean(vals),
                             'median': statistics.median(vals),
                             'ci95_seed_bootstrap': boot_ci(vals)}
        denom = sum(r['learned_gain_abs'] for r in rs)
        for key in ('l1', 'l2c', 'l2f'):
            if rs and denom:
                summ[f'aggregate_recovery_{key}'] = \
                    sum(r[f'null_gain_abs_{key}'] for r in rs)/denom
        summ['ordering_l1_lt_l2c_lt_l2f'] = bool(rs and
            summ['aggregate_recovery_l1'] < summ['aggregate_recovery_l2c']
            < summ['aggregate_recovery_l2f'])
        domains[dom] = summ
    present = [d for d in DOMAINS if 'aggregate_recovery_l2f' in domains[d]]
    hier = {f'aggregate_recovery_{k}': statistics.mean(
                [domains[d][f'aggregate_recovery_{k}'] for d in present])
            for k in ('l1', 'l2c', 'l2f')}
    hier['n_domains_ordering'] = sum(domains[d]['ordering_l1_lt_l2c_lt_l2f']
                                     for d in present)
    hier['domains_present'] = present
    return domains, hier

def stage(costfn, label, reuse=None):
    rows = []
    cache = {}
    for name in DOMAINS:
        for seed in SEEDS:
            if reuse and (name, seed) in reuse:
                learned, train, held = reuse[(name, seed)]
                row, *_ = one_seed(name, seed, costfn, learned, train, held)
            else:
                row, learned, train, held = one_seed(name, seed, costfn)
                cache[(name, seed)] = (learned, train, held)
            rows.append(row)
            print(label, name, seed, 'gain', round(row['gain'], 3),
                  'l1', None if 'recovery_l1' not in row else round(row['recovery_l1'], 3),
                  'l2c', None if 'recovery_l2c' not in row else round(row['recovery_l2c'], 3),
                  'l2f', None if 'recovery_l2f' not in row else round(row['recovery_l2f'], 3),
                  flush=True)
    domains, hier = summarise(rows)
    return rows, domains, hier, cache

if __name__ == '__main__':
    mode = sys.argv[1]
    sha = {n: hashlib.sha256(open(f'data/corpora/cogsci_{n}.json','rb').read()).hexdigest()
           for n in DOMAINS}
    if mode == 'pilot':
        row, *_ = one_seed('bridge', 105000, cost_stitch)
        print('pilot bridge gain', row['gain'], 'l2f', row.get('recovery_l2f'))
    elif mode == '756':
        rows, domains, hier, _ = stage(cost_stitch, '756')
        replicated = hier['n_domains_ordering'] >= 3 and 0.10 <= hier['aggregate_recovery_l2f'] <= 0.60
        verdict = ('REPLICATED cross-dataset' if replicated
                   else 'NOT REPLICATED under frozen criteria')
        res = {'rows': rows, 'domains': domains, 'hier': hier, 'verdict': verdict,
               'corpus_sha256': sha,
               'data_source': 'mlb2251/stitch 350804b data/cogsci JSON only'}
        json.dump(res, open('results/round33_756.json', 'w'), ensure_ascii=False, indent=1)
        print('756 DONE', verdict, hier)
    elif mode == '756b':
        pass  # handled at module end (def below)
    elif mode == '757':
        # reuse learned libraries stored in 756 rows (same seeds/splits)
        prev = json.load(open('results/round33_756.json'))
        reuse = {}
        for r in prev['rows']:
            progs = json.load(open(f"data/corpora/cogsci_{r['domain']}.json"))
            rng = random.Random(r['seed'])
            idx = list(range(len(progs))); rng.shuffle(idx)
            train = [progs[i] for i in idx[:150]]; held = [progs[i] for i in idx[150:]]
            learned = [stitch_core.Abstraction(a['name'], a['body'], a['arity'])
                       for a in r['abstractions']]
            reuse[(r['domain'], r['seed'])] = (learned, train, held)
        rows, domains, hier, _ = stage(cost_uniform, '757', reuse=reuse)
        main_hier = prev['hier']['aggregate_recovery_l2f']
        robust = (hier['n_domains_ordering'] >= 3
                  and abs(hier['aggregate_recovery_l2f'] - main_hier) <= 0.15)
        verdict = ('ROBUST to cost model' if robust
                   else 'NOT ROBUST under frozen criteria')
        res = {'rows': rows, 'domains': domains, 'hier': hier, 'verdict': verdict,
               'main_hier_l2f': main_hier, 'corpus_sha256': sha}
        json.dump(res, open('results/round33_757.json', 'w'), ensure_ascii=False, indent=1)
        print('757 DONE', verdict, hier, 'main', main_hier)

def stage756b():
    """Correction rerun: syntactic matcher invalidated for higher-order
    Stitch abstractions (house gain 0.024 matcher vs 0.875 stitch rewrite).
    Same seeds/constructions/criteria; measurement = stitch_core.rewrite
    via r26.total_cost, panic fallback orig+lib declared per draw."""
    rows = []
    for name in DOMAINS:
        progs = json.load(open(f'data/corpora/cogsci_{name}.json'))
        for seed in SEEDS:
            rng = random.Random(seed); idx = list(range(len(progs))); rng.shuffle(idx)
            train = [progs[i] for i in idx[:150]]; held = [progs[i] for i in idx[150:]]
            learned = stitch_core.compress(train, iterations=10, max_arity=3, threads=4).abstractions
            def tot(lib):
                try:
                    t, o, _, _ = r26.total_cost(held, lib); return t, o, 0
                except Exception:
                    o = sum(r26.body_cost(r26.parse(p)) for p in held)
                    return o + sum(r26.body_cost(r26.parse(a.body)) for a in lib), o, 1
            lt, orig, _ = tot(learned); gain_abs = orig - lt
            row = {'domain': name, 'seed': seed, 'orig': orig, 'learned_total': lt,
                   'gain': gain_abs/orig, 'learned_gain_abs': gain_abs,
                   'n_abstractions': len(learned),
                   'abstractions': [{'name': a.name, 'arity': a.arity, 'body': a.body} for a in learned]}
            if gain_abs <= 0:
                row['excluded_gain_le_0'] = True; rows.append(row); continue
            freq = r26.prim_pool(train)
            pool = []
            for prog in train:
                for s in r32.subtrees(r26.parse(prog), []):
                    if isinstance(s, list) and s and isinstance(s[0], str) and not r32.is_num(s[0]):
                        pool.append(s)
            by_leaves = {}
            for s in pool:
                by_leaves.setdefault(len(r26.leaves(s)), []).append(s)
            panics = {}
            for key, make in [('l1', lambda rng: r26.make_nulls(learned, freq, rng, 1)),
                              ('l2c', lambda rng: r32.l2c_library(learned, train, rng, {}, by_leaves=by_leaves))]:
                recs, pan = [], 0
                for draw in range(DRAWS):
                    rng = random.Random(seed*1000 + (0 if key=='l1' else 500) + draw)
                    nt, _, p = tot(make(rng)); pan += p
                    recs.append((orig-nt)/gain_abs)
                row[f'recovery_{key}_draws'] = recs
                row[f'recovery_{key}'] = statistics.mean(recs)
                row[f'null_gain_abs_{key}'] = statistics.mean(recs)*gain_abs
                panics[key] = pan
            lib, info = r32.l2f_library(learned, train, random.Random(seed*1000+999))
            ft, _, p = tot(lib); panics['l2f'] = p
            row['recovery_l2f'] = (orig-ft)/gain_abs
            row['null_gain_abs_l2f'] = orig-ft
            row['l2f_total'] = ft; row['l2f_info'] = info; row['panics'] = panics
            rows.append(row)
            print('756b', name, seed, 'gain', round(row['gain'],3),
                  'l1', round(row['recovery_l1'],3), 'l2c', round(row['recovery_l2c'],3),
                  'l2f', round(row['recovery_l2f'],3), 'pan', panics, flush=True)
    domains, hier = summarise(rows)
    replicated = hier['n_domains_ordering'] >= 3 and 0.10 <= hier['aggregate_recovery_l2f'] <= 0.60
    verdict = 'REPLICATED cross-dataset' if replicated else 'NOT REPLICATED under frozen criteria'
    sha = {n: hashlib.sha256(open(f'data/corpora/cogsci_{n}.json','rb').read()).hexdigest() for n in DOMAINS}
    res = {'rows': rows, 'domains': domains, 'hier': hier, 'verdict': verdict,
           'corpus_sha256': sha, 'measurement': 'stitch_core.rewrite (correction rerun; matcher run round33_756.json invalidated, retained)'}
    json.dump(res, open('results/round33_756b.json','w'), ensure_ascii=False, indent=1)
    print('756b DONE', verdict, hier)

if __name__ == '__main__' and sys.argv[1] == '756b':
    stage756b()

def _756b_one(args):
    name, seed, abs_list = args
    progs = json.load(open(f'data/corpora/cogsci_{name}.json'))
    rng = random.Random(seed); idx = list(range(len(progs))); rng.shuffle(idx)
    train = [progs[i] for i in idx[:150]]; held = [progs[i] for i in idx[150:]]
    learned = [stitch_core.Abstraction(a['name'], a['body'], a['arity']) for a in abs_list]
    def tot(lib):
        try:
            t, o, _, _ = r26.total_cost(held, lib); return t, o, 0
        except Exception:
            o = sum(r26.body_cost(r26.parse(p)) for p in held)
            return o + sum(r26.body_cost(r26.parse(a.body)) for a in lib), o, 1
    lt, orig, _ = tot(learned); gain_abs = orig - lt
    row = {'domain': name, 'seed': seed, 'orig': orig, 'learned_total': lt,
           'gain': gain_abs/orig, 'learned_gain_abs': gain_abs,
           'n_abstractions': len(learned), 'abstractions': abs_list}
    if gain_abs <= 0:
        row['excluded_gain_le_0'] = True; return row
    freq = r26.prim_pool(train)
    pool = []
    for prog in train:
        for s in r32.subtrees(r26.parse(prog), []):
            if isinstance(s, list) and s and isinstance(s[0], str) and not r32.is_num(s[0]):
                pool.append(s)
    by_leaves = {}
    for s in pool:
        by_leaves.setdefault(len(r26.leaves(s)), []).append(s)
    panics = {}
    for key, make in [('l1', lambda rng: r26.make_nulls(learned, freq, rng, 1)),
                      ('l2c', lambda rng: r32.l2c_library(learned, train, rng, {}, by_leaves=by_leaves))]:
        recs, pan = [], 0
        for draw in range(DRAWS):
            rng = random.Random(seed*1000 + (0 if key=='l1' else 500) + draw)
            nt, _, p = tot(make(rng)); pan += p
            recs.append((orig-nt)/gain_abs)
        row[f'recovery_{key}_draws'] = recs
        row[f'recovery_{key}'] = statistics.mean(recs)
        row[f'null_gain_abs_{key}'] = statistics.mean(recs)*gain_abs
        panics[key] = pan
    lib, info = r32.l2f_library(learned, train, random.Random(seed*1000+999))
    ft, _, p = tot(lib); panics['l2f'] = p
    row['recovery_l2f'] = (orig-ft)/gain_abs
    row['null_gain_abs_l2f'] = orig-ft
    row['l2f_total'] = ft; row['l2f_info'] = info; row['panics'] = panics
    print('756b', name, seed, 'gain', round(row['gain'],3),
          'l1', round(row['recovery_l1'],3), 'l2c', round(row['recovery_l2c'],3),
          'l2f', round(row['recovery_l2f'],3), 'pan', panics, flush=True)
    return row

def stage756c():
    """Parallel correction rerun, learned reused from round33_756.json rows
    (same seeds/splits/abstractions; only measurement instrument corrected)."""
    import multiprocessing as mp
    prev = json.load(open('results/round33_756.json'))
    jobs = [(r['domain'], r['seed'], r['abstractions']) for r in prev['rows']]
    rows = [_756b_one(j) for j in jobs]  # sequential: 1.5 CPU, pool no gain
    domains, hier = summarise(rows)
    replicated = hier['n_domains_ordering'] >= 3 and 0.10 <= hier['aggregate_recovery_l2f'] <= 0.60
    verdict = 'REPLICATED cross-dataset' if replicated else 'NOT REPLICATED under frozen criteria'
    sha = {n: hashlib.sha256(open(f'data/corpora/cogsci_{n}.json','rb').read()).hexdigest() for n in DOMAINS}
    res = {'rows': rows, 'domains': domains, 'hier': hier, 'verdict': verdict,
           'corpus_sha256': sha,
           'measurement': 'stitch_core.rewrite correction rerun (parallel, learned reused); matcher run round33_756.json invalidated, retained'}
    json.dump(res, open('results/round33_756b.json','w'), ensure_ascii=False, indent=1)
    print('756b DONE', verdict, hier)

if __name__ == '__main__' and sys.argv[1] == '756c':
    stage756c()

# --- equivalent optimisation: precompute L2c candidate lists once per seed.
# Candidate order identical to r32.l2c_library (by_leaves insertion order,
# tol stages 2/4/all); rng consumption identical (choice then sample).
def _l2c_fast(learned, cand_by_target, rng):
    out = []
    for a in learned:
        target = len(r26.leaves(r26.parse(a.body)))
        cand = cand_by_target[target]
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
            chosen = sorted(rng.sample(leaf_paths, min(a.arity, len(leaf_paths))),
                            key=leaf_paths.index)
            for j, path in enumerate(chosen):
                node = frag
                for i in path[:-1]:
                    node = node[i]
                node[path[-1]] = f"#{a.arity-1-j}"
            if a.arity > len(chosen):
                frag = frag + [f"#{j}" for j in range(len(chosen), a.arity)]
        out.append(stitch_core.Abstraction(a.name, r26.show(frag), a.arity))
    return out

def _756d_one(args):
    name, seed, abs_list = args
    progs = json.load(open(f'data/corpora/cogsci_{name}.json'))
    rng = random.Random(seed); idx = list(range(len(progs))); rng.shuffle(idx)
    train = [progs[i] for i in idx[:150]]; held = [progs[i] for i in idx[150:]]
    learned = [stitch_core.Abstraction(a['name'], a['body'], a['arity']) for a in abs_list]
    def tot(lib):
        try:
            t, o, _, _ = r26.total_cost(held, lib); return t, o, 0
        except Exception:
            o = sum(r26.body_cost(r26.parse(p)) for p in held)
            return o + sum(r26.body_cost(r26.parse(a.body)) for a in lib), o, 1
    lt, orig, _ = tot(learned); gain_abs = orig - lt
    row = {'domain': name, 'seed': seed, 'orig': orig, 'learned_total': lt,
           'gain': gain_abs/orig, 'learned_gain_abs': gain_abs,
           'n_abstractions': len(learned), 'abstractions': abs_list}
    if gain_abs <= 0:
        row['excluded_gain_le_0'] = True; return row
    freq = r26.prim_pool(train)
    pool = []
    for prog in train:
        for s in r32.subtrees(r26.parse(prog), []):
            if isinstance(s, list) and s and isinstance(s[0], str) and not r32.is_num(s[0]):
                pool.append(s)
    by_leaves = {}
    for s in pool:
        by_leaves.setdefault(len(r26.leaves(s)), []).append(s)
    cand_by_target = {}
    for a in learned:
        target = len(r26.leaves(r26.parse(a.body)))
        if target in cand_by_target:
            continue
        for tol in (2, 4, 10**9):
            cand = [s for L, ss in by_leaves.items() if abs(L-target) <= tol for s in ss]
            if cand:
                cand_by_target[target] = cand; break
    panics = {}
    for key in ('l1', 'l2c'):
        recs, pan = [], 0
        for draw in range(DRAWS):
            rng = random.Random(seed*1000 + (0 if key=='l1' else 500) + draw)
            lib = (r26.make_nulls(learned, freq, rng, 1) if key=='l1'
                   else _l2c_fast(learned, cand_by_target, rng))
            nt, _, p = tot(lib); pan += p
            recs.append((orig-nt)/gain_abs)
        row[f'recovery_{key}_draws'] = recs
        row[f'recovery_{key}'] = statistics.mean(recs)
        row[f'null_gain_abs_{key}'] = statistics.mean(recs)*gain_abs
        panics[key] = pan
    lib, info = r32.l2f_library(learned, train, random.Random(seed*1000+999))
    ft, _, p = tot(lib); panics['l2f'] = p
    row['recovery_l2f'] = (orig-ft)/gain_abs
    row['null_gain_abs_l2f'] = orig-ft
    row['l2f_total'] = ft; row['l2f_info'] = info; row['panics'] = panics
    print('756d', name, seed, 'gain', round(row['gain'],3),
          'l1', round(row['recovery_l1'],3), 'l2c', round(row['recovery_l2c'],3),
          'l2f', round(row['recovery_l2f'],3), 'pan', panics, flush=True)
    return row

def stage756d():
    prev = json.load(open('results/round33_756.json'))
    # deviation declared: 6 seeds/domain (105100-105105), compute limit;
    # criteria unchanged, subset fixed by seed order before corrected results
    jobs = [(r['domain'], r['seed'], r['abstractions']) for r in prev['rows']
            if r['seed'] < 105106 and r['domain'] in ('bridge', 'house')]
    # deviation: castle/city rewrite explosion >8min/seed, declared incomplete
    import multiprocessing as mp
    rows = []
    with mp.Pool(3) as pool:
        for row in pool.imap_unordered(_756d_one, jobs):
            rows.append(row)
            print('done', row['domain'], row['seed'], len(rows), '/48', flush=True)
    rows.sort(key=lambda r: (r['domain'], r['seed']))
    domains, hier = summarise(rows)
    replicated = hier['n_domains_ordering'] >= 3 and 0.10 <= hier['aggregate_recovery_l2f'] <= 0.60
    verdict = 'REPLICATED cross-dataset' if replicated else 'NOT REPLICATED under frozen criteria'
    sha = {n: hashlib.sha256(open(f'data/corpora/cogsci_{n}.json','rb').read()).hexdigest() for n in DOMAINS}
    res = {'rows': rows, 'domains': domains, 'hier': hier, 'verdict': verdict,
           'corpus_sha256': sha,
           'measurement': 'stitch_core.rewrite correction rerun; learned reused; L2c candidate precompute equivalent optimisation; matcher run invalidated retained'}
    json.dump(res, open('results/round33_756b.json','w'), ensure_ascii=False, indent=1)
    print('756b DONE', verdict, hier)

if __name__ == '__main__' and sys.argv[1] == '756d':
    stage756d()

UNIFORM = {'cost_app':1,'cost_ivar':1,'cost_lam':1,'cost_prim_default':1,'cost_var':1}
def tot_kw(held, lib, kw):
    try:
        rw = stitch_core.rewrite(held, lib, **kw)
        orig = rw.json['original_cost']
        if kw:
            libcost = sum(cost_uniform(r26.parse(a.body)) for a in lib)
        else:
            libcost = sum(r26.body_cost(r26.parse(a.body)) for a in lib)
        return rw.json['final_cost'] + libcost, orig, 0
    except Exception:
        if kw:
            orig = sum(cost_uniform(r26.parse(p)) for p in held)
            libcost = sum(cost_uniform(r26.parse(a.body)) for a in lib)
        else:
            orig = sum(r26.body_cost(r26.parse(p)) for p in held)
            libcost = sum(r26.body_cost(r26.parse(a.body)) for a in lib)
        return orig + libcost, orig, 1

def stage757b():
    """Independent measurement: uniform AST cost via stitch rewrite kwargs,
    old four domains, first 12 seeds of round31_749 (same splits/abstractions),
    null constructions as 756d; paired main-cost recompute same run."""
    prev = json.load(open('results/round31_749.json'))
    rows = []
    for dom in ['nuts-bolts','furniture','wheels','dials']:
        progs = json.load(open(f'data/corpora/cogsci_{dom}.json'))
        for r0 in prev['domains'][dom]['per_seed'][:12]:
            seed = r0['seed']
            rng = random.Random(seed); idx = list(range(len(progs))); rng.shuffle(idx)
            train = [progs[i] for i in idx[:150]]; held = [progs[i] for i in idx[150:]]
            learned = [stitch_core.Abstraction(a['name'],a['body'],a['arity']) for a in r0['abstractions']]
            freq = r26.prim_pool(train)
            pool = []
            for prog in train:
                for s in r32.subtrees(r26.parse(prog), []):
                    if isinstance(s,list) and s and isinstance(s[0],str) and not r32.is_num(s[0]): pool.append(s)
            by = {}
            for s in pool: by.setdefault(len(r26.leaves(s)),[]).append(s)
            cand_by_target = {}
            for a in learned:
                target = len(r26.leaves(r26.parse(a.body)))
                if target in cand_by_target: continue
                for tol in (2,4,10**9):
                    cand = [s for L,ss in by.items() if abs(L-target)<=tol for s in ss]
                    if cand: cand_by_target[target]=cand; break
            libs = {'learned': learned}
            libs['l2f'], info = r32.l2f_library(learned, train, random.Random(seed*1000+999))
            draws = {'l1': [], 'l2c': []}
            for draw in range(DRAWS):
                draws['l1'].append(r26.make_nulls(learned, freq, random.Random(seed*1000+draw), 1))
                draws['l2c'].append(_l2c_fast(learned, cand_by_target, random.Random(seed*1000+500+draw)))
            row = {'domain': dom, 'seed': seed}
            for label, kw in [('main', {}), ('uniform', UNIFORM)]:
                lt, orig, _ = tot_kw(held, learned, kw); gain = orig-lt
                row[f'gain_{label}'] = gain/orig; row[f'learned_gain_abs_{label}'] = gain
                for key in ('l1','l2c'):
                    recs = [(orig-tot_kw(held,lib,kw)[0])/gain for lib in draws[key]]
                    row[f'recovery_{key}_{label}'] = statistics.mean(recs)
                    row[f'null_gain_abs_{key}_{label}'] = statistics.mean(recs)*gain
                ft,_,_ = tot_kw(held, libs['l2f'], kw)
                row[f'recovery_l2f_{label}'] = (orig-ft)/gain
                row[f'null_gain_abs_l2f_{label}'] = orig-ft
            row['l2f_info'] = info
            rows.append(row)
            json.dump({'rows': rows}, open('results/round33_757_partial.json','w'))
            print('757', dom, seed, 'main l2f', round(row['recovery_l2f_main'],3),
                  'unif l1/l2c/l2f', round(row['recovery_l1_uniform'],3),
                  round(row['recovery_l2c_uniform'],3), round(row['recovery_l2f_uniform'],3), flush=True)
    out = {'rows': rows, 'domains': {}}
    for label in ('main','uniform'):
        doms = {}
        for dom in ['nuts-bolts','furniture','wheels','dials']:
            rs = [r for r in rows if r['domain']==dom]
            denom = sum(r[f'learned_gain_abs_{label}'] for r in rs)
            agg = {k: sum(r[f'null_gain_abs_{k}_{label}'] for r in rs)/denom for k in ('l1','l2c','l2f')}
            agg['ordering'] = agg['l1'] < agg['l2c'] < agg['l2f']
            agg['gain_mean'] = statistics.mean([r[f'gain_{label}'] for r in rs])
            doms[dom] = agg
        hier = {k: statistics.mean([doms[d][k] for d in doms]) for k in ('l1','l2c','l2f')}
        hier['n_ordering'] = sum(doms[d]['ordering'] for d in doms)
        out['domains'][label] = doms; out[f'hier_{label}'] = hier
    robust = (out['hier_uniform']['n_ordering'] >= 3
              and abs(out['hier_uniform']['l2f'] - out['hier_main']['l2f']) <= 0.15)
    out['verdict'] = 'ROBUST to cost model' if robust else 'NOT ROBUST under frozen criteria'
    json.dump(out, open('results/round33_757.json','w'), ensure_ascii=False, indent=1)
    print('757 DONE', out['verdict'], out['hier_main'], out['hier_uniform'])

def stage756e():
    """Bridge only (6 seeds), incremental save; other new domains incomplete."""
    prev = json.load(open('results/round33_756.json'))
    jobs = [(r['domain'], r['seed'], r['abstractions']) for r in prev['rows']
            if r['domain']=='bridge' and r['seed'] < 105106]
    import multiprocessing as mp
    rows = []
    with mp.Pool(3) as pool:
        for row in pool.imap_unordered(_756d_one, jobs):
            rows.append(row); print('done', row['domain'], row['seed'], len(rows), flush=True)
            json.dump({'rows': rows}, open('results/round33_756b_partial.json','w'))
    rows.sort(key=lambda r: r['seed'])
    domains, hier = summarise(rows)
    res = {'rows': rows, 'domains': domains, 'hier': hier,
           'verdict': 'INCOMPLETE: bridge only; castle/city/house rewrite timeout declared; frozen 4-domain criteria not met',
           'measurement': 'stitch_core.rewrite; learned reused from matcher run'}
    json.dump(res, open('results/round33_756b.json','w'), ensure_ascii=False, indent=1)
    print('756e DONE', hier)

if __name__ == '__main__' and sys.argv[1] == '757b':
    stage757b()
if __name__ == '__main__' and sys.argv[1] == '756e':
    stage756e()
