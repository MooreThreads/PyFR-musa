# PyFR C4 supported matrix and maintenance handoff

Status: **accepted representative-workload handoff.**  The supported statement
below is limited to the exact retained CPU/OpenMP and native-MUSA executions
that passed C3R2.  It is not general PyFR, MUSA-backend, accuracy, or
performance acceptance.  Technical completion remains distinct from formal
acceptance.

## Evidence and result identity

The PyFR upstream source baseline is
`1ba9826e6a0907073f28fa720d131a2220ece235` (`develop`, "Improve the point
sampler").  C0 is `5042a6d7754233e12ec091d2d8dd74ec22172e25`; the explicit
MUSA backend and C1 receipt are
`9f560671abf1df17710655a0d14676b86efc8bf3`; the accepted CPU denominator is
`fddbea8c3671f1c1149830957816d8eefed0d14b`; the first native-MUSA frontier is
`3842f450224cf5dcfb2a1c010d229790af332004`; the bounded muBLASLt repair and
sole completed GPU run are
`ab39713620926b6221ed0c6e941a99f6b38defd0`; and the accepted semantic and
numerical result is
`a1f493e691130b47b91240799636c4fcc4149fba`.  These commits are one
first-parent chain.  The supported source/result identity is the last commit,
not the historical `origin/musa-PyFR` report and not an intermediate
INCONCLUSIVE or NO_GO frontier.  [C0], [C1], [C2R4], [C3], [C3R1], [C3R2]

The complete accepted C-stage evidence trail read for this handoff is:

| Receipt | Role |
|---|---|
| [C0] | source, initial scope, provisional mapping and limits |
| [C1] | Python closure, explicit MUSA implementation, offline native identities and official fixture pin |
| [C2] | workspace-local GCC/OpenMP and libxsmm identities; pre-run contract |
| [C2R1] | restored closure and fixture; corrected archive digest and MPI blocker |
| [C2R3] | Open MPI 5.0.10 identity and persistent-collective operation; superseded non-product gates |
| [C2R4] | accepted semantic mesh/config identity, two-run CPU oracle and frozen comparison contract |
| [C3] | native loader/device/command evidence and first muBLASLt failure |
| [C3R1] | bounded repair, sole complete native-MUSA run, sealed GPU evidence and telemetry |
| [C3R2] | accepted retained semantic, completeness, finiteness, alignment and numerical comparison |

No separate task or review identifier is asserted here: every acceptance
claim resolves to one of these tracked receipts and its recorded commit.

The older independent reviews were also read as conflict controls.  They
review the historical `e57f9e1601fe2b7b5d475f7bbc73b6bed7076d0c` port or
pre-C0 evidence packets, explicitly describe themselves as
advisory/non-consumable, and do not establish the supported runtime cell
below.  Their latest tracked dispositions are:

| Review blob at commit | Advisory disposition and boundary |
|---|---|
| `pyfr_musa_compile_validation_b0_independent_review.md` at `9c23e78abbff3ffaaed8ab70b651c17af6fde633` | NO_GO; required package-build row skipped |
| `pyfr_musa_offline_build_environment_b1_independent_review.md` at `3603e679ac2651451ab31fa863cfcaa50764812b` | NO_GO; future artifact oracle inconsistent |
| `pyfr_musa_offline_build_environment_b1r1_independent_review.md` at `640ab36495de11a83f2e6f712ec3f1415dcad2f6` | GO only for the repaired future offline bundle/artifact contract; no build or runtime evidence |
| `pyfr_api_gap_functional_repro_plan_d2_independent_review.md` at `b10ef9a9430b539cc57cd078820fdff5fea11f69` | NO_GO; plan/taxonomy/probe defects |
| `pyfr_compiler_config_build_matrix_d3_independent_review.md` at `4c5a7a82e4ba353f3539dc6637a8f7fb0fb61c40` | NO_GO; packet and replay defects |
| `pyfr_unit_integration_oracle_milestone_d4_independent_review.md` at `3103f126f8bc57c7c83d3f6b47cc5c64c1d05a3c` | NO_GO; packet ladder and command/receipt defects |
| `musa-target-0021-pyfr_0c266cad_prerequisite_independent_review.md` at `06e99d1ab09750b87c4a006ec44a496ee82ac5fb` | NO_GO; comparator/provenance controls failed |
| `pyfr_upstream_branch_license_provenance_d5_independent_review.md` at `d7a7e5550506894ecab986127ca93e840ead828a` | NO_GO; incomplete dependency and gate denominators |
| `pyfr_test_data_model_artifact_manifest_d6_independent_review.md` at `3662f48a7b29ec33856df40a34122062792f7967` | NO_GO; incomplete dependency denominator and self-attesting verifier |

Their rejected or inconclusive claims are not averaged into the later C-stage
evidence.  In particular, the historical port report, SDK-stub link probes,
synthetic compiler probes, absent fixtures, and unexecuted API claims are not
support evidence.  [C0], [C1], [C3]

## Exact supported matrix

Only the following matrix cell is supported:

| Dimension | Accepted value |
|---|---|
| Source/result | PyFR at `a1f493e691130b47b91240799636c4fcc4149fba`, based on upstream `1ba9826e6a0907073f28fa720d131a2220ece235`, including the explicit `musa` backend and the C3R1 muBLASLt repair |
| Problem | official PyFR-Test-Cases `2d-euler-vortex` at `10e42880081b65b4a11736ffccb385a0b50bfe79` |
| Discretization | Euler, double precision, order 3; one element type, 400 quadrilaterals; Gauss-Legendre solution and line-flux points; Rusanov interface flux |
| Evolution | RK4, controller `none`, `t=0..100`, fixed `dt=0.005`, `dt-lookahead=0`; exactly 20,000 accepted and zero rejected steps |
| Rank/device | one MPI rank and partitioning `1`; CPU oracle at CPU2/`OMP_NUM_THREADS=2`; GPU run on the sole visible physical MTT S5000 (`mp_31`), UUID `e1fd70a2-fcb6-60e3-3cc4-bea59f512937`, selected by `MUSA_VISIBLE_DEVICES=0` and `device-id=local-rank` |
| Backends compared | OpenMP CPU run A as oracle, byte-independent CPU run B as the exact-repeat check, and the first-class native `musa` backend; no CUDA or OpenMP fallback in the MUSA run |
| Output contract | exact `p3-quad` dataset; named `rho,rhou,rhov,E`; 11 nonempty solutions at times `0,10,...,100` and accepted steps `0,2000,...,20000`; residual columns `t,rho,rhou,rhov,E`, 2,000 finite rows at steps `10..20000` and times `0.05..100.0` |

The source MSH is 33,087 bytes, SHA-256
`72e7f0ac21c429cf6cc504bb2c22fa13014109cc51483669e604b5983a18c01d`;
the source INI is 837 bytes, SHA-256
`8573fcfa8ccd0704791c4efb0a88fb553a543f031b1efa98a66935c953dbd378`.
The accepted effective INI is 1,533 bytes, SHA-256
`3eaa08989802ae41232d86ba6f971eff3f37284521076fe9e26c9bed9f61d3df`.
It retains the official physics and evolution and adds the accepted fixed-step
writer trigger, residual observer (`nsteps=10`, `norm=inf`, header enabled),
nancheck, and inactive OpenMP compiler settings recorded verbatim in C2R4.
The imported mesh UUID is `d507feef-742b-a6e3-f555-e6b4785a91ad`; its
canonical dataset/shape/dtype/value/attribute map is SHA-256
`fbaf8d14c760c4c1fb09b29171bb9f0fedb2bdf5d95540a180322e525f5e9648`.
Raw derived HDF5 bytes are deliberately not an identity gate.  [C1], [C2R4],
[C3R2]

## Accepted software and native closure

The retained interpreter is workspace-local CPython 3.12.13 with libffi
3.7.1.  The hash-locked requirements file is SHA-256
`c3018a8308dfa57e0c18c8b6362c913fa51827af98bb8b0f20e3c0b3decedaed`.
Its recorded runtime distribution closure is GiMMiK 3.2.1, h5py 3.16.0, Mako
1.3.12, MarkupSafe 3.0.3, mpi4py 4.1.2, NumPy 2.5.1, platformdirs 4.11.0,
pytools 2026.1.1, Rtree 1.4.1, siphash24 1.8, and typing-extensions 4.16.0.
The CPU closure is GCC 12.3.0, retained `libgomp.so.1.0.0` SHA-256
`d46f9225c1883039e8a6853e6d96ca1af11d034ce186a090952e4a7c8a7c2fdc`,
libxsmm 1.17.0 from commit
`5424ec5e122172ec263ef0cc6473d44b8be16fb2` with shared-object SHA-256
`4ca1ce63da492aba46c5a6d12396ec6dcb177c561e60f1807f26c7672f56cc99`,
and Open MPI 5.0.10 with mpi4py 4.1.2.  The required
`COMM_SELF.Alltoallv_init` request was executed through `Start`, `Wait`, value
check `[42]`, and `Free`; Open MPI's advertised MPI 3.1 macro is metadata, not
a substitute for or negation of that operation gate.  [C1], [C2], [C2R3],
[C2R4], [C3]

The native accelerator closure is MUSA toolkit 5.2.0 at commit
`8c44cbed02a79be2066f1f62bdca039177f71d51`, MCC 5.2.0 at commit
`8a8cb2971e3084fc442baeacb7447e3d73263dc8`, and muBLASLt 1.13.0 for
architecture 31.  The installed `/usr/local/musa/version.json` is SHA-256
`0cb715b308fb3d4abcd89f79a0980714db2b048c562cf9bf688a664340382901`.
The accepted loader identities are:

| Dependency | Resolved object | SHA-256 |
|---|---|---|
| MTRTC | `/usr/local/musa/lib/libmtrtc.so.5.2.0` | `f0af9ce9628b9aede9f61c1ee82c89967b8ef685b89ba120b10db27074a0d2c6` |
| MUSA runtime | `/usr/local/musa/lib/libmusart.so.5.2.0` | `673a12e3b03ffb8ef8e2a1be3e588d36e434cc7d6b2977ffb293d76696d5a46a` |
| MUSA driver | `/usr/lib/x86_64-linux-gnu/libmusa.so.5.2.0` | `a48a83bdc85a6300d839cafbf7d869530ca7ad9dd0f5517aa66b4a829f46b38e` |
| muBLAS | `/usr/local/musa/lib/libmublas.so.1.13.0` | `1c3322672c029b47e6c801fec7e64a81fbd09aab901cfeb47509d4da3431b68d` |
| muBLASLt | `/usr/local/musa/lib/libmublasLt.so.1.13.0` | `31a5e700df1c1214decd9239069bfb0668739fc6a35c0a2f6c1f8a2e45412ab8` |

MCC targets `--offload-arch=mp_31`; MTRTC is an authenticated native runtime
dependency, not a CUDA identity and not a replacement for the accepted MCC
compile path.  muTensor is not referenced and is not part of this closure.
[C1], [C3], [C3R1]

The repair at `ab39713620926b6221ed0c6e941a99f6b38defd0` aligns MUSA
statuses with the installed vendor table: 1 not initialized, 2 allocation
failed, 3 invalid value, 4 architecture mismatch, 5 mapping error, 6 execution
failed, 7 internal error, and 8 not supported.  Only while benchmarking
heuristic candidates, allocation failure, the demonstrated invalid-value
result, mapping error, and not-supported mark that candidate non-viable;
output restoration is unconditional.  Exhausting candidates raises
`NotSuitableError`.  Cached real-execution failures and autotune execution
failures remain loud.  This is the accepted bounded repair, not permission to
suppress other native failures.  [C3], [C3R1]

## Exact retained invocation and artifacts

With the retained Open MPI path, MUSA 5.2 library path,
`PYFR_MCC_PATH=/usr/local/musa/bin/mcc`, `MUSA_VISIBLE_DEVICES=0`,
`OMP_NUM_THREADS=2`, and unrelated numerical pools set to one, the sole
completed native-MUSA run used this unchanged command:

```text
timeout --signal=TERM --kill-after=30s 7200s \
  /workspace/.gluon/pyfr-c1-env/bin/python3.12 -m pyfr -p run -b musa \
  /workspace/.gluon/pyfr-c2r4-oracle-20260804-6/input/euler-vortex.pyfrm \
  /workspace/.gluon/pyfr-c2r4-oracle-20260804-6/input/euler-vortex-effective.ini
```

The fresh run root was
`.gluon/pyfr-c3r1-native-musa-20260804`; `run.exit` is zero with SHA-256
`9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`.
The run produced exactly 19 nonempty native MUSA cache files and no alternate
backend cache.  Its residual CSV is 165,657 bytes, SHA-256
`12ba645eddc5c95d70d2859cc64d1faec330029cf025cd285d3e4d6d96ef9ebd`.
[C3], [C3R1], [C3R2]

The durable sealed inputs to the accepted retained comparison are:

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `/artifacts/pyfr-c2r4-full-cpu-oracle-env-20260804.tar.zst` | 356,902,260 | `b37c09dafa94fe56cad637c804576c11de61c666373a78399cc886d0ab28a5cf` |
| `/artifacts/pyfr-c3r1-gpu-run-evidence-20260804.tar.zst` | 2,166,486 | `a18e477565e07711d74052e880d41229a7718637349bc59e671da8cc65443577` |

The CPU archive contains the accepted 33,096-byte CPU comparison receipt,
SHA-256
`6731d65ce567c4699906c60fdaee505232a9fd233dd57f98a0580ebb08946527`.
The GPU archive retains assigned-device SHA-256
`8d44ec5579ac027c362021b99fcd9d93f94d67ee07b2298a64d31d06ffa6e01f`,
telemetry SHA-256
`38067522cca8587a83d5d98022adc2bed1ab0e262af4d20f56ea4c854f2568b6`,
and output-integrity SHA-256
`39dc6c724d0fd17a39622e30cb568071dd3dccc8d69a1acce201b61f9138e8cf`.
The final C3R2 comparison receipt is 42,705 bytes, SHA-256
`92dc63198a1c21d0b8c1f4e717157b8bd109612e7f07d9434b24640021217127`,
and records `pass: true`.  [C2R4], [C3R1], [C3R2]

## Semantic and numerical gates

The mapping is unchanged from C2R4: group `soln`, exact dataset `p3-quad`,
nested fields by the names `rho,rhou,rhov,E`, and residual columns
`t,rho,rhou,rhov,E`.  Shapes and dtypes must match; every value must be finite;
output time, accepted-step count, and residual time must align exactly.
Missing, extra, unreadable, non-finite, or misaligned evidence fails before
tolerance is considered.  [C2R4], [C3], [C3R2]

The 1,898-byte CPU resolved config must retain SHA-256
`44fc79dcc6bd970b60ce988eaf3b7420d4794379891e429fdbb6b295ca2c79f8`.
Every backend-neutral section, option, and value must compare exactly.  The
only permitted resolved-representation differences are CPU/OpenMP
`[backend] annotate=False` and `[backend-openmp] alignb=64`, `n-soa=1`,
`schedule=static`, versus the complete MUSA `[backend-musa]` dictionary:

```text
device-id=local-rank
mpi-type=standard
gimmik-nkerns=8
gimmik-nbench=5
mublas-nkerns=512
cflags=
```

The accepted MUSA resolved config is 1,966 bytes, SHA-256
`7af235caa3db003d3f9ac7a6c1cd5f9da767dee277fcbe7398255e0530afc5d4`.
No other missing, added, or changed backend representation is allowed.  [C3R1],
[C3R2]

The field and residual formulas remain unchanged:

```text
field:    abs <= 5e-11 + 5e-9*max(abs(CPU oracle))
residual: abs <= 1e-10 + 1e-8*max(abs(CPU residual))
```

The accepted maxima and their frozen limits are:

| Field | Solution max abs | Solution limit | Residual max abs | Residual limit |
|---|---:|---:|---:|---:|
| `rho` | `1.4233059175694507e-13` | `5.057107745276809e-09` | `9.864331573794516e-14` | `2.8053850276264255e-09` |
| `rhou` | `1.1335377081422848e-13` | `6.808481440064078e-09` | `2.007283228522283e-13` | `1.0559954534419216e-08` |
| `rhov` | `2.183364600227833e-12` | `1.1259165966156676e-08` | `1.446620601086579e-13` | `6.362293593597601e-09` |
| `E` | `2.2311041902867146e-12` | `6.39275364747215e-08` | `1.1084466677857563e-12` | `4.7184736401202215e-08` |

CPU run A/B mapped field and residual maxima were exactly `0.0`.  CPU
reference maxima were `rho=1.0`, `rhou=1.3516962880128156`,
`rhov=2.2409699192981534`, `E=12.771989342778468`; residual reference maxima
were `rho=0.2705385027626425`, `rhou=1.0459954534419216`,
`rhov=0.6262293593597601`, `E=4.708473640120221`.  The native telemetry has
61 samples of the assigned UUID, 42 with nonzero GPU activity, observed GPU
utilization up to 64%, and assigned-device memory rising from zero to 159 MiB
and returning to zero.  These are activity observations, not throughput or
performance results.  [C2R4], [C3R1], [C3R2]

## Explicit exclusions

This evidence does not support:

- any system or solver other than this Euler configuration, including other
  equations, fluxes, controllers, or time integrators;
- any element type other than the accepted quadrilateral mesh, any order other
  than 3, any precision other than double, or any mesh/partition other than the
  canonical single-rank 400-quad map;
- multi-rank execution, inter-device communication, multiple or different GPU
  models, virtual devices, architectures other than `mp_31`, or MUSA/MCC,
  MTRTC, muBLAS, or muBLASLt versions other than the identities above;
- analytic-solution error, convergence order, stability outside the accepted
  fixed-step evolution, looser or tighter accuracy regimes, or equivalence of
  raw HDF5 container bytes;
- performance, speedup, latency, throughput, memory-efficiency, or capacity
  claims; and
- a general claim that all PyFR features, plugins, matrix shapes, GiMMiK or
  muBLASLt algorithms, or failure modes are supported.

The C3R2 GO is representative scientific cross-backend correctness for this
one cell only.  Expanding any dimension requires new evidence and acceptance.

## Periodic upstream and MUSA refresh procedure

Perform this procedure at each scheduled maintenance refresh and whenever the
PyFR source, fixture, Python closure, MPI/compiler stack, MUSA toolkit/driver,
MCC, MTRTC, muBLAS, muBLASLt, device model, or backend code changes:

1. Start from the last accepted clean commit and record the candidate PyFR and
   PyFR-Test-Cases commit IDs.  Re-read the complete receipt chain.  Pin and
   hash the source MSH/INI, effective INI, Python lock and distributions, CPU
   toolchain, MPI operation receipt, native version file, loader-resolved
   libraries, device identity, and all run/comparison tools.  Stop on any
   unexplained identity or receipt conflict.
2. Re-audit the `musa` package as an independent registered backend.  Reject
   CUDA/OpenMP imports or fallback, CUDA architecture flags, alternate backend
   caches, a non-native graph, and muTensor substitution.  Compile for
   `mp_31` through MCC and authenticate MTRTC and every native library before
   device work.
3. Revalidate the installed muBLASLt status table and the bounded autotune
   behavior.  Candidate-local skips, unconditional output restoration,
   `NotSuitableError` on exhaustion, and loud cached/real-execution failures
   are maintenance gates; do not broaden the exception set to make a refresh
   pass.
4. In fresh, distinct, retained roots, recreate the canonical mesh map and run
   the unchanged CPU/OpenMP workload twice under CPU2/OMP2.  Require two zero
   exits, exact 20,000 accepted/zero rejected steps, the 11-file set, 2,000
   aligned residual rows, finite named data, and exact mapped CPU repeat.  Raw
   HDF5 byte differences remain non-semantic, but the canonical mesh map and
   effective/resolved configuration gates do not.
5. Only after the CPU denominator and comparator self-check pass, enumerate and
   record the assigned physical device.  Run the same full input once in a
   fresh non-replayable root with the native `musa` backend and the accepted
   resource/environment bounds.  Capture the assigned UUID and 500 ms
   telemetry concurrently; require a zero exit, nonempty native-only cache,
   complete finite output, nonzero assigned-device activity, and memory return
   to zero.  A failure is evidence, not permission to shorten, replay, remap,
   fall back, or weaken a gate.
6. Compare backend-neutral resolved configuration exactly while allowing only
   the enumerated OpenMP/MUSA representations above.  Apply the same dataset,
   field, residual, finiteness, cardinality, step/time-alignment, and unchanged
   numerical formulas.  Any change to mapping or a tolerance is a new contract,
   not a maintenance refresh.
7. Seal the complete CPU environment/oracle and sole GPU evidence as immutable
   artifacts.  Record paths, sizes, SHA-256 digests, safe inventories, command,
   exits, device/telemetry/integrity receipts, comparison receipt, and the new
   direct-child result.  Update this matrix only after the new evidence is
   accepted; retain explicit exclusions and make no performance claim.

[C0]: pyfr-c0-source-scope-dependency-audit.md
[C1]: pyfr-c1-environment-musa-build-oracle.md
[C2]: pyfr-c2-euler-vortex-cpu-oracle.md
[C2R1]: pyfr-c2r1-artifact-restored-cpu-oracle.md
[C2R3]: pyfr-c2r3-local-mpi4-cpu-oracle.md
[C2R4]: pyfr-c2r4-semantic-input-full-cpu-oracle.md
[C3]: pyfr-c3-native-musa-euler-vortex-correctness.md
[C3R1]: pyfr-c3r1-mublaslt-autotune-correctness.md
[C3R2]: pyfr-c3r2-retained-semantic-correctness.md
