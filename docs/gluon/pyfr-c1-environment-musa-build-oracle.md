# PyFR C1 environment, MUSA build, and CPU-oracle receipt

Status: **INCONCLUSIVE for the CPU denominator; MUSA source/import and
offline `mp_31` build checks pass.** No GPU workload was executed. This is an
implementation-frontier receipt, not formal backend or numerical acceptance.

## Baseline and scope

Work began at the accepted C0 result
`5042a6d7754233e12ec091d2d8dd74ec22172e25`, whose complete
`docs/gluon/pyfr-c0-source-scope-dependency-audit.md` was read before any
change. That commit was clean and is the parent of this C1 commit. The resource
limit was CPU2 with `OMP_NUM_THREADS=2`; no GPU index was assigned or queried.

Only the explicit `pyfr.backends.musa` implementation, its package-data
registration, and focused tests are production/test changes. CUDA remains
registered and unchanged as its own backend. The workspace-local `.gluon/`
environment and evidence are ignored build artifacts, not host installations.

## Workspace-local Python environment

The accepted interpreter is `.gluon/pyfr-c1-env/bin/python3.12`, a venv of a
workspace build of CPython 3.12.13. CPython needed `_ctypes`, so libffi 3.7.1
was also built and linked from `.gluon/libffi-3.7.1`; the interpreter does not
use a host-installed replacement.

| Artifact | Exact official URL | SHA-256 |
|---|---|---|
| CPython 3.12.13 source | `https://www.python.org/ftp/python/3.12.13/Python-3.12.13.tar.xz` | `c08bc65a81971c1dd5783182826503369466c7e67374d1646519adf05207b684` |
| CPython Sigstore record | `https://www.python.org/ftp/python/3.12.13/Python-3.12.13.tar.xz.sigstore` | `800ed0e80e753292ba8aee46ea5a9d16c69f2c525dfb103b6d8c15c835cf0e13` |
| libffi 3.7.1 source | `https://github.com/libffi/libffi/releases/download/v3.7.1/libffi-3.7.1.tar.gz` | `d5e9a6638ddbd2513ddb54518eb67e4bbe6fa707bcc01c10f6212f0a088d819d` |

The resolved, hash-locked requirements file is
`.gluon/requirements-pyfr-c1.txt`, SHA-256
`c3018a8308dfa57e0c18c8b6362c913fa51827af98bb8b0f20e3c0b3decedaed`.
The final install explicitly used `https://pypi.org/simple`, `--no-cache`,
`--require-hashes`, and binary wheels only. Its trace records fresh GETs from
the following official `files.pythonhosted.org` URLs:

| Distribution | Exact official wheel URL | SHA-256 |
|---|---|---|
| gimmik 3.2.1 | `https://files.pythonhosted.org/packages/93/01/29808394f21b322dfd3644ffe5d0ad85eb66820fe5f8ddedbe0375fd8137/gimmik-3.2.1-py3-none-any.whl` | `c99a0461699297b568aff95bab585f996502df8b0407e7882fb141322b95e737` |
| h5py 3.16.0 | `https://files.pythonhosted.org/packages/9e/e9/1a19e42cd43cc1365e127db6aae85e1c671da1d9a5d746f4d34a50edb577/h5py-3.16.0-cp312-cp312-manylinux_2_28_x86_64.whl` | `dfc21898ff025f1e8e67e194965a95a8d4754f452f83454538f98f8a3fcb207e` |
| Mako 1.3.12 | `https://files.pythonhosted.org/packages/bc/b1/a0ec7a5a9db730a08daef1fdfb8090435b82465abbf758a596f0ea88727e/mako-1.3.12-py3-none-any.whl` | `8f61569480282dbf557145ce441e4ba888be453c30989f879f0d652e39f53ea9` |
| MarkupSafe 3.0.3 | `https://files.pythonhosted.org/packages/3c/2e/8d0c2ab90a8c1d9a24f0399058ab8519a3279d1bd4289511d74e909f060e/markupsafe-3.0.3-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl` | `d6dd0be5b5b189d31db7cda48b91d7e0a9795f31430b7f271219ab30f1d3ac9d` |
| mpi4py 4.1.2 | `https://files.pythonhosted.org/packages/9f/2b/1e48c4c5f9acbdca8dd28beeba9123dde140cd2ca520f8e3a3cf22faeeaa/mpi4py-4.1.2-cp312-cp312-manylinux1_x86_64.manylinux_2_5_x86_64.whl` | `00f4cce8999d19f35243c3442ea22debbe3336f69c309cd5d3176df4e51c717a` |
| NumPy 2.5.1 | `https://files.pythonhosted.org/packages/b8/a9/6e73d68500f80773f65f0654ea932019d6694329a0eb0ed0533de38df376/numpy-2.5.1-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl` | `59fda5e192b570217ec2580c96f00e9a7e12ef6866a900eb089b62c1a32545ca` |
| platformdirs 4.11.0 | `https://files.pythonhosted.org/packages/7d/68/d8d58938dfb1370b266a1a729e6d77a985be23689a0496498ee17b2cbf90/platformdirs-4.11.0-py3-none-any.whl` | `360ccded2b7fce0af0ff80cc8f5942a1c5d99b0e856033acb030bfc634709e74` |
| pytools 2026.1.1 | `https://files.pythonhosted.org/packages/bb/45/32a4b57ff351213094a533067db1846494db9bba5f3348b75223b94f3d22/pytools-2026.1.1-py3-none-any.whl` | `1f6d9a39c871b6dc761893373792f10b67886c83e38f2aa09b66e11f8c021436` |
| Rtree 1.4.1 | `https://files.pythonhosted.org/packages/d1/75/e5d44be90525cd28503e7f836d077ae6663ec0687a13ba7810b4114b3668/rtree-1.4.1-py3-none-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl` | `12de4578f1b3381a93a655846900be4e3d5f4cd5e306b8b00aa77c1121dc7e8c` |
| siphash24 1.8 | `https://files.pythonhosted.org/packages/e3/cc/e0c352624c1f2faad270aeb5cce6e173977ef66b9b5e918aa6f32af896bf/siphash24-1.8-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl` | `ac6fa84ebfd47677262aa0bcb0f5a70f796f5fc5704b287ee1b65a3bd4fb7a5d` |
| typing-extensions 4.16.0 | `https://files.pythonhosted.org/packages/49/d3/b8441a820a491ddfc024b0b0cf0393375b75ea13866d9c66727e54c2fc80/typing_extensions-4.16.0-py3-none-any.whl` | `481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8` |

An earlier staging install followed a preconfigured Tsinghua mirror. Its wheel
hashes matched these official PyPI records, but it was rejected as the final
environment. It remains untouched only because deletion and cleanup were out
of scope. The final environment above was separately created from fresh
official downloads. Python reports 3.12.13; `_ctypes` and all eight declared
PyFR dependencies import successfully.

## Three-commit MUSA lead disposition

The internal lead was audited commit by commit:

1. `06d330492f552a461e7dac7ea9ee20bb1ab227ee` supplied the explicit MUSA
   driver, compiler, providers, matrices, graph, templates, and muBLASLt
   integration. These were replayed onto current `develop`, with MUSA package
   data registered alongside, not instead of, CUDA.
2. `86e6b2343d39876b18e929a7a5835bed2a3189ae` mixed valid MUSA fixes with
   unrelated compatibility downgrades. The `<stdint.h>` template fix,
   muBLASLt mapping-error fallback, unsupported carveout guard, and documented
   GiMMiK intrinsic adaptations were retained. The Python/NumPy downgrade,
   Python-3.10 mesh rewrite, and MPI fallback were rejected. The sequential
   graph rewrite was also rejected: on current `develop` it bypasses every
   `add_to_graph`, group substitution, and stale-parameter update. MUSA 5.2
   exposes the native graph symbols, so the coherent MUSA-native graph from
   the first commit is used.
3. `e57f9e1601fe2b7b5d475f7bbc73b6bed7076d0c` is a historical test report,
   not reproducible evidence, and was not copied.

The historical GiMMiK provider imported `CUDAMatMul`. C1 replaces that with an
independent `MUSAMatMul` built on GiMMiK's neutral `MatMul` base and local MUSA
templates. The templates replace unsupported `__barrier_sync`, `__ldcg`, and
`__stcg` uses without importing or dispatching through CUDA. Compiler targeting
uses the MUSA spelling `--offload-arch=mp_31`.

Focused tests in `pyfr/tests/test_musa_backend.py` reject imports of CUDA or
OpenMP from the MUSA package, reject `CUDAMatMul` and CUDA compiler-architecture
flags, assert independent backend inheritance, require a native MUSA graph,
map only MUSA status 801 for the carveout compatibility path, and render four
GiMMiK variants without the unsupported intrinsics.

## MUSA 5.2 offline build frontier

`/usr/local/musa/version.json` has SHA-256
`0cb715b308fb3d4abcd89f79a0980714db2b048c562cf9bf688a664340382901`.
It identifies toolkit 5.2.0 at commit
`8c44cbed02a79be2066f1f62bdca039177f71d51`, MCC 5.2.0 at commit
`8a8cb2971e3084fc442baeacb7447e3d73263dc8`, and muBLASLt 1.13.0 built for
architectures 22 and 31. `libmtrtc.so.5.2.0` and
`libmublasLt.so.1.13.0` are present. muTensor is not referenced by this
backend and is therefore not silently substituted. The MUSA stub library
(SHA-256 `8f4013eaafd78413a823bff264de0ce84d7ae16df9b5eb98ae9853b6c49c87fe`)
exports the graph v2 entry points used by the ctypes wrapper.

No driver context or device was opened. MCC compiled a minimal MUSA device
kernel and all four double-precision `MUSAMatMul` candidates using
`--musa-device-only -c --offload-arch=mp_31`. The representative object
receipts were:

| Variant block | Bytes | SHA-256 |
|---|---:|---|
| `(128, 1, 1)` cstream | 18680 | `b8aae7ec6caa9734b682b610627ae5f4fdd83f0596e23da63fc18d00342e7189` |
| `(128, 1, 1)` bstream | 18680 | `b8aae7ec6caa9734b682b610627ae5f4fdd83f0596e23da63fc18d00342e7189` |
| `(32, 4, 1)` bstream-msplit | 20152 | `837023dfdd5a1173aebe4e1af6e6bb128dfb62ea7434a0966c4f63e335f04f94` |
| `(32, 2, 1)` cstream-ksplit | 20024 | `c47fc1d4d254921737525b44db7369419bd250e47e44638fae2382a0c1fcf1b5` |

This establishes source generation, MUSA identity, Python import, and real MCC
device-object compilation. Runtime module load, graph instantiation, memory,
muBLASLt execution, and numerical behavior remain deliberately unclaimed
because each would require a GPU workload.

## Official fixture and exact CPU-oracle blocker

The official `https://github.com/PyFR/PyFR-Test-Cases.git` `main` HEAD resolved
with `git ls-remote` to immutable commit
`10e42880081b65b4a11736ffccb385a0b50bfe79`. The exact fixture files were
retrieved from:

| File | Exact official URL | SHA-256 |
|---|---|---|
| `euler-vortex.ini` | `https://raw.githubusercontent.com/PyFR/PyFR-Test-Cases/10e42880081b65b4a11736ffccb385a0b50bfe79/2d-euler-vortex/euler-vortex.ini` | `8573fcfa8ccd0704791c4efb0a88fb553a543f031b1efa98a66935c953dbd378` |
| `euler-vortex.msh` | `https://raw.githubusercontent.com/PyFR/PyFR-Test-Cases/10e42880081b65b4a11736ffccb385a0b50bfe79/2d-euler-vortex/euler-vortex.msh` | `72e7f0ac21c429cf6cc504bb2c22fa13014109cc51483669e604b5983a18c01d` |

The fixture requests double precision, Euler order 3, RK4, `t = 0` through
`100`, and `dt = 0.005` (20,000 steps), with outputs every 10 time units. These
are pinned successor inputs, but they are not mislabeled as a completed oracle.

The exact first CPU blocker is the compiler: `gcc` and `g++` are Ubuntu
11.4.0, no `gcc-12` or `gcc-13` exists, and preprocessing `_OPENMP` under
`-fopenmp` returns `201511` (OpenMP 4.5), below the documented OpenMP 5.1
requirement. A read-only library search also found no libxsmm, whose documented
required revision is `5424ec5e122172ec263ef0cc6473d44b8be16fb2`.

Therefore no mesh import or OpenMP solver run was started, and no synthetic
case, noncompliant CPU backend, or GPU result was substituted. Deterministic
`.pyfrs` outputs, conserved fields (`rho`, `rhou`, `rhov`, `E`), residual rows,
and the C0-proposed tolerances remain **unfrozen**. The smallest successor is a
workspace-local GCC 12+ (or another demonstrated OpenMP 5.1 compiler) plus the
exact documented libxsmm revision; then import this pinned mesh once, add the
C0 residual observer, run the unchanged 20,000-step fixture twice under
CPU2/OMP2, and only then hash outputs and justify tolerances before any GPU
task.

## Verification record

With `OMP_NUM_THREADS=2`, `PYTHONPATH=/workspace`, and the accepted final
environment:

```text
python3.12 -m unittest -v pyfr.tests.test_musa_backend
Ran 5 tests — OK

python3.12 -m compileall -q pyfr
exit 0

python3.12 -c <declared imports and from pyfr.backends import MUSABackend>
Python 3.12.13; declared imports: OK; backend musa

PYFR_MCC_PATH=/usr/local/musa/bin/mcc python3.12 .gluon/run-musa-mp31-build.py
four objects compiled; hashes recorded above; exit 0
```

No required check was silently skipped. The implementation frontier passed,
but the real CPU denominator could not be established in this environment, so
the task result is **INCONCLUSIVE**, never GO.
