#!/usr/bin/env bash
set -euo pipefail

# Bounded, read-only authentication followed by non-overwriting extraction of
# the two immutable handoff archives.  No network access or cleanup is done.
workspace=${1:-/workspace}
c1=${2:-"$workspace/pyfr-c1-python-fixture-20260804.tar.zst"}
c2=${3:-"$workspace/pyfr-c2-gcc12-libxsmm-20260804.tar.zst"}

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
    echo "$label: safe inventory (paths only):"
    tar --zstd --list --file "$path" --quoting-style=shell
}

check_archive "$c1" 142239372 c8c3624587014ceaa7146a366c26db02fc43defea80e2cfe178a36d6358a2e8 C1
check_archive "$c2" 97671667 8b3f6a80ce8fd9b56ebb141b63a036c47701e6dd823e7b9364f3bb4f1e6d6856 C2

# Keep existing files intact; a rerun therefore fails loudly instead of
# silently changing an accepted environment.
tar --zstd --extract --file "$c1" --directory "$workspace" --keep-old-files
tar --zstd --extract --file "$c2" --directory "$workspace" --keep-old-files
echo "restored both authenticated archives under $workspace"
