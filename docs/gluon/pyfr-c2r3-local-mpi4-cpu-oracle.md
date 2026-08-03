# PyFR C2R3 local MPI-4 CPU/OpenMP oracle receipt

Status: **NO_GO at mandatory pre-run gates.** Official Open MPI 5.0.10 built
and installed locally, mpi4py loaded it, and its MPI-4 persistent
`Alltoallv_init` operation worked. However, Open MPI 5.0.x officially reports
MPI standard 3.1 rather than the required 4.0 or newer. The immutable archives
also omit C2R2's derived frozen mesh/config bytes. Neither full CPU run was
started, no tolerance was frozen, and no GPU was enumerated or executed. This
is a demonstrated prerequisite failure, not formal correctness acceptance.

Successor note: **C2R4 demonstrates that both gates below were non-product
gates.** Open MPI's advertised standard macro is not a capability failure when
the required persistent collective executes, and semantic imported-mesh
identity does not require byte-identical derived HDF5 containers. The full
successor evidence is in `pyfr-c2r4-semantic-input-full-cpu-oracle.md`; this
receipt otherwise remains an exact historical account of C2R3.

## Baseline, restored handoff, and limits

Work began from clean detached commit
`e73bfcef2521f329c46012b48f9a1ab1e72e537e`, the exact accepted C2R2 result
and parent of this receipt. The complete C0, C1, C2, and C2R2 receipts and the
complete corrected restore implementation were read before restoration. The
assigned limit remained CPU2 with `OMP_NUM_THREADS=2`; OpenBLAS, MKL, BLIS,
veclib, and NumExpr thread limits were set to one for the runtime probe. No
command queried a GPU.

The corrected `tools/pyfr-c2r1-restore.sh` was invoked with the exact
project-qualified paths into an initially absent `.gluon` tree. Authentication,
safe inventory, and non-overwriting extraction all exited zero:

| Archive | Bytes | SHA-256 | Safe members |
|---|---:|---|---:|
| `/artifacts/pyfr-c1-python-fixture-project-20260804.tar.zst` | 142239372 | `c8c3624587014ceaa7146a366c26db02fc43defea80e8c2fe178a36d6358a2e8` | 12615 |
| `/artifacts/pyfr-c2-gcc12-libxsmm-project-20260804.tar.zst` | 97671667 | `8b3f6a80ce8fd9b56ebb141b63a036c47701e6dd823e7b9364f3bb4f1e6d6856` | 1825 |

An independent authentication-only rerun also exited zero. Reauthenticated
restored identities include the official MSH
`72e7f0ac21c429cf6cc504bb2c22fa13014109cc51483669e604b5983a18c01d`,
official INI
`8573fcfa8ccd0704791c4efb0a88fb553a543f031b1efa98a66935c953dbd378`,
locked requirements
`c3018a8308dfa57e0c18c8b6362c913fa51827af98bb8b0f20e3c0b3decedaed`,
GCC wrapper
`8f1d05d1c882966b63fbecc6bf576d2b04045a5ffa7a39b1df448b8f0727aee8`,
and `libxsmm.so.1.17.0`
`4ca1ce63da492aba46c5a6d12396ec6dcb177c561e60f1807f26c7672f56cc99`.

## Official Open MPI source freeze

The selected stable source is official Open MPI 5.0.10, retrieved directly
from the Open MPI download host with curl startup configuration and credential
lookup disabled. Its identity was frozen before extraction:

| Item | Frozen observation |
|---|---|
| Exact URL | `https://download.open-mpi.org/release/open-mpi/v5.0/openmpi-5.0.10.tar.bz2` |
| Version | `5.0.10` |
| Bytes | `30565735` |
| SHA-256 | `0acecc4fc218e5debdbcb8a41d182c6b0f1d29393015ed763b2a91d5d7374cc6` |
| Safe inventory | 11306 members, sole root `openmpi-5.0.10`, zero symlinks |

The inventory rejected absolute/traversing paths, special files, escaping
links, unexpected roots, and members descending through symlinks. The source,
out-of-tree build, logs, and installation are retained only under
`.gluon/pyfr-c2r3-deps/`. Nothing was installed on the host.

Configuration used the retained GCC 12 wrapper and disabled Fortran, OpenSHMEM,
Java, CUDA, ROCm, libfabric, UCX, and PSM2, while selecting the bundled hwloc
and libevent. It explicitly reported:

```text
Version: 5.0.10
MPI Standard Version: 3.1
Build MPI C bindings: yes
Build MPI Fortran bindings: no
CUDA support: no
ROCm support: no
```

Configure, `make -j2`, and `make -j2 install` each exited zero with
`OMP_NUM_THREADS=2`. The installation prefix is
`.gluon/pyfr-c2r3-deps/prefix/openmpi-5.0.10`. The installed
`libmpi.so.40.40.7` is 3652464 bytes with SHA-256
`56ddeb9ee4729b5caa2f6f441e53e37866d4fd277c60829245cca2b45c87e071`.
It exports `MPI_Alltoallv_init`; its installed `mpi.h` defines
`MPI_VERSION 3` and `MPI_SUBVERSION 1`.

The principal retained log receipts are:

| Log | Bytes | SHA-256 |
|---|---:|---|
| `configure.stdout` | 236055 | `f81ae04c2d3858647a04514fe002b0be68fcc5e6bc72a03412fb639592e9c8e2` |
| `configure.stderr` | 2806 | `e2c927b76ae48e8c16e6cb5fbaeaaa4f200db3731c169293da40f00bd50161d5` |
| `build.stdout` | 173951 | `a8f283beecfbc9cea3259213b81835719ba5c234afe7574f38f8b450880a7d52` |
| `build.stderr` | 27965 | `31905684a0c8abecd1c1175564a66562107f82d328ae0b435ffe892ae3f29795` |
| `install.stdout` | 378384 | `923da18eec9d3535dfb6d3d55401856a144cc26f6a6d39a6cd062ba664c7d5c4` |
| `install.stderr` | 707 | `50ad7550e3c1b6792a287315bd60b21adc62423f6eef9277ab19a6a3bc1406b5` |

Build stderr contains compiler/archive warnings but no failed command; the
three authoritative exit observations are zero.

## Local mpi4py resolution and fail-loud gate

With only the local prefix prepended to `LD_LIBRARY_PATH`, `ldd` on the restored
`MPI.openmpi.cpython-312-x86_64-linux-gnu.so` resolved `libmpi.so.40`,
`libopen-pal.so.80`, `libpmix.so.2`, bundled libevent, and bundled hwloc beneath
the C2R3 prefix. It did not resolve host Open MPI 4.1.2. The complete link map
is retained with SHA-256
`c4e6cee8d89afc84c9cc996aff559f9af93bf6e4853028e231b4a368432c7dd0`.

The restored Python 3.12.13 and mpi4py 4.1.2 probe printed:

```text
vendor=('Open MPI', (5, 0, 10))
MPI_VERSION=3 MPI_SUBVERSION=1
library=Open MPI v5.0.10, package: Open MPI @2891b3f8461d Distribution, ident: 5.0.10, repo rev: v5.0.10, Feb 23, 2026
Alltoallv_init=implemented recv=[42]
```

The operation was a real persistent `COMM_SELF.Alltoallv_init` request over a
one-element NumPy buffer, including `Start`, `Wait`, data check, and `Free`.
After recording the successful value `[42]`, the probe compared
`MPI.Get_version()` with `(4, 0)` and exited **40** with
`FAIL: required MPI standard >= 4.0`. Stdout is 248 bytes with SHA-256
`cb90340606edccfd770574d20b8d3aea45249f285400989c955267b87e15c8a8`;
stderr is 35 bytes with SHA-256
`9fa653e372f61ffc87f4faa511128b289ef6231053391c301d95f39ee0c4e67f`.

This is not an accidental host resolution. Open MPI's official 5.0.x MPI
functionality documentation states that the series supports all MPI 3.1 and
some MPI 4.0 functionality, including persistent collectives, while setting
the advertised standard macros to 3.1. Therefore the task's simultaneous
requirements for an exact 5.0.x implementation and reported MPI standard at
least 4.0 cannot both pass with this official series.

## Frozen C2R2 input-byte frontier

C2R2 froze an imported mesh SHA-256 of
`946d15ced26516df201920a55b1f03b10258febed70c18002b15caad1752a6ae`,
mesh UUID `d507feef-742b-a6e3-f555-e6b4785a91ad`, and effective-config SHA-256
`5fee93625ccd897119c0c04e0726d9d156328969dcc646c83f04a818341e1fb4`.
Neither derived file is a tracked object or a member of the two restored
archives.

A bounded one-time import was attempted from the reauthenticated official MSH
using the restored interpreter. It exited zero with empty stdout/stderr and
produced the same 48982-byte size and mesh UUID, but the raw HDF5 SHA-256 was
`6a65d3001162d3831bba01f553f73b07069a719739721259ee44d5477e5986a8`,
not the frozen C2R2 digest. The new file is retained under
`.gluon/pyfr-c2r3-frozen/` as a rejected reproduction trace and was never used
as solver input. No replacement effective config was fabricated. Thus the
unchanged-byte denominator is independently unavailable in this workspace.

## Oracle and tolerance disposition

The MPI-standard gate and immutable-input gate both precede solver execution.
Starting either workload after either failure would weaken the explicit
contract. Consequently there are no new run roots, accepted steps, exits,
solution files, residual rows, raw output comparisons, field-mapped
`rho/rhou/rhov/E` differences, or CPU-repeat tolerances. The official
double-precision order-3 RK4 `t=0..100`, `dt=0.005` workload was not shortened
or replaced, and PyFR communication was not changed.

The later-MUSA mappings remain exactly the four conserved field names and the
aligned residual columns `rho`, `rhou`, `rhov`, and `E`. The C0 provisional
upper limits remain unchanged and **unfrozen**: solution fields
`abs <= 5e-11 + 5e-9*max(|CPU oracle|)` and residuals
`abs <= 1e-10 + 1e-8*max(|CPU residual|)`. Missing or non-finite values remain
unconditional failures. No CPU evidence exists from which to freeze a tighter
repeat tolerance.

`tools/pyfr-c2r3-local-mpi4.sh` freezes the source identity, local two-job
build, link-map check, real persistent-collective probe, and exit-40 standard
gate. `tools/pyfr-c2r3-compare.py` is bounded to the C2R2 mesh/config hashes,
two distinct roots, zero exit receipts, the exact 11-file writer set, 2000
aligned residual rows, and named finite nested fields. The comparator was
syntax/help checked but intentionally not run on nonexistent oracle outputs.

No required failure was hidden or retried away. The local build and operation
are established, but the required standard identity and unchanged frozen input
bytes are not; this task result is **NO_GO**, never GO.

## C2R4 correction of the two gates

C2R4 reused this exact source/version/configuration recipe under CPU2 and
observed Open MPI 5.0.10 plus mpi4py 4.1.2 execute
`COMM_SELF.Alltoallv_init` with result `[42]`. The probe now records
`MPI_VERSION=3 MPI_SUBVERSION=1` as metadata and exits zero after the operation;
it no longer converts a successful required operation into exit 40.

C2R4 also reimported the exact official MSH in fresh retained roots. Three
observed raw derived-container hashes differed, including
`6cce45a40dd2bf814b5f43b1474b204e3fff59a35ec1afe78d3fd7be4bf9874b`,
`e1c96e03687a46d0c99593c52e5085483664dc02b7d0e3d8f381041068a0b497`,
and the accepted run's
`60225c4a0c880800a66c8d7b1a39b6b49427cc480eee9e288fa47f74d379ae6b`.
All mapped to UUID `d507feef-742b-a6e3-f555-e6b4785a91ad`, 400 quad
elements, partitioning `1`, and canonical mapped digest
`fbaf8d14c760c4c1fb09b29171bb9f0fedb2bdf5d95540a180322e525f5e9648`.
Raw HDF5 byte identity is consequently not an input-identity requirement.
