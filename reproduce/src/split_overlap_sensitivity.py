#!/usr/bin/env python3
"""Post-hoc sensitivity analysis for round 31 (not preregistered).
Nadeau-Bengio corrected resampled-t intervals for L2f selection share.
Usage: python3 split_overlap_sensitivity.py path/to/round31_749.json"""
import json, sys, math, statistics as st, itertools

T_39 = 2.0227            # two-sided 95%, 39 df (J = 40 splits)
N_TRAIN, N_TEST = 150, 100

domains = json.load(open(sys.argv[1]))["domains"]
intervals = {}
for name, dom in domains.items():
    share = [1 - (s["orig"] - s["l2f_total"]) / (s["orig"] - s["learned_total"])
             for s in dom["per_seed"]]
    j = len(share)
    assert j == 40
    m = st.mean(share)
    half = T_39 * st.stdev(share) * math.sqrt(1 / j + N_TEST / N_TRAIN)
    intervals[name] = (m - half, m + half)
    print(f"{name:12s} share {m:.1%}  corrected 95% CI [{m-half:.1%}, {m+half:.1%}]")
for a, b in itertools.combinations(intervals, 2):
    (lo_a, hi_a), (lo_b, hi_b) = intervals[a], intervals[b]
    print(f"{a} vs {b}: {'overlap' if lo_a <= hi_b and lo_b <= hi_a else 'separated'}")
