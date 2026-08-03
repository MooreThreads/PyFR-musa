# PyFR C2R1 artifact-restored CPU/OpenMP oracle receipt

Status: **INCONCLUSIVE — required handoff archives were not mounted.** No
archive was authenticated or extracted, and no mesh import, CPU/OpenMP solver
run, or GPU operation was performed. This receipt records the exact blocker;
it does not claim a denominator or formal acceptance.

## Starting state and evidence read

Work started at the exact accepted C2 result
`294814556f515889d379184f08f1d2d7cff4ad9f`; the complete C0, C1, and C2
receipts were read before any action. The worktree was clean. The assigned
resource remained CPU2 with `OMP_NUM_THREADS=2`; no GPU index was enumerated.

## Immutable handoff authentication

The task supplied these required mounted inputs:

| Archive | Required bytes | Required SHA-256 | Observation |
|---|---:|---|---|
| `pyfr-c1-python-fixture-20260804.tar.zst` | 142239372 | `c8c3624587014ceaa7146a366c26db02fc43defea80e2cfe178a36d6358a2e8` | **absent** |
| `pyfr-c2-gcc12-libxsmm-20260804.tar.zst` | 97671667 | `8b3f6a80ce8fd9b56ebb141b63a036c47701e6dd823e7b9364f3bb4f1e6d6856` | **absent** |

Read-only searches of `/workspace` and the filesystem found neither file.
Consequently there is no size, digest, safe inventory, extraction receipt, or
restored C1 Python/fixture and C2 GCC/OpenMP/libxsmm root to reauthenticate.
The missing inputs cannot be reconstructed from prose, downloaded, or replaced
with the host Python 3.10 toolchain without violating the task boundary.

The bounded handoff tool [pyfr-c2r1-restore.sh](../../tools/pyfr-c2r1-restore.sh)
accepts explicit archive paths, checks exact size and SHA-256, prints a tar
path-only inventory, and extracts with `--keep-old-files` (no cleanup or
overwrite). Its invocation was attempted with the required default paths and
failed immediately with `C1: missing archive`.

## Oracle contract left pending

Because restoration did not occur, the exact frozen mesh/config identities,
single import, effective configuration hash, and two distinct retained
CPU2/OpenMP output roots do not exist in this checkout. Neither required
20,000-step run was started. Thus there are no exit statuses, complete
`.pyfrs` writer sets, finite named `rho`, `rhou`, `rhov`, `E` fields, aligned
2,000-row residual trajectories, raw output hashes, or mapped repeat
differences to report.

The C0 provisional later-MUSA bounds remain unchanged and explicitly unfrozen:
fields `abs <= 5e-11 + 5e-9*max(|CPU oracle|)` and residual components
`abs <= 1e-10 + 1e-8*max(|CPU residual|)`. No repeat tolerance was inferred in
the absence of observations. The result is therefore **INCONCLUSIVE**, never
GO or NO_GO.

