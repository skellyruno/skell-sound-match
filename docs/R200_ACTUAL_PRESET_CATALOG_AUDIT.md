# R200 — actual preset catalog audit and targeted adlib corrections

Continues R199 without a second audio engine. The current Core/consumer drafts already contain R185 wet routing and R198 constant-work sparse reset. Their exact reset header/test blobs matched local source. Fresh UBSan comparison: 5,733,337 bit-exact frames at six rates, including wrap, stale history and reprepare. Permanent sparse echo test passed. No duplicate source commits.

## Actual full processor audit

Completed all 32 available R166 older paired-stage manifests through the archived actual SkellPresetAlchemistRender R167 binary, SHA256 da49b644521b36359c6cca5b41f5538605a2e30b35faace62e62b0fb5c55a342, recorded revision 1ec2599f9be600b4dc4c36936591c3c49dfa4109 with local overlay as described by its build receipt. This is not a current R199 processor rebuild. Source/reference/package hashes checked, exact geometry retained. 64 package variants evaluated at nominal and actual +6 dB input: 7/32 original packages met -1 dBTP, all 32 separate research safety trims did. No approval or factory change. Deep Voice reports 768 samples (17.41 ms at 44.1 kHz), fails <3 ms. Audit now records PDC rather than aborting on nonzero latency. Some older pairings remain tentative; scores use R166 windows, not directly comparable to the R140 historical ledger.

| Stage | R167 rack baseline on R166 late window | R200 decision |
|---|---:|---|
| Wobbly | 5.068361 | selected trial 4.259443 rejected, crest regression |
| Zaam | 6.207192 | research 4.613844, passes historical gates |
| Muffle | 3.625984 | no qualified change |
| Uhhuh base | 5.029002 | no qualified change |

40 rack package screens (4 baselines and 36 attack/release, width and modulation/room variations), 7 additional train-only gain-compensation evaluations. All audio rendered through the actual R167 processor. No postprocessing substitute. Zaam selected actual width slot at 200% and -2.068018 dB common output calibration: train 5.997491 -> 4.300930; development 5.694687 -> 3.993380; historical late 6.207192 -> 4.613844. Nominal -11.131629 dBTP, +6dB input -5.133420 dBTP. Wobbly selected lower score fails crest budget. No late-window reselection, no independent take. Original Wobbly approved winner remains unresolved. Muffle and Uhhuh require wet/dynamics changes. No new production winner.

## Build repair

R199 Preset Windows CI 48357275411 failed at compile with C2220/C4456: inner i shadows outer node index in HistoricalCascade.h. [Core 3ed35ad](https://github.com/skellyruno/skellcore-vst-template/commit/3ed35ad0da85845aa692cf5572ceadbf526e6e49) renames that identifier only; strict GCC with existing verified compiler-compat headers, both six-rate cascade and wet tests passed. Initial raw strict GCC attempt hit pre-existing misleading-indentation warnings in frozen header; used existing source-compatible statement-boundary overlay, no warning suppression. [Preset 04102c7](https://github.com/skellyruno/skell-preset-vst/commit/04102c7eb07cdc213e4dc3d5be72044006b7dbbb) pins repair. Exact-head Windows qualification still pending. R184 clock optimization, R188 peak projection, R197 room and exact R193 package remain to consolidate. No claim of complete latest-processor catalog replay, CPU/FL Studio freeze qualification, independent transfer or production bank integration.

Private checkpoint Skell_Sound_Match_R200_catalog_and_adlibs_checkpoint.zip, 111164 bytes, 95 members, SHA256 ea8e79afe51d57329e704b4ce13d1a8e8f379a85e113a8dce27e8c4809acca68. CRC and every payload digest verified, uploaded successfully to owner Library. Scripts, results and all tested private packages, no duplicated audio. Do not commit private presets or fit values. Preserve owner-approved states; listening and actual latest processor validation precede bank replacement.
