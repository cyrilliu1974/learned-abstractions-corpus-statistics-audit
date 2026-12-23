#!/usr/bin/env python3
"""Round 26: graded matched-null protocol applied to Stitch (external validity).
Prereg: ROUND26_PREREG.md (hash in ROUND26_HASH.txt).
Corpora are not redistributed. Place public CogSci corpus JSON files in
$CORPORA_DIR (default: data/corpora) as cogsci_<domain>.json. Plain JSON
and the historical connector-envelope JSON format are both accepted.
Requires stitch_core (pip install stitch-core==0.1.29).
"""
import json, random, re, sys, hashlib, collections, statistics, os

import stitch_core

CORPORA_DIR = os.environ.get("CORPORA_DIR", "data/corpora")
CORPORA = {
    name: os.path.join(CORPORA_DIR, f"cogsci_{name}.json")
    for name in ("nuts-bolts", "furniture", "wheels", "house")
}
SEEDS = list(range(91000, 91040))
DRAWS = 5
K, MAX_ARITY, N_TRAIN = 10, 3, 150

def load_corpus(path):
    raw = open(path, "rb").read()
    d = json.loads(raw)
    if isinstance(d, dict) and "result" in d:
        txt = d["result"]["content"][1]["resource"]["text"]
        return json.loads(txt), hashlib.sha256(txt.encode()).hexdigest()
    return d, hashlib.sha256(raw).hexdigest()

def parse(s):
    toks = re.findall(r"\(|\)|[^\s()]+", s)
    pos = 0
    def rec():
        nonlocal pos
        t = toks[pos]; pos += 1
        if t == "(":
            out = []
            while toks[pos] != ")":
                out.append(rec())
            pos += 1
            return out
        return t
    return rec()

def show(t):
    if isinstance(t, list):
        return "(" + " ".join(show(x) for x in t) + ")"
    return t

def leaves(t):
    if isinstance(t, list):
        out = []
        for x in t: out += leaves(x)
        return out
    return [t]

def body_cost(t):
    # Stitch cost model: leaf 100, application 1, lam 1
    if isinstance(t, list):
        if t and t[0] == "lam":
            return 1 + sum(body_cost(x) for x in t[1:])
        return max(0, len(t) - 1) + sum(body_cost(x) for x in t)
    return 100

def is_number(tok):
    try:
        float(tok); return True
    except Exception:
        return False

def prim_pool(train):
    freq = collections.Counter()
    for p in train:
        for tok in leaves(parse(p)):
            if tok == "lam" or tok.startswith("$") or tok.startswith("#"):
                continue
            freq[tok] += 1
    return freq

def sample_prim(rng, freq, numbers_only=False):
    items = [(k, v) for k, v in freq.items() if is_number(k) == numbers_only] or list(freq.items())
    total = sum(v for _, v in items)
    r = rng.random() * total
    for k, v in items:
        r -= v
        if r <= 0: return k
    return items[-1][0]

def random_tree(rng, n_leaves, leaf_labels):
    # random n-ary tree with exactly n_leaves leaves, labels in given order shuffled by caller
    if n_leaves == 1:
        return leaf_labels[0]
    # split into 2-4 groups
    g = rng.randint(2, min(4, n_leaves))
    cuts = sorted(rng.sample(range(1, n_leaves), g - 1)) if g > 1 else []
    parts, prev = [], 0
    for c in cuts + [n_leaves]:
        parts.append(leaf_labels[prev:c]); prev = c
    return [random_tree(rng, len(p), p) for p in parts]

def make_nulls(learned, freq, rng, level):
    """learned: list of Abstraction. Returns list of Abstraction nulls."""
    bodies = [parse(a.body) for a in learned]
    leaf_counts = [len(leaves(b)) for b in bodies]
    # L3 global label permutation over vocabulary
    vocab = list(freq.keys())
    perm = vocab[:]; rng.shuffle(perm)
    mapping = dict(zip(vocab, perm))
    out = []
    for i, a in enumerate(learned):
        body = bodies[i]
        if level == 1:
            n = rng.choice(leaf_counts)
            n = max(n, a.arity + 1, 2)
            labels = [f"#{j}" for j in range(a.arity)]
            while len(labels) < n:
                if rng.random() < 0.15 and a.arity > 0:
                    labels.append(f"#{rng.randrange(a.arity)}")
                else:
                    labels.append(sample_prim(rng, freq, numbers_only=rng.random() < 0.2))
            rng.shuffle(labels)
            # validity constraint (declared deviation): root head leaf must be a
            # non-number primitive, as in learned bodies; metavar-headed random
            # bodies trigger a backend panic (seed 91001 L1 draw0)
            labels[0] = sample_prim(rng, freq, numbers_only=False)
            tree = random_tree(rng, n, labels)
            if not isinstance(tree, list):
                tree = [tree, sample_prim(rng, freq)]
        elif level == 2:
            def repl(t):
                if isinstance(t, list):
                    return [repl(x) for x in t]
                if t.startswith("#") or t.startswith("$") or t == "lam" or re.fullmatch(r"fn_\d+", t):
                    return t
                return sample_prim(rng, freq, numbers_only=is_number(t))
            tree = repl(body)
        else:  # level 3
            def repl3(t):
                if isinstance(t, list):
                    return [repl3(x) for x in t]
                if t.startswith("#") or t.startswith("$") or t == "lam" or re.fullmatch(r"fn_\d+", t):
                    return t
                return mapping.get(t, t)
            tree = repl3(body)
        out.append(stitch_core.Abstraction(a.name, show(tree), a.arity))
    return out

def total_cost(heldout, abstractions):
    rw = stitch_core.rewrite(heldout, abstractions)
    lib = sum(body_cost(parse(a.body)) for a in abstractions)
    return rw.json["final_cost"] + lib, rw.json["original_cost"], rw.json["final_cost"], lib

def bootstrap_ci(vals, rng, n=2000):
    m = len(vals)
    means = sorted(statistics.mean(vals[rng.randrange(m)] for _ in range(m)) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n)]

def run_corpus(name, path):
    progs, sha = load_corpus(path)
    per_seed = []
    for seed in SEEDS:
        rng = random.Random(seed)
        idx = list(range(len(progs))); rng.shuffle(idx)
        train = [progs[i] for i in idx[:N_TRAIN]]
        held = [progs[i] for i in idx[N_TRAIN:]]
        res = stitch_core.compress(train, iterations=K, max_arity=MAX_ARITY, threads=int(os.environ.get('STITCH_THREADS','1')))
        learned = res.abstractions
        freq = prim_pool(train)
        l_total, orig, l_rew, l_lib = total_cost(held, learned)
        row = {"seed": seed, "orig": orig, "learned_total": l_total,
               "learned_rewrite": l_rew, "learned_lib": l_lib,
               "n_abstractions": len(learned),
               "abstractions": [{"name": a.name, "arity": a.arity, "body": a.body} for a in learned]}
        for level in (1, 2, 3):
            totals = []
            panics = 0
            for draw in range(DRAWS):
                for attempt in range(20):
                    nrng = random.Random(seed * 1000 + level * 100 + draw * 20 + attempt)
                    nulls = make_nulls(learned, freq, nrng, level)
                    try:
                        t, _, _, _ = total_cost(held, nulls)
                        break
                    except Exception:
                        panics += 1
                        t = orig + sum(body_cost(parse(a.body)) for a in nulls)
                totals.append(t)
            row[f"null{level}_panics"] = panics
            row[f"null{level}_totals"] = totals
            row[f"null{level}_mean"] = statistics.mean(totals)
            row[f"spec{level}"] = (row[f"null{level}_mean"] - l_total) / orig
        row["learned_gain"] = (orig - l_total) / orig
        per_seed.append(row)
        print(name, seed, "gain", round(row["learned_gain"], 3),
              "spec", [round(row[f"spec{l}"], 3) for l in (1, 2, 3)], flush=True)
    summary = {"corpus": name, "sha256": sha, "n_programs": len(progs)}
    brng = random.Random(12345)
    for key in ["learned_gain", "spec1", "spec2", "spec3"]:
        vals = [r[key] for r in per_seed]
        lo, hi = bootstrap_ci(vals, brng)
        summary[key] = {"mean": statistics.mean(vals), "ci95": [lo, hi],
                        "min": min(vals), "max": max(vals)}
    summary["ladder_monotone_mean"] = (
        summary["spec1"]["mean"] >= summary["spec2"]["mean"] >= summary["spec3"]["mean"])
    if summary["spec1"]["mean"] > 0:
        summary["collapse_fraction_L1_to_L2"] = (
            (summary["spec1"]["mean"] - summary["spec2"]["mean"]) / summary["spec1"]["mean"])
    summary["per_seed"] = per_seed
    return summary

def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    results = {}
    for name, path in CORPORA.items():
        if only and name != only:
            continue
        results[name] = run_corpus(name, path)
    out = os.path.join(os.path.dirname(__file__), "..", "results", f"round26_stitch_{only or 'all'}.json")
    # merge with existing if partial run
    if os.path.exists(out):
        old = json.load(open(out)); old.update(results); results = old
    json.dump(results, open(out, "w"), indent=1)
    for name, s in results.items():
        print(name, "gain", round(s["learned_gain"]["mean"], 3),
              "spec", [round(s[f"spec{l}"]["mean"], 3) for l in (1, 2, 3)],
              "ci_lo", [round(s[f"spec{l}"]["ci95"][0], 3) for l in (1, 2, 3)],
              "monotone", s["ladder_monotone_mean"],
              "collapse", round(s.get("collapse_fraction_L1_to_L2", float("nan")), 3))

if __name__ == "__main__":
    main()
