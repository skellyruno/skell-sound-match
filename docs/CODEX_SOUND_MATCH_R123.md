# Codex handoff — R123: recover our best sounds and fix matching regressions

Continue the existing Sound Match draft PR #2 and branch feature/deuce-v25-listening-approved-20261115. Do not restart or merge. Read AGENTS.md and the shared SkellWorld/AGENTS.md. Focus exclusively on sound matching, not UI development. The pre-handoff head 0f0a66db50cbcbc83c3f0d4b962ee01e007700ff contains the R114 native bridge; R115–R122 research is in private checkpoints, not the public production engine.

## Restore the evidence first
The owner-facing SKELL_CODEX_ASSET_INDEX.json identifies 71 available project files totaling 1,825,293,707 bytes, SHA-256 of the index: 8d0e392b031d15dd93001de1fc9aa28818aa9e0861116259fc4fb40dbd6a1ff9. This is not exhaustive historical Library recovery. Binary assets were not pushed: the repository is public and the available connector lacks bulk binary/LFS upload. Obtain the actual owner-provided archives and index from the handoff downloads. Restore to the same checkout, not a separate project:

    python tools/import_soundmatch_handoff.py --index /path/to/SKELL_CODEX_ASSET_INDEX.json --source /path/to/downloads --check-only
    python tools/import_soundmatch_handoff.py --index /path/to/SKELL_CODEX_ASSET_INDEX.json --source /path/to/downloads

Requires Python 3.11+. The importer restores into private_workspace/sound-match-r122/, already Git-ignored. All 71 indexed assets were verified in the preparing environment. Tested rename recovery, check-only, copy, idempotence, conflict refusal, unsafe paths and missing-file fail-closed. Missing files in Codex must be reported. Never overwrite history.

SKELL_CODEX_R122_ALL_LISTENING_AUDIO.zip contains all 74 exact embedded audio blobs, payload manifest, group mappings and actual R122 feedback (17 groups). Size 89,646,643 bytes; SHA-256 8b85eb2a32284e96dd060e5211315bcfb6f7bd2482ba8184d8f2313d2955586c. These are listening excerpts; full-length recordings are in the separate original checkpoints. Extract each round separately, preserve checksums, and replace hardcoded workspace paths with configurable paths.

Recover R100 baseline, R104/R110 recipes, R111–R117 labs and feedback, R121/R122 research, R12/R14/R20/R27/R28/R29 native research, R48/R50/R53 catalog archives, native Flangus V3 and the verified Quick4 offline dependency kit. Reuse the pinned dependencies. Do not assume the original build caches exist in Codex.

## Latest owner feedback overrides numerical ranking
- YoungThug B: YoungThug_R121_Finish.wav. Preserve exact audio.
- Alchemist D: Alchemist_R121_Paired.wav. Preserve exact audio.
- Benjifr E: Benjifr_R121_Space1.wav. Preserve preferred wet sound despite descriptor regression; preserve the R116 preferred dry vocal separately as diagnostic.
- Adynify: none. All presented variants rejected, including historical R117 B.
- Pray: none. All presented variants rejected, including historical R117 C.
- StayDown: none, none sound close. Rebuild fundamentals.
- Wobbly Adlib: owner reports apparent loss of prior progress. Recover exact historical vote-to-hash mapping, including R12 archived wobbly_chorus_trial.flac and older nested archives. Do not infer approval from filename.
- Blank votes are not approvals or rejections. I Guess, Audio Vocals, Club Gate, Hop Out, Muffle, Zaam, Angelic, Deuce, both Speakerz entries and Wobbly have no new winner vote. Preserve documented earlier decisions only.
- Speakerz: R6 C identity remains unconfirmed. Recovered R6 stereo trial and R9 belong to a different reference excerpt from R121. Audit source/take/stage/length/alignment before comparisons.

## Why R122 regressed
R122 frozen R100 descriptor reduction was 14.49% versus 14.07% for R121; neither establishes perceptual similarity or the 70% target. Adynify's numeric 6.9% improvement was rejected. Benjifr Space1 was preferred despite worse metrics. Repeated post-processing and reusing short excerpts have made the optimizer unreliable. Owner listening decisions are authoritative. Never call numeric improvements audible progress without evidence.

## Work order
1. Build a permanent, immutable decision ledger with each feedback export, candidate/reference/source hash, stage, settings, sample rate and offset. Reconcile older approved survivors before new renders. Recover Wobbly and original adlibs. Preserve all historical versions but don't keep stale rejected candidates in active battles.
2. Rebuild from dry audio, not repeated corrections to processed renders. Establish real native gain staging, EQ, compression, saturation, de-essing and gate. Fit direct vocal character and envelope before wet stages. Distinguish same-take paired measurements from different-performances; do not optimize waveform error between unrelated performances. Use actual recovered FL states and stage references.
3. Use verified native Chorus, Flangus, delay, room/reverb and stereo engines, respecting code licensing and existing contracts. Recover known raw states before attempting blind searches. Native R114 bridge passed 19 tests; R120 Skell Preset integration is separate and not proof of Sound Match production parity. Blind continuous identification failed confidence gates. Benjifr Space1 is the wet preference: fit tail/echo using bounded native sends without destroying its direct vocal. Give Adynify and Pray genuinely different native-stage alternatives. Rebuild StayDown with pristine high end, controlled dynamics and natural ambience, no harshness.
4. Establish independent recordings and untouched holdout before search. Keep training, development and validation distinct. Freeze calibration and reference/slice hashes. Test deterministic replay, finite output, true peak, clipping, silence/tails, stereo, +6 dB input stress, rate and block-size parity, CPU/latency for actual native code. Do not mix reference samples into output. Preserve real-time safety; distinguish offline experimental processing from native plugin implementation.
5. Restore battle royale: two verified survivors plus one genuinely different challenger where available. Do not invent winners if a group has none. One self-contained HTML with embedded lossless audio, separate dry/reference, exclusive playback, reset/position retention, optional loudness matching, blind letters, notes and feedback JSON. Verify byte identities and mapping; no browser/UI work unless listening breaks. Deliver audibly meaningful changes, not dozens of similar trials.
6. Commit a coherent batch of verified reusable code and documentation to the existing draft branch. Preserve factory identities, parameter IDs, old projects and all old audio. No merge, no fabricated test results or percentage. Keep all private assets together inside the checkout. For remote binary storage use an authorized destination and actual Git LFS/transfer capability; don't publish commercial reference audio or proprietary sources accidentally.

## Exact R122 checkpoint
- SKELL_R122_AUDIO_AND_RESEARCH.zip, 65,444,095 bytes, SHA-256 bfcbfba4f28ad47316a4ffe685439f07bbf7a7b580195b1003181786b6301e50.
- SKELL_R122_COMPLETE_LISTENING.html, 119,436,829 bytes, SHA-256 89a46585be8a4a69d226bdcda9bedf7d61e8c5dd510adbcb7883a640498b0029.
- SKELL_R122_LISTENING_FEEDBACK.json, 34,989 bytes, SHA-256 1f501ca78b830591197c34816e76de743e79f9562550d2bfb451f2670db7430a.
- SKELLY_QUICK4_OFFLINE_KIT_2026-11-26.zip, 95,861,264 bytes, SHA-256 cd3e689c410cf4a7f6503659b0125a36c1c9e001f50b83fa29a2244d943307a6.

No new DSP renders in this handoff. Independent validation, full historical identity recovery, native production parity, and Windows/FL Studio host verification remain unfinished.
