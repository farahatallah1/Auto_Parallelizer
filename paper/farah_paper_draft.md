# StencilGuard: Dependence-Aware Automatic OpenMP Generation for Image and Stencil Kernels

## Abstract

Automatic parallelization transforms sequential programs into parallel programs by identifying loops that can execute concurrently without changing program semantics. This project presents StencilGuard, a conservative source-to-source educational tool for automatic OpenMP generation on regular two-dimensional C kernels. Instead of attempting full C compilation, the tool targets four representative codebases: Mandelbrot pixel rendering, box blur image filtering, Jacobi heat diffusion, and Gauss-Seidel relaxation. The analyzer accepts independent pixel maps, read-only input/write-only output image filters, and two-buffer stencils with max reductions. It rejects in-place Gauss-Seidel updates because loop iterations can consume values written by earlier iterations. The evaluation compares sequential GCC builds against generated OpenMP builds using execution time and deterministic checksums. The results show that automatic pragmas can improve performance for suitable kernels, while conservative rejection is necessary for correctness.

## Introduction

Multicore processors are common, but many C programs are still written sequentially. Automatic parallelization tries to recover parallelism without requiring the programmer to manually reason about every thread interaction. The difficulty is correctness: a loop can only be parallelized when different iterations do not depend on one another in a way that changes the output.

This project focuses on image and stencil kernels because they are common in scientific computing, visualization, simulation, and signal processing. They also make dependence reasoning easy to explain in a course discussion. Some kernels write each output cell independently, while others update an array in place and therefore preserve a meaningful sequential order.

The contribution of this project is StencilGuard, a small web-based automatic parallelization lab that:

- analyzes four sequential C codebases;
- classifies loop dependences;
- emits OpenMP for safe loops;
- blocks unsafe loops;
- compiles and runs sequential and generated variants;
- verifies correctness using checksums;
- reports runtime and speedup.

## Related Work

Automatic parallelization research uses dependence analysis to decide whether iterations of a loop can run concurrently. Classic compiler approaches include affine subscript analysis, direction vectors, GCD tests, and Banerjee-style tests. OpenMP provides a practical target for source-to-source transformation because `parallel for`, `collapse`, `schedule`, and `reduction` clauses express common loop parallelism patterns in C programs.

Stencil computations are a standard benchmark family in parallel computing. Jacobi-style two-buffer stencils are usually parallelizable because the input and output arrays are different. Gauss-Seidel-style in-place stencils are harder because each update can affect later updates in the same sweep.

## Proposed Solution

StencilGuard is intentionally conservative. The analyzer does not claim to understand arbitrary C. It recognizes four educational patterns:

| Codebase | Pattern | Decision | Generated Technique |
| --- | --- | --- | --- |
| Mandelbrot | Independent pixel map | Accept | `parallel for collapse(2) schedule(dynamic, 8)` |
| Box blur | Read-only source, write-only destination | Accept | `parallel for collapse(2) schedule(static)` |
| Jacobi heat | Two-buffer stencil with max reduction | Accept | `parallel for collapse(2) reduction(max:max_delta)` |
| Gauss-Seidel | In-place stencil dependence | Reject | No pragma emitted |

The key design choice is that unsafe rejection is considered a successful analysis result. A wrong pragma is worse than no pragma.

## Evaluation Method

Each accepted kernel is compiled twice:

- sequential baseline: `gcc -O2`;
- generated OpenMP: `gcc -O2 -fopenmp`.

Each run prints:

- problem size;
- runtime in seconds;
- deterministic checksum.

Speedup is computed as:

`speedup = sequential_time / openmp_time`

Correctness passes only if the sequential and OpenMP checksums match.

## Expected Results And Discussion

Mandelbrot is expected to show the strongest speedup because each pixel is independent and computationally heavy. Dynamic scheduling is used because some pixels escape quickly while others require many iterations.

Box blur is expected to show limited scaling compared with Mandelbrot because the kernel performs many memory reads per output pixel. Memory bandwidth can become the limiting factor before all CPU cores are fully used.

Jacobi heat diffusion should benefit from OpenMP when the grid is large enough. The important correctness issue is the max reduction used for convergence measurement.

Gauss-Seidel must be rejected. If a simple `parallel for` is inserted, the result can change because each update reads neighboring cells from the same array that is being written. A future version could apply red-black coloring, but the current tool correctly blocks the unsafe transformation.

## Conclusion

StencilGuard demonstrates automatic parallelization as a correctness-first source-to-source transformation. The project shows that simple OpenMP generation can be useful for common image and stencil kernels, but it also shows why dependence analysis matters. The rejected Gauss-Seidel case is the clearest proof: automatic parallelization is not just adding pragmas; it is deciding when a pragma is legal.

## Future Work

- Add red-black Gauss-Seidel transformation.
- Add gprof reports for each codebase.
- Add larger benchmark sweeps for thread counts 1, 2, 4, 8, and 12.
- Add static AST parsing instead of pattern matching.
- Export a final IEEE-format PDF.
