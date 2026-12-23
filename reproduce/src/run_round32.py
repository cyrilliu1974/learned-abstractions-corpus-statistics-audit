#!/usr/bin/env python3
"""Round32: graded matched-null protocol on DreamCoder traces.
Prereg ROUND32_PREREG.md. Data: compression_benchmark benches
(JSON only, no repo code executed) extracted to a staging dir.
Run from project root:
  python3 src/run_round32.py pilot <benches_dir>
  python3 src/run_round32.py 752 <benches_dir>
  python3 src/run_round32.py 753 <benches_dir>
Requires stitch-core==0.1.29 (conversion utilities only for
learned inventions; rewrite via own syntactic matcher, validated
against stitch rewrite in prereg pilot)."""
import sys, os, json, glob, random, statistics, hashlib, copy, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_round26 as r26
import stitch_core

DOMAINS = ['list', 'logo', 'text', 'towers', 'physics']
DRAWS = 20

# ---------- DreamCoder invention conversion ----------
def conv_abs(name, e, nm):
    s = e[1:] if e.startswith('#') else e
    for nm_name, anon in reversed(nm):
        s = s.replace(anon, nm_name)
    s = s.replace('#(', '(').replace('(lambda ', '(lam ')
    sexpr, n = stitch_core.strip_lambdas(stitch_core.parse(s))
    body = stitch_core.show_sexpr(stitch_core.dc_to_stitch_vars(sexpr, 0, n))
    if n > 1:  # stitch # numbering is reverse of DC conversion output
        body = re.sub(r'#(\d+)', lambda m: f"#{n-1-int(m.group(1))}", body)
    return stitch_core.Abstraction(name, body, n)

def load_bench(path):
    raw = open(path, 'rb').read()
    d = json.loads(raw)
    conv = stitch_core.from_dreamcoder(d)
    old = {p['expression'] for p in d['DSL']['productions']}
    new = [p['expression'] for p in d['info']['new_grammar']['productions']
           if p['expression'] not in old]
    learned = [conv_abs(f'fn_{i}', e, conv['name_mapping'])
               for i, e in enumerate(new)]
    run = path.split('/')[-2]
    return {'path': path, 'run': run, 'domain': run.split('_')[0],
            'bench': path.split('/')[-1], 'iteration': d['info']['iteration'],
            'sha256': hashlib.sha256(raw).hexdigest(),
            'programs': conv['programs'], 'tasks': conv['tasks'],
            'learned': learned}

# ---------- syntactic matcher (partial-application prefix) ----------
def match(pat, tgt, caps):
    if isinstance(pat, str):
        if pat.startswith('#') and pat[1:].isdigit():
            i = int(pat[1:])
            if i in caps:
                return caps[i] == tgt
            caps[i] = tgt
            return True
        return pat == tgt
    if not isinstance(tgt, list) or len(pat) > len(tgt):
        return False
    return all(match(p, t, caps) for p, t in zip(pat, tgt))

def all_matches(pat, tree, path=()):
    out = []
    caps = {}
    if match(pat, tree, caps):
        extra = tree[len(pat):] if isinstance(pat, list) and isinstance(tree, list) else []
        out.append((path, dict(caps), tree, extra))
    if isinstance(tree, list):
        for i, c in enumerate(tree):
            out += all_matches(pat, c, path + (i,))
    return out

def cost(t):
    return r26.body_cost(t)

def apply_abs(trees, abs_):
    pat = r26.parse(abs_.body)
    used = 0
    out = []
    for prog in trees:
        ms = []
        for path, caps, sub, extra in all_matches(pat, prog):
            if any(i not in caps for i in range(abs_.arity)):
                continue
            app = [abs_.name] + [caps[i] for i in range(abs_.arity)] + list(extra)
            saving = cost(sub) - cost(app)
            if saving > 0:
                ms.append((saving, len(r26.leaves(sub)), path, app))
        ms.sort(key=lambda x: (-x[0], -x[1], x[2]))
        chosen, used_paths = [], []
        for saving, _, path, app in ms:
            if any(path[:len(u)] == u or u[:len(path)] == path for u in used_paths):
                continue
            chosen.append((path, app))
            used_paths.append(path)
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

def taskmin_total(programs, tasks, abstractions):
    trees = [r26.parse(p) for p in programs]
    orig = {}
    for t, tr in zip(tasks, trees):
        orig[t] = min(orig.get(t, 10**18), cost(tr))
    used = []
    for a in abstractions:
        trees, u = apply_abs(trees, a)
        used.append(u)
    fin = {}
    for t, tr in zip(tasks, trees):
        fin[t] = min(fin.get(t, 10**18), cost(tr))
    lib = sum(cost(r26.parse(a.body)) for a in abstractions)
    return {'total': sum(fin.values()) + lib, 'orig': sum(orig.values()),
            'final': sum(fin.values()), 'lib': lib, 'used': used,
            'per_task_orig': orig, 'per_task_final': fin}

# ---------- null constructions (round26/29/30, adapted) ----------
def subtrees(t, out):
    if isinstance(t, list):
        out.append(t)
        for x in t[1:]:
            subtrees(x, out)
    return out

def is_num(tok):
    try:
        float(tok)
        return True
    except Exception:
        return False

def l2c_library(learned, train, rng, relax_counts, by_leaves=None):
    if by_leaves is None:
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
            cand = [s for L, ss in by_leaves.items() if abs(L - target) <= tol for s in ss]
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

def leaf_paths_of(t):
    out = []
    def walk(x, path):
        if isinstance(x, list):
            for i, c in enumerate(x):
                if i == 0 and path == ():
                    continue
                walk(c, path + (i,))
        else:
            out.append(path)
    walk(t, ())
    return out

def skeleton(t):
    if isinstance(t, list):
        return ('L',) + tuple(skeleton(x) for x in t[1:])
    return ('S',)

def get_at(t, path):
    for i in path:
        t = t[i]
    return t

def set_at(t, path, val):
    node = t
    for i in path[:-1]:
        node = node[i]
    node[path[-1]] = val

def candidates(train):
    import itertools
    groups = collections.defaultdict(list)
    for pi, prog in enumerate(train):
        tree = r26.parse(prog)
        stack = [(tree, ())]
        while stack:
            node, path = stack.pop()
            if isinstance(node, list) and node and isinstance(node[0], str) \
                    and not is_num(node[0]):
                lp = leaf_paths_of(node)
                vals = tuple(get_at(node, p) for p in lp)
                groups[(skeleton(node), node[0])].append(((pi, path), node, lp, vals))
            if isinstance(node, list):
                for i, c in enumerate(node):
                    if isinstance(c, list):
                        stack.append((c, path + (i,)))
    cands = []
    for (skel, head), occs in groups.items():
        if len(occs) < 2:
            continue
        lp = occs[0][2]
        rows = [o[3] for o in occs]
        npos = len(rows[0])
        varying = [p for p in range(npos) if len({r[p] for r in rows}) > 1]
        if len(varying) > 15:
            varying = sorted(varying, key=lambda p: -len({r[p] for r in rows}))[:15]
        for arity in range(0, 4):
            for V in itertools.combinations(sorted(varying), arity):
                fixed = [p for p in range(npos) if p not in V]
                buckets = collections.defaultdict(list)
                for oi, r in enumerate(rows):
                    buckets[tuple(r[p] for p in fixed)].append(oi)
                key, idxs = max(buckets.items(), key=lambda kv: len(kv[1]))
                if len(idxs) < 2:
                    continue
                match_ = [occs[i] for i in idxs]
                if any(len({o[3][p] for o in match_}) < 2 for p in V):
                    continue
                frag = json.loads(json.dumps(occs[0][1]))
                for j, p in enumerate(fixed):
                    set_at(frag, lp[p], key[j])
                for j, p in enumerate(sorted(V)):
                    set_at(frag, lp[p], f"#{arity-1-j}")
                cands.append({'body': r26.show(frag), 'arity': arity,
                              'leaves': len(r26.leaves(frag)), 'count': len(idxs),
                              'occ': {o[0] for o in match_}})
    best = {}
    for c in cands:
        k = (c['body'], c['arity'])
        if k not in best or c['count'] > best[k]['count']:
            best[k] = c
    ranked = sorted(best.values(), key=lambda c: (-c['count'], -c['leaves'], c['body']))
    keep, seen = [], collections.Counter()
    for c in ranked:
        b = (c['arity'], c['leaves'])
        if seen[b] < 100:
            keep.append(c)
            seen[b] += 1
    return keep

def l2f_library(learned, train, rng):
    cands = candidates(train)
    slots = [{'name': a.name, 'arity': a.arity,
              'target': len(r26.leaves(r26.parse(a.body))), 'filled': None}
             for a in learned]
    selected = []
    relax = collections.Counter()
    def overlap_ok(c):
        for s in selected:
            inter = len(c['occ'] & s['occ'])
            if inter / min(len(c['occ']), len(s['occ'])) > 0.5:
                return False
        return True
    for stage, (tol, check_overlap) in enumerate(
            [(2, True), (4, True), (10**9, True), (10**9, False)]):
        for c in cands:
            if any(s['filled'] is c for s in slots):
                continue
            if any(s['body'] == c['body'] for s in selected):
                continue
            if check_overlap and not overlap_ok(c):
                continue
            open_slots = [s for s in slots if s['filled'] is None
                          and s['arity'] == c['arity']
                          and abs(c['leaves'] - s['target']) <= tol]
            if not open_slots:
                continue
            slot = min(open_slots,
                       key=lambda s: (abs(c['leaves'] - s['target']), slots.index(s)))
            slot['filled'] = c
            selected.append(c)
            if stage > 0:
                relax[f'stage{stage}'] += 1
        if all(s['filled'] is not None for s in slots):
            break
    lib, fallback = [], 0
    l2c = None
    for i, s in enumerate(slots):
        if s['filled'] is not None:
            lib.append(stitch_core.Abstraction(s['name'], s['filled']['body'], s['arity']))
        else:
            if l2c is None:
                l2c = l2c_library(learned, train, rng, {})
            lib.append(l2c[i])
            fallback += 1
    info = {'n_candidates': len(cands), 'relax': dict(relax),
            'l2c_fallback_slots': fallback,
            'selected': [{'body': s['filled']['body'] if s['filled'] else None,
                          'arity': s['arity'],
                          'count': s['filled']['count'] if s['filled'] else None}
                         for s in slots]}
    return lib, info

def boot_ci(vals, seed=777, n=4000):
    rng = random.Random(seed)
    m = len(vals)
    means = sorted(statistics.mean(vals[rng.randrange(m)] for _ in range(m))
                   for _ in range(n))
    return [means[int(0.025 * n)], means[int(0.975 * n)]]

# ---------- stages ----------
def bench_row(b, idx):
    progs, tasks, learned = b['programs'], b['tasks'], b['learned']
    lt = taskmin_total(progs, tasks, learned)
    orig, gain_abs = lt['orig'], lt['orig'] - lt['total']
    row = {'domain': b['domain'], 'run': b['run'], 'bench': b['bench'],
           'iteration': b['iteration'], 'sha256': b['sha256'],
           'n_programs': len(progs), 'n_tasks': len(set(tasks)),
           'n_inventions': len(learned),
           'inventions': [{'name': a.name, 'arity': a.arity, 'body': a.body}
                          for a in learned],
           'orig': orig, 'learned_total': lt['total'],
           'gain': gain_abs / orig if orig else None,
           'learned_used': lt['used']}
    if gain_abs <= 0:
        row['excluded_gain_le_0'] = True
        return row
    freq = r26.prim_pool(progs)
    # L2c pool prebuilt once per bench
    pool = []
    for prog in progs:
        for s in subtrees(r26.parse(prog), []):
            if isinstance(s, list) and s and isinstance(s[0], str) and not is_num(s[0]):
                pool.append(s)
    by_leaves = {}
    for s in pool:
        by_leaves.setdefault(len(r26.leaves(s)), []).append(s)
    for level, key in [(1, 'l1'), (2, 'l2'), (3, 'l3')]:
        recs = []
        for draw in range(DRAWS):
            rng = random.Random(103000 + idx * 100 + draw)
            nulls = r26.make_nulls(learned, freq, rng, level)
            nt = taskmin_total(progs, tasks, nulls)
            recs.append((orig - nt['total']) / gain_abs)
        row[f'recovery_{key}_draws'] = recs
        row[f'recovery_{key}'] = statistics.mean(recs)
        row[f'null_gain_abs_{key}'] = statistics.mean(recs) * gain_abs
    recs, relax = [], {}
    for draw in range(DRAWS):
        rng = random.Random(103000 + idx * 100 + 50 + draw)
        nulls = l2c_library(learned, progs, rng, relax, by_leaves=by_leaves)
        nt = taskmin_total(progs, tasks, nulls)
        recs.append((orig - nt['total']) / gain_abs)
    row['recovery_l2c_draws'] = recs
    row['recovery_l2c'] = statistics.mean(recs)
    row['null_gain_abs_l2c'] = statistics.mean(recs) * gain_abs
    row['l2c_relax_counts'] = {str(k): v for k, v in relax.items()}
    lib, info = l2f_library(learned, progs, random.Random(103000 + idx * 100 + 99))
    ft = taskmin_total(progs, tasks, lib)
    row['recovery_l2f'] = (orig - ft['total']) / gain_abs
    row['null_gain_abs_l2f'] = orig - ft['total']
    row['learned_gain_abs'] = gain_abs
    row['l2f_total'] = ft['total']
    row['l2f_info'] = info
    # downstream: task coverage + removal (753 quantities, computed here)
    cov_l = statistics.mean([1.0 if lt['per_task_final'][t] < lt['per_task_orig'][t]
                             else 0.0 for t in lt['per_task_orig']])
    cov_f = statistics.mean([1.0 if ft['per_task_final'][t] < ft['per_task_orig'][t]
                             else 0.0 for t in ft['per_task_orig']])
    row['task_coverage_learned'] = cov_l
    row['task_coverage_l2f'] = cov_f
    row['removal_cost_frac'] = gain_abs / orig
    row['mdl_proxy_per_task'] = gain_abs / len(lt['per_task_orig'])
    return row

def stage752(benches_dir):
    files = sorted(glob.glob(os.path.join(benches_dir, '*', 'bench*.json')))
    rows = []
    for idx, f in enumerate(files):
        b = load_bench(f)
        r = bench_row(b, idx)
        rows.append(r)
        print('752', r['domain'], r['bench'], 'gain',
              None if r['gain'] is None else round(r['gain'], 4),
              'rec_l2f', None if 'recovery_l2f' not in r else round(r['recovery_l2f'], 3),
              'rec_l2c', None if 'recovery_l2c' not in r else round(r['recovery_l2c'], 3),
              flush=True)
    domains = {}
    for dom in DOMAINS + ['origami']:
        rs = [r for r in rows if r['domain'] == dom and 'recovery_l2f' in r]
        excl = [r for r in rows if r['domain'] == dom and 'recovery_l2f' not in r]
        summ = {'n_benches': len(rs) + len(excl), 'n_included': len(rs),
                'n_excluded_gain_le_0': len(excl)}
        for key in ('gain', 'recovery_l1', 'recovery_l2', 'recovery_l3',
                    'recovery_l2c', 'recovery_l2f',
                    'task_coverage_learned', 'task_coverage_l2f'):
            vals = [r[key] for r in rs]
            if vals:
                summ[key] = {'mean': statistics.mean(vals),
                             'median': statistics.median(vals),
                             'ci95_bench_bootstrap': boot_ci(vals)}
        # aggregate (gain-weighted) recovery per level
        denom = sum(r['learned_gain_abs'] for r in rs)
        for key in ('l1', 'l2', 'l3', 'l2c', 'l2f'):
            if rs and denom:
                summ[f'aggregate_recovery_{key}'] = \
                    sum(r[f'null_gain_abs_{key}'] for r in rs) / denom
        # run-level means for l2f
        runs = {}
        for r in rs:
            runs.setdefault(r['run'], []).append(r['recovery_l2f'])
        summ['run_mean_recovery_l2f'] = {k: statistics.mean(v) for k, v in runs.items()}
        domains[dom] = summ
        print('752 domain', dom, summ['n_included'], '/', summ['n_benches'],
              'rec_l2f', round(summ['recovery_l2f']['mean'], 3) if rs else None,
              'rec_l1', round(summ['recovery_l1']['mean'], 3) if rs else None, flush=True)
    hier = {f'aggregate_recovery_{key}': statistics.mean(
                [domains[d][f'aggregate_recovery_{key}'] for d in DOMAINS])
            for key in ('l1', 'l2', 'l3', 'l2c', 'l2f')}
    hier['recovery_l2f'] = hier['aggregate_recovery_l2f']
    hier['recovery_l1'] = hier['aggregate_recovery_l1']
    hier['mean_of_ratios_l2f'] = statistics.mean(
        [domains[d]['recovery_l2f']['mean'] for d in DOMAINS])
    replicated = (0.10 <= hier['recovery_l2f'] <= 0.60
                  and hier['recovery_l2f'] - hier['recovery_l1'] >= 0.05)
    verdict = ('REPLICATED: hier L2f recovery in [0.10,0.60] and exceeds L1 by >=0.05'
               if replicated else
               'NOT REPLICATED under frozen criteria')
    return {'rows': rows, 'domains': domains, 'hier': hier, 'verdict': verdict,
            'data_source': 'mlb2251/compression_benchmark main '
                           '3bb7ea1fe318bcee24791678344a6401ae1daa94'}

def stage753(benches_dir):
    files = sorted(glob.glob(os.path.join(benches_dir, '*', 'bench*.json')))
    rows = []
    for idx, f in enumerate(files):
        b = load_bench(f)
        progs, tasks, learned = b['programs'], b['tasks'], b['learned']
        lt = taskmin_total(progs, tasks, learned)
        orig, gain_abs = lt['orig'], lt['orig'] - lt['total']
        # pure-null pseudo-learned: L2c libraries as fake libraries
        pool = []
        for prog in progs:
            for s in subtrees(r26.parse(prog), []):
                if isinstance(s, list) and s and isinstance(s[0], str) and not is_num(s[0]):
                    pool.append(s)
        by_leaves = {}
        for s in pool:
            by_leaves.setdefault(len(r26.leaves(s)), []).append(s)
        pseudo_gains = []
        for draw in range(DRAWS):
            rng = random.Random(104000 + idx * 100 + draw)
            nulls = l2c_library(learned, progs, rng, {}, by_leaves=by_leaves)
            nt = taskmin_total(progs, tasks, nulls)
            pseudo_gains.append((orig - nt['total']) / orig)
        # label-shuffled corpus: permute primitive labels, learned gain collapse
        freq = r26.prim_pool(progs)
        vocab = list(freq.keys())
        rng = random.Random(104000 + idx * 100 + 77)
        perm = vocab[:]
        rng.shuffle(perm)
        mapping = dict(zip(vocab, perm))
        def relabel(t):
            if isinstance(t, list):
                return [relabel(x) for x in t]
            if t.startswith('#') or t.startswith('$') or t == 'lam':
                return t
            return mapping.get(t, t)
        shuffled = [r26.show(relabel(r26.parse(p))) for p in progs]
        st = taskmin_total(shuffled, tasks, learned)
        rows.append({'domain': b['domain'], 'run': b['run'], 'bench': b['bench'],
                     'learned_gain': gain_abs / orig if orig else None,
                     'pseudo_null_gain_draws': pseudo_gains,
                     'pseudo_null_gain_mean': statistics.mean(pseudo_gains),
                     'pseudo_null_gain_gt_0_frac':
                         statistics.mean([1.0 if g > 0 else 0.0 for g in pseudo_gains]),
                     'shuffled_corpus_learned_gain': (st['orig'] - st['total']) / st['orig']})
        print('753', b['domain'], b['bench'],
              'learned_gain', round(rows[-1]['learned_gain'], 4),
              'pseudo_mean', round(rows[-1]['pseudo_null_gain_mean'], 4),
              'shuffled_gain', round(rows[-1]['shuffled_corpus_learned_gain'], 4),
              flush=True)
    summ = {}
    for dom in DOMAINS + ['origami']:
        rs = [r for r in rows if r['domain'] == dom]
        summ[dom] = {
            'learned_gain_mean': statistics.mean([r['learned_gain'] for r in rs]),
            'pseudo_null_gain_mean': statistics.mean([r['pseudo_null_gain_mean'] for r in rs]),
            'pseudo_null_gt_0_frac': statistics.mean([r['pseudo_null_gain_gt_0_frac'] for r in rs]),
            'shuffled_gain_mean': statistics.mean([r['shuffled_corpus_learned_gain'] for r in rs])}
    return {'rows': rows, 'domains': summ}

if __name__ == '__main__':
    stage, benches_dir = sys.argv[1], sys.argv[2]
    if stage == 'pilot':
        import time
        for dom in DOMAINS:
            f = sorted(glob.glob(os.path.join(benches_dir, f'{dom}*', 'bench*.json')))[0]
            t0 = time.time()
            r = bench_row(load_bench(f), 0)
            print('pilot', dom, r['bench'], 'secs', round(time.time() - t0, 1),
                  'gain', r['gain'], 'rec_l2f', r.get('recovery_l2f'))
    elif stage == '752':
        res = stage752(benches_dir)
        json.dump(res, open('results/round32_752.json', 'w'),
                  ensure_ascii=False, indent=1)
        print('752 DONE', res['verdict'], 'hier', res['hier'])
    elif stage == '753':
        res = stage753(benches_dir)
        json.dump(res, open('results/round32_753.json', 'w'),
                  ensure_ascii=False, indent=1)
        print('753 DONE', res['domains'])
