# StencilGuard Auto-Parallelization Lab

This is a separate CSCI465/ECEN433 automatic parallelization project built for a different team direction.

The idea is not a general OpenMP workbench. It is a dependence-aware tool focused on regular image and stencil kernels. The tool checks whether a sequential C loop is safe to parallelize, explains the dependence decision, generates OpenMP for safe kernels, and blocks unsafe in-place updates.

## Run

```powershell
cd "C:\Users\PC\Downloads\Paralel\farah project"
python -m src.stencilguard.app --port 6060
```

Open:

```text
http://127.0.0.1:6060
```

## Verify

```powershell
cd "C:\Users\PC\Downloads\Paralel\farah project"
python -m src.stencilguard.runner
python scripts\run_trials.py
```

## Project Difference

The earlier project is a broad Auto-OpenMP workbench with multiple C loop examples and PolyBench evidence.

This version is a specialized stencil and pixel-kernel analyzer. It uses a different scope, different examples, different UI language, different paper story, and a different technical discussion:

- Independent pixel maps.
- Memory-bound image filters.
- Two-buffer stencil updates.
- In-place stencil rejection.

## Main Files

- `src/stencilguard/app.py`: Flask web server.
- `src/stencilguard/analyzer.py`: dependence classifier and OpenMP generator.
- `src/stencilguard/runner.py`: compile/run verification.
- `codebases/`: four sequential C codebases.
- `docs/notes/demo-trials.md`: test cases to show in discussion.
- `paper/farah_paper_draft.md`: paper draft content.
