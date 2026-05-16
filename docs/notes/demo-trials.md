# Demo Trials

Use these in the presentation discussion.

## Trial 1: Mandelbrot

Load `Mandelbrot Pixel Renderer`.

Expected:

- Analyzer accepts it.
- Generated pragma uses `collapse(2)` and `schedule(dynamic, 8)`.
- Reason: every pixel is independent.
- Correctness should pass.
- Speedup should usually be visible because the computation per pixel is high.

## Trial 2: Box Blur

Load `Box Blur Image Filter`.

Expected:

- Analyzer accepts it.
- Generated pragma uses `collapse(2)` and `schedule(static)`.
- Reason: it reads `src` and writes `dst`.
- Speedup may be smaller because memory bandwidth dominates.

## Trial 3: Jacobi Heat

Load `Jacobi Heat Diffusion`.

Expected:

- Analyzer accepts it.
- Generated pragma uses `collapse(2)` and `reduction(max:max_delta)`.
- Reason: it reads from `grid` and writes to `next`.
- This is the direct upgrade from the zip project.

## Trial 4: Gauss-Seidel

Load `Gauss-Seidel Relaxation`.

Expected:

- Analyzer rejects it.
- No OpenMP code is emitted.
- Reason: in-place updates cause loop-carried dependences.
- This is the strongest discussion point because it proves the tool is not blindly adding pragmas.

## Discussion Script

Say:

The project is not trying to be a full compiler. We built a conservative automatic parallelization assistant for a specific class of programs: image and stencil kernels. It accepts patterns where the write set is unique and the read set is separate, and it rejects Gauss-Seidel because parallel execution would change the numerical result.
