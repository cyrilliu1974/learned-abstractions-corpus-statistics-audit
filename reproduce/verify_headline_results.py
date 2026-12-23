#!/usr/bin/env python3
"""Verify headline numbers from stored results without rerunning experiments.

Run from the repository root:
    python3 reproduce/verify_headline_results.py
or from reproduce/:
    python3 verify_headline_results.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path


RESULTS = Path(__file__).resolve().parent / "results"


def load(name: str):
    with (RESULTS / name).open(encoding="utf-8") as handle:
        return json.load(handle)


def close(actual: float, expected: float, tolerance: float = 0.0005) -> None:
    if not math.isclose(actual, expected, abs_tol=tolerance):
        raise AssertionError(f"expected {expected}, got {actual}")


def main() -> None:
    main_table = load("round31_749.json")
    close(main_table["hier_recovery_l2f"], 0.414, 0.001)
    close(main_table["hier_recovery_l2c"], 0.265, 0.001)
    residuals = {
        domain: values["selection_share_l2f"]["mean"]
        for domain, values in main_table["domains"].items()
    }
    close(min(residuals.values()), 0.360, 0.001)
    close(max(residuals.values()), 0.816, 0.001)

    calibration = load("round29_742.json")
    close(calibration["fp_rate_gt_0.10"], 0.139, 0.001)
    if calibration["fp_rate_gt_0.10"] <= 0.05:
        raise AssertionError("calibration should fail the 5% false-positive bound")

    coverage = load("round34_759.json")["domains"]
    bridge = coverage["bridge"]
    close(bridge["matched_rate"], 0.20)
    close(bridge["fallback_rate"], 0.80)
    close(bridge["n_candidates_mean"], 4.0)
    for domain in ("nuts-bolts", "furniture", "wheels", "dials"):
        close(coverage[domain]["matched_rate"], 1.0)
        close(coverage[domain]["fallback_rate"], 0.0)

    cost = load("round33_757.json")
    close(cost["hier_main"]["l2f"], 0.420, 0.001)
    close(cost["hier_uniform"]["l2f"], 0.426, 0.001)

    print("Headline stored-result checks passed.")
    print(f"L2f hierarchical recovery: {main_table['hier_recovery_l2f']:.3f} (41.4%)")
    print(f"L2c hierarchical recovery: {main_table['hier_recovery_l2c']:.3f} (26.5%)")
    print(
        "Residual range relative to L2f: "
        f"{min(residuals.values()):.3f}-{max(residuals.values()):.3f} "
        "(36.0%-81.6%; not a pure selection effect)"
    )
    print(
        "Planted-effect calibration false-positive rate: "
        f"{calibration['fp_rate_gt_0.10']:.3f} (13.9%, above the 5% bound)"
    )
    print(
        "Bridge coverage: 4 candidates on average, 20% matched, "
        "80% fallback (measurement breakdown)"
    )
    print(
        "Paired 12-seed cost check: "
        f"main cost {cost['hier_main']['l2f']:.3f}, "
        f"uniform cost {cost['hier_uniform']['l2f']:.3f}"
    )


if __name__ == "__main__":
    main()
