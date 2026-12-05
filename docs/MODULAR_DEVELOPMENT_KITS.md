# Modular private development kits

`tools/modular_soundmatch.py` builds a private modular release from the immutable
full kit, current canonical database and source checkout. Keep the complete backup.
Generated indexes, archives, fitted data and audio stay outside public Git.

CORE contains code, fitted data, database, evaluation tools and exact file manifest.
Audio is routed by catalog identities into references/current/history and family
packs; shared assets occur once. Uncatalogued audio is preserved as explicit history,
without guessing approvals or substituting filenames. Pack planning resolves shared
dependencies. Each ZIP is independently checksummed, with a 399 MB budget; core
parts use a 99 MB budget. The builder reports actual sizes.

Byte SHA-256 is the original-file identity. Eligible WAVs are stored as FLAC only
after decoded samples and exact original WAV reconstruction both pass. Headers,
ancillary chunks, signed zero and float detail are preserved; incompatible files
stay original lossless bytes. No MP3 conversion or dithering is performed. Identical
stored payloads are globally deduplicated, regardless of family or historical role.

Reuse the existing pinned Quick4/JUCE cache and scientific Python environment.
Repeated runtimes/dependencies, build outputs, original ZIP containers and embedded
listening HTML are excluded from the modular release and indexed as backup-only.
This preserves unique container/history evidence without duplicating its audio.

```text
python tools/modular_soundmatch.py build BACKUP.zip CURRENT_DATABASE.json REPO OUTPUT --previous LEGACY_INVENTORY.json
python tools/modular_soundmatch.py plan OUTPUT/release-index.json FAMILY
python tools/modular_soundmatch.py restore OUTPUT/release-index.json RESTORED _core
python tools/modular_soundmatch.py restore OUTPUT/release-index.json RESTORED FAMILY
python tools/modular_soundmatch.py restore OUTPUT/release-index.json RESTORED FAMILY --history
python tools/modular_soundmatch.py delta OUTPUT/release-index.json PREVIOUS_INDEX.json UPDATE.zip
python tools/modular_soundmatch.py apply UPDATE.zip RESTORED
```

Download the index, standalone tool and only the ZIPs returned by `plan`. Restore
checks pack SHA, stored-object SHA, WAV reconstruction SHA and existing aliases.
Dirty destinations are refused. Deltas compare original logical identities rather
than encoded format, include only changed/new files, and report removals without
deleting historical data. A legacy full-kit inventory can be the previous release.

The CORE ZIP also contains a standalone restoration script, README and embedded
asset map. The external release index provides the final CORE checksum: the
embedded map deliberately omits that self-referential checksum. `_core` restores
recipes, source and metadata without audio packs. The dependency lock and source
license notices travel with CORE; compiler/system SDKs are external prerequisites.
Shared audio payloads are assigned their strongest role, so current restoration
does not require a historical pack merely because the same bytes appeared earlier.

Incremental application checks expected old hashes before writing. A modular base
also requires its release marker; missing/modified base files are refused. An update
is applied to its corresponding base workspace, not an arbitrary partial family.
Generate a new index for each release and retain previous indexes for future deltas.
After an update, plan against the new index again. A dependency promoted from
history to CORE can require a newly selected pack even when its bytes are unchanged;
the delta intentionally does not duplicate unchanged audio or models.

Use frozen replay tools for actual audio/metric verification. A successfully built
archive is not proof of matching. Missing assets and unverified scores remain as
recorded in the database. Remote private publication still requires an approved
destination; do not claim local packs are remotely retrievable.

December 5 verification produced 63 packs totaling 2,243,104,318 bytes, with
60,713,788-byte CORE and a 295,056,257-byte largest pack. The complete 7.89 GB
backup remains unchanged. All final pack/object hashes, ZIP CRCs and payload
uniqueness passed; original-file reconstruction passed, including 171 exact
WAV/FLAC conversions. Seven nested states and four compact standalone recipes are
retained; a required Myers full-chain delay model was promoted into CORE after
selective replay exposed its incorrect historical routing.

All 36 explicit retained selections reproduced from restored assets: 34 matched
decoded PCM24 exactly; two paired mains differed by at most one PCM24 step
(1.1920928955078125e-7), with recorded metrics within 0.001 and nominal/+6 dB
peak checks passing. These are replay checks, not new sound-quality improvements.
The 4,969,445-byte legacy-base delta applied successfully, contained no unchanged
audio and preserved historical files. A same-release delta contained zero files.
Sixteen packaging/restore regression tests passed. Aggregate non-sensitive facts
are in `MODULAR_KIT_RELEASE_2026-12-05.json`; full identities/recipes stay private.

The packaged source snapshot is `4dff36dca397d0c0944d7e085340f91f911f4d2c`.
The supplemental portable evaluator `tools/replay_retained_stages.py` was also
tested on the final restoration and is supplied beside the private index:

```text
python tools/replay_retained_stages.py RESTORED RELEASE_INDEX.json OUTPUT_DIRECTORY
```

Restore `myers`, `up` and `nobody` first. This evaluator renders their four retained
modulation/full-chain selections from original inputs; it reads references only
for the subsequent measurements. Thirty modern style/source replays use
`tools/master_development_kit.py replay`; two paired main plans use
`tools/replay_paired_transfer.py`. Free/missing indexed assets and unresolved
historical associations remain recorded gaps. No new approvals are inferred.
