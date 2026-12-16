# R1.8 — isolated-reference control experiment (2026-12-16)

The owner requested the missing true-isolated-reference control for R1.7. Reconstructed the identical three-second constructed-song experiment and source training excerpt. Replayed the frozen R1.7 estimated-reference package through the same archived R213 native processor; output matched the archived float PCM exactly and both published scores reproduced within 1e-6. Ran the existing unified style matcher from neutral with the true isolated lead as its reference instead, with the same eight native training invocations (including final selection replay). No algorithm change.

| Input/fit | Estimated reference error | True isolated reference error |
|---|---:|---:|
| Unprocessed | 7.949311 | 7.119918 |
| Estimated-reference fit | 1.957250 | 6.724390 |
| True-reference fit | 4.964534 | 3.692618 |

True-reference fit reduces true-reference error by 45.09% versus the estimated-reference fit. The direct-fit score remains high: weighted tone 2.358509 dB, envelope 8.238919 dB, width 0 dB, crest 0.888578 dB. The estimated-reference fit has true width error 17.636368 dB and envelope error 9.597832 dB. Reference extraction therefore distorts the optimization target; dynamics/performance distribution remains a major residual even with the isolated reference. The direct fit selected neutral + power-domain tone; repeat bit-exact, nominal -8.433559 and +6 dB stress -2.433560 estimated dBTP.

These are unpaired style-distribution-v1 training diagnostics on the same archived three-second constructed arrangement, not paired Main error, independent validation, perceptual listening approval, commercial-song separation quality, or a guaranteed upper bound. No protected preset or gate changed. Private audio and fitted preset/receipts remain in the authorized private handoff only. No promotion or merge. Next controlled experiment should improve dynamics transfer against isolated ground truth before changing separation or comparing different estimated-reference scores.
