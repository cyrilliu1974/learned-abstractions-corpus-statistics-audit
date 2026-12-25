#!/usr/bin/env python3
"""Round37 stage 762: slot-matched M2 kill test. Prereg ROUND37_PREREG.md.
Run from project root: python3 src/run_round37.py (from reproduce/; corpora in $CORPORA_DIR, default data/corpora)"""
import sys, os, json, random, statistics, math, collections, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_round26 as r26
import stitch_core
from run_round29 import total, boot_ci
from run_round30 import candidates
from run_round35 import split, score, select_library
from run_round36 import standardize, kmeans, entropy, lib_of, DOMAINS, SEEDS, K

def stamp_scores(cands, stamps, utils):
    mu, sd = statistics.mean(utils), statistics.pstdev(utils) or 1.0
    z = [(u - mu) / sd for u in utils]
    vals = []
    for pos in range(2):
        d = {}
        for s in range(8):
            mem = [z[i] for i in range(len(cands)) if stamps[i][pos] == s]
            d[s] = statistics.mean(mem) if mem else 0.0
        vals.append(d)
    return [vals[0][stamps[i][0]] + vals[1][stamps[i][1]]
            for i in range(len(cands))]

def ordered(cands, scores, seed):
    rng = random.Random(seed * 31 + 7)
    idx = sorted(range(len(cands)),
                 key=lambda i: (-scores[i], rng.random()))
    return [cands[i] for i in idx]

def greedy_slot(learned, train, cands, utils):
    slots = [{'name': a.name, 'arity': a.arity,
              'target': len(r26.leaves(r26.parse(a.body)))}
             for a in learned]
    chosen, chosen_bodies = [], set()
    for slot in slots:
        def overlap_ok(c):
            return all(len(c['occ'] & s['occ']) /
                       min(len(c['occ']), len(s['occ'])) <= 0.5
                       for s in chosen)
        elig = []
        for tol, chk in ((2, True), (4, True), (10**9, True), (10**9, False)):
            elig = [c for c in cands
                    if c['body'] not in chosen_bodies
                    and c['arity'] == slot['arity']
                    and abs(c['leaves'] - slot['target']) <= tol
                    and (overlap_ok(c) if chk else True)]
            if elig:
                break
        if not elig:
            chosen.append(None); continue
        short = sorted(elig, key=lambda c: -score(c))[:50]
        best, best_t = None, None
        base = [c for c in chosen if c]
        for c in short:
            t, _ = total(train, lib_of(base + [c]), 10**18)
            if best_t is None or t < best_t or \
                    (t == best_t and c['body'] < best['body']):
                best, best_t = c, t
        chosen.append(best); chosen_bodies.add(best['body'])
    return [stitch_core.Abstraction(s['name'], c['body'], s['arity'])
            if c else None for s, c in zip(slots, chosen)], chosen

def rec_of(held, lib, orig, gain_abs):
    t, pan = total(held, lib, orig)
    return (orig - t) / gain_abs, t, pan

def one(args):
    name, seed, stored = args
    train, held = split(name, seed)
    learned = [stitch_core.Abstraction(a['name'], a['body'], a['arity'])
               for a in stored['abstractions']]
    l_total, orig, _, _ = r26.total_cost(held, learned)
    assert orig == stored['orig'] and l_total == stored['learned_total']
    gain_abs = orig - l_total
    cands = candidates(train)
    utils = [score(c) for c in cands]
    row = {'seed': seed, 'n_candidates': len(cands)}
    # L2f reproduction gate via same select_library, frequency order
    lib_f, info_f = select_library(learned, train,
                                   random.Random(seed * 777 + 1), cands)
    row['recovery_l2f'], _, _ = rec_of(held, lib_f, orig, gain_abs)
    row['l2f_repro_eq'] = abs(row['recovery_l2f']
                              - stored['recovery_l2f']) < 1e-12
    row['l2f_relax'] = info_f['relax']
    # learned symbols, frozen, slot-matched
    feats_a = standardize([[math.log(c['count']), c['leaves'], c['arity'],
                            math.log(len({p for p, _ in c['occ']}))]
                           for c in cands])
    feats_b = standardize([[c['leaves'], c['arity']] for c in cands])
    stamps = list(zip(kmeans(feats_a), kmeans(feats_b)))
    sc = stamp_scores(cands, stamps, utils)
    lib_s, info_s = select_library(learned, train,
                                   random.Random(seed * 777 + 1),
                                   ordered(cands, sc, seed))
    row['recovery_symbol'], _, _ = rec_of(held, lib_s, orig, gain_abs)
    row['symbol_relax'] = info_s['relax']
    row['symbol_fallback'] = info_s['l2c_fallback_slots']
    # random placebo x5, slot-matched
    recs = []
    for d in range(5):
        perm = stamps[:]
        random.Random(seed * 101 + d).shuffle(perm)
        lib_r, _ = select_library(
            learned, train, random.Random(seed * 777 + 1),
            ordered(cands, stamp_scores(cands, perm, utils), seed))
        r, _, _ = rec_of(held, lib_r, orig, gain_abs)
        recs.append(r)
    row['recovery_random_draws'] = recs
    row['recovery_random'] = statistics.mean(recs)
    # greedy ceiling, same slots
    lib_g, chosen_g = greedy_slot(learned, train, cands, utils)
    if any(a is None for a in lib_g):
        # fill empty slots via L2f library positions (declared)
        lib_g = [a if a is not None else lib_f[i]
                 for i, a in enumerate(lib_g)]
        row['greedy_fallback_slots'] = sum(1 for c in chosen_g if c is None)
    else:
        row['greedy_fallback_slots'] = 0
    row['recovery_greedy_ceiling'], _, _ = rec_of(held, lib_g, orig, gain_abs)
    usage = collections.Counter(s for pair in stamps for s in pair)
    card_bits = statistics.median(
        [math.log2(r26.body_cost(r26.parse(c['body'])) + 1) for c in cands])
    row['void'] = {'V1_cap_ge_card': 6.0 >= card_bits,
                   'card_bits_median': card_bits,
                   'V2_entropy': entropy(usage),
                   'V3_unused_frac': 1 - len(usage) / 8}
    print('762', name, seed,
          {k: round(v, 3) for k, v in row.items()
           if k.startswith('recovery_') and isinstance(v, float)},
          'repro', row['l2f_repro_eq'], flush=True)
    return row

def main():
    stored_all = json.load(open('results/round31_749.json'))
    from multiprocessing import Pool
    domains = {}
    for name in DOMAINS:
        stored = {r['seed']: r for r in stored_all['domains'][name]['per_seed']}
        with Pool(2) as pool:
            per_seed = pool.map(one, [(name, s, stored[s]) for s in SEEDS])
        summ = {'per_seed': per_seed,
                'l2f_repro_all': all(r['l2f_repro_eq'] for r in per_seed)}
        for key in ('recovery_l2f', 'recovery_symbol', 'recovery_random',
                    'recovery_greedy_ceiling'):
            vals = [r[key] for r in per_seed]
            summ[key] = {'mean': statistics.mean(vals),
                         'ci95': boot_ci(vals, seed=777)}
        for tag, a, b in (('delta_symbol_l2f', 'recovery_symbol', 'recovery_l2f'),
                          ('delta_ceiling_l2f', 'recovery_greedy_ceiling',
                           'recovery_l2f'),
                          ('delta_symbol_random', 'recovery_symbol',
                           'recovery_random')):
            ds = [r[a] - r[b] for r in per_seed]
            summ[tag] = {'mean': statistics.mean(ds),
                         'ci95': boot_ci(ds, seed=777),
                         'seeds_up': sum(1 for d in ds if d > 0)}
        domains[name] = summ
        print('762 domain', name,
              {k: round(summ[k]['mean'], 4) for k in summ
               if k.startswith('recovery_')}, flush=True)
    hier = {k: statistics.mean([domains[n][k]['mean'] for n in DOMAINS])
            for k in domains[DOMAINS[0]] if k.startswith('recovery_')}
    space = hier['recovery_greedy_ceiling'] - hier['recovery_l2f']
    delta = hier['recovery_symbol'] - hier['recovery_l2f']
    both_up = all(domains[n]['recovery_symbol']['mean'] >
                  domains[n]['recovery_l2f']['mean'] for n in DOMAINS)
    if not all(domains[n]['l2f_repro_all'] for n in DOMAINS):
        verdict = 'NO VERDICT: L2f reproduction gate failed'
    elif space < 0.10:
        verdict = ('INCONCLUSIVE-BY-SPACE: usable space %.4f < 0.10; '
                   'symbol capture share %.4f' % (space, delta / space
                                                  if space else float('nan')))
    elif delta >= 0.10 and both_up:
        verdict = 'M2 PASS'
    else:
        verdict = 'M2 FAIL: stop symbol-bottleneck line, negative result'
    out = {'domains': domains, 'hier': hier, 'usable_space': space,
           'delta_symbol_l2f_hier': delta, 'both_domains_up': both_up,
           'capture_share': delta / space if space else None,
           'verdict': verdict}
    json.dump(out, open('results/round37_762.json', 'w'),
              ensure_ascii=False, indent=1)
    print('762 DONE', verdict, 'hier',
          {k: round(v, 4) for k, v in hier.items()},
          'space', round(space, 4), 'delta', round(delta, 4),
          'both_up', both_up)

if __name__ == '__main__':
    main()
