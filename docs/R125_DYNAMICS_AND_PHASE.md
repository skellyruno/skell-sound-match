# R125 dynamics, phase and replay evidence

Continues draft PR 2 from 368a208. This round covers main vocals and adlibs. Owner R122 selections remain the listening authority.

## Implementation

The offline dry chain supports explicit gain after its first native EQ and a second native EQ after dynamics and saturation. These positions preserve the detector gain and stage order of saved original-main recipes. Defaults preserve existing callers.

The new source-conditioned tone fitter uses the existing delayed, smoothed band-gain renderer. It fits active spectral and level distributions for unpaired recordings, with bounded controls and regularization. An absolute 0.1 dB numerical derivative prevents float32 replay from swallowing parameter perturbations around zero. The first relative-derivative prototype did not move its controls and is retained privately as a failed attempt.

Paired evidence now reports waveform residual after the same RMS adjustment used by the established score. Earlier raw waveform residuals depended on output trim. The unchanged composite can score an inverted waveform perfectly, so the added waveform cosine and adjusted residual expose polarity and phase differences. A regression test exercises that case.

The offline lab uses each track's measured peak headroom to set one common playback target. This allows a quiet safety-trimmed render to reach the comparison level while retaining at least 1 dB of estimated peak headroom. Embedded audio bytes remain exact.

## Audio searches and results

The three original-main searches recorded 590 native parameter evaluations, including initial baselines and repeated evaluations. They vary actual compressor attack, release, threshold, ratio slope, knee, peak blend and parallel mix, plus bounded oversampled saturation. Two fixed multiband configurations and three regularization strengths test a separate offline dynamics hypothesis. Phase kernels are fitted on earlier training data and replay with declared latency. All chains start from authenticated original inputs.

| Main | R124 paired score | R125 native direct | R125 phase alternative |
|---|---:|---:|---:|
| Alchemist | 1.253 | 1.060 | 1.262 |
| Speakerz | 0.988 | 0.687 | 0.748 |
| Hop Out | 1.077 | 1.316 | 1.322 |

Alchemist's gain-matched waveform residual is about 1.31 for the direct version and 0.32 for its phase alternative. Speakerz's values are about 1.15 and 0.43. These represent different tradeoffs. Hop Out's new conditioned phase hypothesis reaches a smaller waveform residual but a worse composite than R124. Its earlier native and phase candidates carry forward.

| Adlib | R124 paired score | R125 best paired score |
|---|---:|---:|
| Muffle | 3.409 | 3.409 |
| Zaam | 4.218 | 3.980 |
| Angelic | 2.977 | 2.600 |
| Wobbly | 4.483 | 4.018 |

The adlib study retains the recovered native modulation and IR stages, then tests bounded source-conditioned dynamics and additional room hypotheses. Muffle showed no meaningful score gain. Additional room did not improve the selected dynamics alternative for Zaam, Angelic or Wobbly. Wobbly's envelope error remains about 9.61 dB. All adlib waveform residuals remain large, so these scores cannot establish exact effect parity.

Modern-main experiments use the existing dry input route, including the frozen native EQ/dynamics and separately controlled spatial effects. The later quarter remains a reused diagnostic. The new drier Adynify alternative has lower level-distribution error, while its preserved NativeSpace alternative retains a lower tone error. Pray has another tone/dynamics tradeoff. The new StayDown and I Guess attempts regress against their earlier best tone diagnostics and stay archived. Audio Vocals improves its tone diagnostic from 6.738 to 5.366 dB through the reusable public level-dependent fitter. An attempted exact coefficient comparison between the private prototype and public fitter failed, so this candidate was regenerated through the public entry point and replay-checked.

## Verification and limits

Private reports retain exact source/reference hashes, fit/development/excerpt boundaries, every tried setting, emitted-audio hashes, phase kernels and complete frozen replay recipes. The original-main exports reproduce through the reusable public dry-chain API within 1e-6 maximum sample error. Actual nominal, +6 dB and unrelated-input renders verify finite output and estimated 4x peaks. Native block-size replay, silence, causality, synthetic-filter transfer, polarity visibility and safe listening gain are covered by focused tests.

An initial optimizer seed exceeded the chosen search slope bound while remaining valid native DSP input. The search bounds were corrected to the native contract and the seed is clipped before future searches. The initial warning remains in the private run log.

The source-conditioned fitter is offline processing. The phase alternatives have explicit offline alignment compensation. Independent matched target recordings, owner audition and Windows/FL Studio plugin-host parity remain open. No production preset or owner preference is replaced.
