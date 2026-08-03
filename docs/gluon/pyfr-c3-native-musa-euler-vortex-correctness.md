# PyFR C3 native-MUSA full Euler-vortex correctness receipt

Status: **NO_GO at the first native-MUSA solver gate.** The exact sealed C2R4
environment and complete CPU oracle authenticated, the accepted first-class
MUSA backend and authentic MUSA 5.2 libraries passed pre-run identity checks,
and exactly one unchanged full-workload invocation was made on the dynamically
assigned physical S5000. The invocation exited 1 before integration when the
first muBLASLt autotune matmul raised `MUBLASLtAllocFailed`. It completed zero
accepted steps, so no numerical comparison or correctness GO is claimed.

## Baseline, archive, and retained CPU denominator

Work began from clean detached commit
`fddbea8c3671f1c1149830957816d8eefed0d14b`, the exact accepted C2R4 result.
Its parent is `650412da7f9cc4968ea49838ed94d11fd16bb2fc`. The complete C0, C1, C2,
C2R1, C2R3, and C2R4 receipts and the accepted restore, MPI, oracle, and
comparison implementations were read before restoration or device use.

The mounted handoff archive authenticated before extraction:

| Item | Required and observed value |
|---|---|
| Path | `/artifacts/pyfr-c2r4-full-cpu-oracle-env-20260804.tar.zst` |
| Bytes | `356902260` |
| SHA-256 | `b37c09dafa94fe56cad637c804576c11de61c666373a78399cc886d0ab28a5cf` |
| Safe streamed inventory | 42,829 members: 38,943 files, 3,517 directories, 369 links |
| Allowed root | sole root `.gluon` |

The inventory rejected absolute or traversing paths, devices/FIFOs, escaping
links, unexpected roots, and members descending through symlinks. `.gluon`
was absent before extraction. GNU tar used `--keep-old-files`, and the archive
contained no tracked source root, so the restore neither replaced current
source nor overwrote a retained file.

The restored interpreter is Python 3.12.13. The environment reports GiMMiK
3.2.1, h5py 3.16.0, Mako 1.3.12, mpi4py 4.1.2, NumPy 2.5.1, platformdirs
4.11.0, pytools 2026.1.1, and Rtree 1.4.1. mpi4py resolves the retained Open
MPI 5.0.10 stack and reports vendor `('Open MPI', (5, 0, 10))`; its advertised
standard `(3, 1)` remains metadata rather than the already passed persistent
operation gate. Other restored identities include:

| Item | SHA-256 |
|---|---|
| locked requirements | `c3018a8308dfa57e0c18c8b6362c913fa51827af98bb8b0f20e3c0b3decedaed` |
| GCC 12 wrapper | `8f1d05d1c882966b63fbecc6bf576d2b04045a5ffa7a39b1df448b8f0727aee8` |
| `libxsmm.so.1.17.0` | `4ca1ce63da492aba46c5a6d12396ec6dcb177c561e60f1807f26c7672f56cc99` |

The official PyFR-Test-Cases revision remains
`10e42880081b65b4a11736ffccb385a0b50bfe79`:

| Input | Bytes | SHA-256 |
|---|---:|---|
| `euler-vortex.msh` | 33087 | `72e7f0ac21c429cf6cc504bb2c22fa13014109cc51483669e604b5983a18c01d` |
| `euler-vortex.ini` | 837 | `8573fcfa8ccd0704791c4efb0a88fb553a543f031b1efa98a66935c953dbd378` |
| effective C2R4 INI | 1533 | `3eaa08989802ae41232d86ba6f971eff3f37284521076fe9e26c9bed9f61d3df` |

The imported mesh retains UUID `d507feef-742b-a6e3-f555-e6b4785a91ad`, 400
quad elements, partitioning `1`, and canonical mapped SHA-256
`fbaf8d14c760c4c1fb09b29171bb9f0fedb2bdf5d95540a180322e525f5e9648`.
Its raw derived HDF5 digest is non-identity metadata, as decided in C2R4.

The C2R4 comparator was rerun against distinct retained CPU runs A and B. It
again required both zero exits, the exact 11 files at times 0 through 100,
`nacptsteps` 0 through 20,000, finite named nested fields, and exactly 2,000
finite residual rows aligned at accepted steps 10 through 20,000. Its output
was byte-identical to `comparison-v3.json`, 33,096 bytes, SHA-256
`6731d65ce567c4699906c60fdaee505232a9fd233dd57f98a0580ebb08946527`.
Thus the complete two-run denominator authenticated before GPU use.

## Pre-frozen C3 comparison contract

Before device enumeration, `tools/pyfr-c3-compare.py` encoded the existing
C2R4 mapping unchanged: group `soln`; exact `p<order>-<element-type>` dataset
names; nested fields `rho`, `rhou`, `rhov`, and `E` by name; residual columns
`t,rho,rhou,rhov,E`; and exact CPU/MUSA residual-time alignment. Missing,
extra, unreadable, shape/dtype-mismatched, or non-finite data is an
unconditional failure.

The C0 upper limits were not tuned after seeing MUSA behavior:

```text
field:    abs <= 5e-11 + 5e-9*max(abs(CPU oracle))
residual: abs <= 1e-10 + 1e-8*max(abs(CPU residual))
```

A CPU-A/CPU-B self-check passed the new bounded comparator before device use.
Applying the formulas to the accepted CPU arrays gives the following fixed
numeric ceilings; these are derived representations of the formulas, not new
or looser limits:

| Field | Solution ceiling | Residual ceiling |
|---|---:|---:|
| `rho` | `5.057107745276809e-09` | `2.8053850276264255e-09` |
| `rhou` | `6.808481440064078e-09` | `1.0559954534419216e-08` |
| `rhov` | `1.1259165966156676e-08` | `6.362293593597601e-09` |
| `E` | `6.39275364747215e-08` | `4.7184736401202215e-08` |

No post-run edit changed these constants or mappings.

## Native MUSA backend and dependency gates

The PyFR/backend source remained exactly the accepted checkout; `pyfr/` and
`pyproject.toml` had no uncommitted change. The backend imported as the
independent `MUSABackend` named `musa`. Five focused tests passed, including
AST-level rejection of imports from CUDA or OpenMP, rejection of
`CUDAMatMul` and CUDA architecture flags, native MUSA graph identity, and
rendering of all four MUSA GiMMiK variants. A separate source scan found no
CUDA/OpenMP fallback token, and `compileall` passed.

`/usr/local/musa/version.json` is SHA-256
`0cb715b308fb3d4abcd89f79a0980714db2b048c562cf9bf688a664340382901`.
It identifies toolkit 5.2.0, MCC 5.2.0 commit
`8a8cb2971e3084fc442baeacb7447e3d73263dc8`, and muBLASLt 1.13.0 built for
architectures 22 and 31. MCC reported target `x86_64-unknown-linux-gnu` and
version 5.2.0. Before the solver invocation, MCC compiled the four generated
double-precision `MUSAMatMul` candidates with `--offload-arch=mp_31`; all
four exited zero and produced nonempty device objects.

An actual loader probe mapped exactly the authentic libraries below, not a
CUDA implementation or MUSA stub:

| Dependency | Resolved object | SHA-256 where recorded |
|---|---|---|
| MTRTC | `/usr/local/musa/lib/libmtrtc.so.5.2.0` | `f0af9ce9628b9aede9f61c1ee82c89967b8ef685b89ba120b10db27074a0d2c6` |
| MUSA runtime | `/usr/local/musa/lib/libmusart.so.5.2.0` | `673a12e3b03ffb8ef8e2a1be3e588d36e434cc7d6b2977ffb293d76696d5a46a` |
| MUSA driver | `/usr/lib/x86_64-linux-gnu/libmusa.so.5.2.0` | `a48a83bdc85a6300d839cafbf7d869530ca7ad9dd0f5517aa66b4a829f46b38e` |
| muBLAS | `/usr/local/musa/lib/libmublas.so.1.13.0` | `1c3322672c029b47e6c801fec7e64a81fbd09aab901cfeb47509d4da3431b68d` |
| muBLASLt | `/usr/local/musa/lib/libmublasLt.so.1.13.0` | `31a5e700df1c1214decd9239069bfb0668739fc6a35c0a2f6c1f8a2e45412ab8` |

## Dynamic assignment and the single run

Only after the comparison contract was frozen, `mthreads-gmi` enumerated one
container-visible device:

```text
index=0
product=MTT S5000
uuid=e1fd70a2-fcb6-60e3-3cc4-bea59f512937
PCI=00000000:18:00.0
device-type=Physical
driver=5.2.0-server
```

The runtime set `MUSA_VISIBLE_DEVICES=0`; PyFR's unchanged `local-rank`
selection therefore mapped rank zero to the sole visible ordinal. It also set
`OMP_NUM_THREADS=2`, all unrelated numerical thread pools to one, the exact
retained Open MPI path, `PYFR_MCC_PATH=/usr/local/musa/bin/mcc`, and the MUSA
5.2 library path. The solver command was exactly:

```text
timeout --signal=TERM --kill-after=30s 7200s \
  /workspace/.gluon/pyfr-c1-env/bin/python3.12 -m pyfr -p run -b musa \
  /workspace/.gluon/pyfr-c2r4-oracle-20260804-6/input/euler-vortex.pyfrm \
  /workspace/.gluon/pyfr-c2r4-oracle-20260804-6/input/euler-vortex-effective.ini
```

The command was invoked exactly once in the fresh retained root
`.gluon/pyfr-c3-native-musa-20260804/run`. The runtime tool refuses any root
that already exists, and the nonzero result was not replayed. Concurrent
500 ms capture observed the same UUID throughout. Assigned-device memory rose
from 0 MiB to 110 MiB and then 119 MiB while the process was alive, returning
to 0 MiB afterward; this is genuine context/allocation activity on the mapped
physical device. The sampled GPU and memory-engine utilization counters stayed
at 0%, consistent with the failure occurring during setup/autotuning rather
than a completed integration kernel sequence.

## First exact failure frontier and disposition

The process exited **1**, not by timeout. It created four nonempty MUSA object
cache entries and reached the first `disu` matrix provider selection. For the
double-precision key

```text
(float64, alpha=1, beta=0, m=1664, n=16, k=16,
 lda=1664, ldb=32, ldc=1664)
```

`MUSAMUBLASLtKernels.mul` obtained heuristics and invoked a candidate through
the authentic muBLASLt wrapper. `mublasLtMatmul` returned status `0x3`, mapped
by the accepted backend to `MUBLASLtAllocFailed`; that exception is the final
line of the retained traceback. This occurred while constructing the solver,
before the integrator accepted a step.

| Retained observation | Value |
|---|---|
| `run.exit` | `1`; SHA-256 `4355a46b19d348dc2f57c046f8ef63d4538ebb936000f3c9ee954a27460dd865` |
| stdout | empty; SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| stderr | 2,668 bytes; SHA-256 `817f6cbb285e879b7e827c0515c287b51d76bb457cce42bf5ee8a0ef7fa14d22` |
| device-utilization CSV | 596 bytes; SHA-256 `7b122868eeb12461c1f958e474e6468a2ce737fcbfb61fc5409d942dfb4c498d` |
| solution files | `0` (required `11`) |
| residual CSV | header only, `0` data rows (required `2000`); SHA-256 `c4284ab562916f0466b5581092cbe715c21d27391fb7a9059ebd7bbc3165ebb5` |
| accepted steps | `0` (required `20000`) |

Because exit zero, 20,000 accepted steps, the complete finite 11-file set,
the aligned finite residual history, and the frozen numerical comparisons are
mandatory, their absence is not waived. The demonstrated native-backend
failure makes this result **NO_GO**, not GO or INCONCLUSIVE. The workload was
not shortened, its mapping and limits were not weakened, and no alternate
backend or replay was used.

No host install, credential, service, database, cleanup, deletion, move,
rename, overwrite, push, deployment, performance claim, or formal acceptance
was performed.

## C3R1 successor

The bounded successor is recorded in
`pyfr-c3r1-mublaslt-autotune-correctness.md`.  It corrects the vendor MUSA
status mapping, makes allocation and the demonstrated invalid-value result
candidate-local only during autotuning, and completes the unchanged workload.
The frozen comparator then reaches a new, later **NO_GO** frontier: its CPU
resolved-config byte hash rejects the necessarily backend-specific MUSA
defaults before numerical comparisons are evaluated.
