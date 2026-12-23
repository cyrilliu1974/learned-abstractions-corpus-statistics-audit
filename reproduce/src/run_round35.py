#!/usr/bin/env python3
"""Round35 stage 760: L2s saving-ranked baseline. Prereg ROUND35_PREREG.md.
Run from project root:
  python3 src/run_round35.py pilot  (seed 102000, excluded)
  python3 src/run_round35.py 760
Only change vs L2f: candidate ranking key. Candidate generation copied
verbatim from run_round30.candidates; equivalence asserted in pilot and
per split (rank='f' order == original). Selection copied from
run_round30.l2f_library with candidate list as parameter.
Corpora in $CORPORA_DIR/cogsci_<name>.json (default: data/corpora),
SHA256 checked vs run_round30.SHA.
stitch-core==0.1.29."""
import sys, os, json, random, statistics, hashlib, collections, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_round26 as r26
import stitch_core
from run_round29 import l2c_library, total, boot_ci, is_num
from run_round30 import l2f_library, candidates as candidates_orig, SHA
from run_round30 import leaf_paths, skeleton, get_at, set_at

CORPUS_DIR = os.environ.get('CORPORA_DIR', 'data/corpora')

def score(c):
    bc = r26.body_cost(r26.parse(c['body']))
    saving = bc - 100 * c['arity'] - (100 + c['arity'])
    return c['count'] * saving - bc

def candidates_ranked(train, rank):
    """Verbatim run_round30.candidates except ranking key (rank='s')."""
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
    if rank == 'f':
        ranked = sorted(best.values(),
                        key=lambda c: (-c['count'], -c['leaves'], c['body']))
    else:
        for c in best.values():
            c['score'] = score(c)
        ranked = sorted(best.values(),
                        key=lambda c: (-c['score'], -c['count'],
                                       -c['leaves'], c['body']))
    keep, seen = [], collections.Counter()
    for c in ranked:
        b = (c['arity'], c['leaves'])
        if seen[b] < 100:
            keep.append(c); seen[b] += 1
    return keep

def select_library(learned, train, rng, cands):
    """Verbatim selection half of run_round30.l2f_library."""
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
                          'arity': s['arity'],
                          'count': s['filled']['count'] if s['filled'] else None,
                          'score': s['filled'].get('score') if s['filled'] else None}
                         for s in slots]}
    return lib, info

def split(name, seed):
    progs = json.load(open(f'{CORPUS_DIR}/cogsci_{name}.json'))
    rng = random.Random(seed)
    idx = list(range(len(progs))); rng.shuffle(idx)
    return [progs[i] for i in idx[:150]], [progs[i] for i in idx[150:]]

def one(args):
    name, seed, stored = args
    train, held = split(name, seed)
    res = stitch_core.compress(train, iterations=10, max_arity=3, threads=1)
    learned = res.abstractions
    l_total, orig, _, _ = r26.total_cost(held, learned)
    gain_abs = orig - l_total
    # L2f via original implementation (reproduction)
    lib_f, info_f = l2f_library(learned, train, random.Random(seed * 777 + 1))
    f_total, f_pan = total(held, lib_f, orig)
    # equivalence: ranked-f candidate order == original candidates order
    cand_f = candidates_ranked(train, 'f')
    cand_o = candidates_orig(train)
    equiv = ([(c['body'], c['arity'], c['count'], c['leaves']) for c in cand_f]
             == [(c['body'], c['arity'], c['count'], c['leaves']) for c in cand_o])
    # L2s
    cand_s = candidates_ranked(train, 's')
    lib_s, info_s = select_library(learned, train,
                                   random.Random(seed * 777 + 1), cand_s)
    s_total, s_pan = total(held, lib_s, orig)
    repro = {
        'orig_eq': orig == stored['orig'],
        'learned_total_eq': l_total == stored['learned_total'],
        'abstractions_eq': ([{'name': a.name, 'arity': a.arity, 'body': a.body}
                             for a in learned] == stored['abstractions']),
        'l2f_total_eq': f_total == stored['l2f_total'],
        'candidates_equiv': equiv,
    }
    row = {'seed': seed, 'orig': orig, 'learned_total': l_total,
           'gain': gain_abs / orig,
           'l2f_total': f_total, 'l2f_panic': f_pan,
           'recovery_l2f': (orig - f_total) / gain_abs if gain_abs else None,
           'l2s_total': s_total, 'l2s_panic': s_pan,
           'recovery_l2s': (orig - s_total) / gain_abs if gain_abs else None,
           'repro': repro, 'l2f_info': info_f, 'l2s_info': info_s}
    print('760', name, seed, 'rec_l2f', round(row['recovery_l2f'], 3),
          'rec_l2s', round(row['recovery_l2s'], 3),
          'repro', all(repro.values()), flush=True)
    return row

def pilot():
    name, seed = 'nuts-bolts', 102000
    train, held = split(name, seed)
    res = stitch_core.compress(train, iterations=10, max_arity=3, threads=1)
    learned = res.abstractions
    lib_o, info_o = l2f_library(learned, train, random.Random(seed * 777 + 1))
    cand_f = candidates_ranked(train, 'f')
    cand_o = candidates_orig(train)
    print('candidates equiv',
          [(c['body'], c['arity'], c['count']) for c in cand_f]
          == [(c['body'], c['arity'], c['count']) for c in cand_o],
          len(cand_f), len(cand_o))
    lib_m, info_m = select_library(learned, train,
                                   random.Random(seed * 777 + 1), cand_f)
    print('selection equiv', [a.body for a in lib_m] == [a.body for a in lib_o],
          info_m['relax'], info_o['relax'])
    cand_s = candidates_ranked(train, 's')
    lib_s, info_s = select_library(learned, train,
                                   random.Random(seed * 777 + 1), cand_s)
    l_total, orig, _, _ = r26.total_cost(held, learned)
    for tag, lib in (('l2f', lib_o), ('l2s', lib_s)):
        t, pan = total(held, lib, orig)
        print(tag, 'total', t, 'panic', pan,
              'recovery', round((orig - t) / (orig - l_total), 4))

def stage760():
    for name, sha in SHA.items():
        raw = open(f'{CORPUS_DIR}/cogsci_{name}.json', 'rb').read()
        assert hashlib.sha256(raw).hexdigest() == sha, f'SHA mismatch {name}'
    stored_all = json.load(open('results/round31_749.json'))
    from multiprocessing import Pool
    domains, repro_fail = {}, []
    for name in SHA:
        stored = {r['seed']: r for r in stored_all['domains'][name]['per_seed']}
        seeds = list(range(102100, 102140))
        with Pool(4) as pool:
            per_seed = pool.map(one, [(name, s, stored[s]) for s in seeds])
        for r in per_seed:
            if not all(r['repro'].values()):
                repro_fail.append({'domain': name, 'seed': r['seed'],
                                   'repro': r['repro']})
            if abs(r['recovery_l2f'] - stored[r['seed']]['recovery_l2f']) >= 1e-12:
                repro_fail.append({'domain': name, 'seed': r['seed'],
                                   'recovery_diff': r['recovery_l2f']
                                   - stored[r['seed']]['recovery_l2f']})
        summ = {'sha256': SHA[name], 'per_seed': per_seed}
        for key in ('recovery_l2f', 'recovery_l2s'):
            vals = [r[key] for r in per_seed]
            summ[key] = {'mean': statistics.mean(vals),
                         'sd': statistics.stdev(vals),
                         'ci95': boot_ci(vals, seed=777)}
        deltas = [r['recovery_l2s'] - r['recovery_l2f'] for r in per_seed]
        summ['delta'] = {'mean': statistics.mean(deltas),
                         'ci95': boot_ci(deltas, seed=777),
                         'seeds_up': sum(1 for d in deltas if d > 0),
                         'seeds_down': sum(1 for d in deltas if d < 0),
                         'seeds_tie': sum(1 for d in deltas if d == 0)}
        summ['l2s_panics'] = sum(r['l2s_panic'] for r in per_seed)
        summ['l2f_panics'] = sum(r['l2f_panic'] for r in per_seed)
        summ['l2s_fallback_slots'] = sum(r['l2s_info']['l2c_fallback_slots']
                                         for r in per_seed)
        summ['l2f_fallback_slots'] = sum(r['l2f_info']['l2c_fallback_slots']
                                         for r in per_seed)
        for tag in ('l2f', 'l2s'):
            rc = collections.Counter()
            for r in per_seed:
                rc.update(r[f'{tag}_info']['relax'])
            summ[f'{tag}_relax'] = dict(rc)
        domains[name] = summ
        print('760 domain', name,
              'l2f', round(summ['recovery_l2f']['mean'], 4),
              'l2s', round(summ['recovery_l2s']['mean'], 4),
              'delta_pp', round(100 * summ['delta']['mean'], 2), flush=True)
    hier_f = statistics.mean([domains[n]['recovery_l2f']['mean'] for n in domains])
    hier_s = statistics.mean([domains[n]['recovery_l2s']['mean'] for n in domains])
    delta_pp = 100 * (hier_s - hier_f)
    domains_up = sum(1 for n in domains if domains[n]['delta']['mean'] > 0)
    if repro_fail:
        verdict = ('NO VERDICT: L2f reproduction gate failed '
                   f'({len(repro_fail)} mismatches); L2s descriptive only')
    elif delta_pp > 10 and domains_up >= 3:
        verdict = 'LARGE IMPROVEMENT: delta >10pp and >=3 domains up'
    elif delta_pp <= 5:
        verdict = 'LIMITED: delta <=5pp'
    else:
        verdict = 'MODERATE: other'
    out = {'domains': domains, 'hier_recovery_l2f': hier_f,
           'hier_recovery_l2s': hier_s, 'delta_pp': delta_pp,
           'domains_up': domains_up, 'repro_failures': repro_fail,
           'verdict': verdict}
    json.dump(out, open('results/round35_760.json', 'w'),
              ensure_ascii=False, indent=1)
    print('760 DONE', verdict, 'hier_l2f', round(hier_f, 4),
          'hier_l2s', round(hier_s, 4), 'delta_pp', round(delta_pp, 2),
          'domains_up', domains_up, 'repro_failures', len(repro_fail))

if __name__ == '__main__':
    if sys.argv[1] == 'pilot':
        pilot()
    else:
        stage760()
