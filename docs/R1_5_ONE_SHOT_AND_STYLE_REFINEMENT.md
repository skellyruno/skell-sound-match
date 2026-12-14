# R1.5: neutral-start model regularization and style distribution refinement

All 20 archived paired vocals were processed with the actual R213 native Skell Preset renderer (SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685). All 35 original source/reference WAV hashes were recovered and verified, Quick4 recovery manifest checked and QA V3 hash matched. No new native binary. New neutral packages start with no fitted prior slots. Six per-frequency/per-feature regularized native model proposals (two gate states, three model configurations), then three post-shape/coherent/joint envelope candidates derived only from the training winner. Rank is unchanged canonical training score plus .02*absolute loudness error; final global gain calibrated on training only. One frozen finalist per voice is measured across the original complete Main. No private coefficients or recordings in Git. This is archival experimental research, not a claim of first-attempt success on an unseen recording.

## Complete paired catalog

| Vocal | R1.2 cold start | R1.5 cold start | Whole LU difference |
|---|---:|---:|---:|
| SUWOO | 1.280122 | 1.295661 | -.001 |
| Club Angelic | 2.031445 | 1.852108 | .040 |
| Muffle | 2.388315 | 2.361739 | .405 |
| Zaam | 3.180083 | 2.904354 | .003 |
| Deep Voice | 5.981236 | 5.772733 | 1.117 |
| Distortion | 1.693131 | 1.391177 | .150 |
| Free | 2.436475 | 2.661121 | -.047 |
| Hop Out | .730845 | .593153 | .044 |
| Lonely | 1.172810 | .975585 | 1.027 |
| Myers Angelic | 2.181098 | 3.189950 | 2.846 |
| Myers | 1.757713 | 1.650688 | .086 |
| Nobody | 1.558690 | .959368 | .381 |
| Overtime | .753708 | .620370 | .385 |
| Passionate | 1.306324 | 1.102027 | .272 |
| Plan | 1.643902 | 1.688091 | -.439 |
| Poor | 1.265251 | 1.175426 | -.873 |
| Skellian | 1.815108 | 1.905543 | 1.039 |
| Speakerz | .766341 | .636191 | .014 |
| UP | .768577 | .709238 | .084 |
| Wait | 1.831357 | 1.828290 | .307 |

180 native candidate evaluations, 15/20 lower error versus R1.2, 4/20 below .800, 0/20 below .500. Mean canonical error 1.827127 to 1.763641; mean absolute LU difference .477838. R1.3 Zaam 1.548 remains better than this neutral-start alternative. Five regressed versus R1.2. Some nominal outputs exceed full scale; no new stress qualification, independent transfer, or promotion. Two interrupted final receipts (UP and Poor) reconstructed via native training rank replay, exact frozen state, calibrated gain, and exact rerender. Initial Hop Out prefix assumption failed because its training interval begins at 11025; corrected slice and completed.

## Unpaired style refinement

Seven R1.4 packages were refined on archived Onoma/Without You clips and recovered processed reference excerpts. Source archive clip hashes verified before float conversion. Fit first 60% of source/reference excerpts using active envelope quantile curves plus bounded tone proposals, with separate native output calibration. One training-selected candidate per style; assess reserved final 40% and second dry clip. New consistent descriptor: 12 log-spaced mid spectrum bands from 70–16000 Hz, relative side level (capped error), crest, median-relative active 20 ms energy percentiles, absolute LUFS; same component weighting .42/.15/.10/.18/.15 as prior style experiments, but a different implementation and exact source conversion, so no direct comparison to R1.4 reported descriptor numbers.

| Style | Reserved old | Reserved new | Second old | Second new |
|---|---:|---:|---:|---:|
| Young Thug | 3.554 | 2.907 | 4.288 | 3.397 |
| BabyStayDown | 4.466 | 3.793 | 3.812 | 3.469 |
| Adynify | 2.327 | 2.223 | 3.425 | 3.098 |
| Benjifr | 2.696 | 2.622 | 3.349 | 2.901 |
| Alchemist | 3.284 | 3.247 | 2.474 | 2.380 |
| Deuce | 8.978 | 8.902 | 8.469 | 8.384 |
| Luh Pray | 2.369 | 2.608 | 3.557 | 3.911 |

Six improve on both archived dry clips. Luh Pray rejected, retain previous version. Take2 missing target, no new comparison. JSON serialization of numpy boolean initially failed; corrected and reran all seven style experiments to reproduce results and full receipts. New extracted reusable scaled_native_fit.py passes 10 tests; exact numerical parity with campaign fit on Overtime and style curve on Adynify. This is analysis/proposal code, not a second renderer. Generic live optimizer integration and native C++ consumer build not yet done. No change to prior approved presets or historical metric.

Private delivery: R1.5 HTML 27 groups, 75 unique FLAC tracks at 16-bit, common attenuation per group, decoded PCM verified exactly after quantization, JS syntax checked; full browser interaction unverified. Private ZIP contains frozen native experimental packages, receipts and research scripts, no private audio. Keep draft PRs and existing approved states. Further priority: stable train-internal selection across model families, nonlinear vocal/transient reconstruction, wet effects and native Live Match integration. Do not relax guard conditions or claim qualification from historical renders.
