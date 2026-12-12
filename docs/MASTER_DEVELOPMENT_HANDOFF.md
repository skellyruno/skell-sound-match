# Private master development kit — verified December 3, 2026

December 5 update: the immutable full backup is now supplemented by verified
selective family packs, a 60.7 MB CORE and a 4.97 MB incremental kit. See
[modular restoration and results](MODULAR_DEVELOPMENT_KITS.md). Private upload is
still pending explicit destination approval; local verification is complete.

Continue draft PR #2 on `feature/deuce-v25-listening-approved-20261115`.
R134–R140 were fast-forward synchronized and preserved; their historical experiments
do not replace the frozen R132/R133 profiles. Source utility verification is pinned
to `e175bdb6efda8085a3b29df5f39996c78885c9f5`; native Core remains
`ea87e7896b7189289bd363798310f3364f48ff3f`, consumer
`b6c3f1d06774335e743ff0baa8c642bc111da938`.

## Private contents and entry points

`SKELLY_SOUND_MATCH_MASTER_DEVELOPMENT_KIT_2026-12-02.zip` is the December 2
snapshot, verified December 3. It contains a SHA-addressed store of 21,449 logical
workspace files, 14,436 unique objects, full locally available repository bundles,
original recordings/states, current and rejected research, frozen recipes,
Windows runtime/dependencies, native sources, build instructions and the full
lossless listening lab. About 10.95 GB of logical files use about 7.81 GB of unique
asset bytes. Generated kit/audio/model data remain excluded from public Git.

Use `CURRENT_RESTORE_COMMANDS.md`, `SAFE_RESTORE_CURRENT.py` and
`PREPARE_CURRENT_WORKSPACE.py`; older helpers are preserved as history.
`VOCAL_ERRORS_CURRENT.json` is the current canonical database. The original
`vocal-errors.json` snapshot is retained, not silently rewritten. The preparation
helper installs the current database and records the explicit source-only overlays.

The database covers 30 identities / 25 families and 115 stages, with 36 explicit
retained selections, candidate-specific measurements and 4,694 report observations.
Other winner/metric associations remain explicitly unresolved. Never treat null as
zero or rank observations from different score definitions. Preserve this curated
database as the selection seed; generating an older raw catalog is not a replacement.
Owner-approved recordings remain authoritative independently of numerical choices.

Bootstrap after extracting the two named helper files from the ZIP:

```text
python SAFE_RESTORE_CURRENT.py restore SKELLY_SOUND_MATCH_MASTER_DEVELOPMENT_KIT_2026-12-02.zip RESTORED_ROOT
python PREPARE_CURRENT_WORKSPACE.py SKELLY_SOUND_MATCH_MASTER_DEVELOPMENT_KIT_2026-12-02.zip RESTORED_ROOT
```

For bounded execution sessions, `resume_restore.py ARCHIVE RESTORED_ROOT 40`
checkpoints verified copies; repeat until complete, then prepare the workspace.
The restore rejects path escapes and checks source ZIP CRC/destination SHA-256.
The original interrupted sequential copy and its recovered verified prefix are
recorded in the receipts. The final previously present file was rechecked.

Use the restored Windows Python with `verify_clean.py RESTORED_ROOT` for all thirty
modern nominal/stress/metric replays, native compilation and regression tests;
`verify_paired.py RESTORED_ROOT` reproduces Myers/Nobody paired scores. The drivers
generate exact native compiler commands for the chosen root. Visual Studio 18
Community C++/system SDKs are prerequisites; Linux parity is not verified here.

## Actual clean-restoration results

- All 30 modern outputs match frozen decoded PCM24 exactly. Descriptor errors
  reproduce within 9.54e-6 (declared tolerance 1e-3); all nominal/+6 dB peaks pass,
  worst stress -2.257567 dBTP (4x estimate).
- Myers main reproduces 0.780287; Nobody main 0.945571. Metric differences are at
  most 1e-6; saved diagnostic PCM differences at most 8.95e-8. Actual +6 dB
  rerenders pass. These are established paired composites, not artist similarity.
- A fresh MSVC native Core/actual wet-chain C ABI build passed; twelve complete
  native comparisons have maximum sample difference 7.83e-7, excluding documented
  final padding. This is not a fresh complete JUCE/VST3 wrapper build.
- 84 restored regression tests pass. Restored actual wet-chain five-rate tests
  pass block/PDC/allocation/control-stress checks; all six actual processor
  host-state/live/offline roundtrips pass. Those processor executables are the
  hash-verified delivered builds, separately from the newly compiled C ABI.
- 46 nested original recording/preset/project archive members were SHA-verified.

The first verification found five Take 2 metric failures despite exact audio.
The listening clip is 80–92 seconds, while the recorded scoring region is 80–100.
The verifier now uses the original full reference and correct 20-second region;
all five reruns pass without changing audio, recipes or recorded scores. Both
reference roles and hashes remain explicit. Initial failed checks are retained.

## Remaining and retrieval status

Free and 66 indexed entries remain missing. Some historical winner/score mappings,
owner listening, FL Studio scan/project reload, sustained multi-instance CPU and
Linux/cloud native parity remain unverified. R134–R140 public sources/docs are
present; no inaccessible cloud-only fitted artifacts are claimed recovered.
Errors are not all below one. Numerical replay agreement is not audible improvement.

The latest listening lab is
`r123/private_workspace/recovery/SKELL_R132_COMPLETE_CATALOG_AND_SIX_STYLES.html`
inside the restored workspace. Full status, missing assets, checksum manifests,
verification receipts and next-agent notes accompany the kit.

**Remote retrieval is pending.** Automatic approval review rejected an attempted
Google Drive export because the specific file/destination was not approved.
Nothing was uploaded. Do not claim this local archive is already remotely
retrievable or publish it in this public repository. Once the owner approves a
private destination, upload the actual kit/bootstrap files, verify the remote
object, and record its authenticated URL and checksum here. Keep PR #2 draft.
