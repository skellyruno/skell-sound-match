# R168 — causal multi-timescale adaptive native transfer

One engine, one optimization, one winning preset. Resumed R167; no alternative candidate DSP renderer. Verified latest Quick4 recovery, QA V3 and SDK source cache, internal checksums, and ten original pair hashes.

Core draft 328b17ec1d2647ae1169e452f14838e1123a4d90 adds optional four complementary mid/side bands, 2/25/150ms envelope detectors, eight bounded features per band/channel, 1ms gain target updates and per-sample smoothing. No additional PDC, no allocations on callback. Preset draft 216c2578bede37fe9a28d3f4d9e7b3ba87dd8108 decodes schema v3 with complete bounded adaptive state; preserves v1/v2. Malformed new recipe rejected; old binary rejects v3. Actual Linux SkellPresetAlchemistRender compiled from 1ec2599 cache plus exact R167 and R168 overlays. Final pins updated and reconfigure Ninja no work, binary unchanged SHA256 9b9df9deff9e87ffee92cc4b34e4a5b45590d2af45e6bcd79a0399f902c29d3f. Not a fresh full post-commit CI build. Pre-existing warnings remain.

90 actual package evaluations: 66 initial, 24 main follow-up, 14 repeated baselines. All 90 nominal/+6 dB estimated peak and latency tests passed (worst nominal -1.769062, stress -1.079679 dBTP). Train-only feature/level regression proposes native coefficients; nominal/stress output calibration is applied to serialized package, actual plugin rerenders final candidate. Development selection, late veto; reused late windows are not independent.
| Stage | R167 | R168 retained research | Historical offline record |
|---|---:|---:|---:|
| Poor main | 1.777491 | 1.777491 | 0.829849 |
| Lonely main | 2.325203 | 2.325203 | 0.918799 |
| SUWOO main | 2.175208 | 2.175208 | 0.956448 |
| Passionate main | 1.811899 | 1.811899 | 0.747436 |
| Lonely chorus/flangus | 3.194217 | 3.061936 | 0.992858 |
| SUWOO flangus | 2.755938 | 2.544350 | 1.121485 |
| Passionate flangus | 2.282496 | 2.282496 | 1.562746 |
| Lonely full | 3.572994 | 3.521883 | 0.970705 |
| SUWOO full | 2.481659 | 2.481659 | 1.087014 |
| Passionate full | 2.172364 | 2.172364 | 1.100580 |

All three selected v3 research candidates use side-only adaptive gains. Actual state/live/offline smoke passes zero difference, zero PDC. Ten v1/v2 incumbent replays sample-exact. Poor main diagnostic 1.668994 rejected (crest 2.791731 -> 2.992663 dB); SUWOO main 1.850007 rejected (crest 1.659976 -> 2.105777 dB). Main follow-up fit removed train loudness offset and explicitly weighted multiple envelope scales. No historical parity, no .500. Six-rate isolated 32–192k and five-rate integrated tests including saturation PDC20, exact blocks/reset, finite, allocation and UBSan pass. Isolated 10 seconds .051731 wall seconds in single synthetic run, includes stimulus generation, not DAW timing. Build target/reference path collision, duplicate mono packages, missing private script import caught and corrected; failures excluded from evaluation counts. No claim sustained host performance. LiveMatchOptimizer still uses separate rack NativeCandidate/Recipe, no v3 package worker. No new modulation phase or diffuse reflection implementation. Windows/FL Studio, independent takes, cache qualification and production promotion outstanding. Public 121/39 and private preview 123/49 unchanged. No private audio/fitted data in Git.

Private continuation checkpoint Skell_Sound_Match_R168_native_first_checkpoint.zip SHA256 c2a1dbb07f7655769148cee8f0c74a97b6791a32df2da9845a04e002c78ba6a5 contains renderer, exact overlays, regression sources, scripts, receipts, pair hashes, build evidence and R168_HANDOFF.md; three research packages ZIP SHA256 3ab7fd2adf20028cb979257b81ef0397583bc3909401e9d541075a24136ec529; full results SHA256 8ae741459de370631d9aeff51d9ae88d2dc20bbda5422e778544177fc4cd9c76. Next improve transient-specific transfer, modulation phase and diffuse reflection capabilities in shared Core before actual-package optimization. Keep retained winners and strict gates; do not restart research-only engine.