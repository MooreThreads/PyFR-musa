# PyFR C2R1 artifact-restored CPU/OpenMP oracle receipt

Status: **INCONCLUSIVE — both handoff archives restored and the official mesh
imported, but the restored Python environment resolves to MPI 3.1/Open MPI
4.1.2 and fails before integration at PyFR's required MPI-4 persistent
`Alltoallv_init`.** No GPU was enumerated or executed. This is not a CPU
denominator, a tolerance freeze, or formal acceptance.

## Baseline and scope

Work started from clean detached commit
`402dcea14889899bbde137a46d0abeb3f7c324c8`, the exact accepted C2R1 result.
The complete C0, C1, C2, and C2R1 receipts were read first. The assigned limit
remained CPU2 with `OMP_NUM_THREADS=2`; BLAS thread counts were limited to one.
There was no network, host install, credential, service, database, cleanup,
push, deployment, or GPU query.

## Mounted archive authentication and restoration

The exact mounted files were used; no older filename was searched:

| Archive | Bytes | Observed and required SHA-256 | Safe inventory |
|---|---:|---|---:|
| `/artifacts/pyfr-c1-python-fixture-project-20260804.tar.zst` | 142239372 | `c8c3624587014ceaa7146a366c26db02fc43defea80e8c2fe178a36d6358a2e8` | 12615 members |
| `/artifacts/pyfr-c2-gcc12-libxsmm-project-20260804.tar.zst` | 97671667 | `8b3f6a80ce8fd9b56ebb141b63a036c47701e6dd823e7b9364f3bb4f1e6d6856` | 1825 members |

The previous C2R1 receipt and restore tool omitted `8c` from the C1 digest and
therefore contained 63 hexadecimal characters, which cannot encode SHA-256.
The table records the complete 64-character digest of the now-mounted
immutable archive; the bounded tool is corrected accordingly.

The host has `libzstd.so.1` but no `zstd` executable. The retained
`tools/pyfr-zstdcat.py` streams through that existing library. Before
extraction, the revised restore tool rejected absolute/traversing member
paths, special files, links outside the restored `.gluon` tree, unexpected
top-level roots, and members descending through a symlink. Both inventories
contained only the `.gluon` root and passed. The C1 archive's one absolute
symlink resolves to the restored
`.gluon/python-3.12.13/bin/python3.12`; all links remain within `.gluon`.

The required invocation exited zero:

```text
tools/pyfr-c2r1-restore.sh /workspace \
  /artifacts/pyfr-c1-python-fixture-project-20260804.tar.zst \
  /artifacts/pyfr-c2-gcc12-libxsmm-project-20260804.tar.zst

C1: safe inventory members=12615 roots=['.gluon']
C2: safe inventory members=1825 roots=['.gluon']
restored both authenticated archives under /workspace
```

Extraction used GNU tar `--keep-old-files`; `.gluon` did not exist before the
successful extraction. `PYFR_C2R1_AUTH_ONLY=1` now permits later identity and
inventory checks without attempting another extraction.

## Restored dependency and fixture identities

The official fixture root names PyFR-Test-Cases commit
`10e42880081b65b4a11736ffccb385a0b50bfe79`. Reauthentication produced:

| Item | SHA-256 / identity |
|---|---|
| `euler-vortex.msh` (33087 bytes) | `72e7f0ac21c429cf6cc504bb2c22fa13014109cc51483669e604b5983a18c01d` |
| `euler-vortex.ini` (837 bytes) | `8573fcfa8ccd0704791c4efb0a88fb553a543f031b1efa98a66935c953dbd378` |
| locked requirements | `c3018a8308dfa57e0c18c8b6362c913fa51827af98bb8b0f20e3c0b3decedaed` |
| local GCC wrapper | `8f1d05d1c882966b63fbecc6bf576d2b04045a5ffa7a39b1df448b8f0727aee8`; GCC 12.3.0 |
| restored libgomp | `d46f9225c1883039e8a6853e6d96ca1af11d034ce186a090952e4a7c8a7c2fdc` |
| libxsmm source archive | `3336aeca86a8d2e0fb426e4022bd4662003148abfbbc59f2438376889fae1fb8`; commit `5424ec5e122172ec263ef0cc6473d44b8be16fb2` |
| `libxsmm.so.1.17.0` | `4ca1ce63da492aba46c5a6d12396ec6dcb177c561e60f1807f26c7672f56cc99` |

The restored interpreter is Python 3.12.13. The locked declared dependencies
resolve as GiMMiK 3.2.1, h5py 3.16.0, Mako 1.3.12, mpi4py 4.1.2, NumPy 2.5.1,
platformdirs 4.11.0, pytools 2026.1.1, and Rtree 1.4.1. The restored OpenMP
feature probe ran with two threads and printed
`_OPENMP=201511 max=9.0 threads=2`.

## One-time mesh import and frozen pre-run inputs

The official mesh was imported exactly once. Import exited zero with empty
stdout/stderr and produced a 48982-byte shared mesh:

```text
effective config SHA-256  5fee93625ccd897119c0c04e0726d9d156328969dcc646c83f04a818341e1fb4
imported mesh SHA-256     946d15ced26516df201920a55b1f03b10258febed70c18002b15caad1752a6ae
mesh UUID                 d507feef-742b-a6e3-f555-e6b4785a91ad
```

The effective config preserves the official double-precision, order-3 Euler,
RK4 evolution from `t=0` through `t=100` at `dt=0.005`, the 11 writer times,
and all official numerical settings. Its only additions are the exact local
GCC path and a residual observer with `nsteps=10`, `norm=inf`,
`file=residual.csv`, and `header=true`. (`header` is the option implemented by
`pyfr.plugins.common.init_csv`; the earlier receipt's `file-header` spelling
is not a PyFR option.) Both intended processes reference these same imported
bytes and this same config. Separate retained working, cache, and temporary
roots were created under `.gluon/pyfr-c2r1-oracle-20260804/cpu-{a,b}`.
`tools/pyfr-c2r1-sitecustomize/sitecustomize.py` disables Python temporary
directory removal, and `PYFR_DEBUG_OMP_KEEP_LIBS=1` retains generated compiler
inputs and libraries.

## First concrete solver blocker

The restored mpi4py wheel loads the host's exact Open MPI 4.1.2 library and
reports MPI standard version 3.1:

```text
Open MPI v4.1.2, package: Debian OpenMPI
MPI_VERSION 3 1
mpi4py vendor ('Open MPI', (4, 1, 2))
```

PyFR 3.1 constructs a persistent `AlltoallFuture` while reading the imported
mesh, before the backend, integrator, or first accepted step is reached. Its
call to `Comm.Alltoallv_init` is an MPI-4 operation. The symbol-shaped mpi4py
method exists, but against MPI 3.1 it raises `NotImplementedError`. A second
fresh-root invocation captured the process exit correctly as 1. Its empty
stdout has SHA-256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`;
the 1867-byte traceback/stderr has SHA-256
`28b3ba22e2ab5f35fd222d56c65d1fc4f8be11fceca071852a2c95117c52171c`.
No `.pyfrs` or residual CSV was created.

The first attempt has the identical traceback, but its wrapper erroneously
wrote `run_exit=0` after the failed command because that wrapper lacked
`set -e`. That status is explicitly invalid and is retained rather than
overwritten. It is not used as evidence. The independent second capture is
the authoritative exit observation.

No MPI-4 library or launcher exists in either restored archive. Substituting a
nonpersistent collective, modifying PyFR communication, or using reconstructed
dependencies would violate the unchanged official denominator. The smallest
next frontier is an authenticated workspace-local MPI-4 implementation built
for the restored mpi4py/Python environment (or a replacement immutable C1
archive that contains it). After reauthentication, start two new output roots;
do not reuse either attempted root.

## Comparison and tolerance disposition

Because neither process reached one accepted step, the mandatory two exits,
11-file solution sets, 2000-row residual trajectories, finite named
`rho/rhou/rhov/E` fields, raw output hashes, and mapped repeat differences do
not exist. Consequently no CPU-repeat tolerance and no later-MUSA mapping can
be evidence-frozen.

The C0 provisional upper limits remain unchanged and **unfrozen**: solution
fields `abs <= 5e-11 + 5e-9*max(|CPU oracle|)` and residual components
`abs <= 1e-10 + 1e-8*max(|CPU residual|)`. Missing/non-finite values remain
unconditional failures. No GPU use can proceed from this receipt. The result
is **INCONCLUSIVE**, never GO or NO_GO.

## C2R3 successor disposition

The direct-child C2R3 attempt is recorded separately in
`pyfr-c2r3-local-mpi4-cpu-oracle.md`. It authenticated, built, and installed
official Open MPI 5.0.10 under a fresh workspace prefix. The restored mpi4py
resolved that local library and a real `COMM_SELF.Alltoallv_init` operation
worked, but Open MPI 5.0.x advertises MPI standard 3.1 by design. The mandatory
MPI-standard gate therefore exited 40 before either solver run. The restored
archives also did not contain this receipt's derived frozen `.pyfrm` or
effective INI bytes; a new import matched the mesh UUID but not the frozen raw
hash and was rejected. C2R3 consequently preserves this receipt's missing CPU
denominator and unfrozen tolerance disposition.

## C2R4 successor disposition

The direct-child C2R4 receipt is recorded in
`pyfr-c2r4-semantic-input-full-cpu-oracle.md`. It removes the two C2R3
non-product gates without changing PyFR communication or the official
numerical case. The exact Open MPI 5.0.10/mpi4py stack again executed a real
`COMM_SELF.Alltoallv_init` request, including `Start`, `Wait`, value check, and
`Free`; that demonstrated operation is the capability gate, while Open MPI's
advertised MPI 3.1 macro is descriptive metadata. Fresh imports from the exact
source MSH produced different raw HDF5 hashes but the same UUID,
element/partition maps, and canonical mapped dataset digest. C2R4 then
completed two distinct CPU2/OMP2 runs at exactly 20,000 fixed RK4 steps and
froze the mapped repeat and later-MUSA contracts. This historical receipt's
MPI blocker therefore does not apply to C2R4.
