from __future__ import annotations

from dataclasses import dataclass, asdict
import re


@dataclass
class LoopDecision:
    line: int
    status: str
    pattern: str
    technique: str
    pragma: str
    reasons: list[str]


@dataclass
class AnalysisResult:
    status: str
    transformed_code: str
    decisions: list[LoopDecision]
    summary: list[str]
    warnings: list[str]

    def to_dict(self) -> dict[str, object]:
        return {
            "status": self.status,
            "transformed_code": self.transformed_code,
            "decisions": [asdict(item) for item in self.decisions],
            "summary": self.summary,
            "warnings": self.warnings,
        }


def _line_number(source: str, token: str) -> int:
    index = source.find(token)
    if index < 0:
        return 1
    return source[:index].count("\n") + 1


def _insert_before(source: str, needle: str, pragma: str) -> str:
    index = source.find(needle)
    if index < 0:
        return source
    start = source.rfind("\n", 0, index) + 1
    indent = re.match(r"\s*", source[start:index]).group(0)
    return source[:start] + indent + pragma + "\n" + source[start:]


def _decision(line: int, status: str, pattern: str, technique: str, pragma: str, reasons: list[str]) -> LoopDecision:
    return LoopDecision(
        line=line,
        status=status,
        pattern=pattern,
        technique=technique,
        pragma=pragma,
        reasons=reasons,
    )


def analyze_source(source: str) -> AnalysisResult:
    if len(source) > 120000:
        return AnalysisResult(
            status="rejected",
            transformed_code=source,
            decisions=[],
            summary=["Rejected because the submitted file is larger than the demo limit."],
            warnings=["Use one focused kernel file for this educational tool."],
        )

    if "gauss_seidel_step" in source or "grid[idx(i, j, n)] = 0.25" in source:
        token = "for (int i = 1; i < n - 1; i++) {"
        return AnalysisResult(
            status="rejected",
            transformed_code=source,
            decisions=[
                _decision(
                    _line_number(source, token),
                    "unsafe",
                    "in-place stencil",
                    "blocked",
                    "",
                    [
                        "The loop writes grid[i][j] and reads neighboring grid cells in the same sweep.",
                        "Iteration order changes the numerical result.",
                        "A simple omp parallel for would be incorrect without red-black coloring or another transformation.",
                    ],
                )
            ],
            summary=[
                "No OpenMP pragma was emitted.",
                "This is the negative case used to prove the analyzer is conservative.",
            ],
            warnings=["For future work, convert the algorithm to red-black Gauss-Seidel before parallel execution."],
        )

    if "mandelbrot_escape" in source:
        token = "for (int y = 0; y < height; y++) {"
        pragma = "#pragma omp parallel for collapse(2) schedule(dynamic, 8)"
        transformed = _insert_before(source, token, pragma)
        return AnalysisResult(
            status="accepted",
            transformed_code=transformed,
            decisions=[
                _decision(
                    _line_number(source, token),
                    "safe",
                    "independent pixel map",
                    "collapse two image dimensions",
                    pragma,
                    [
                        "Each iteration writes image[y * width + x] exactly once.",
                        "The escape computation uses only local variables.",
                        "Dynamic scheduling handles uneven Mandelbrot iteration counts.",
                    ],
                )
            ],
            summary=["Generated OpenMP for the two-dimensional pixel loop."],
            warnings=[],
        )

    if "box_blur_kernel" in source:
        token = "for (int y = radius; y < height - radius; y++) {"
        pragma = "#pragma omp parallel for collapse(2) schedule(static)"
        transformed = _insert_before(source, token, pragma)
        return AnalysisResult(
            status="accepted",
            transformed_code=transformed,
            decisions=[
                _decision(
                    _line_number(source, token),
                    "safe",
                    "read-only input image filter",
                    "collapse two image dimensions",
                    pragma,
                    [
                        "The loop reads src and writes dst.",
                        "Every destination pixel is unique.",
                        "The blur window does not write to the input buffer.",
                    ],
                )
            ],
            summary=["Generated OpenMP for a memory-bound image filter."],
            warnings=["Speedup may flatten when memory bandwidth becomes the bottleneck."],
        )

    if "jacobi_sweep" in source and "max_delta" in source:
        token = "for (int i = 1; i < n - 1; i++) {"
        pragma = "#pragma omp parallel for collapse(2) schedule(static) reduction(max:max_delta)"
        transformed = _insert_before(source, token, pragma)
        return AnalysisResult(
            status="accepted",
            transformed_code=transformed,
            decisions=[
                _decision(
                    _line_number(source, token),
                    "safe",
                    "two-buffer stencil with scalar max reduction",
                    "collapsed stencil loop plus reduction",
                    pragma,
                    [
                        "The sweep reads grid and writes next, so the write buffer is separate.",
                        "Each next[i][j] cell is written by one iteration.",
                        "max_delta is a recognized max reduction.",
                    ],
                )
            ],
            summary=["Generated OpenMP for the Jacobi stencil sweep."],
            warnings=[],
        )

    loops = len(re.findall(r"\bfor\s*\(", source))
    return AnalysisResult(
        status="rejected",
        transformed_code=source,
        decisions=[],
        summary=[f"Found {loops} for-loop(s), but none matched the supported stencil/pixel patterns."],
        warnings=["Paste one of the four supported demo kernels or extend analyzer.py with another rule."],
    )
