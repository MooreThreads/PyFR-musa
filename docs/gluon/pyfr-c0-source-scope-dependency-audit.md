# PyFR C0 source, scope, and dependency audit

Status: **INCONCLUSIVE preflight; no GPU execution and no production edits.**
This is a source-readiness and correctness-denominator record, not acceptance of
the historical MUSA port.

## Source identity and provenance

The checkout used for this record is the clean PyFR `develop` commit
`1ba9826e6a0907073f28fa720d131a2220ece235` (`Improve the point sampler`,
2026-05-01). `git status --short --branch` was clean before work. The internal
`origin/musa-PyFR` tip is
`e57f9e1601fe2b7b5d475f7bbc73b6bed7076d0c` (`docs: add MUSA porting test
report`, 2026-05-12), with the three-commit port sequence:

```
06d330492f552a461e7dac7ea9ee20bb1ab227ee  feat: add MUSA backend for MooreThreads GPU support
86e6b2343d39876b18e929a7a5835bed2a3189ae  fix: MUSA backend compatibility fixes for MTT S5000
e57f9e1601fe2b7b5d475f7bbc73b6bed7076d0c  docs: add MUSA porting test report
```

The first port commit has parent `1ba9826e…`; the clean checkout contains no
`pyfr/backends/musa/` package and no `MUSA`, `musa`, `mtrtc`, `muTensor`, or
`mublasLt` identifiers. The report and migration report exist only on the
internal port tip and are historical leads, not evidence for current
correctness. In particular, their claimed S5000 runs, timings, library loads,
and endpoint checks were not rerun here.

## Dependency and identity dispositions

| Item | Evidence in this checkout / preflight | Frozen disposition |
|---|---|---|
| Python/build | `pyproject.toml` requires Python `>=3.12`; build backend is `setuptools.build_meta` with `setuptools >=61`. Host is Python 3.10.12. `python3 -m pip` is unavailable. `python3 -m compileall -q pyfr` fails at the existing nested f-string in `pyfr/plugins/cli/mesh.py:78`. | **Blocked** until a Python 3.12+ environment and isolated build are supplied; do not relax the source requirement in this task. |
| Required Python packages | Declared: gimmik >=3.2.1, h5py >=2.10, mako >=1.0, mpi4py >=4.0, numpy >=2.4.2, platformdirs >=2.2, pytools >=2016.2.1, rtree >=1.4.1. Imports of all eight failed with `ModuleNotFoundError`. | **Unavailable/unverified**; install and version-capture in the implementation task. |
| MPI | Documentation requires an MPI-4 library; `mpiexec` is OpenMPI 4.1.2. `mpi4py` is absent, so the PyFR MPI path and MPI-aware device transport are unverified. | **Unavailable/unverified**; correctness case is single-rank first. |
| OpenMP/CPU | Documentation requires GCC >=12 or an OpenMP 5.1 compiler and libxsmm (main at commit `5424ec5…`). Host GCC is 11.4.0 and no libxsmm was found. | **Blocked oracle preflight**; use a compliant CPU2/OMP2 toolchain for the oracle run. |
| mtrtc | No current source reference. The historical migration report says the MTRTC API exposed only `mtrtcVersion`, so its port used the `mcc` command-line compiler instead. | **Excluded from C0**; no claim that mtrtc works. |
| MCC/MUSA driver | Historical code (not this checkout) invokes `mcc --musa-device-only`, loads `mu*` Driver API symbols from `libmusa`, and targets `mp_31`. No MUSA SDK, `mcc`, device, or library was probed. | **Future implementation prerequisite**, not established here. |
| muTensor | No reference in either the clean source or the three port commits inspected; the historical backend uses handwritten ctypes wrappers and templates. | **Not a dependency / excluded**, pending contrary upstream evidence. |
| muBLASLt | Historical `pyfr/backends/musa/mublaslt.py` loads `mublasLt` after RTLD_GLOBAL loads of `musart`, `musa`, and `mublas`, and catches a mapping error in its later fix. None are present or tested in C0. | **Future runtime prerequisite**, with algorithm fallback and matrix-shape evidence required. |
| CUDA/MUSA boundary | Clean `pyfr/backends/__init__.py` registers only CUDA, HIP, Metal, OpenCL, and OpenMP. CUDA docs/configuration remain the only accelerator identity in this checkout. | **MUSA is out of supported scope for this commit**; an implementation must add an explicit backend and package data rather than aliasing CUDA. |
| Bundled tests/examples | Only `pyfr/tests/hex-gleg-ord3.npz` and element-matrix unit tests are bundled. Full CFD fixtures (`2d-euler-vortex`, etc.) are referenced as the external `PyFR-Test-Cases` repository and are not present. | **Fixture acquisition is a prerequisite**; no synthetic API probe substitutes for the case. |

## Smallest representative case and correctness denominator

Use the real external **2D Euler Vortex** fixture, single-rank, double
precision, order 3. It is the smallest documented end-to-end Euler case with a
periodic analytic vortex and exercises mesh import, element kernels, time
integration, solution output, and the same backend/provider boundary needed by
MUSA. Freeze one exact fixture revision and record SHA-256 hashes for
`euler-vortex.msh` and `euler-vortex.ini` before execution; the fixture is not
available in this checkout, so those hashes are intentionally still open.

The implementation task must run the *same imported* `euler-vortex.pyfrm` and
INI twice, changing only backend and output paths:

```sh
# in the pinned PyFR-Test-Cases/2d-euler-vortex directory
pyfr import euler-vortex.msh euler-vortex.pyfrm
OMP_NUM_THREADS=2 pyfr -p run -b openmp euler-vortex.pyfrm euler-vortex.ini
OMP_NUM_THREADS=2 pyfr export volume euler-vortex.pyfrm euler-vortex-100.0.pyfrs oracle.vtu

# after the MUSA backend is implemented, on S5000 mp_31 only
OMP_NUM_THREADS=2 pyfr -p run -b musa euler-vortex.pyfrm euler-vortex-musa.ini
OMP_NUM_THREADS=2 pyfr export volume euler-vortex.pyfrm euler-vortex-100.0.pyfrs musa.vtu
```

For a bounded denominator, add the documented `soln-plugin-residual` section
with `nsteps = 10`, `norm = inf`, and separate CSV paths. Compare, at the
common final time `t = 100.0`, the four conserved fields `rho`, `rhou`, `rhov`,
and `E` from the final `.pyfrs` (and the residual CSV rows at identical step
numbers). Freeze before seeing MUSA output: per-field max-norm acceptance is
`abs <= 5e-11 + 5e-9*max(|oracle|)`; each residual component uses
`abs <= 1e-10 + 1e-8*max(|oracle residual|)`. Any missing field, step, or CSV
row is a failure, not an omitted denominator. These tolerances are a proposed
double-precision cross-backend contract and require confirmation by the first
real CPU/MUSA run; they are not claimed results.

## Executable next tasks

1. Supply Python 3.12+, GCC/OpenMP 5.1 plus libxsmm, and the declared Python
   packages; capture versions and rerun the source preflight under CPU2/OMP2.
2. Pin and hash the external Euler-vortex fixture, run the OpenMP oracle, and
   archive final fields and residual CSV as the denominator.
3. Port MUSA as an explicit backend using MCC (not mtrtc), then establish
   S5000 `mp_31` driver, kernel, graph, and muBLASLt evidence with the same
   fixture. Only then execute the frozen comparison; no historical report can
   waive a missing observation.

## Checks performed in this task

```
git rev-parse HEAD -> 1ba9826e6a0907073f28fa720d131a2220ece235
python3 --version -> Python 3.10.12
mpiexec --version -> OpenRTE 4.1.2
gcc --version -> gcc (Ubuntu 11.4.0-1ubuntu1~22.04.3) 11.4.0
python3 -m compileall -q pyfr -> FAIL (pre-existing mesh.py:78 SyntaxError)
```

No GPU command, MUSA import, host install, network access, service, database,
or production source edit was performed. Because required dependencies and the
real fixture are absent, this record is **INCONCLUSIVE**, not GO.
