# PyFR C2 Euler-vortex CPU/OpenMP oracle receipt

Status: **INCONCLUSIVE; the CPU toolchain prerequisite is established, but the
required retained C1 Python environment and official fixture are absent, so no
solver run was started.** No GPU was executed or enumerated. This is the exact
first solver blocker, not a synthetic CPU oracle and not formal acceptance.

## Baseline and bounded scope

Work began from clean detached commit
`9f560671abf1df17710655a0d14676b86efc8bf3`, the exact accepted C1 result.
Its parent is accepted C0 commit
`5042a6d7754233e12ec091d2d8dd74ec22172e25`. Both complete receipts,
`docs/gluon/pyfr-c0-source-scope-dependency-audit.md` and
`docs/gluon/pyfr-c1-environment-musa-build-oracle.md`, and the complete C1
commit diff were read before dependency work. The assigned limit remained
CPU2 with `OMP_NUM_THREADS=2`; no command queried or opened a GPU.

Only the named official Ubuntu GCC packages and exact libxsmm source used
network access. All downloads, extraction roots, compiler probes, source,
build products, and failed fetch traces are retained below
`.gluon/pyfr-c2-deps/`. Nothing was installed on or substituted into the host.

## Authenticated workspace-local GCC and OpenMP runtime

The selected compiler is Ubuntu's Jammy Security GCC
`12.3.0-1ubuntu1~22.04.3` for `amd64`, which satisfies PyFR's documented
"GCC >= 12.0 or another C compiler with OpenMP 5.1 support" prerequisite.
The signed package index came from
`https://security.ubuntu.com/ubuntu/dists/jammy-security/`:

| Signed metadata | SHA-256 |
|---|---|
| `InRelease` | `e380a0a1793594e4571116276315814a9d6aec3fd99feb3a349237266ba5a4c0` |
| `main/binary-amd64/Packages.xz` | `175c2b67c5179647b3dc2a0e94d5e4e50049bf79cd5e12e81ba7ca856b84f389` |

`gpgv --keyring /usr/share/keyrings/ubuntu-archive-keyring.gpg InRelease`
reported a good signature by Ubuntu archive key
`F6ECB3762474EDA9D21B7022871920D1991BC93C`. Each HTTPS download below
exactly matched the SHA-256 in that signed index and reported the expected
package, version, architecture tuple through `dpkg-deb -f`:

| Package | Exact official URL suffix under `https://security.ubuntu.com/ubuntu/` | SHA-256 |
|---|---|---|
| `cpp-12` | `pool/main/g/gcc-12/cpp-12_12.3.0-1ubuntu1~22.04.3_amd64.deb` | `58a71c973aaaa24e2194ac061c362118e9aab3f2c926c92f6ecc70f82ac78c76` |
| `gcc-12-base` | `pool/main/g/gcc-12/gcc-12-base_12.3.0-1ubuntu1~22.04.3_amd64.deb` | `7f9253b7e0976f0526fc21346c73ee006e185a7b2f2f865048ea78a2af55bc8d` |
| `gcc-12` | `pool/main/g/gcc-12/gcc-12_12.3.0-1ubuntu1~22.04.3_amd64.deb` | `f1ce0ee798bd9c3d30c5602962521fc7faf309795fc6596de88df1cfc4732d55` |
| `libgcc-12-dev` | `pool/main/g/gcc-12/libgcc-12-dev_12.3.0-1ubuntu1~22.04.3_amd64.deb` | `a9933d9949219f3a0598bf48390091f45c03c036fe736de38f33b7c60eddca0e` |
| `libgomp1` | `pool/main/g/gcc-12/libgomp1_12.3.0-1ubuntu1~22.04.3_amd64.deb` | `870c27299185a5dd4accad3b15bf82a7409fd7073cccaa8025875307da4d0ce2` |

The packages were extracted separately under
`.gluon/pyfr-c2-deps/roots/<package>/`, avoiding package-root overwrites. The
workspace compiler wrapper is `.gluon/pyfr-c2-deps/gcc-12-local` (SHA-256
`8f1d05d1c882966b63fbecc6bf576d2b04045a5ffa7a39b1df448b8f0727aee8`)
and reports
`x86_64-linux-gnu-gcc-12 (Ubuntu 12.3.0-1ubuntu1~22.04.3) 12.3.0`.

GCC 12 retains the conservative `_OPENMP=201511` feature-date macro, so that
macro was not misrepresented as proof of OpenMP 5.1. Instead, the retained
probe compiles the OpenMP 5.1 `atomic compare` construct used verbatim by
`pyfr/backends/openmp/kernels/base.mako`, enters a real two-thread parallel
region, and links the extracted runtime dynamically. Under
`OMP_NUM_THREADS=2` it printed:

```text
_OPENMP=201511 max=9.0 seen=1,1 max_threads=2
```

`ldd` resolved `libgomp.so.1` to
`/workspace/.gluon/pyfr-c2-deps/roots/libgomp1/usr/lib/x86_64-linux-gnu/libgomp.so.1`.
The underlying `libgomp.so.1.0.0` SHA-256 is
`d46f9225c1883039e8a6853e6d96ca1af11d034ce186a090952e4a7c8a7c2fdc`;
the linked probe SHA-256 is
`0457894e530805977181602aec8a0d3b51df88ff9abe92c2ff2dfeca81ae8f14`.
Thus the selected GCC exposes the exact OpenMP 5.1 feature PyFR requires and
the observed CPU2/OMP2 runtime is retained locally.

## Exact official libxsmm input and build

The source is the exact PyFR-documented libxsmm commit
`5424ec5e122172ec263ef0cc6473d44b8be16fb2`, obtained from the immutable
official URL
`https://codeload.github.com/libxsmm/libxsmm/tar.gz/5424ec5e122172ec263ef0cc6473d44b8be16fb2`.
The archive SHA-256 is
`3336aeca86a8d2e0fb426e4022bd4662003148abfbbc59f2438376889fae1fb8`;
its single top-level directory embeds the complete requested commit ID. A
direct shallow Git fetch was attempted first but produced no object or worktree;
it remains as an empty retained `.git` trace and was not treated as evidence.

`make -j2 CC=/workspace/.gluon/pyfr-c2-deps/gcc-12-local AR=/usr/bin/ar`
completed successfully in the separately extracted source root. The build
identified `LIBXSMM fix_util-1.17-3798`, GCC 12.3.0, and an SSE4.2 target. The
shared library is
`.gluon/pyfr-c2-deps/libxsmm-archive/lib/libxsmm.so.1.17.0`, SHA-256
`4ca1ce63da492aba46c5a6d12396ec6dcb177c561e60f1807f26c7672f56cc99`.
The static archive SHA-256 is
`386acecc55c6a525ee176e3841aed26b4a2d3e8f7246bc64789f088a183d1ff5`.
The shared object exports all six functions PyFR wraps:
`libxsmm_init`, `libxsmm_finalize`, `libxsmm_fsspmdm_create`,
`libxsmm_fsspmdm_execute`, `libxsmm_fsspmdm_destroy`, and
`libxsmm_timer_tick`. A `ctypes.CDLL` load followed by real
`libxsmm_init()`/`libxsmm_finalize()` calls exited zero.

## Pre-run fixture and comparison contract

The following contract was frozen before any mesh import or solver attempt.
It carries forward the accepted C0/C1 evidence and does not claim unavailable
outputs:

1. The only fixture is official `PyFR-Test-Cases` commit
   `10e42880081b65b4a11736ffccb385a0b50bfe79`. Source inputs must be byte-for-byte
   `2d-euler-vortex/euler-vortex.msh` SHA-256
   `72e7f0ac21c429cf6cc504bb2c22fa13014109cc51483669e604b5983a18c01d`
   and `euler-vortex.ini` SHA-256
   `8573fcfa8ccd0704791c4efb0a88fb553a543f031b1efa98a66935c953dbd378`.
   Neither source may be shortened, regenerated, or replaced.
2. Import exactly that MSH once. Import must exit zero; freeze the resulting
   `.pyfrm` SHA-256 and mesh UUID before either run. Both runs must consume the
   same imported bytes. This identity remains open because import did not start.
3. Preserve the official double-precision Euler order-3 RK4 evolution from
   `t = 0` through `t = 100` at `dt = 0.005`: exactly 20,000 accepted steps.
   The residual observer is non-numerical configuration only:
   `nsteps = 10`, `norm = inf`, `file-header = true`, with a distinct CSV path
   per run. Freeze the complete effective config hash before the first run.
4. Execute twice in distinct retained roots with the same repository commit,
   Python environment, imported mesh, effective config, local GCC/libgomp,
   local libxsmm, `PYTHONPATH=/workspace`, `OMP_NUM_THREADS=2`, and backend
   `openmp`. Mesh import and each solver process must exit zero.
5. Require the complete writer set at `t = 0, 10, 20, ..., 100`, including
   the final `euler-vortex-100.0.pyfrs`; no missing, extra, unreadable, or
   non-finite solution is ignored. Require exactly 2,000 residual data rows,
   corresponding to accepted steps 10 through 20,000, plus header
   `t,rho,rhou,rhov,E`. Time and row alignment are denominators, not optional
   metadata.
6. Parse native solution arrays by element type in stable key order. Map the
   nested `soln` dtype fields by name, never position, to `rho`, `rhou`,
   `rhov`, and `E`; require identical shapes and finite values. For each field
   report maximum absolute difference and the index/value pair attaining it.
   Parse residual columns by the same names; require finite values and compare
   each aligned row and trajectory maximum. Hash every `.pyfrs`, residual CSV,
   stdout, and stderr first; exact byte equality is recorded when present but
   is not used to waive semantic parsing.
7. CPU repeat tolerances must be derived from the two observed runs. Only after
   that evidence may the later MUSA contract be frozen, with floors no looser
   than the C0 provisional field bound
   `abs <= 5e-11 + 5e-9*max(|CPU oracle|)` and residual bound
   `abs <= 1e-10 + 1e-8*max(|CPU residual|)`. Missing or non-finite data always
   fails regardless of tolerance. These remain provisional because no CPU
   repeat evidence exists in this checkout.

## Exact first solver blocker

At task start `.gluon/` did not exist. A workspace-wide search found none of
the accepted C1 retained assets:

```text
.gluon/pyfr-c1-env/bin/python3.12       absent
.gluon/requirements-pyfr-c1.txt         absent
euler-vortex.msh                        absent
euler-vortex.ini                        absent
```

No other `python3.12` exists in the inspected workspace or standard local
roots. The task explicitly requires reuse of that exact retained environment
and fixture, while network authority is limited to the named compiler packages
and libxsmm source. Re-downloading Python, its wheels, or the fixture would
exceed that authority; using host Python 3.10, reconstructing inputs from the
C1 prose, or inventing a small case would be a synthetic substitute.

Consequently the official fixture could not be re-hashed locally, the
effective residual config and imported mesh hashes could not be frozen, the
PyFR OpenMP backend could not be imported under the accepted Python 3.12
environment, and neither 20,000-step run could begin. There are no CPU output
or residual hashes and no evidence-backed deterministic tolerances to report.
The dependency prerequisite is real and retained, but the requested CPU oracle
is **INCONCLUSIVE**, never GO.

## Verification disposition

The signed-package verification, GCC 12/OpenMP 5.1 feature compile, dynamic
two-thread libgomp run, libxsmm CPU2 build, exported-symbol check, and libxsmm
load/init/finalize check all passed. The mandatory mesh import, PyFR OpenMP
import, two full solver exits, finite output parsing, deterministic comparison,
and final tolerance freeze were not run for the blocker above. No GPU command,
host installation, credential, service, database, push, deployment, cleanup,
deletion, move, rename, or formal acceptance occurred.
