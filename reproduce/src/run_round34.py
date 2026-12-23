#!/usr/bin/env python3
"""Round34 (759): structural-coverage diagnostic, stored data only, no rewrite.
Post-hoc diagnostic after round 33. Compares old four
corpora (round31_749, 40 seeds each) with bridge (round33_756b, 6 seeds):
L2f candidate pool, matched/fallback slots, relaxation, learned-abstraction
complexity (leaves/depth/arity/fn-refs), selected-candidate size, recovery.
"""
import json, re, statistics as st, collections, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent

def parse(s):
    toks = re.findall(r'\(|\)|[^\s()]+', s); i = 0
    def rec():
        nonlocal i
        if toks[i] == '(':
            i += 1; out = []
            while toks[i] != ')': out.append(rec())
            i += 1; return out
        v = toks[i]; i += 1; return v
    return rec()

def leaves(t): return 1 if isinstance(t, str) else sum(leaves(x) for x in t)
def depth(t): return 0 if isinstance(t, str) else 1 + max([depth(x) for x in t], default=0)
def fnrefs(t):
    if isinstance(t, str): return 1 if re.fullmatch(r'fn_\d+', t) else 0
    return sum(fnrefs(x) for x in t)

def domain_stats(rows):
    abs_ = [a for r in rows for a in r['abstractions']]
    sel = [s for r in rows for s in r['l2f_info']['selected']]
    matched = [s for s in sel if s['body']]
    relax = collections.Counter()
    for r in rows:
        for k, v in r['l2f_info']['relax'].items(): relax[k] += v
    m = lambda f: st.mean(f(r) for r in rows)
    return {
        'seeds': len(rows), 'slots': len(sel),
        'n_candidates_mean': m(lambda r: r['l2f_info']['n_candidates']),
        'matched_rate': len(matched) / len(sel),
        'fallback_rate': m(lambda r: r['l2f_info']['l2c_fallback_slots'] / len(r['abstractions'])),
        'relax_counts': dict(sorted(relax.items())),
        'relax_rate_of_slots': sum(relax.values()) / len(sel),
        'recovery_l2f_mean': m(lambda r: r['recovery_l2f']),
        'gain_mean': m(lambda r: r['gain']),
        'abs_leaves_mean': st.mean(leaves(parse(a['body'])) for a in abs_),
        'abs_depth_mean': st.mean(depth(parse(a['body'])) for a in abs_),
        'abs_arity_mean': st.mean(a['arity'] for a in abs_),
        'abs_fnrefs_mean': st.mean(fnrefs(parse(a['body'])) for a in abs_),
        'sel_leaves_mean': st.mean(leaves(parse(s['body'])) for s in matched) if matched else None,
        'sel_depth_mean': st.mean(depth(parse(s['body'])) for s in matched) if matched else None,
        'sel_count_mean': st.mean(s['count'] for s in matched) if matched else None,
    }

def main():
    d = json.load(open(ROOT / 'results/round31_749.json'))
    out = {dom: domain_stats(v['per_seed']) for dom, v in d['domains'].items()}
    b = json.load(open(ROOT / 'results/round33_756b.json'))
    out['bridge'] = domain_stats(b['rows'])
    # corpus shape: top-level head type, from staging corpora if present
    shape = {}
    for dom in out:
        p = ROOT / 'data' / 'corpora' / f'cogsci_{dom}.json'
        if p.exists():
            progs = json.load(open(p))
            heads = collections.Counter()
            for prog in progs:
                t = parse(prog)
                heads['list-head(sequence)' if isinstance(t, list) and t and isinstance(t[0], list)
                      else (t[0] if isinstance(t, list) and t else 'atom')] += 1
            shape[dom] = dict(heads.most_common(5))
    result = {'iteration': 759, 'kind': 'post-hoc diagnostic, stored data only, no rewrite',
              'sources': ['results/round31_749.json', 'results/round33_756b.json',
                          'data/corpora/cogsci_*.json (shape only, if supplied)'],
              'domains': out, 'corpus_top_level_heads': shape}
    json.dump(result, open(ROOT / 'results/round34_759.json', 'w'), indent=1)
    for dom, s in out.items():
        print(dom, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()})
    print(shape)

if __name__ == '__main__':
    main()
