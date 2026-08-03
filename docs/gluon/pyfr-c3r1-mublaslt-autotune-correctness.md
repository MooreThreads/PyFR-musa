# PyFR C3R1 muBLASLt autotune and native-MUSA correctness receipt

Status: **NO_GO at the first frozen post-run comparison gate.**  The bounded
muBLASLt repair passes its intent tests, and exactly one unchanged full
20,000-step native-MUSA workload completed on the assigned physical S5000
with complete finite output and observed activity.  The unchanged frozen C3
comparator rejects the first MUSA solution before field/residual comparison
because its embedded resolved configuration has backend-specific MUSA
defaults and therefore does not have the frozen CPU/OpenMP resolved-config
SHA-256.  No workload replay, fallback, shortening, remapping, or limit change
was made, so this is not a correctness GO.

## Baseline and sealed denominator

Work began from clean detached commit
`3842f450224cf5dcfb2a1c010d229790af332004`, the exact accepted C3 NO_GO
result.  Its complete C1, C2R4, and C3 receipts, the MUSA and CUDA BLASLt
providers, immediate provider selection caller, benchmarking implementation,
and `NotSuitableError` semantics were read before changes.  This result is a
direct child of that commit.

The mounted archive authenticated at the required path, size 356,902,260, and
SHA-256
`b37c09dafa94fe56cad637c804576c11de61c666373a78399cc886d0ab28a5cf`.
A streamed inventory found exactly 42,829 members (38,943 files, 3,517
directories, 369 links) under sole root `.gluon`; it rejected absolute and
traversing paths, devices/FIFOs, escaping links, and members below symlinks.
`.gluon` was absent before GNU tar extracted with `--keep-old-files`.

Before device enumeration, the retained CPU-A/CPU-B comparison was rerun and
was byte-identical to accepted `comparison-v3.json`: 33,096 bytes, SHA-256
`6731d65ce567c4699906c60fdaee505232a9fd233dd57f98a0580ebb08946527`.
The C3 CPU self-check also passed with unchanged mappings and ceilings.  The
official source MSH, source INI, and effective C2R4 INI retained hashes
`72e7f0ac…c01d`, `8573fcfa…d378`, and `3eaa0898…3df`, respectively.  Open MPI
5.0.10 again executed `Alltoallv_init` on `COMM_SELF` with result `[42]`.

The frozen contract remained group `soln`, exact dataset `p3-quad`, nested
fields `rho,rhou,rhov,E` by name, residual columns `t,rho,rhou,rhov,E`, and
exact accepted-step time alignment.  Missing or non-finite values remain an
unconditional failure.  The formulas remained:

```text
field:    abs <= 5e-11 + 5e-9*max(abs(CPU oracle))
residual: abs <= 1e-10 + 1e-8*max(abs(CPU residual))
```

## Exact vendor status behavior and bounded repair

MUSA 5.2's installed `internal/mublas_types.h` and the authentic
`libmublasLt.so.1.13.0` function `mublasLtGetStatusName` agree on contiguous
status values: 1 not initialized, 2 allocation failed, 3 invalid value, 4
architecture mismatch, 5 mapping error, 6 execution failed, 7 internal error,
and 8 not supported.  The accepted MUSA wrapper instead had CUDA's sparse
status numbers; consequently C3's returned `0x3` was labeled
`MUBLASLtAllocFailed` although the vendor library identifies it as
`MUBLASLtInvalidValue`.

The repair corrects only the MUSA table.  Inside the heuristic benchmark loop,
allocation failure and the demonstrated invalid-value candidate join the
already explicit not-supported and mapping-error non-viable statuses.  The
loop continues to later candidates and always restores the output in a
`finally` block.  If no candidate succeeds it raises `NotSuitableError` so the
normal provider-selection semantics remain loud.  Calls made after a selected
descriptor is cached are outside this exception handler, so allocation or
execution failure during real kernel execution is never hidden.

Controlled wrapper/provider tests prove:

- an allocation-failed candidate is skipped and candidate 1 is selected;
- C3's actual vendor invalid-value status is candidate-local;
- two allocation-failed candidates restore output and raise
  `NotSuitableError` without caching;
- cached execution allocation failure propagates;
- autotune execution failure propagates and still restores output; and
- the wrapper status table exactly matches MUSA 5.2.

All 11 focused MUSA identity, no-CUDA/OpenMP-fallback, graph, GiMMiK rendering,
status, and autotune tests passed under OMP2.  `compileall` passed.  The direct
element-matrix reference test passed.  The retained test receipt SHA-256 is
`0511775d5f09a44d35ca441ad33e0570b553797f91483ff6e24bdf889153c4c3`;
the final source, test, and run-tool hashes are `a704cd98…cdc6`,
`98ceb90e…7259`, and `d62b7d98…3cbf`.

## Native dependencies, assignment, and sole execution

`/usr/local/musa/version.json` retained SHA-256 `0cb715b3…2901` and identifies
MUSA/MCC 5.2 with `mp_31` plus muBLASLt 1.13.0 for architecture 31.  Loader
resolution and hashes remained authentic MTRTC `f0af9ce9…2c6`, musart
`673a12e3…46a`, MUSA driver `a48a83bd…38e`, muBLAS `1c332267…68d`, and
muBLASLt `31a5e700…ab8`.  No CUDA or OpenMP backend was imported or selected.
The run produced 19 nonempty native MUSA object-cache entries.

After all denominator and contract checks, exactly one visible ordinal was
enumerated:

```text
0, MTT S5000, e1fd70a2-fcb6-60e3-3cc4-bea59f512937
```

`MUSA_VISIBLE_DEVICES=0` mapped local rank zero to that assigned physical
device.  `OMP_NUM_THREADS=2`; unrelated numerical thread pools were one.  The
fresh non-replayable root was `.gluon/pyfr-c3r1-native-musa-20260804`, and the
sole invocation was the same double-precision order-3 RK4 workload and command
shape recorded by C3, bounded by `timeout 7200s`.  It exited zero.  Concurrent
500 ms telemetry retained 61 samples of the same UUID: memory rose from 0 to
159 MiB, 42 samples had nonzero GPU activity, and observed utilization reached
64% before returning to zero.  Telemetry SHA-256 is
`38067522cca8587a83d5d98022adc2bed1ab0e262af4d20f56ea4c854f2568b6`.

The run produced exactly 11 nonempty `.pyfrs` files at times 0, 10, ..., 100.
Every file has only `p3-quad`, finite named conserved fields, matching time,
and accepted-step counts 0, 2,000, ..., 20,000 with zero rejected steps.  The
residual has exactly 2,000 finite rows at `t=0.05..100.0`, aligned to accepted
steps 10..20,000.  Its SHA-256 is
`12ba645eddc5c95d70d2859cc64d1faec330029cf025cd285d3e4d6d96ef9ebd`;
the integrity receipt is `39dc6c72…e8cf`.  `stdout` is empty, and `run.exit`
contains zero with SHA-256 `9a271f2a…86aa`.

## First exact NO_GO frontier

The unchanged `tools/pyfr-c3-compare.py` was then invoked against retained CPU
run A and this MUSA run.  An initial invocation omitted `PYTHONPATH` and failed
before importing PyFR; it did not access comparison data or replay the
workload.  The accepted-environment invocation reached the first MUSA file and
failed exactly:

```text
.gluon/pyfr-c3r1-native-musa-20260804/run/euler-vortex-0.0.pyfrs:
resolved config SHA-256
7af235caa3db003d3f9ac7a6c1cd5f9da767dee277fcbe7398255e0530afc5d4
!= 44fc79dcc6bd970b60ce988eaf3b7420d4794379891e429fdbb6b295ca2c79f8
```

The 1,966-byte MUSA resolved config preserves every effective workload option
unchanged, but differs from the 1,898-byte CPU config by backend defaults:
MUSA adds `[backend-musa]` (`device-id=local-rank`, standard MPI, GiMMiK and
muBLASLt tuning defaults, empty `cflags`), while CPU adds OpenMP scheduling,
alignment, and annotation defaults.  The frozen comparator first demands the
CPU resolved-config byte hash before checking the effective-option subset or
field arrays.  Therefore none of the frozen field or residual comparisons was
evaluated, and "every frozen comparison passing" is false.  Changing that
gate after the run would alter the frozen contract, so it was not done.

This is a demonstrated **NO_GO**, despite the completed native-MUSA execution
and complete finite outputs.  No conclusive workload was replayed.  No host
install, credential, service, database, cleanup, deletion, move, rename,
overwrite, push, deployment, performance claim, or formal acceptance was
performed.

## Sealed retained handoff and C3R2 successor

The sole C3R1 run was subsequently mounted read-only as
`/artifacts/pyfr-c3r1-gpu-run-evidence-20260804.tar.zst`: 2,166,486 bytes,
SHA-256
`a18e477565e07711d74052e880d41229a7718637349bc59e671da8cc65443577`.
This sealed archive contains the same fresh C3R1 root and no second run.  Its
assigned-device receipt is 51 bytes with SHA-256
`8d44ec5579ac027c362021b99fcd9d93f94d67ee07b2298a64d31d06ffa6e01f`;
its telemetry retains SHA-256 `38067522…568b6`; and its output-integrity
receipt retains SHA-256 `39dc6c72…e8cf`.  Thus the successor can compare the
already completed run without device enumeration or workload replay.

C3R2, recorded in `pyfr-c3r2-retained-semantic-correctness.md`, removes only
the impossible CPU/OpenMP-versus-MUSA resolved-config byte-identity gate.  It
retains the CPU config hash as an oracle-authenticity gate, requires exact
backend-neutral section/option/value equality, and permits only the enumerated
backend representations above.  The historical C3R1 disposition remains
NO_GO at its then-frozen gate; the successor independently records the
retained numerical result.
