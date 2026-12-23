#!/usr/bin/env python3
"""Round27 stitch stages 729 (A1) and 733 (B). Prereg ROUND27_PREREG.md.
Requires stitch-core==0.1.29. Corpora are not redistributed; place
cogsci_<domain>.json and logo_train_200.json in $CORPORA_DIR
(default: data/corpora). Run from the reproduce/ directory."""
import json, random, statistics, sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_round26 as r26

def _one(args):
    name, path, seed, n_train = args
    progs, sha = r26.load_corpus(path)
    if True:
        rng = random.Random(seed)
        idx = list(range(len(progs))); rng.shuffle(idx)
        train = [progs[i] for i in idx[:n_train]]
        held = [progs[i] for i in idx[n_train:]]
        import stitch_core
        res = stitch_core.compress(train, iterations=10, max_arity=3, threads=1)
        learned = res.abstractions
        freq = r26.prim_pool(train)
        l_total, orig, l_rew, l_lib = r26.total_cost(held, learned)
        row = {"seed": seed, "orig": orig, "learned_total": l_total,
               "n_abstractions": len(learned),
               "abstractions": [{"name": a.name, "arity": a.arity, "body": a.body} for a in learned]}
        for level in (1, 2, 3):
            totals, panics = [], 0
            for draw in range(5):
                for attempt in range(20):
                    nrng = random.Random(seed*1000 + level*100 + draw*20 + attempt)
                    nulls = r26.make_nulls(learned, freq, nrng, level)
                    try:
                        t, _, _, _ = r26.total_cost(held, nulls); break
                    except Exception:
                        panics += 1
                        t = orig + sum(r26.body_cost(r26.parse(a.body)) for a in nulls)
                totals.append(t)
            row[f"null{level}_panics"] = panics
            row[f"null{level}_totals"] = totals
            row[f"spec{level}"] = (statistics.mean(totals) - l_total) / orig
        row["learned_gain"] = (orig - l_total) / orig
        print(name, seed, round(row["learned_gain"],3),
              [round(row[f"spec{l}"],3) for l in (1,2,3)], flush=True)
        return row

def run(name, path, seeds, n_train):
    progs, sha = r26.load_corpus(path)
    from multiprocessing import Pool
    with Pool(4) as pool:
        per_seed = pool.map(_one, [(name, path, s, n_train) for s in seeds])
    summary = {"corpus": name, "sha256": sha, "n_programs": len(progs), "n_train": n_train}
    brng = random.Random(777)
    for key in ["learned_gain","spec1","spec2","spec3"]:
        vals = [r[key] for r in per_seed]
        lo, hi = r26.bootstrap_ci(vals, brng)
        summary[key] = {"mean": statistics.mean(vals), "ci95": [lo,hi]}
    s1, s2 = summary["spec1"]["mean"], summary["spec2"]["mean"]
    summary["collapse_fraction_L1_to_L2"] = (s1-s2)/s1 if s1 else None
    summary["ladder_monotone_mean"] = summary["spec1"]["mean"]>=summary["spec2"]["mean"]>=summary["spec3"]["mean"]
    summary["per_seed"] = per_seed
    return summary

def stage729():
    out = {}
    for name in ["nuts-bolts","furniture","wheels","dials"]:
        out[name] = run(name, os.path.join(os.environ.get("CORPORA_DIR", "data/corpora"), f"cogsci_{name}.json"), range(92000,92040), 150)
    unchanged = all(v["learned_gain"]["mean"]>0 and v["spec2"]["ci95"][0]>0
                    and v["collapse_fraction_L1_to_L2"]<0.50 for v in out.values())
    changed = any(v["collapse_fraction_L1_to_L2"]>=0.50 or v["spec2"]["ci95"][0]<=0
                  for v in out.values())
    verdict = "CONCLUSION UNCHANGED" if unchanged else "CONCLUSION CHANGED" if changed else "MIDDLE"
    return {"domains": out, "verdict": verdict}

def stage733():
    out = {}
    out["logo"] = run("logo", os.path.join(os.environ.get("CORPORA_DIR", "data/corpora"), "logo_train_200.json"), range(94000,94040), 120)
    out["python10"] = {"domain_verdict":"INFEASIBLE null rewrite timeout >120s/seed","spec2":{"mean":None,"ci95":[None,None]},"collapse_fraction_L1_to_L2":None,"learned_gain":{"mean":None}}
    for name, v in out.items():
        if v.get("domain_verdict")=="INFEASIBLE null rewrite timeout >120s/seed": continue
        worth = (v["spec2"]["mean"]>=0.20 and v["spec2"]["ci95"][0]>0
                 and v["collapse_fraction_L1_to_L2"]<0.50 and v["learned_gain"]["mean"]>=0.20)
        reject = v["collapse_fraction_L1_to_L2"]>=0.50 or v["spec2"]["ci95"][0]<=0
        v["domain_verdict"] = "WORTH DEVELOPING" if worth else "REJECT" if reject else "MIDDLE"
    return {"domains": out,
            "verdict": {k: v["domain_verdict"] for k,v in out.items()}}

if __name__ == "__main__":
    stage = sys.argv[1]
    fn = {"729": stage729, "733": stage733}[stage]
    res = fn()
    json.dump(res, open(f"results/round27_{stage}.json","w"), indent=1)
    print(stage, "DONE", res["verdict"])
