# R142–R143 new-target research
Three owner-provided archives supplied 10 stereo 44.1 kHz prints and one saved mixer preset. Original floating-point references (including over-range peaks) preserved. New targets are separate from the existing canonical catalog and approved presets. Training 45%, development 25%, repeated later diagnostics 30%; not independent vocal validation.

R142 initial source-only stage reconstruction used existing native DSP, bounded FIRs and sparse echo identification. R143 tested envelope-conditioned FIR features, broad EQ and smoothed input-dependent dynamics. No reference audio enters replay. Fitted kernels, raw states and audio remain private. Offline centered FIR and peak protector are not production realtime implementations.

| Stage | R142 refined baseline | R143 retained stage candidate | Lowest R143 evaluated |
|---|---:|---:|---:|
| Lonely main | 1.504693 | 1.079523 | 1.010231 |
| Lonely chorus/flangus | 1.533237 | 0.992858 | 0.992858 |
| Lonely full | 2.154221 | 1.550811 | 1.550811 |
| Poor main | 1.806602 | 1.806602 | 1.634774 |
| SUWOO main | 2.025855 | 1.587727 | 1.096663 |
| SUWOO flangus | 2.150613 | 1.780458 | 1.169096 |
| SUWOO full | 1.805385 | 1.519564 | 0.946654 |

Fixed paired composite from paired_error.measure; objective includes 0.3 times gain-matched waveform residual. Initial R143 development search completed 15 eligible conditioned FIR evaluations (other proposed fits excluded by coefficient bound), 36 finishing evaluations, nine Poor blend evaluations and six SUWOO blend evaluations. Long remaining blend/wet-tail search timed out. Candidate selection uses earlier development evidence; later diagnostic sections have been examined previously. Six first-pass stage trials passed score, component and nominal/+6 dB peak gates. Lonely finishing stage 2 and 3 also passed relative to R143 first-pass output, but its upstream main stage exceeded the tone regression tolerance by 0.008248 dB, so do not claim one fully qualified rack. Lowest SUWOO full score rejected due crest regression, despite safe peaks. Poor blend score 1.650214 rejected on crest. Separate stage outputs and low-score trials for owner audition. Existing original presets unchanged. No new native VST3, host test, independent take verification, or UI changes. Verified existing Quick4 cache CRC, not new pinned kit equivalence.

Private checkpoint contains recipes, kernels, scripts and measurement receipts; original uploads and restored R133 environment required for replay. Three separate local listening packs contain synchronized file-based A/B switching and common RMS audition level with at least 1.9 dB estimated true peak headroom. ZIP CRC and asset presence passed; browser playback not separately tested. No original files or private fit coefficients committed.
