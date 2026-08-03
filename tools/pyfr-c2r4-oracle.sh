#!/usr/bin/env bash
set -euo pipefail
set -C

# Prepare and execute the unchanged C2R4 full CPU oracle in fresh retained
# roots.  This script never removes, replaces, or truncates an existing file.
mode=${1:-all}
workspace=${2:-/workspace}
oracle_root=${3:-$workspace/.gluon/pyfr-c2r4-oracle-20260804}

python=$workspace/.gluon/pyfr-c1-env/bin/python3.12
fixture=$workspace/.gluon/fixtures/pyfr-test-cases-10e42880081b65b4a11736ffccb385a0b50bfe79/2d-euler-vortex
source_msh=$fixture/euler-vortex.msh
source_ini=$fixture/euler-vortex.ini
mpi_prefix=$workspace/.gluon/pyfr-c2r3-deps/prefix/openmpi-5.0.10
gcc=$workspace/.gluon/pyfr-c2-deps/gcc-12-local
gcc_driver=$workspace/.gluon/pyfr-c2-deps/roots/gcc-12/usr/bin/x86_64-linux-gnu-gcc-12
xsmm=$workspace/.gluon/pyfr-c2-deps/libxsmm-archive/lib/libxsmm.so.1.17.0
mesh=$oracle_root/input/euler-vortex.pyfrm
config=$oracle_root/input/euler-vortex-effective.ini

export PATH="$mpi_prefix/bin:/usr/bin:/bin"
export LD_LIBRARY_PATH="$mpi_prefix/lib:$workspace/.gluon/pyfr-c2-deps/roots/libgomp1/usr/lib/x86_64-linux-gnu"
export PYTHONPATH="$workspace/tools/pyfr-c2r1-sitecustomize:$workspace"
export PYFR_XSMM_LIBRARY_PATH="$xsmm"
export PYFR_DEBUG_OMP_KEEP_LIBS=1
export OMP_NUM_THREADS=2
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1

require_stack() {
    [[ -x $python && -x $gcc && -x $gcc_driver && -f $xsmm && -f $source_msh &&
       -f $source_ini && -f $mpi_prefix/lib/libmpi.so.40 ]] || {
        echo 'authenticated C1/C2/Open MPI stack is incomplete' >&2
        return 2
    }
    "$workspace/tools/pyfr-c2r3-local-mpi4.sh" probe "$workspace"
}

prepare() {
    [[ ! -e $oracle_root ]] || {
        echo "oracle root is not fresh: $oracle_root" >&2
        return 3
    }
    require_stack
    mkdir -p "$oracle_root/input" "$oracle_root/run-a" "$oracle_root/run-b"

    "$python" - "$source_msh" "$source_ini" "$config" \
        "$workspace/.gluon/pyfr-c2-deps" "$gcc_driver" <<'PY'
import hashlib
from pathlib import Path
import sys

msh, ini, output, task_root, gcc = map(Path, sys.argv[1:])
expected = {
    msh: '72e7f0ac21c429cf6cc504bb2c22fa13014109cc51483669e604b5983a18c01d',
    ini: '8573fcfa8ccd0704791c4efb0a88fb553a543f031b1efa98a66935c953dbd378',
}
for path, digest in expected.items():
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != digest:
        raise SystemExit(f'{path}: SHA-256 {actual} != {digest}')

compiler_roots = [
    task_root / 'roots/cpp-12/usr/lib/gcc/x86_64-linux-gnu/12',
    task_root / 'roots/gcc-12/usr/lib/gcc/x86_64-linux-gnu/12',
    task_root / 'roots/libgcc-12-dev/usr/lib/gcc/x86_64-linux-gnu/12',
]
gomp = task_root / 'roots/libgomp1/usr/lib/x86_64-linux-gnu'
cflags = ' '.join([*(f'-B{root}/' for root in compiler_roots),
                   f'-L{task_root}/lib', f'-Wl,-rpath,{gomp}'])
official = ini.read_bytes()
fixed_dt = b'dt = 0.005'
literal_fixed_dt = b'dt = 0.005\ndt-lookahead = 0'
writer_dt = b'dt-out = 10.0'
writer_gate = (b'trigger = oracle-writer-step\n'
               b'trigger-action = gate')
if official.count(writer_dt) != 1:
    raise SystemExit('official writer dt-out line is absent or ambiguous')
if official.count(fixed_dt) != 1:
    raise SystemExit('official fixed-dt line is absent or ambiguous')
instrumented = official.replace(fixed_dt, literal_fixed_dt)
instrumented = instrumented.replace(writer_dt, writer_gate)
effective = instrumented.rstrip(b'\n') + f'''\n\n[backend-openmp]
cc = {gcc}\ncflags = {cflags}\n\n[soln-plugin-residual]\nnsteps = 10\nnorm = inf
file = residual.csv\nheader = true\n\n[trigger-oracle-writer-step]
type = expression\ncondition = step %% 2000 <= 0\nmode = edge\n'''.encode()
with output.open('xb') as dst:
    dst.write(effective)
print(f'effective-config bytes={len(effective)} '
      f'sha256={hashlib.sha256(effective).hexdigest()}')
PY

    set +e
    "$python" -m pyfr import "$source_msh" "$mesh" \
        > "$oracle_root/input/import.stdout" \
        2> "$oracle_root/input/import.stderr"
    status=$?
    set -e
    printf '%s\n' "$status" > "$oracle_root/input/import.exit"
    [[ $status == 0 ]] || return "$status"

    "$python" "$workspace/tools/pyfr-c2r3-compare.py" identity \
        "$source_msh" "$source_ini" "$mesh" "$config" \
        > "$oracle_root/input/semantic-identity.json"
}

run_one() {
    local root=$oracle_root/run-$1
    [[ -d $root && ! -e $root/run.exit && ! -e $root/stdout &&
       ! -e $root/stderr ]] || {
        echo "run root is absent or already used: $root" >&2
        return 4
    }
    [[ -f $mesh && -f $config ]] || {
        echo 'prepared mesh/config are absent' >&2
        return 5
    }
    mkdir "$root/cache" "$root/tmp"
    export XDG_CACHE_HOME="$root/cache"
    export TMPDIR="$root/tmp"

    set +e
    (cd "$root" && "$python" -m pyfr -p run -b openmp "$mesh" "$config") \
        > "$root/stdout" 2> "$root/stderr"
    status=$?
    set -e
    printf '%s\n' "$status" > "$root/run.exit"
    [[ $status == 0 ]] || return "$status"
}

case $mode in
    prepare) prepare ;;
    run-a) require_stack; run_one a ;;
    run-b) require_stack; run_one b ;;
    compare)
        "$python" "$workspace/tools/pyfr-c2r3-compare.py" compare \
            "$source_msh" "$source_ini" "$mesh" "$config" \
            "$oracle_root/run-a" "$oracle_root/run-b"
        ;;
    all) prepare; run_one a; run_one b
         "$python" "$workspace/tools/pyfr-c2r3-compare.py" compare \
            "$source_msh" "$source_ini" "$mesh" "$config" \
            "$oracle_root/run-a" "$oracle_root/run-b" ;;
    *) echo "usage: $0 {prepare|run-a|run-b|compare|all} [WORKSPACE] [ROOT]" >&2
       exit 64 ;;
esac
