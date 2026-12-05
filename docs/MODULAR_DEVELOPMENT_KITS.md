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

Use frozen replay tools for actual audio/metric verification. A successfully built
archive is not proof of matching. Missing assets and unverified scores remain as
recorded in the database. Remote private publication still requires an approved
destination; do not claim local packs are remotely retrievable.
