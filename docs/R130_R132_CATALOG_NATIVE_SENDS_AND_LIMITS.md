# R130–R132: catalog recovery and standalone native-send experiments

Updated December 2, 2026. Continue draft PR #2 on `feature/deuce-v25-listening-approved-20261115`; do not merge. Owner listening is authoritative. No new approval or production preset replacement is recorded.

## Recovery and preservation

All 34 files in the supplied original-recordings ZIP were checked against the manifest, supplied SHA-256 list and recovered historical originals. All exact recordings already existed in the canonical cache: 34 reused, zero duplicate audio copies. Thirty-eight available/nested ZIPs were searched without hitting a scan limit. Nobody's five originals and 63 checkpoint files were recovered and checksum-verified. Free was not located in available local, Library and connected Drive searches. Sixty-six indexed checkpoint/original entries remain unavailable byte-for-byte; none were replaced by similar filenames.

The private master catalog has 30 known preset identities across 25 families; 29 identities in 24 families have audio. Its 106 unique original audio recordings include dry takes and processed stage prints, not 106 independent performances. Two original song mixes are classified separately. New transfer rows reuse these sources.

Immutable snapshot guards detect removed identities, changed original pairings, lost historical candidates and protected decisions. Listening coverage requires all active/protected stages, visible approved anchors, registered candidate lineage and rejection ancestry checks. Exact original crops, embedded lossless hashes, decoded four-times-oversampled peaks and loudness metadata are verified. Feedback export includes stage IDs, pairings and catalog fingerprint. Blank votes remain blank.

Exact R121 Young Thug B, Alchemist D and Benjifr E remain preserved. Alchemist and Angelic processing was left alone. Young Thug/Benjifr transfer experiments are separate from their approved recordings. Gate work remains deprioritized.

## Six priority styles on five dry recordings

Adynify, Pray, BabyStayDown, Young Thug, Benjifr and Take 2 were rebuilt on Onoma, Without You, full available Wait and Overtime dry recordings, and the different-microphone DAMN DAMN recording. Every candidate starts from original input; no reference samples or prior candidate audio enter its output.

Direct tone/dynamics selection precedes bounded parallel native Flangus, filtered stereo delay, feedback, offset/modulation, room early reflections/decay/diffusion and source-driven wet ducking. A separate wet-only stereo matrix refinement preserves the direct vocal. Input-only gain calibration uses a declared prefix and freezes before the remainder is rendered.

Onoma/Without You prefixes train the new direct fit. Later sections plus Wait select settings. Overtime and DAMN DAMN are transfer diagnostics. These sources and artist excerpts have been examined before; this is not newly independent paired validation. Take 2 uses separate reference regions at 10–30, 40–55 and 80–100 seconds. Different performances do not provide a sample-aligned waveform target.

The first Take 2 replacement worsened tone on four of five recordings. A further experiment retained its earlier bounded eight-band direct model, replayed from dry, while replacing the wet architecture with native sends. Development selection chose that alternative. Transfer remains mixed, and the previous recreation remains available.

Mean supporting errors over the same five newly declared later source sections:

| Style | Tone descriptor before → after | Stereo width error, dB before → after |
| --- | ---: | ---: |
| Adynify | 5.495867 → 5.515872 | 6.269915 → 1.426399 |
| Pray | 4.868985 → 4.919572 | 18.079320 → 3.833938 |
| BabyStayDown | 6.719234 → 4.748570 | 15.402368 → 2.464714 |
| Young Thug | 5.702726 → 4.942265 | 1.039828 → 2.500283 |
| Benjifr | 8.015985 → 6.120344 | 2.819661 → 3.597537 |
| Take 2 | 3.832292 → 3.871524 | 3.167463 → 2.766599 |

These are different-performance descriptor errors, not perceptual similarity percentages or the paired composite below. BabyStayDown improves both measures across all five sources. Adynify/Pray improve width while mean tone slightly regresses. Young Thug/Benjifr improve tone while width regresses. Take 2 remains unresolved. No claim that every error reached one or zero is justified.

New supporting spatial measurements retain distributions of left/right balance, interchannel correlation, width and movement. Whitened mid-to-later-side correlation requires recurring signed evidence across three regions before suggesting an echo time. Other tested times are hypotheses, not recovered settings. Performance, panning and reflections can make the evidence ambiguous.

## Recovered paired-stage work

Native Flangus now supports frozen zero-input clock preroll. It primes the actual native engine without output shifting or waveform warping. Original saved states remain private. Myers isolated Flangus paired composite improved 0.579240 → 0.091164, with gain-matched waveform relative RMS 0.024532 and cosine 0.999699. UP improved 0.309133 → 0.210048. Later windows are reused historical diagnostics. Original stage inputs also support Myers delay 0.520563, Wait delay 0.432046 and Overtime distortion delay 0.280403.

A hash-pinned external Gridline limiter-only dependency adds actual native transient control and explicit lookahead. The preparer verifies canonical source SHA-256 and preserves the selected upstream DSP body under an isolated namespace. Generated source is not committed. Public dependency: `skellyruno/skell-studio`, commit `bc857c1808378410420cdd40d8585b0be6fbfbb4`, `EffectsDynK2.cpp`; its GPL-3.0 license remains with the external source.

| Same-take diagnostic | Previous composite | New composite |
| --- | ---: | ---: |
| Myers main | 1.420133 | 0.780287 |
| Nobody main | 1.583519 | 0.945571 |
| Myers complete original-source chain | 1.742235 | 1.117628 |
| Nobody complete original-source chain | 2.586426 | 1.985705 |

Myers waveform residual slightly worsens despite improved crest/aggregate error. Clipped references leave ambiguity between original preset processing and export clipping. Wait/Overtime did not improve with the extra limiter, so it was not activated. Plan's small change remains archived. Nobody delay routing attempts failed; isolated recovered dub/reverb performed much better. Static EQ/FIR was not counted as pitch/formant recovery. Deep voice, formants, several complete chains and Wobbly's exact historical winner remain unresolved. An effectively identical UP stereo print does not identify a general stereo algorithm.

## Implementation and verification

- `NativeWetSends` binds recovered standalone delay, ducker and Studio room engines with owned buffers and bounded controls. Native delay timing/routing/reset/block replay passed at 32, 44.1, 48, 96 and 192 kHz. This delay is a Skell adaptation, not bit-identical FL Delay 3.
- `NativeSpatialStyle` and `tools/replay_vocal_style.py` replay hash-frozen private plans from dry without target audio, FL or original plugin binaries. All 30 selected renders replayed at block 127 with exactly equal decoded PCM24. All passed finite output and nominal/frozen-gain +6 dB peak checks; worst stress peak -2.257567 dBTP. Silence stayed below 1e-15. New-mic +6 dB input-only recalibration changed output by at most 2.756715e-7.
- Initial Young Thug and Take 2 Overtime attempts failed the -1 dBTP stress threshold and were withheld. The final routing batch uses a larger development margin and passed all 30 combinations. Later diagnostics are repeated tests, not a fresh holdout.
- Native bell/compression, Flangus, delay, ducker and reverb are actually invoked. High-pass/send filters, de-essing, oversampled coloration and Take 2's optional direct model retain offline Python implementations. This is a standalone hybrid research chain, not completed real-time Skell Preset rack integration.
- The limiter passed actual MSVC builds and five-rate C++ reset, exact block replay, ceiling, latency and zero measured callback-allocation checks. The recovered Nobody static DSP subset passed 28 C++ checks; that is not proof of full JUCE host equivalence.
- R131 paired-plan CLI replays differed from saved PCM24 by at most 8.940697e-8. Full new-mic recordings were rendered. Input-only +6 dB recalibration residuals were below 4.5e-7.
- Broad local suite: 1,147 passed, four optional skips before the final spatial replay additions. Subsequent native/spatial/catalog runs are recorded separately. CI adds a pinned Linux limiter build and actual limiter/matrix/compressor replay checks. Private wet-engine tests require the verified external research bridges; ordinary CI skips do not establish their native execution.
- Final focused run after the runtime changes: 65 passed with actual native tone, Flangus, limiter, delay and room bridges configured. It covers standalone replay, wet-only matrix behavior, refusal of clipping outputs, source ownership, catalog guards, approved anchors, original crops and feedback export. These counts overlap the broad suite and must not be summed as unique tests.

The single-file R132 lab preserves every available catalog comparison, adds 30 style transfers and four R131 transient challengers, with embedded lossless audio, reference playback, synchronized switching, optional loudness matching, blind letters and feedback export. Earlier labs, snapshots, states, algorithms and rejected trials remain archived. Original audio, fitted models, preset states, dependency bodies, binaries and generated HTML stay outside public Git.

The independent final audit passed 113/113 required available stages: 114 comparisons including the preserved/deprioritized gate, with 276 unique lossless payloads. Free and 66 missing indexed entries remain explicit. The HTML is 431,811,999 bytes, SHA-256 `2e8aab18599e58c4d24a36f5e5cfd84b3446064e9d2c2985bd568194264f840a`. Its catalog fingerprint is `1d15872a1e89c0a0a1badf165bd60d93cfe8bc7380db288426d7eed1add64b23`. Decoded peak/loudness metadata, original crops, approved anchors, rejection ancestry and candidate identities passed; the extracted final JavaScript passed Node syntax checking. Private delivery: `private_workspace/recovery/SKELL_R132_COMPLETE_CATALOG_AND_SIX_STYLES.html`.

Production rack integration, exact modern wet-state identification, further direct-tone work, owner listening, missing checkpoints and genuinely independent processed validation recordings remain open. Builds, deterministic replay and lower measurements do not establish audible similarity.
