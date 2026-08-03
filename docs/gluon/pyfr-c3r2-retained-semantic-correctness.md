# PyFR C3R2 retained native-MUSA semantic correctness receipt

Status: **correctness GO.**  The two read-only artifacts authenticated, the
sealed GPU evidence is exactly C3R1's sole authentic exit-zero native-MUSA
run, and the corrected semantic comparator passed every identity,
completeness, finiteness, alignment, and unchanged numerical gate.  Neither
workload was rerun and no GPU was queried or executed.  This is technical
completion, not formal acceptance or a performance claim.

## Baseline, resource bound, and sealed artifacts

Work began from clean detached commit
`ab39713620926b6221ed0c6e941a99f6b38defd0`, the exact accepted C3R1 result.
The C2R4, C3, and C3R1 receipts, the original frozen mapping and limits,
`tools/pyfr-c3-compare.py`, `Inifile`, the integrator config mutation and
serialization path, solution writer/reader, and immediate OpenMP and MUSA
default callers were read completely before changes.  Work and verification
were CPU2 with `OMP_NUM_THREADS=2`; unrelated numerical thread pools were one.

Only these mounted read-only inputs were used:

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| C2R4 CPU oracle/environment | 356902260 | `b37c09dafa94fe56cad637c804576c11de61c666373a78399cc886d0ab28a5cf` |
| C3R1 GPU run evidence | 2166486 | `a18e477565e07711d74052e880d41229a7718637349bc59e671da8cc65443577` |

Both size and SHA-256 gates passed before comparison.  The archives were
restored without replacing tracked source or an existing retained file.

## Authentic retained native-MUSA run

The GPU archive has the sole fresh root
`.gluon/pyfr-c3r1-native-musa-20260804`.  Its evidence matches the C3R1
receipt:

| Gate | Required and observed value |
|---|---|
| `assigned-device.csv` | 51 bytes, SHA-256 `8d44ec5579ac027c362021b99fcd9d93f94d67ee07b2298a64d31d06ffa6e01f`; `0, MTT S5000, e1fd70a2-fcb6-60e3-3cc4-bea59f512937` |
| device telemetry | 6293 bytes, SHA-256 `38067522cca8587a83d5d98022adc2bed1ab0e262af4d20f56ea4c854f2568b6` |
| telemetry summary | 131 bytes, SHA-256 `2139d0ca7da96e5e055a594ff5a4250c7bbaaa6686ab4a15c8784d8e8c239f9f` |
| output-integrity receipt | 993 bytes, SHA-256 `39dc6c724d0fd17a39622e30cb568071dd3dccc8d69a1acce201b61f9138e8cf` |
| `run.exit` | `0`, SHA-256 `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa` |
| native cache | exactly 19 nonempty files under `cache/pyfr/musa`, with no alternate backend cache |

The sealed telemetry is the C3R1 61-sample capture of that assigned UUID,
including 42 active samples and memory returning to zero.  The embedded
resolved config is 1,966 bytes, SHA-256
`7af235caa3db003d3f9ac7a6c1cd5f9da767dee277fcbe7398255e0530afc5d4`,
and has the exact accepted `[backend-musa]` section.  Together with the
native-only cache and the C3R1 source identity tests, these gates exclude a
CUDA or OpenMP fallback; C3R2 performed no live device check.

The retained run has exactly 11 nonempty outputs at `(time, accepted steps)`

```text
(0, 0), (10, 2000), (20, 4000), (30, 6000), (40, 8000),
(50, 10000), (60, 12000), (70, 14000), (80, 16000),
(90, 18000), (100, 20000)
```

Every output reports matching total and accepted steps and zero rejected
steps.  The residual file remains 165,657 bytes with SHA-256
`12ba645eddc5c95d70d2859cc64d1faec330029cf025cd285d3e4d6d96ef9ebd`:
exactly 2,000 finite rows at accepted steps 10 through 20,000 and times
`0.05..100.0`.

## Corrected configuration gate

PyFR mutates its in-memory `Inifile` when callers request defaults, then
`BaseIntegrator.cfgmeta` serializes that resolved object through the solution
writer.  Consequently byte identity across two different backends is not a
workload-semantic requirement.  The C3 comparator's dataset mapping and
formulas were left unchanged; only this configuration gate was corrected.

The 1,898-byte CPU resolved config must still have its accepted SHA-256
`44fc79dcc6bd970b60ce988eaf3b7420d4794379891e429fdbb6b295ca2c79f8`.
Both configs must contain every effective input option exactly, including
double precision, constants, Euler/order 3, RK4/controller, `t=0..100`,
`dt=0.005`, `dt-lookahead=0`, interface and quadrature choices, initial
conditions, writer/residual/nancheck and trigger semantics, and the retained
inactive OpenMP compiler options.  All remaining resolved sections, options,
and values compare exactly.  Mesh/source identity covers the periodic
boundary mapping; the effective config has no separate physical-boundary
section.

Only these serialized backend representations are removed before exact
equality:

| Side | Section/options |
|---|---|
| CPU/OpenMP only | `[backend] annotate=False`; `[backend-openmp] alignb=64`, `n-soa=1`, `schedule=static` |
| MUSA only | `[backend-musa] device-id=local-rank`, `mpi-type=standard`, `gimmik-nkerns=8`, `gimmik-nbench=5`, `mublas-nkerns=512`, empty `cflags` |

The MUSA section must equal that complete dictionary.  Any other missing,
extra, or changed backend section/option fails.  Three mutation-sensitive
unit tests passed: a backend-neutral `solver/order` change fails, an
unexpected MUSA option fails, and the exact enumerated representation
difference passes.  The comparator and tests are respectively 17,462 and
2,305 bytes with SHA-256 `d6abcf6e…a6d78` and `6c7a3b76…cc33f`.

## Single retained numerical comparison

After the unit tests passed, the corrected comparator was invoked exactly
once against C2R4 run A and the sealed C3R1 run.  It authenticated both
archives and all run-evidence gates before reading fields.  The source MSH,
source INI, effective INI, mesh UUID, single-rank partition, and canonical
mesh map retained their C2R4 identities; the mapped mesh SHA-256 is
`fbaf8d14c760c4c1fb09b29171bb9f0fedb2bdf5d95540a180322e525f5e9648`.

The frozen mapping remains group `soln`, exact dataset `p3-quad`, named nested
fields `rho,rhou,rhov,E`, and residual columns `t,rho,rhou,rhov,E`.  Every
mapped value on both sides was finite, and time and accepted-step alignment
were exact.  The unchanged limits and observed maxima are:

| Field | Solution max abs | Frozen solution limit | Residual max abs | Frozen residual limit |
|---|---:|---:|---:|---:|
| `rho` | `1.4233059175694507e-13` | `5.057107745276809e-09` | `9.864331573794516e-14` | `2.8053850276264255e-09` |
| `rhou` | `1.1335377081422848e-13` | `6.808481440064078e-09` | `2.007283228522283e-13` | `1.0559954534419216e-08` |
| `rhov` | `2.183364600227833e-12` | `1.1259165966156676e-08` | `1.446620601086579e-13` | `6.362293593597601e-09` |
| `E` | `2.2311041902867146e-12` | `6.39275364747215e-08` | `1.1084466677857563e-12` | `4.7184736401202215e-08` |

The formulas remain, verbatim:

```text
field:    abs <= 5e-11 + 5e-9*max(abs(CPU oracle))
residual: abs <= 1e-10 + 1e-8*max(abs(CPU residual))
```

The comparison receipt reports `pass: true`: 42,705 bytes, SHA-256
`92dc63198a1c21d0b8c1f4e717157b8bd109612e7f07d9434b24640021217127`.
No discrepancy was replayed, remapped, or used to change a threshold.

No network, host install, credential, service, database, cleanup, deletion,
move, rename, overwrite, push, deployment, GPU query/execution, performance
claim, or formal acceptance was performed.

## Maintenance handoff

The final accepted supported matrix, explicit exclusions, sealed identities,
and refresh procedure are indexed in
[`pyfr-c4-supported-matrix-maintenance.md`](pyfr-c4-supported-matrix-maintenance.md).
