# R9: raw waveform, absolute level, and first-pass research

The owner requested more accurate, faster matching, including waveform and loudness, and an eventual first-run whole-Main error below 0.500 on a newly supplied aligned dry/reference pair. Do not change the historical metric to manufacture that result. RMS/shape diagnostics are separate; these are not LUFS measurements or perceptual proof. Frozen application is reference-free; fitting to a supplied paired reference is a distinct operation. No independent new paired recording was recovered.

Recovered the R8 research and lossless archives, frozen R1 profiles, Quick4 recovery and QA V3 kits, and exact R213 native preview processor. Verified archive hashes and pinned renderer. Nine exact historical paired targets recovered from the original 34 recordings. Replayed retained and R8 candidates and verified the recorded scores; no alternate renderer.

R9 residual, spectral and quiet-level research: 54 planned proposals (45 successful scored native training proposals, nine invalid imports due to the initially unsupported FIR geometry; subsequent corrected shape geometry rendered). Nineteen full comparisons. Twelve further single analytic level-curve proposals (six voices, two peak-control arrangements) actually rendered. No new archived qualification or promotion. The nine residual/shape campaign experimental best scores are below; historical selection and frozen baselines remain intact.

| Vocal | R8 experimental | R9 residual/shape experimental |
|---|---:|---:|
| UP | .361475 | .334044 |
| Myers | .548609 | .512650 |
| Overtime | .625257 | .581055 |
| Plan | 1.805722 | 1.396046 |
| Distortion | 3.511078 | 2.577766 |
| Deep Voice | 2.482364 | 2.058347 |
| Myers Angelic | 2.095591 | 1.877277 |
| Skellian | 1.727381 | 1.702194 |
| Wait | 1.945227 | 1.922716 |

Raw RMS difference on those experimental native renders: Overtime -8.20 dB, Skellian -6.88 dB, Wait -3.45 dB, Myers -3.42 dB, UP -2.27 dB, Plan -0.46 dB, Deep Voice -0.07 dB. Overtime sample-synchronous waveform correlation about .959, despite the large gain mismatch. No normalization in the new diagnostics. The original canonical score removes integrated gain by design; existing component, stereo, peak, repeat, and independent-pair gates remain unchanged.

Analytical first-pass curve fitting on training windows of the existing native start: one proposal per voice per arrangement. UP .485381, RMS difference -.136 dB, stressed peak +1.071 dBTP, reject. Overtime first curve .624896, RMS +.504 dB, stress +8.078 dBTP, reject. Wait 1.838065 (RMS +.433 dB, stress -.652 dBTP) reject; linked peak alternative 1.885806, +.397 dB RMS, stress -1.232 dBTP, other gates reject. Moving global trim to a linked sample-peak node improved stress in some cases but still failed estimated true peak; do not assume a sample ceiling guarantees true-peak compliance. These are refinements starting from R8, not a first attempt at an unseen reference. No claim of a universal first-run match.

The vectorized raw waveform/level helper, analytical monotone curve estimator, and training-only ranking helper passed 14 local synthetic tests. Median raw diagnostics time across nine R9 experimental native outputs was about 0.076 s, and analytic fit approximately .04-.19 s for the measured training windows on this session. Not an end-to-end speedup benchmark. The frozen_main report adds raw diagnostics without modifying the canonical metric, actual rendering, or qualification. Remote integration CI still needs verification. Rank on training only; full nominal/stress/repeat and chronological vetoes remain mandatory before research acceptance. Future objective: measure cold-start wall time and first-pass success on unseen same-performance pairs, rather than repeated old-pair fitting. Do not label dry-only application as a match.

Pray is the legacy native style label associated with the frozen catalog entry Luh Pray. The original R1 profile and Young Thug are different-performance style anchors with no verified complete paired Main. All eight unscored frozen profiles were actually rendered on archived Overtime dry; nominal and +6 dB stress were below -1 dBTP and repeats bit-identical. Luh Pray -6.825/-4.130 and Young Thug -6.591/-2.718 dBTP. This is application/safety evidence on one archived source, not sound-match accuracy. No score assigned. Recover or capture the complete same-take Main and true tempo for all eight unscored profiles. Club Gate is excluded from the active next matching queue per owner feedback; retain historical evidence and IDs, do not delete the profile. Explicitly rejected Muffle, Skellian and Distortion options remain research, not selected. Private listening comments and fitted parameters stay outside public Git.

No native engine or production bank replacement; no new independent pair, Windows/FL Studio test, or approved sound. Preserve PR #2 in draft.
