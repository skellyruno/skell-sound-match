# R1.6 — energy-balanced fresh native matching and two-source styles

Resumed R1.5 exact draft 2f1660a51062b0ae91a6cd062a7cb2d611c83892. Preset #102 bfb91c6f0f9f1c60993f44a7fd0187254e0ec86e and Core #55 60cf62b0ec2a8f8ce6b89dafae5c58324c3000ff unchanged. Recovered Quick4 recovery manifest passed 10 hashes, QA V3 archive SHA verified, all 20 paired inputs verified against original source/reference SHA bindings, 7 style reference and both dry clip hashes matched R1.5 receipts. Actual R213 processor renderer SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685. No native C++ build or live optimizer integration.

## Fresh automatic pipeline experiment

Start only from neutral rack, gate off/on, no historical fitted winners. Energy-balanced training spectral regression weights quieter active windows, per-frequency/per-feature ridge; native kind 3/4/2 proposals with 1025/4097/8193 taps and both gate states. Native joint tone/dynamics, spectral and level-dependent envelope candidates. Rank .65*canonical whole training score + .35*worst of first two-thirds and last third of training. Both subsets are fitted training, not independent held-out folds. One selected package calibrated through existing final linear global output gain, full reference evaluated after freeze. 180 native candidate evaluations. Then a uniform continuation on each neutral-generated package: two bounded minimum-phase broad-band EQ proposals and residual envelope curve plus baseline evaluation, 80 further evaluations; same rank, train-only choice and final linear calibration. No whole-file scores used for individual selection. The continuation reuses the earlier neutral run's state (not retained approved profiles). It was tested as two stages, not a single newly integrated invocation; report as extended neutral-start experiment, not qualified first attempt on unseen pairs. Exact 40 frozen package hashes and training rank receipts verified.

| Vocal | R1.5 | R1.6 initial | R1.6 extended |
|---|---:|---:|---:|
| Hop Out | .593153 | .642670 | .408993 |
| Overtime | .620370 | .601598 | .508277 |
| Speakerz | .636191 | .532543 | .535349 |
| UP | .709238 | .861862 | .717977 |
| Passionate | 1.102027 | .710286 | .741883 |
| Lonely | .975585 | .790153 | .786022 |
| Poor | 1.175426 | 1.061913 | .845336 |
| Nobody | .959368 | .929306 | .922366 |
| SUWOO | 1.295661 | 1.124832 | .983192 |
| Wait | 1.828290 | 1.644723 | 1.434387 |
| Plan | 1.688091 | 1.600935 | 1.435269 |
| Myers | 1.650688 | 1.637833 | 1.495271 |
| Distortion | 1.391177 | 1.866813 | 1.774854 |
| Skellian | 1.905543 | 1.890030 | 1.926824 |
| Club Angelic | 1.852108 | 1.894050 | 1.927337 |
| Muffle | 2.361739 | 2.172217 | 1.961010 |
| Free | 2.661121 | 2.352039 | 2.081285 |
| Myers Angelic | 3.189950 | 2.468914 | 2.285913 |
| Zaam | 2.904354 | 2.461181 | 2.303874 |
| Deep Voice | 5.772733 | 5.232109 | 5.304259 |

Mean whole canonical score 1.763641 -> 1.518984; 16/20 improved vs R1.5, six below .800, one below .500. 13 estimated nominal 4x peaks exceed 0 dBTP; mean absolute LU error .482661. Do not promote unsafe packages; R1.3 Zaam 1.548 still better than extended 2.304; historical best preserved. Four regressions vs R1.5. Hop Out .408993 exact repeat render and 256 sample alignment; chronological training .832828, development 1.215135, late .654865. Nominal estimated 16x dBTP -3.337152; +6 dB stress -.031135, fails -1 dBTP requirement. No independent qualification or complete component/stereo pass. Preserve retained .343472. No dedicated peak optimization.

## Style fitting

Minimum-phase 1025-tap correction derived from broad mid/side band energies, not specific notes across different performances. Suppress side correction for near-mono material; do not manufacture stereo to chase unstable side-energy ratio. Single-source seven-profile experiment: Deuce improved both archived comparisons, six failed the two-source test. Then fit same shared candidate from the earlier 60% of BOTH Onoma and Without You; train rank worst relative descriptor error of two sources; use only training excerpts of processed reference. Assess reserved final 40% of each dry and reference. Same R1.5 descriptor implementation, not same whole second-source window. Four improved both reserved excerpts, three no eligible training challenger. Reuse of previously heard archives is not independent. Take2 target still missing.

| Profile | Onoma reserved old -> new | Without You reserved old -> new |
|---|---:|---:|
| Adynify | 2.223 -> 2.078 | 3.804 -> 3.371 |
| BabyStayDown | 3.793 -> 3.279 | 5.700 -> 5.439 |
| Alchemist | 3.247 -> 3.057 | 3.479 -> 3.325 |
| Deuce | 8.902 -> 8.225 | 8.492 -> 7.667 |

Luh Pray, Young Thug, Benjifr retained, no new score improvement claim. BabyStayDown nominal true peaks exceed 0; research only. Deuce near-mono descriptor width remains misleadingly large; historical metric unchanged.

23 regression tests passed for robust_fit.py and broad_style_eq.py at code commit f9bacc4e0fe675ae00b44a8072cf304345a827e2 (finite bounds, repeatability, basis dimensions, gain/identity, near-mono preservation). New fit code supports at most 30s training to bound working memory. These are proposal helpers, not a separate renderer. Private experiment scripts and receipts archived in R1.6 private checkpoint; generic automatic campaign CLI and built-in Live Match do not yet consume new pipeline. No private audio, coefficients, fitted states or HTML committed. 27-group 89-track self-contained listening lab, shared attenuation per group, 16-bit FLAC exact decoded PCM verification and JS syntax check; full browser interaction unverified. Do not install unqualified variants. Preserve all approved states and draft PRs.
