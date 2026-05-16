from __future__ import annotations

import csv
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.stencilguard.runner import run_scenario
from src.stencilguard.scenarios import SCENARIOS


def main() -> None:
    out_dir = ROOT / "results"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "trial_results.csv"
    rows = []
    for scenario in SCENARIOS:
        result = run_scenario(str(scenario["id"]))
        row = {
            "scenario": scenario["id"],
            "title": scenario["title"],
            "status": result["status"],
            "correct": "",
            "baseline_time": "",
            "openmp_time": "",
            "speedup": "",
        }
        if result["status"] == "ok":
            row["correct"] = str(result["correct"])
            row["baseline_time"] = f"{result['baseline']['reported_time']:.6f}"
            row["openmp_time"] = f"{result['parallel']['reported_time']:.6f}"
            row["speedup"] = f"{result['speedup']:.3f}"
        rows.append(row)
        print(row)
    with out_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(out_path)


if __name__ == "__main__":
    main()
