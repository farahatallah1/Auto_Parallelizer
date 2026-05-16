# Farah Project Plan

## Title

StencilGuard: Dependence-Aware Automatic OpenMP Generation for Image and Stencil Kernels

## Core Direction

This project should not copy the broader Auto-OpenMP workbench. The separate vision is a domain-specific analyzer for regular two-dimensional codebases. It accepts safe patterns, rejects unsafe patterns, and explains the dependence decision.

## Why This Fits The Course Spec

- The input codebases are sequential C programs.
- The tool identifies parallelization opportunities by analyzing loop dependences.
- The implementation emits OpenMP pragmas automatically for supported safe loops.
- The evaluation compares original sequential code against generated OpenMP code.
- The paper can discuss profiling, correctness, speedup, and limitations.

## Four Codebases

1. Mandelbrot pixel renderer: embarrassingly parallel but load-imbalanced.
2. Box blur image filter: memory-bound read-only input and write-only output.
3. Jacobi heat diffusion: two-buffer stencil with max reduction.
4. Gauss-Seidel relaxation: in-place stencil that must be rejected by a conservative analyzer.

## Technical Difference From The Other Project

The other project is a general web workbench for several C loop patterns and PolyBench evidence.

This project is a specialized dependence classifier for image/stencil kernels. The main technical story is the dependence board:

- Output uniqueness.
- Read/write buffer separation.
- Reduction recognition.
- In-place stencil hazard detection.

## Implementation Phases

1. Preserve the zip's Jacobi idea as one scenario only.
2. Add three more scenarios so the discussion is not one-dimensional.
3. Build a different interface called StencilGuard Lab.
4. Generate OpenMP only for safe cases.
5. Add compile/run timing and checksum comparison.
6. Use the rejected Gauss-Seidel case to show correctness-first design.
7. Write the paper around acceptance, rejection, and measured speedup.

## Manual Needs

No manual install is needed if Python, Flask, GCC, and OpenMP are already available. If Flask is missing, run:

```powershell
pip install Flask==3.0.3
```
