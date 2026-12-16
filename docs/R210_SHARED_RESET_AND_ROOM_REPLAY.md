# R210 — exact modulation reset and pre-echo room recovery

R206 full Windows VST3 CI passed. R207–R209 private diagnostic findings retained; no rejected echo/gain/stereo recipe promoted. Reused verified Quick4 kit and R171 immutable dependency cache with committed overlays.

[Flang 760dcc3](https://github.com/skellyruno/skell-flang-vst/commit/760dcc357a767ee7055fe9269233d3a21d119c49) adds opt-in exact silent phase/cursor advance to historical Flangus implementation. [Core 1c75659](https://github.com/skellyruno/skellcore-vst-template/commit/1c756598946b12634099211611d18fa730de78d8) tests fast dispatch and fallback, [Preset cdaf4e6](https://github.com/skellyruno/skell-preset-vst/commit/cdaf4e6532b75a8785b650824e4f684057b4e536) opts in and pins exact verified source. Preserves newer interleaved adapter. 126 bit-exact isolated cases with no callback C++ allocation; six-rate Core wet test passed. Actual shared consumer/decoder: five existing packages, six rates, nine repeated resets each, 270 cycles per variant. Old/new 30 audio/PDC comparisons bit-identical, output digest ddb012a3f13234a6ed4e0229b0fcb0f81569e89635e85a96ff585129499ccc39. No full processor parity claim.

| Stage | Rate | Median reset before/after ms |
|---|---|---|
| SUWOO Flangus | 44100 | 13.788138 / .007675 |
| SUWOO Full | 44100 | 13.660342 / .006712 |
| SUWOO Flangus | 192000 | 58.136148 / .013760 |
| SUWOO Full | 192000 | 66.865832 / .013608 |

First Flang build failed old provenance checks. [438731c](https://github.com/skellyruno/skell-flang-vst/commit/438731cb306ff8a5b1655098eccc3b31abcbbe8d) corrects the three exact source hashes and registers standalone regression. Original immutable reference source remains at earlier pinned revision; existing render arithmetic unchanged. New opt-in API is only qualified for the original-source dependency, not RT variant; do not call it on the RT-only object. Preset intentionally keeps exact immutable engine commit. Core and Preset portable tests passed; current Windows runs pending.

Local staged R197 pre-echo room replay on current engine: Lonely Full .982927 -> .962533 late, train 1.768363 -> .717329, development .827747 -> .811380; estimated true peaks at 16x -2.514096/-2.283517 dBTP nominal/+6dB, PDC128 at 44.1k. Zero wet and 30 old-package comparisons exact, six multirate buffer comparisons exact, seven invalid packages rejected. Reconstructed recipe ZIP bytes differ from original checkpoint; original measured results reproduce exactly. No new fit or fresh independent recording. Overlay not yet pushed to avoid superseding useful current Windows run; requires permanent tests, exact latest full processor, actual host and independent qualification. R186 serial-only echo rejected and retained as research, not necessary to integrate that failed architecture.

Private checkpoint Skell_Sound_Match_R210_reset_and_room_checkpoint.zip, 130243 bytes, 23 entries, SHA256 bf8b0995b0cfa257732cdc10e5672a567220c3c04466672ff2601729115c2fd0. CRC and per-payload digests passed; saved to owner Library. No private audio or presets in Git. Next: integrate room once reset build evidence is inspected, finish actual processor catalog audit, target Uhhuh formant/spatial, Wobbly, Muffle, Zaam, Passionate Full and SUWOO dynamics, optimize active playback, verify independent recordings and listening before bank promotion. No approved sounds replaced.