"""Small statistical helpers used by the bilinear search runners.

Extracted as a standalone module so that
run_round19.py, run_round20.py, and run_round21.py do not depend on
modules outside the package. Function bodies are unchanged from the
originals used to produce the stored results.
"""
import math
import statistics


def wilson(k, n):
    """Wilson score interval (95%) for k successes in n trials."""
    if n == 0:
        return [0.0, 0.0]
    p = k / n; d = 1 + 3.8416 / n; c = (p + 1.9208 / n) / d
    h = 1.96 * math.sqrt(p * (1 - p) / n + 0.9604 / n / n) / d
    return [max(0.0, c - h), min(1.0, c + h)]


def spearman(xs, ys):
    """Spearman rank correlation with average ranks for ties."""
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for t in range(i, j + 1):
                r[order[t]] = avg
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys); n = len(xs)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx)**2 for a in rx) * sum((b - my)**2 for b in ry))
    return num / den if den else 0.0
