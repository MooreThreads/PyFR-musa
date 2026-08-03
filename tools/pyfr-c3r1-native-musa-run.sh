#!/usr/bin/env bash
set -euo pipefail
set -C

# Execute the frozen C2R4 workload once with the bounded C3R1 source repair.
workspace=${1:-/workspace}
run_root=${2:-$workspace/.gluon/pyfr-c3r1-native-musa-20260804}
expected_uuid=${3:?expected physical S5000 UUID is required}

archive=/artifacts/pyfr-c2r4-full-cpu-oracle-env-20260804.tar.zst
python=$workspace/.gluon/pyfr-c1-env/bin/python3.12
oracle=$workspace/.gluon/pyfr-c2r4-oracle-20260804-6
mesh=$oracle/input/euler-vortex.pyfrm
config=$oracle/input/euler-vortex-effective.ini
mpi=$workspace/.gluon/pyfr-c2r3-deps/prefix/openmpi-5.0.10

[[ $(git -C "$workspace" rev-parse HEAD) == \
   3842f450224cf5dcfb2a1c010d229790af332004 ]] || {
    echo 'checkout is not the exact accepted C3 parent' >&2
    exit 2
}
changed=$(git -C "$workspace" diff --name-only -- pyfr pyproject.toml)
[[ $changed == $'pyfr/backends/musa/mublaslt.py\npyfr/tests/test_musa_backend.py' ]] || {
    echo "unexpected bounded source/test changes: $changed" >&2
    exit 3
}
git -C "$workspace" diff --check -- pyfr pyproject.toml
[[ ! -e $run_root ]] || {
    echo "C3R1 run root already exists; refusing replay: $run_root" >&2
    exit 4
}
[[ $(stat -c '%s' "$archive") == 356902260 ]] || {
    echo 'sealed C2R4 archive size mismatch' >&2
    exit 5
}
[[ $(sha256sum "$archive" | awk '{print $1}') == \
   b37c09dafa94fe56cad637c804576c11de61c666373a78399cc886d0ab28a5cf ]] || {
    echo 'sealed C2R4 archive SHA-256 mismatch' >&2
    exit 6
}
[[ -x $python && -f $mesh && -f $config && -x /usr/local/musa/bin/mcc ]] || {
    echo 'retained oracle or MUSA compiler is incomplete' >&2
    exit 7
}
[[ $(sha256sum /usr/local/musa/version.json | awk '{print $1}') == \
   0cb715b308fb3d4abcd89f79a0980714db2b048c562cf9bf688a664340382901 ]] || {
    echo 'MUSA 5.2 version identity mismatch' >&2
    exit 8
}

export PATH="$mpi/bin:/usr/local/musa/bin:/usr/bin:/bin"
export LD_LIBRARY_PATH="/usr/local/musa/lib:$mpi/lib"
export PYTHONPATH="$workspace/tools/pyfr-c2r1-sitecustomize:$workspace"
export PYFR_MCC_PATH=/usr/local/musa/bin/mcc
export MUSA_VISIBLE_DEVICES=0
export OMP_NUM_THREADS=2
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1

device_csv=$(mthreads-gmi --query-gpu=index,name,uuid --format=csv,noheader -i 0)
[[ $(printf '%s\n' "$device_csv" | wc -l) == 1 ]] || {
    echo "expected one container-visible device, observed: $device_csv" >&2
    exit 9
}
IFS=, read -r observed_index observed_name observed_uuid <<< "$device_csv"
observed_index=${observed_index//[[:space:]]/}
observed_name=${observed_name#${observed_name%%[![:space:]]*}}
observed_name=${observed_name%${observed_name##*[![:space:]]}}
observed_uuid=${observed_uuid//[[:space:]]/}
[[ $observed_index == 0 && $observed_name == 'MTT S5000' && \
   $observed_uuid == "$expected_uuid" ]] || {
    echo "assigned-device mismatch: $device_csv" >&2
    exit 10
}

mkdir -p "$run_root/run/cache" "$run_root/run/tmp"
export XDG_CACHE_HOME="$run_root/run/cache"
export TMPDIR="$run_root/run/tmp"
printf '%s\n' "$device_csv" > "$run_root/assigned-device.csv"
mthreads-gmi --query-gpu=timestamp,index,name,uuid,memory.used,utilization.gpu,utilization.memory \
    --format=csv -i 0 > "$run_root/device-before.csv"

mthreads-gmi --query-gpu=timestamp,index,name,uuid,memory.used,utilization.gpu,utilization.memory \
    --format=csv -i 0 -lms=500 \
    > "$run_root/device-utilization.csv" \
    2> "$run_root/device-utilization.stderr" &
monitor_pid=$!
stop_monitor() {
    if kill -0 "$monitor_pid" 2>/dev/null; then
        kill "$monitor_pid" 2>/dev/null || true
    fi
    wait "$monitor_pid" 2>/dev/null || true
}
trap stop_monitor EXIT

set +e
(cd "$run_root/run" && timeout --signal=TERM --kill-after=30s 7200s \
    "$python" -m pyfr -p run -b musa "$mesh" "$config") \
    > "$run_root/run/stdout" 2> "$run_root/run/stderr"
status=$?
set -e
stop_monitor
trap - EXIT
printf '%s\n' "$status" > "$run_root/run/run.exit"
mthreads-gmi --query-gpu=timestamp,index,name,uuid,memory.used,utilization.gpu,utilization.memory \
    --format=csv -i 0 > "$run_root/device-after.csv"
[[ $status == 0 ]] || exit "$status"
