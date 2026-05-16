# Research Summary

## Core References

- Course specification: automatic parallelization project, CSCI465/ECEN433, Spring 2026.
- Samuel P. Midkiff, Automatic Parallelization: An Overview of Fundamental Compiler Techniques.
- OpenMP specification material for `parallel for`, `collapse`, `schedule`, and `reduction`.
- Allen and Kennedy style dependence analysis: loop-carried dependences, direction vectors, and affine subscript reasoning.
- Amdahl's law for interpreting speedup limits.

## Concepts Used In This Version

- Pixel-map parallelism: every output pixel can be computed independently.
- Two-buffer stencil parallelism: reads and writes are separated into different arrays.
- Reduction recognition: scalar max updates can be privatized and combined.
- Unsafe in-place stencil detection: Gauss-Seidel reads values that may have been updated earlier in the same sweep.

## Paper Position

The report should emphasize correctness over aggressive speedup. The main claim is not that every loop can be parallelized. The claim is that a small automatic analyzer can safely identify common parallel patterns and reject a dangerous one with an understandable reason.
