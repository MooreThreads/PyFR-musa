# PyFR C2R4 semantic-input full CPU/OpenMP oracle receipt

Status: **the bounded full CPU oracle is established.** This is a retained CPU
denominator and comparison contract, not formal acceptance and not a GPU or
cross-backend correctness claim. No GPU was enumerated or executed.

## Baseline, restored handoff, and limits

Work began from clean detached commit
`650412da7f9cc4968ea49838ed94d11fd16bb2fc`, the exact accepted C2R3 result.
The complete C0, C1, C2, C2R1, and C2R3 receipts and accepted restore, MPI,
and comparison tools were read first. The assigned limit was CPU2 with
`OMP_NUM_THREADS=2`; OpenBLAS, MKL, BLIS, veclib, and NumExpr thread limits
were one throughout probes and solver processes.

The accepted non-overwriting restore tool authenticated and restored the two
project-qualified immutable archives into an initially absent `.gluon` tree:

| Archive | Bytes | SHA-256 | Safe members |
|---|---:|---|---:|
| `/artifacts/pyfr-c1-python-fixture-project-20260804.tar.zst` | 142239372 | `c8c3624587014ceaa7146a366c26db02fc43defea80e8c2fe178a36d6358a2e8` | 12615 |
| `/artifacts/pyfr-c2-gcc12-libxsmm-project-20260804.tar.zst` | 97671667 | `8b3f6a80ce8fd9b56ebb141b63a036c47701e6dd823e7b9364f3bb4f1e6d6856` | 1825 |

An authentication-only rerun also exited zero. Nothing was installed on the
host. The restored environment remained Python 3.12.13, mpi4py 4.1.2, GCC
12.3.0, the retained libgomp, and libxsmm 1.17.0 from documented commit
`5424ec5e122172ec263ef0cc6473d44b8be16fb2`.

## Required MPI operation gate

The archives do not carry ignored C2R3 build products, so the accepted
`tools/pyfr-c2r3-local-mpi4.sh build` path reproduced the exact official Open
MPI 5.0.10 source/version/configuration under the same workspace prefix and
two-job bound. The source remained 30565735 bytes with SHA-256
`0acecc4fc218e5debdbcb8a41d182c6b0f1d29393015ed763b2a91d5d7374cc6`
and its safe inventory remained 11306 members under sole root
`openmpi-5.0.10`.

Configure, build, and install exited zero. The retained
`libmpi.so.40.40.7` is 3652464 bytes with SHA-256
`d4586e239224139cdfe3db5f106fba02c3185b702736b92a325b57f49d03a491`.
The current log digests are:

| Receipt | SHA-256 |
|---|---|
| `configure.stdout` | `0727d5632e20eaaad46694c9de7ed062c6e164dd6a898dc68380db1f3675ed42` |
| `configure.stderr` | `e2c927b76ae48e8c16e6cb5fbaeaaa4f200db3731c169293da40f00bd50161d5` |
| `build.stdout` | `b499925a6d0d71f292db6f91358c8582e2e04f125d60bca6e80039f50b3c271e` |
| `build.stderr` | `31905684a0c8abecd1c1175564a66562107f82d328ae0b435ffe892ae3f29795` |
| `install.stdout` | `013c9013ccc7846353abf0b0c15066a2ba6608675a349114ed8673bf02311fc9` |
| `install.stderr` | `50ad7550e3c1b6792a287315bd60b21adc62423f6eef9277ab19a6a3bc1406b5` |

`ldd` resolved mpi4py's Open MPI extension to the retained local
`libmpi.so.40`, `libopen-pal.so.80`, PMIx, libevent, and hwloc, not host Open
MPI. The probe reported:

```text
python=3.12.13
mpi4py=4.1.2
vendor=('Open MPI', (5, 0, 10))
MPI_VERSION=3 MPI_SUBVERSION=1
Alltoallv_init=implemented recv=[42]
PASS: required Alltoallv_init operation
NOTE: advertised MPI standard is not the operation gate
```

The request used a one-element NumPy buffer on `COMM_SELF`, then called
`Start`, `Wait`, checked `[42]`, and called `Free`. This directly executed
operation is the capability gate. Open MPI's conservative advertised MPI 3.1
macro is recorded but does not negate the working required operation.

## Semantic source, config, and mesh identity

The source fixture remained official PyFR-Test-Cases commit
`10e42880081b65b4a11736ffccb385a0b50bfe79`:

| Source | Bytes | SHA-256 |
|---|---:|---|
| `euler-vortex.msh` | 33087 | `72e7f0ac21c429cf6cc504bb2c22fa13014109cc51483669e604b5983a18c01d` |
| `euler-vortex.ini` | 837 | `8573fcfa8ccd0704791c4efb0a88fb553a543f031b1efa98a66935c953dbd378` |

The MSH was reimported in accepted fresh retained root
`.gluon/pyfr-c2r4-oracle-20260804-6`. Import exited zero with empty stdout and
stderr. The derived `.pyfrm` raw SHA-256 was
`60225c4a0c880800a66c8d7b1a39b6b49427cc480eee9e288fa47f74d379ae6b`;
it is explicitly non-identity metadata. Other fresh retained imports had raw
digests `6cce45a4…9874b` and `e1c96e03…a0b497` but the same semantic map.

The canonical map hashes each dataset's logical name, shape, NumPy dtype,
values, and sorted attributes, ignoring HDF5 layout/metadata. Its overall
SHA-256 is
`fbaf8d14c760c4c1fb09b29171bb9f0fedb2bdf5d95540a180322e525f5e9648`.

| Mapped dataset | Shape | Values SHA-256 |
|---|---|---|
| `codec` | `[6]` | `3b1fd0033d11a44b28ec1049cda9df75ac26800b9495e0118eb00324493f75b8` |
| `creator` | `[]` | `386035d35ff40a3db2fe2482269a445c94131e8aeb45dab361b62a9c02cab72b` |
| `eles/quad` | `[400]` | `16e8465e9741ea7c4747f6724fce6956c385de14f43e0db96bed9f51d1c23815` |
| `mesh-uuid` | `[]` | `afa4709a3d3a32421bb0e088cceb1d0b51a5b9870bc373aa762c31a8f27569c4` |
| `nodes` | `[441]` | `977b90355f5d508b549798beeb7cd8b952d0f5508eb15e752dd16bdb227dba4a` |
| `partitionings/1/eles` | `[400]` | `4d1a187c7ef4e27616b805e78acaf13ef5d14885ae2e3cb572dd1969e7cd6c2d` |
| `periodic/0` | `[20, 2]` | `950205c039d71dc2d390a24926a96784119e9de84c83e67301b3302ebb4973da` |
| `periodic/1` | `[20, 2]` | `c8b1193c9b3395356bffe766f13c6ed144091ab0fd0e03b23645bf3a2f151806` |
| `version` | `[]` | `d86e8112f3c4c4442126f8e9f44f16867da487f29052bf91b810457db34209a4` |

The UUID is `d507feef-742b-a6e3-f555-e6b4785a91ad`; there is one element type,
400 `quad` elements, and exact single-rank partitioning `1`. Dataset
attributes, including element points and partition regions, are included in
the overall digest and retained JSON receipt.

## Effective config and literal fixed-step observation

The effective INI is 1533 bytes with SHA-256
`3eaa08989802ae41232d86ba6f971eff3f37284521076fe9e26c9bed9f61d3df`.
PyFR's normalized pre-run form is 1433 bytes with SHA-256
`6fefdc98fc0e8c3642e71783afd3d34481f955e98def28056e3493c46154c274`.
The semantic option contents are reproduced below; the retained identity JSON
also preserves the exact raw text, including comments and whitespace:

```ini
[backend]
precision = double

[constants]
gamma = 1.4
S = 13.5
M = 0.4
R = 1.5

[solver]
system = euler
order = 3

[solver-time-integrator]
scheme = rk4
controller = none
tstart = 0.0
tend = 100.0
dt = 0.005
dt-lookahead = 0

[solver-interfaces]
riemann-solver = rusanov

[solver-interfaces-line]
flux-pts = gauss-legendre

[solver-elements-quad]
soln-pts = gauss-legendre

[soln-plugin-nancheck]
nsteps = 50

[soln-plugin-writer]
trigger = oracle-writer-step
trigger-action = gate
basedir = .
basename = euler-vortex-{t:.1f}

[soln-ics]
f = ((1 - x*x - y*y)/(2*R*R))
rho = pow(1 - S*S*M*M*(gamma - 1)*exp(2*%(f)s)/(8*pi*pi), 1/(gamma - 1))
u = S*y*exp(%(f)s)/(2*pi*R)
v = 1 - S*x*exp(%(f)s)/(2*pi*R)
p = 1/(gamma*M*M)*pow(1 - S*S*M*M*(gamma - 1)*exp(2*%(f)s)/(8*pi*pi), gamma/(gamma - 1))

[backend-openmp]
cc = /workspace/.gluon/pyfr-c2-deps/roots/gcc-12/usr/bin/x86_64-linux-gnu-gcc-12
cflags = -B/workspace/.gluon/pyfr-c2-deps/roots/cpp-12/usr/lib/gcc/x86_64-linux-gnu/12/ -B/workspace/.gluon/pyfr-c2-deps/roots/gcc-12/usr/lib/gcc/x86_64-linux-gnu/12/ -B/workspace/.gluon/pyfr-c2-deps/roots/libgcc-12-dev/usr/lib/gcc/x86_64-linux-gnu/12/ -L/workspace/.gluon/pyfr-c2-deps/lib -Wl,-rpath,/workspace/.gluon/pyfr-c2-deps/roots/libgomp1/usr/lib/x86_64-linux-gnu

[soln-plugin-residual]
nsteps = 10
norm = inf
file = residual.csv
header = true

[trigger-oracle-writer-step]
type = expression
condition = step %% 2000 <= 0
mode = edge
```

Physics, double precision, order 3, RK4, `t=0..100`, and fixed `dt=0.005`
are unchanged. Two bounded settings enforce that literal contract.
`dt-lookahead=0` prevents default target-time smoothing from changing fixed
steps near `tend`. The step-edge writer uses PyFR's official trigger facility
to write at steps 0, 2000, ..., 20000 without inserting target times into the
integrator. It produces times 0, 10, ..., 100 while preserving exactly 20,000
steps. The residual observer records every tenth accepted step.

PyFR resolves defaults before embedding config metadata. Both runs embedded
the same 1898-byte resolved config, SHA-256
`44fc79dcc6bd970b60ce988eaf3b7420d4794379891e429fdbb6b295ca2c79f8`.
The comparator requires every effective option/value to be present unchanged
and records the complete resolved contents.

## Two complete retained runs

Runs A and B used distinct output, cache, scratch, and retained compiler roots
under `.gluon/pyfr-c2r4-oracle-20260804-6/run-{a,b}`. Both referenced the same
mesh and INI, used backend `openmp` under CPU2/OMP2, and limited BLAS pools to
one thread. Both exits were zero. Each final file records `tcurr=100.0`,
`nacptsteps=20000`, zero rejected steps, and the same mesh/config identity.
Each run has exactly 11 files at pairs `(time, accepted steps)`:

```text
(0, 0), (10, 2000), (20, 4000), (30, 6000), (40, 8000),
(50, 10000), (60, 12000), (70, 14000), (80, 16000),
(90, 18000), (100, 20000)
```

Raw solution hashes differ because derived metadata includes wall timing;
mapped field values are compared independently:

| Output | Run A SHA-256 | Run B SHA-256 |
|---|---|---|
| `euler-vortex-0.0.pyfrs` | `fd54bdedc778abe2dbf8d5258e0fdcdf74d4ec9713a408422dbe8b306705b2cb` | `fd7a1903b9c26ecccbfba49ed4ffea96b20c65d3fda1129ef62d7d605fb7282b` |
| `euler-vortex-10.0.pyfrs` | `35cfc436705237a3e8d56afb6d32325ab4f15b4a2830528a939f0c89a42f281c` | `7a7738c887c79922d8b135c27924b6faa42b5c1fd2adafc151f6ab972b1d0534` |
| `euler-vortex-20.0.pyfrs` | `26c5d395bb9425550d873c98ab59b47526edfe7f44fc8d69bacd3c557362a234` | `7bb97679b5de3f39418619c131714268e5c888c685d2dfc3dbfbae45eb40051d` |
| `euler-vortex-30.0.pyfrs` | `c3a1c7f600c28003c985243c84ba713de98209a5eef1b68607dfd4a30e5746e0` | `b2da3ae49bba6bd639893afd9cedbb5790b003717d5c9885bbc9f07bfa3bf089` |
| `euler-vortex-40.0.pyfrs` | `dc468234917474c6b05b781561512f65165ed19b5674f185f7abe5293fbb27c7` | `1d1581999b953ca94c340c171c8c7972565252ccf183de33546c3deafdf8adcc` |
| `euler-vortex-50.0.pyfrs` | `39771494a6079261900a38a1f733832592f02384be9f2e60677c163336c18a5e` | `4e478a0cb0cbf1f632bb507f6779b3efac43c4c1fb108c17c4f079226cb5cdb7` |
| `euler-vortex-60.0.pyfrs` | `5ca17273c5135ded27cb0842a2d26a71edd43dae65daaa513adba37b0e3b0d9c` | `ca0562a6fc6e9f8df9e99939e0695fecde263ff4a8982d98db6ffddcd22e46f4` |
| `euler-vortex-70.0.pyfrs` | `30e24912de49a56ed5ab1796cbd909e0d0844d74b53acc8be9ff0ff377eee1dc` | `52745c022a5c79e3c6f70621a90b21d27cb730b2fde611957de0ff01a60608d0` |
| `euler-vortex-80.0.pyfrs` | `5ef80c9c283b4a8cce6826851c7401059d68303e125d82cd887484637e2691cc` | `8cfb994b4ed0983f06b2f54f691b0904ef2374695dd73aaebb088d6002e745cc` |
| `euler-vortex-90.0.pyfrs` | `712fcca1f1ca55b7f8da61e76e545bb2981a151deb929d43642d1b7c117ffe2b` | `86eccc58b659e8feac592d6d50f44c5ff7b5f6a05d38be463ca4b85b8c280fef` |
| `euler-vortex-100.0.pyfrs` | `fc487f8f7c5e0f6b00fbe4a7a3d176d769c2745ff86c2e8443967ea3ff808209` | `5b7aebd6f3e60f009822647e055faa32e36015664168f9c7f5b43a98abaacaec` |

Each residual CSV has one header plus exactly 2000 finite rows aligned at
accepted steps 10 through 20000 (`t=0.05..100.0`). Both are 165667 bytes with
SHA-256
`a98b2e2b164b15690fa8c6f12877a8e4391ff532dd475b2dcfdeb71a5d9d5a27`.
Both stdout files are empty (`e3b0c442…b855`); progress stderr hashes differ
with wall timing: A `66e728af…322c`, B `b9f6cb49…9f50`.

## Frozen repeat and later-MUSA contracts

At all 11 times the comparator matched `p3-quad` by dataset name and nested
conserved fields by name, never position. It required matching shapes/dtypes
and finite `rho`, `rhou`, `rhov`, and `E`. Every mapped field maximum absolute
difference was exactly `0.0`. The 2000-row residual trajectories were exactly
time-aligned and every named residual maximum was also `0.0`.

The evidence-backed CPU repeat contract is frozen at absolute `0.0`, relative
`0.0`, on mapped values; raw HDF5 equality is not required. Missing datasets,
fields, rows, times, or any non-finite value are unconditional failures.

The later-MUSA mapping is frozen without executing a GPU:

1. Match group `soln` and datasets by `p<order>-<element-type>`; map nested
   fields by exact names `rho`, `rhou`, `rhov`, and `E`.
2. Match residual columns `t,rho,rhou,rhov,E` and require exact time alignment
   for accepted steps 10 through 20000.
3. Preserve C0 upper limits exactly: fields use
   `abs <= 5e-11 + 5e-9*max(abs(CPU oracle))`; residuals use
   `abs <= 1e-10 + 1e-8*max(abs(CPU residual))`.
4. Never waive missing/non-finite data through tolerance, raw hash, or field
   position.

Observed CPU reference maxima over all mapped solutions were `rho=1.0`,
`rhou=1.3516962880128156`, `rhov=2.2409699192981534`, and
`E=12.771989342778468`. Residual maxima were `rho=0.2705385027626425`,
`rhou=1.0459954534419216`, `rhov=0.6262293593597601`, and
`E=4.708473640120221`. These observations do not loosen the formulas.

## Verification and disposition

`tools/pyfr-c2r4-oracle.sh` bounds preparation/runs;
`tools/pyfr-c2r3-local-mpi4.sh` gates on the operation; and
`tools/pyfr-c2r3-compare.py` pins source/config/map identities, output
cardinality, accepted-step stats, finite mapped fields, exact repeat tolerance,
and later-MUSA mapping. The accepted comparison receipt is
`.gluon/pyfr-c2r4-oracle-20260804-6/comparison-v3.json`, 33096 bytes, SHA-256
`6731d65ce567c4699906c60fdaee505232a9fd233dd57f98a0580ebb08946527`.

Earlier roots fail loudly and are not denominator evidence: an identity-tool
API bug; a compiler-wrapper probe before integration; a time-target run with
20010 steps/2001 residual rows; an invalid first trigger encoding; and a gated
run whose step 20000 landed at `99.9955`. These motivated only bounded
observation/configuration fixes, with no PyFR production/communication change.

No required check was skipped. No host install, credential, service, database,
cleanup, deletion, move, rename, overwrite, push, deployment, GPU
query/workload, GPU correctness claim, or formal acceptance occurred.
