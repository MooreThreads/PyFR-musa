#!/usr/bin/env bash
set -euo pipefail

# Build and probe the exact C2R3 Open MPI candidate without touching the host.
# BUILD requires a fresh dependency root.  PROBE is read-only and is expected
# to exit 40 for Open MPI 5.0.x because that series advertises MPI 3.1.
mode=${1:-probe}
workspace=${2:-/workspace}
dep_root=$workspace/.gluon/pyfr-c2r3-deps
version=5.0.10
url=https://download.open-mpi.org/release/open-mpi/v5.0/openmpi-$version.tar.bz2
archive=$dep_root/download/openmpi-$version.tar.bz2
archive_size=30565735
archive_sha=0acecc4fc218e5debdbcb8a41d182c6b0f1d29393015ed763b2a91d5d7374cc6
mpi_prefix=$dep_root/prefix/openmpi-$version
python=$workspace/.gluon/pyfr-c1-env/bin/python3.12
gcc=$workspace/.gluon/pyfr-c2-deps/gcc-12-local

authenticate_archive() {
    [[ -f $archive ]] || { echo "missing archive: $archive" >&2; return 2; }
    [[ $(stat -c '%s' "$archive") == "$archive_size" ]] || {
        echo "Open MPI archive size mismatch" >&2; return 3;
    }
    [[ $(sha256sum "$archive" | awk '{print $1}') == "$archive_sha" ]] || {
        echo "Open MPI archive SHA-256 mismatch" >&2; return 4;
    }

    python3 - "$archive" "$version" <<'PY'
import pathlib
import posixpath
import sys
import tarfile

path, version = sys.argv[1:]
expected_root = f'openmpi-{version}'
count = 0
members = []
roots = set()
symlinks = []
with tarfile.open(path, 'r:bz2') as tf:
    for member in tf:
        pure = pathlib.PurePosixPath(member.name)
        if not member.name or pure.is_absolute() or '..' in pure.parts:
            raise SystemExit(f'unsafe member path: {member.name!r}')
        if member.isdev() or member.isfifo():
            raise SystemExit(f'unsafe special member: {member.name!r}')

        roots.add(pure.parts[0])
        members.append(str(pure))
        count += 1
        if member.issym() or member.islnk():
            target = pathlib.PurePosixPath(posixpath.normpath(
                posixpath.join(str(pure.parent), member.linkname)
                if member.issym() else member.linkname
            ))
            if (target.is_absolute() or '..' in target.parts or
                    not target.parts or target.parts[0] != expected_root):
                raise SystemExit(
                    f'unsafe link: {member.name!r} -> {member.linkname!r}'
                )
            if member.issym():
                symlinks.append(str(pure))

if roots != {expected_root}:
    raise SystemExit(f'unexpected roots: {sorted(roots)!r}')
for link in symlinks:
    if any(name.startswith(link + '/') for name in members):
        raise SystemExit(f'member descends through symlink: {link!r}')
print(f'authenticated size={pathlib.Path(path).stat().st_size} '
      f'sha256=0acecc4fc218e5debdbcb8a41d182c6b0f1d29393015ed763b2a91d5d7374cc6')
print(f'safe inventory members={count} roots={sorted(roots)!r} '
      f'symlinks={len(symlinks)}')
PY
}

build() {
    [[ ! -e $dep_root ]] || {
        echo "dependency root is not fresh: $dep_root" >&2; return 5;
    }
    [[ -x $gcc && -x $python ]] || {
        echo 'restore the authenticated C1/C2 archives first' >&2; return 6;
    }

    mkdir -p "$dep_root"/{download,source,build,prefix,evidence}
    curl -q --proto '=https' --tlsv1.2 --fail --location --show-error \
        --netrc-file /dev/null --output "$archive" "$url"
    authenticate_archive
    tar --extract --bzip2 --file "$archive" --directory "$dep_root/source" \
        --keep-old-files

    local src=$dep_root/source/openmpi-$version
    local build_root=$dep_root/build/openmpi-$version
    mkdir "$build_root" "$mpi_prefix"
    (
        cd "$build_root"
        OMP_NUM_THREADS=2 "$src/configure" \
            CC="$gcc" CXX=/usr/bin/g++ --prefix="$mpi_prefix" \
            --disable-mpi-fortran --disable-oshmem --disable-mpi-java \
            --disable-man-pages --without-cuda --without-rocm \
            --without-verbs --without-libfabric --without-ucx \
            --without-psm --without-psm2 --with-libevent=internal \
            --with-hwloc=internal \
            > "$dep_root/evidence/configure.stdout" \
            2> "$dep_root/evidence/configure.stderr"
        OMP_NUM_THREADS=2 make -j2 \
            > "$dep_root/evidence/build.stdout" \
            2> "$dep_root/evidence/build.stderr"
        OMP_NUM_THREADS=2 make -j2 install \
            > "$dep_root/evidence/install.stdout" \
            2> "$dep_root/evidence/install.stderr"
    )
}

probe() {
    authenticate_archive
    [[ -x $python && -x $mpi_prefix/bin/ompi_info && \
       -f $mpi_prefix/lib/libmpi.so.40 ]] || {
        echo 'restored Python or local Open MPI installation is incomplete' >&2
        return 7
    }

    export PATH="$mpi_prefix/bin:/usr/bin:/bin"
    export LD_LIBRARY_PATH="$mpi_prefix/lib"
    export OMP_NUM_THREADS=2
    export OPENBLAS_NUM_THREADS=1
    export MKL_NUM_THREADS=1
    export BLIS_NUM_THREADS=1
    export VECLIB_MAXIMUM_THREADS=1
    export NUMEXPR_NUM_THREADS=1

    "$mpi_prefix/bin/ompi_info" --version
    local mpi_ext ldd_out
    mpi_ext=$($python -c 'import mpi4py.MPI as MPI; print(MPI.__file__)')
    ldd_out=$(ldd "$mpi_ext")
    printf '%s\n' "$ldd_out"
    printf '%s\n' "$ldd_out" | grep -F \
        "libmpi.so.40 => $mpi_prefix/lib/libmpi.so.40" > /dev/null || {
        echo 'mpi4py did not resolve the retained local libmpi' >&2; return 8;
    }

    exec "$python" - <<'PY'
import sys

import mpi4py
import numpy as np
from mpi4py import MPI

version = MPI.Get_version()
print(f'python={sys.version.split()[0]}')
print(f'mpi4py={mpi4py.__version__}')
print(f'vendor={MPI.get_vendor()}')
print(f'MPI_VERSION={version[0]} MPI_SUBVERSION={version[1]}')
print('library=' + MPI.Get_library_version().strip('\0\n').replace('\n', ' | '))

send = np.array([42], dtype=np.int32)
recv = np.array([-1], dtype=np.int32)
count = np.array([1], dtype=np.int32)
disp = np.array([0], dtype=np.int32)
req = MPI.COMM_SELF.Alltoallv_init((send, (count, disp)),
                                   (recv, (count, disp)))
req.Start()
req.Wait()
req.Free()
print(f'Alltoallv_init=implemented recv={recv.tolist()}')
if recv.tolist() != [42]:
    raise SystemExit('Alltoallv_init returned incorrect data')
if version < (4, 0):
    print('FAIL: required MPI standard >= 4.0', file=sys.stderr)
    raise SystemExit(40)
print('PASS: required MPI standard >= 4.0')
PY
}

case $mode in
    build) build; probe ;;
    probe) probe ;;
    *) echo "usage: $0 {build|probe} [WORKSPACE]" >&2; exit 64 ;;
esac
