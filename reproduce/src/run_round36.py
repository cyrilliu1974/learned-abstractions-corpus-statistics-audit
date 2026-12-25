#!/usr/bin/env python3
"""Round36 stage 761: upper bounds + symbol-bottleneck M1 MVP.
Prereg ROUND36_PREREG.md. Run from project root:
  python3 src/run_round36.py (from reproduce/; corpora in $CORPORA_DIR, default data/corpora)"""
import sys, os, json, random, statistics, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_round26 as r26
import stitch_core
from run_round29 import total, boot_ci
from run_round30 import candidates
from run_round35 import split, score

DOMAINS = ['nuts-bolts', 'dials']
SEEDS = list(range(102100, 102112))
K = 10

def lib_of(cands):
    return [stitch_core.Abstraction(f'fn{i}', c['body'], c['arity'])
            for i, c in enumerate(cands)]

def recovery(held, cands, orig, gain_abs):
    t, pan = total(held, lib_of(cands), orig)
    return (orig - t) / gain_abs, t, pan

def greedy(eval_progs, cands):
    chosen, rest = [], list(cands)
    for _ in range(K):
        best, best_t = None, None
        for c in rest:
            t, _ = total(eval_progs, lib_of(chosen + [c]), 10**18)
            if best_t is None or t < best_t or (t == best_t and c['body'] < best['body']):
                best, best_t = c, t
        chosen.append(best); rest.remove(best)
    return chosen

def standardize(rows):
    cols = list(zip(*rows)); out = []
    stats = [(statistics.mean(c), statistics.pstdev(c) or 1.0) for c in cols]
    for r in rows:
        out.append([(r[j] - stats[j][0]) / stats[j][1] for j in range(len(r))])
    return out

def kmeans(rows, k=8, iters=50):
    n = len(rows)
    order = sorted(range(n), key=lambda i: sum(rows[i]))
    centers = [rows[order[int((j + 0.5) * n / k)]] for j in range(k)]
    assign = [0] * n
    for _ in range(iters):
        assign = [min(range(k), key=lambda j: sum((rows[i][d] - centers[j][d])**2
                    for d in range(len(rows[i])))) for i in range(n)]
        for j in range(k):
            members = [rows[i] for i in range(n) if assign[i] == j]
            if members:
                centers[j] = [statistics.mean(m[d] for m in members)
                              for d in range(len(rows[0]))]
    return assign

def selector_pick(cands, stamps, utils, rng):
    mu, sd = statistics.mean(utils), statistics.pstdev(utils) or 1.0
    z = [(u - mu) / sd for u in utils]
    vals = []
    for pos in range(2):
        d = {}
        for s in range(8):
            mem = [z[i] for i in range(len(cands)) if stamps[i][pos] == s]
            d[s] = statistics.mean(mem) if mem else 0.0
        vals.append(d)
    scored = [(vals[0][stamps[i][0]] + vals[1][stamps[i][1]], rng.random(), i)
              for i in range(len(cands))]
    scored.sort(reverse=True)
    picked, bodies = [], set()
    for _, _, i in scored:
        if cands[i]['body'] in bodies:
            continue
        picked.append(cands[i]); bodies.add(cands[i]['body'])
        if len(picked) == K:
            break
    return picked

def entropy(counter):
    n = sum(counter.values()); h = 0.0
    for c in counter.values():
        if c:
            p = c / n; h -= p * math.log2(p)
    return h

def one(args):
    name, seed, stored = args
    train, held = split(name, seed)
    learned = [stitch_core.Abstraction(a['name'], a['body'], a['arity'])
               for a in stored['abstractions']]
    l_total, orig, _, _ = r26.total_cost(held, learned)
    assert orig == stored['orig'] and l_total == stored['learned_total'], (name, seed)
    gain_abs = orig - l_total
    cands = candidates(train)
    utils = [score(c) for c in cands]
    row = {'seed': seed, 'n_candidates': len(cands),
           'recovery_l2f': stored['recovery_l2f']}
    # upper bounds
    short = [cands[i] for i in sorted(range(len(cands)), key=lambda i: -utils[i])[:50]]
    for tag, progs in (('greedy_train', train), ('greedy_held', held)):
        chosen = greedy(progs, short)
        rec, t, pan = recovery(held, chosen, orig, gain_abs)
        row[f'recovery_{tag}'] = rec; row[f'{tag}_panic'] = pan
        row[f'{tag}_bodies'] = [c['body'] for c in chosen]
    # frequency-only
    freq = sorted(cands, key=lambda c: (-c['count'], -c['leaves'], c['body']))[:K]
    row['recovery_freq'], _, _ = recovery(held, freq, orig, gain_abs)
    # learned symbols
    feats_a = standardize([[math.log(c['count']), c['leaves'], c['arity'],
                            math.log(len({p for p, _ in c['occ']}))]
                           for c in cands])
    feats_b = standardize([[c['leaves'], c['arity']] for c in cands])
    sa, sb = kmeans(feats_a), kmeans(feats_b)
    stamps = list(zip(sa, sb))
    rng = random.Random(seed * 31 + 7)
    picked = selector_pick(cands, stamps, utils, rng)
    row['recovery_learned'], _, _ = recovery(held, picked, orig, gain_abs)
    row['learned_bodies'] = [c['body'] for c in picked]
    # random placebo x5
    recs = []
    for d in range(5):
        r2 = random.Random(seed * 101 + d)
        perm = stamps[:]; r2.shuffle(perm)
        p = selector_pick(cands, perm, utils, random.Random(seed * 31 + 7))
        rec, _, _ = recovery(held, p, orig, gain_abs)
        recs.append(rec)
    row['recovery_random_draws'] = recs
    row['recovery_random'] = statistics.mean(recs)
    # shape-only symbols
    leaves_sorted = sorted(c['leaves'] for c in cands)
    def octile(v):
        return min(7, sum(1 for x in leaves_sorted if x < v) * 8 // len(leaves_sorted))
    shape_stamps = [(c['arity'] % 8, octile(c['leaves'])) for c in cands]
    p = selector_pick(cands, shape_stamps, utils, random.Random(seed * 31 + 7))
    row['recovery_shape'], _, _ = recovery(held, p, orig, gain_abs)
    # void checks
    usage = collections.Counter(s for pair in stamps for s in pair)
    card_bits = statistics.median([math.log2(r26.body_cost(r26.parse(c['body'])) + 1)
                                   for c in cands])
    freq_bodies = {c['body'] for c in freq}
    row['void'] = {
        'V1_cap_ge_card': 6.0 >= card_bits, 'card_bits_median': card_bits,
        'V2_entropy': entropy(usage), 'V3_unused_frac': 1 - len(usage) / 8,
        'V5_freq_overlap': len(freq_bodies & {c['body'] for c in picked}) / K}
    print('761', name, seed, {k: round(v, 3) for k, v in row.items()
          if k.startswith('recovery_') and isinstance(v, float)}, flush=True)
    return row

def main():
    stored_all = json.load(open('results/round31_749.json'))
    from multiprocessing import Pool
    domains = {}
    for name in DOMAINS:
        stored = {r['seed']: r for r in stored_all['domains'][name]['per_seed']}
        with Pool(2) as pool:
            per_seed = pool.map(one, [(name, s, stored[s]) for s in SEEDS])
        summ = {'per_seed': per_seed}
        for key in ('recovery_l2f', 'recovery_greedy_train', 'recovery_greedy_held',
                    'recovery_freq', 'recovery_learned', 'recovery_random',
                    'recovery_shape'):
            vals = [r[key] for r in per_seed]
            summ[key] = {'mean': statistics.mean(vals),
                         'ci95': boot_ci(vals, seed=777)}
        deltas = [r['recovery_learned'] - r['recovery_random'] for r in per_seed]
        summ['delta_m1'] = {'mean': statistics.mean(deltas),
                            'ci95': boot_ci(deltas, seed=777),
                            'seeds_up': sum(1 for d in deltas if d > 0)}
        domains[name] = summ
        print('761 domain', name, {k: round(summ[k]['mean'], 4) for k in summ
              if k.startswith('recovery_')}, 'delta_m1',
              round(summ['delta_m1']['mean'], 4), flush=True)
    hier = {k: statistics.mean([domains[n][k]['mean'] for n in DOMAINS])
            for k in domains[DOMAINS[0]] if k.startswith('recovery_')}
    delta = hier['recovery_learned'] - hier['recovery_random']
    verdict = ('M1 PASS' if delta >= 0.15 else 'M1 FAIL: stop, no M2/M3')
    out = {'domains': domains, 'hier': hier, 'delta_m1_hier': delta,
           'verdict': verdict}
    json.dump(out, open('results/round36_761.json', 'w'),
              ensure_ascii=False, indent=1)
    print('761 DONE', verdict, 'hier', {k: round(v, 4) for k, v in hier.items()},
          'delta', round(delta, 4))

if __name__ == '__main__':
    main()
