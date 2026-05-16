from __future__ import annotations

import argparse
from pathlib import Path
import re
import shutil
import subprocess
import time
from uuid import uuid4

from .analyzer import analyze_source
from .scenarios import SCENARIOS, find_scenario, load_source


ROOT = Path(__file__).resolve().parents[2]
RUN_ROOT = ROOT / "build" / "runs"


class RunnerError(RuntimeError):
    pass


def _gcc() -> str:
    compiler = shutil.which("gcc")
    if not compiler:
        raise RunnerError("gcc was not found on PATH.")
    return compiler


def _compile(source_path: Path, exe_path: Path, openmp: bool) -> str:
    command = [_gcc(), "-O2"]
    if openmp:
        command.append("-fopenmp")
    command.extend([str(source_path), "-lm", "-o", str(exe_path)])
    result = subprocess.run(command, cwd=source_path.parent, text=True, capture_output=True, timeout=20)
    if result.returncode != 0:
        raise RunnerError(result.stderr or result.stdout or "Compilation failed.")
    return " ".join(command)


def _run(exe_path: Path, args: list[str]) -> dict[str, object]:
    start = time.perf_counter()
    result = subprocess.run([str(exe_path), *args], cwd=exe_path.parent, text=True, capture_output=True, timeout=20)
    wall = time.perf_counter() - start
    if result.returncode != 0:
        raise RunnerError(result.stderr or result.stdout or "Execution failed.")
    text = result.stdout
    time_match = re.search(r"TIME_SECONDS=([0-9.]+)", text)
    checksum_match = re.search(r"CHECKSUM=([-+0-9.eE]+)", text)
    return {
        "stdout": text,
        "reported_time": float(time_match.group(1)) if time_match else wall,
        "wall_time": wall,
        "checksum": checksum_match.group(1) if checksum_match else "",
    }


def run_source(source: str, args: list[str] | None = None) -> dict[str, object]:
    args = args or []
    analysis = analyze_source(source)
    if analysis.status != "accepted":
        return {
            "status": "blocked",
            "analysis": analysis.to_dict(),
            "logs": ["The analyzer rejected this code, so no parallel binary was compiled."],
        }

    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    run_dir = RUN_ROOT / uuid4().hex
    run_dir.mkdir(parents=True, exist_ok=True)
    baseline_c = run_dir / "baseline.c"
    parallel_c = run_dir / "parallel.c"
    baseline_exe = run_dir / "baseline.exe"
    parallel_exe = run_dir / "parallel.exe"
    baseline_c.write_text(source, encoding="utf-8")
    parallel_c.write_text(analysis.transformed_code, encoding="utf-8")

    logs: list[str] = []
    baseline_command = _compile(baseline_c, baseline_exe, False)
    parallel_command = _compile(parallel_c, parallel_exe, True)
    logs.append(baseline_command)
    logs.append(parallel_command)
    baseline = _run(baseline_exe, args)
    parallel = _run(parallel_exe, args)
    baseline_time = float(baseline["reported_time"])
    parallel_time = float(parallel["reported_time"])
    speedup = baseline_time / parallel_time if parallel_time > 0 else 0.0
    correct = baseline["checksum"] == parallel["checksum"] and baseline["checksum"] != ""
    return {
        "status": "ok",
        "analysis": analysis.to_dict(),
        "baseline": baseline,
        "parallel": parallel,
        "speedup": speedup,
        "correct": correct,
        "logs": logs,
    }


def run_scenario(scenario_id: str) -> dict[str, object]:
    scenario = find_scenario(scenario_id)
    if not scenario:
        raise RunnerError(f"Unknown scenario: {scenario_id}")
    return run_source(str(scenario["source"]), list(scenario["args"]))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", default="")
    parsed = parser.parse_args()
    ids = [parsed.scenario] if parsed.scenario else [item["id"] for item in SCENARIOS]
    for scenario_id in ids:
        scenario = find_scenario(scenario_id)
        if not scenario:
            raise SystemExit(f"Unknown scenario: {scenario_id}")
        result = run_source(load_source(str(scenario["file"])), list(scenario["args"]))
        print(f"{scenario_id}: {result['status']}")
        if result["status"] == "ok":
            print(f"  speedup={result['speedup']:.3f} correct={result['correct']}")
        else:
            print(f"  {result['analysis']['summary'][0]}")


if __name__ == "__main__":
    main()
