#!/usr/bin/env python3
"""Round30 stage 746: L2f most-frequent-first baseline.
Prereg ROUND30_PREREG.md. Run from project root:
  python3 src/run_round30.py pilot   (seed 101000, excluded)
  python3 src/run_round30.py 746
Corpora in $CORPORA_DIR/cogsci_<name>.json (default: data/corpora), SHA256 checked vs round27 record.
stitch-core==0.1.29."""
import sys, os, json, random, statistics, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_round26 as r26
import stitch_core
from run_round29 import l2c_library, total, subtrees, is_num, boot_ci

SHA = {
    'nuts-bolts': '4e8ea30925b96736cb290f9f704167c4ca13e1a7da87eeaad2d5d0d0e29deb8d',
    'furniture': 'aa13ceb23c21fbb0c1ab3a33819b54f5594e27fbc16c632a40519d82d022eeb7',
    'wheels': '6fba388933764bbfab36f165eacb3da03d486df51b6022297a1c220e5ee7d5d6',
    'dials': '1d607e2371513a925dfcfc358c9d337cee7f317c68baf25f51fb3706ac71fedb',
}

def leaf_paths(t):
    """Leaf positions excluding root head, traversal order (same as L2c)."""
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
    """Frequent-pattern candidates: per shape group and variable subset
    (size<=3, varying positions only, cap 15 most-varying), the exact
    most-frequent fixed-value pattern. Amended after pilot (see prereg)."""
    import itertools
    groups = collections.defaultdict(list)
    for pi, prog in enumerate(train):
        tree = r26.parse(prog)
        stack = [(tree, ())]
        while stack:
            node, path = stack.pop()
            if isinstance(node, list) and node and isinstance(node[0], str) \
                    and not is_num(node[0]):
                lp = leaf_paths(node)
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
        lp = occs[0][2]; rows = [o[3] for o in occs]; npos = len(rows[0])
        varying = [p for p in range(npos) if len({r[p] for r in rows}) > 1]
        if len(varying) > 15:
            varying = sorted(varying,
                             key=lambda p: -len({r[p] for r in rows}))[:15]
        for arity in range(0, 4):
            for V in itertools.combinations(sorted(varying), arity):
                fixed = [p for p in range(npos) if p not in V]
                buckets = collections.defaultdict(list)
                for oi, r in enumerate(rows):
                    buckets[tuple(r[p] for p in fixed)].append(oi)
                key, idxs = max(buckets.items(), key=lambda kv: len(kv[1]))
                count = len(idxs)
                if count < 2:
                    continue
                match = [occs[i] for i in idxs]
                if any(len({o[3][p] for o in match}) < 2 for p in V):
                    continue
                frag = json.loads(json.dumps(occs[0][1]))
                for j, p in enumerate(fixed):
                    set_at(frag, lp[p], key[j])
                for j, p in enumerate(sorted(V)):
                    set_at(frag, lp[p], f"#{arity-1-j}")
                cands.append({'body': r26.show(frag), 'arity': arity,
                              'leaves': len(r26.leaves(frag)), 'count': count,
                              'occ': {o[0] for o in match}})
    best = {}
    for c in cands:
        k = (c['body'], c['arity'])
        if k not in best or c['count'] > best[k]['count']:
            best[k] = c
    ranked = sorted(best.values(),
                    key=lambda c: (-c['count'], -c['leaves'], c['body']))
    # keep top 100 per (arity, leaves) for selection tractability
    keep, seen = [], collections.Counter()
    for c in ranked:
        b = (c['arity'], c['leaves'])
        if seen[b] < 100:
            keep.append(c); seen[b] += 1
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
            lib.append(l2c[i]); fallback += 1
    info = {'n_candidates': len(cands), 'relax': dict(relax),
            'l2c_fallback_slots': fallback,
            'selected': [{'body': s['filled']['body'] if s['filled'] else None,
                          'arity': s['arity'], 'count': s['filled']['count'] if s['filled'] else None}
                         for s in slots]}
    return lib, info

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
    # paired L2c reference, 5 draws (same construction as 743)
    relax, l2c_totals, panics = {}, [], 0
    for draw in range(5):
        for attempt in range(20):
            l2c = l2c_library(learned, train,
                              random.Random(seed*1000 + draw*20 + attempt), relax)
            t, pan = total(held, l2c, orig)
            if not pan:
                break
            panics += 1
        l2c_totals.append(t)
    l2c_mean = statistics.mean(l2c_totals)
    row = {'seed': seed, 'orig': orig, 'learned_total': l_total,
           'n_abstractions': len(learned),
           'abstractions': [{'name': a.name, 'arity': a.arity, 'body': a.body}
                            for a in learned],
           'gain': gain_abs / orig,
           'l2f_total': f_total, 'l2f_panic': f_pan,
           'recovery_l2f': (orig - f_total) / gain_abs if gain_abs else None,
           'l2c_totals': l2c_totals, 'l2c_mean': l2c_mean, 'l2c_panics': panics,
           'recovery_l2c': (orig - l2c_mean) / gain_abs if gain_abs else None,
           'collapse_l2c': (orig - l2c_mean) / gain_abs if gain_abs else None,
           'l2f_info': info}
    print('746', name, seed, 'gain', round(row['gain'], 3),
          'rec_l2f', None if row['recovery_l2f'] is None else round(row['recovery_l2f'], 3),
          'rec_l2c', None if row['recovery_l2c'] is None else round(row['recovery_l2c'], 3),
          'fb', info['l2c_fallback_slots'], flush=True)
    return row

def stage746(seeds):
    for name, sha in SHA.items():
        raw = open(os.path.join(os.environ.get('CORPORA_DIR', 'data/corpora'), f'cogsci_{name}.json'), 'rb').read()
        assert hashlib.sha256(raw).hexdigest() == sha, f'SHA mismatch {name}'
    from multiprocessing import Pool
    domains = {}
    for name in SHA:
        with Pool(4) as pool:
            per_seed = pool.map(one, [(name, s) for s in seeds])
        summ = {'sha256': SHA[name], 'per_seed': per_seed}
        for key in ('gain', 'recovery_l2f', 'recovery_l2c'):
            vals = [r[key] for r in per_seed if r[key] is not None]
            summ[key] = {'mean': statistics.mean(vals), 'ci95': boot_ci(vals, seed=777)}
        summ['l2f_panics'] = sum(r['l2f_panic'] for r in per_seed)
        summ['l2c_panics'] = sum(r['l2c_panics'] for r in per_seed)
        summ['fallback_slots'] = sum(r['l2f_info']['l2c_fallback_slots'] for r in per_seed)
        domains[name] = summ
        print('746 domain', name, 'rec_l2f', round(summ['recovery_l2f']['mean'], 3),
              'rec_l2c', round(summ['recovery_l2c']['mean'], 3), flush=True)
    hier = statistics.mean([domains[n]['recovery_l2f']['mean'] for n in domains])
    hier_l2c = statistics.mean([domains[n]['recovery_l2c']['mean'] for n in domains])
    interp = ('RECOVERY>=60% value mostly frequency heuristic'
              if hier >= 0.60 else
              'RECOVERY<=30% selection load-bearing'
              if hier <= 0.30 else 'MIXED recovery 30-60%')
    return {'domains': domains, 'hier_recovery_l2f': hier,
            'hier_recovery_l2c': hier_l2c,
            'interpretation': interp, 'verdict': interp}

if __name__ == '__main__':
    if sys.argv[1] == 'pilot':
        import time; t0 = time.time()
        r = one(('nuts-bolts', 101000))
        print('pilot secs', round(time.time() - t0, 1),
              'rec_l2f', r['recovery_l2f'], 'rec_l2c', r['recovery_l2c'],
              'info', r['l2f_info']['n_candidates'], r['l2f_info']['relax'],
              r['l2f_info']['l2c_fallback_slots'])
        print([s['count'] for s in r['l2f_info']['selected']])
    else:
        res = stage746(list(range(101100, 101140)))
        json.dump(res, open('results/round30_746.json', 'w'),
                  ensure_ascii=False, indent=1)
        print('746 DONE', res['verdict'], round(res['hier_recovery_l2f'], 4))
