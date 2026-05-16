from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CODEBASE_DIR = ROOT / "codebases"


SCENARIOS = [
    {
        "id": "mandelbrot",
        "title": "Mandelbrot Pixel Renderer",
        "pattern": "Independent pixel map",
        "file": "mandelbrot.c",
        "args": ["900", "620", "700"],
        "threads": [1, 2, 4, 8, 12],
        "expected": "safe",
        "reason": "Each pixel writes one output cell and never reads another pixel result.",
    },
    {
        "id": "box_blur",
        "title": "Box Blur Image Filter",
        "pattern": "Read-only input, write-only output",
        "file": "box_blur.c",
        "args": ["1200", "900", "4"],
        "threads": [1, 2, 4, 8, 12],
        "expected": "safe",
        "reason": "The blur reads from src and writes to dst, so neighboring output pixels do not communicate.",
    },
    {
        "id": "jacobi_heat",
        "title": "Jacobi Heat Diffusion",
        "pattern": "Two-buffer stencil with max reduction",
        "file": "jacobi_heat.c",
        "args": ["720", "180"],
        "threads": [1, 2, 4, 8, 12],
        "expected": "safe",
        "reason": "The sweep reads grid and writes next; convergence is a max reduction.",
    },
    {
        "id": "gauss_seidel",
        "title": "Gauss-Seidel Relaxation",
        "pattern": "In-place loop-carried dependence",
        "file": "gauss_seidel.c",
        "args": ["720", "180"],
        "threads": [1, 2, 4, 8, 12],
        "expected": "unsafe",
        "reason": "The same grid is read and written inside one sweep, so later cells can consume earlier updates.",
    },
]


def load_source(name: str) -> str:
    path = CODEBASE_DIR / name
    return path.read_text(encoding="utf-8")


def scenario_payload() -> list[dict[str, object]]:
    payload = []
    for item in SCENARIOS:
        enriched = dict(item)
        enriched["source"] = load_source(item["file"])
        payload.append(enriched)
    return payload


def find_scenario(scenario_id: str) -> dict[str, object] | None:
    for item in SCENARIOS:
        if item["id"] == scenario_id:
            enriched = dict(item)
            enriched["source"] = load_source(item["file"])
            return enriched
    return None
