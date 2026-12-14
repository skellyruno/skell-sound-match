# R1.7: bounded neutral-start engine and window-aware dynamics

Recovered the R1.6 private checkpoint, verified all 35 original WAV hashes underlying 20 paired profiles, verified all Quick4 recovery kit checksums and QA V3 hash. Reused the R213 native preview renderer SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685. No new native binary or UI capture. All scored candidates rendered with the actual Skell Preset processor, using exact native package bytes and training-prefix selection; previous approved presets unchanged.

New helpers: band_fit17.py (bounded robust linked four-band native dynamics proposals), window_dynamics.py (causal detector and 25 ms energy-window-aware robust curve proposals), one_shot_pipeline.py (fixed neutral-start search, actual render callback, existing canonical score, training-fold consistency, separate final linear output gain). The proxy energy-window fit is analysis only, never a substitute audio renderer. 25 tests passed (11 band, 11 window, 3 orchestration). Actual native search exercised separately. The caller still owns provenance, qualification and publication; this is not wired into the built-in C++ Live Match optimizer.

## Complete automatic continuation, archived paired vocals

First pass: 120 native candidate evaluations including two R1.6 neutral-pipeline starts per pair (selected on training only), four linked band variants per pair. 20 paired profiles, eight improved, two regressed, ten effectively unchanged versus R1.6 extended. Second pass: 72 evaluations including three starts per profile and three timing proposals on 12 priority profiles. Below is the predetermined combined output (window continuation where run, multiband elsewhere), not retrospective best-of-full selection.

| Profile | R1.6 extended | R1.7 combined |
|---|---:|---:|
| SUWOO | .983192 | .797645 |
| Club Angelic | 1.927337 | 1.888291 |
| Muffle | 1.961010 | 1.961010 |
| Zaam | 2.303874 | 2.125980 |
| Deep Voice | 5.304259 | 5.304259 |
| Distortion | 1.774854 | 1.620499 |
| Free | 2.081285 | 1.926012 |
| Hop Out | .408993 | .462423 |
| Lonely | .786022 | .595061 |
| Myers Angelic | 2.285913 | 2.185159 |
| Myers | 1.495271 | 1.427258 |
| Nobody | .922366 | .922366 |
| Overtime | .508277 | .508277 |
| Passionate | .741883 | .682869 |
| Plan | 1.435269 | 1.435269 |
| Poor | .845336 | .845336 |
| Skellian | 1.926824 | 1.926824 |
| Speakerz | .535349 | .535350 |
| UP | .717977 | .717977 |
| Wait | 1.434387 | .800103 |

10 improved by >.001, one regressed, nine within .001. Mean 1.518984 -> 1.433398, seven below .800 and one below .500. Not comparable to strongest historical retained winners; e.g. earlier Zaam and Hop Out scores remain protected. Wait is ABOVE .800. Final selection is research only.

## Actual scratch search through reusable entrypoint

No prior fitted package input to this search. Eight archived pairs, 15 scored proposals each, 18 native training renders each including two neutral renders and calibrated finalist. Total 120 scored and 144 native training renders, zero candidate errors. These are fresh runs on known recordings, not independent new pairs.

| Profile | Whole score | LU delta |
|---|---:|---:|
| Hop Out | .418364 | .034966 |
| Overtime | .516200 | .251623 |
| Speakerz | .574181 | .016582 |
| Lonely | .622853 | .909090 |
| SUWOO | .799698 | .054004 |
| UP | .839758 | .123059 |
| Passionate | 1.049183 | .285180 |
| Wait | 1.136897 | .023150 |

Five below .800, one below .500; mean absolute LU difference .212207. Six nominal peaks above full scale; no installation approval. Hop Out exact native repeat passed; 128-sample removed latency consistent under +6 dB stress; nominal 16x estimated true peak -2.43656 dBTP, +6 dB -0.22792 dBTP (fails existing -1 dBTP requirement). No full component/stereo/chronological qualification or independent pair. Do not change the established gates.

## Styles

Re-decoded hash-verified R122 archive clips. Earlier WAV container hashes differ due to conversion, so use within-pass descriptor comparisons only. Two-source common envelope-quantile proposals trained on first 60% of Onoma and Without You and reference excerpts. Young Thug reserved descriptor scores 2.907 -> 2.877 and 4.772 -> 4.346. Five other styles did not select an improved candidate; Deuce hit the 16-slot limit, all three proposals rejected. Take2 original reference still missing. No protected state changed.

Private R1.7 HTML: 27 groups, 91 unique FLAC tracks, exact decoded PCM after quantization verified, JS syntax checked, full browser interactions not retested. R1.6 playback tracks restored from previous attenuated FLAC at their recorded relative level before group attenuation; minor prior quantization remains. ZIP: 47 receipts with exact frozen research package hashes verified and ZIP integrity passed. No private recordings, fitted model data or preset bytes in GitHub. Public source commit 5dc523c53460227f7f1a3a5e4ad5725c38bfb402; no native Live Match integration, new plugin build, Windows or FL Studio qualification. Keep draft PRs.
