#!/usr/bin/env bash
set -euo pipefail

# Bounded, read-only authentication followed by non-overwriting extraction of
# the two immutable handoff archives.  No network access or cleanup is done.
workspace=${1:-/workspace}
c1=${2:-/artifacts/pyfr-c1-python-fixture-project-20260804.tar.zst}
c2=${3:-/artifacts/pyfr-c2-gcc12-libxsmm-project-20260804.tar.zst}
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
zstdcat=(python3 "$script_dir/pyfr-zstdcat.py")

safe_inventory() {
    local path=$1 label=$2
    "${zstdcat[@]}" "$path" | python3 -c '
import pathlib
import posixpath
import sys
import tarfile

label = sys.argv[1]
workspace = pathlib.PurePosixPath(sys.argv[2])
count = 0
roots = set()
members = []
symlinks = []
with tarfile.open(fileobj=sys.stdin.buffer, mode="r|") as tf:
    for member in tf:
        name = member.name
        pure = pathlib.PurePosixPath(name)
        if not name or pure.is_absolute() or ".." in pure.parts:
            raise SystemExit(f"{label}: unsafe member path: {name!r}")
        if member.isdev() or member.isfifo():
            raise SystemExit(f"{label}: unsafe special member: {name!r}")
        if member.issym() or member.islnk():
            if member.issym():
                target = pathlib.PurePosixPath(
                    posixpath.normpath(posixpath.join(str(pure.parent), member.linkname))
                )
            else:
                target = pathlib.PurePosixPath(posixpath.normpath(member.linkname))
            if target.is_absolute():
                try:
                    reltarget = target.relative_to(workspace)
                except ValueError:
                    raise SystemExit(
                        f"{label}: unsafe absolute link: {name!r} -> {member.linkname!r}"
                    )
                if not reltarget.parts or reltarget.parts[0] != ".gluon":
                    raise SystemExit(
                        f"{label}: link leaves restored tree: {name!r} -> {member.linkname!r}"
                    )
            elif not target.parts or target.parts[0] != ".gluon" or ".." in target.parts:
                raise SystemExit(
                    f"{label}: unsafe link: {name!r} -> {member.linkname!r}"
                )
            if member.issym():
                symlinks.append(str(pure))
        roots.add(pure.parts[0])
        members.append(str(pure))
        count += 1
if roots != {".gluon"}:
    raise SystemExit(f"{label}: unexpected inventory roots: {sorted(roots)!r}")
for link in symlinks:
    if any(name.startswith(link + "/") for name in members):
        raise SystemExit(f"{label}: member descends through symlink: {link!r}")
print(f"{label}: safe inventory members={count} roots={sorted(roots)!r}")
' "$label" "$workspace"
}

check_archive() {
    local path=$1 size=$2 digest=$3 label=$4
    [[ -f "$path" ]] || { echo "$label: missing archive: $path" >&2; return 2; }
    local actual_size actual_digest
    actual_size=$(stat -c '%s' "$path")
    [[ "$actual_size" == "$size" ]] || {
        echo "$label: size mismatch: $actual_size (expected $size)" >&2; return 3;
    }
    actual_digest=$(sha256sum "$path" | awk '{print $1}')
    [[ "$actual_digest" == "$digest" ]] || {
        echo "$label: SHA-256 mismatch: $actual_digest (expected $digest)" >&2; return 4;
    }
    echo "$label: authenticated size=$actual_size sha256=$actual_digest"
    safe_inventory "$path" "$label"
}

check_archive "$c1" 142239372 c8c3624587014ceaa7146a366c26db02fc43defea80e8c2fe178a36d6358a2e8 C1
check_archive "$c2" 97671667 8b3f6a80ce8fd9b56ebb141b63a036c47701e6dd823e7b9364f3bb4f1e6d6856 C2

if [[ ${PYFR_C2R1_AUTH_ONLY:-0} == 1 ]]; then
    echo "authenticated both archives; extraction disabled by PYFR_C2R1_AUTH_ONLY"
    exit 0
fi

# Keep existing files intact; a rerun therefore fails loudly instead of
# silently changing an accepted environment.
"${zstdcat[@]}" "$c1" | tar --extract --file - --directory "$workspace" --keep-old-files
"${zstdcat[@]}" "$c2" | tar --extract --file - --directory "$workspace" --keep-old-files
echo "restored both authenticated archives under $workspace"
