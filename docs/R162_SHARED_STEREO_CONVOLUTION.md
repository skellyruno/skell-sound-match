# R162 — shared stereo convolution and causal finishing

Resumed R161 7d7b1d8d3f398d08c7506025a7616081abf2f85d. Recovered R144/R153/R157/R158/R160/R161 and original SUWOO, lonely, passionate stage WAVs; verified source and each stage SHA256 against R144. Latest Quick4 recovery SHA256 e06e571c43853925a516e2b6220db59e0a99ebe4e343d4bb24c49bf26750a533 and nine internal hashes passed; cached source and QA V3 hashes matched. Exact compiled upstream Git blob hashes verified. No missing historical model hunt. Independent-pair search yielded earlier excerpts of the same takes, not independent recordings.

New opt-in research stereo partitioner shares two input FFTs/two output IFFTs across the four input-output paths, explicit SoA complex products, contiguous duplicated head history, optional 128/512 tiers with zero prefix or uniform 128. Same causal timing; does not add latency. Existing shared Core sparse echoes, main/refinement/modulation code retained. Optional bounded minimum-phase FIR finishing (max 257 taps) before the existing linked dynamics/peak guard. No reference in process, no allocation on callback. No shipping schema or state changed.

144 finishing candidates (48 each, train-derived EQ and source-conditioned dynamics; selection on training/development only) plus 120 Lonely reconstruction candidates (24 short stereo modulation, 96 sparse filtered long echo trials). The late windows are reused across research, not independent. Candidate finishing:
| Full stage | R161 baseline | R162 trial | Crest baseline -> trial | Width baseline -> trial |
|---|---:|---:|---:|---:|
| SUWOO | 0.723219 | 0.745289 | 0.539823 -> 0.423314 | 0.118820 -> 0.522523 |
| Lonely | 3.578310 | 3.182812 | 3.839108 -> 3.123049 | 1.033381 -> 0.293183 |
| Passionate | 1.488966 | 1.410021 | 4.486139 -> 3.019750 | 0.228904 -> 1.078256 |

SUWOO finishing rejected; best retained research 0.723219. Passionate crest improves but width regresses; not qualified. Lonely finishing loses to R159 1.287483 and offline 0.970705. Rebuilt R159-style short stereo/sparse echo from existing prints; hybrid trial stage2 1.937581, full 3.376708, stress -2.949056 dBTP; rejected before complete native verification. Not a recovered historical winner. No stage reaches 0.500. No new production candidate.

Final exact rebuilt bridge: tiered baseline replay max absolute float error 1.7881394e-7; uniform max 1.1920929e-7 vs R161 over all three original recordings. Both retain 304-frame / 6.893 ms alignment. Tiered baseline and finishing sample-exact at block sizes 64/127/512/1024. All six integrated nominal and +6 dB estimated peak checks passed, worst nominal -1.158671 and stress -1.242417 dBTP. Portable tests and UBSan passed for both layouts, six IR lengths, reset, impulse alignment, final EQ, long residual, one-second echo, allocation trap and invalid states. Synthetic maximum error 2.23517418e-7. Compile g++ -std=c++17 -O3 -ffp-contract=off -Wall -Wextra -I native/shared_match/include native/research/test_efficient_chain.cpp -o /tmp/efficient-test (and test_stereo_tail.cpp); both also tested -fsanitize=undefined.

Measured Linux Intel Xeon Platinum 8573C, 4-vCPU quota, 44.1k, same 5s SUWOO original dry; six interleaved warmed bulk trials per path, including prepare, R161 median .820668s vs tiered .607685s (25.95% less). Separate short sequential callback profiling with 1 or 4 instances, no DAW, all deadline misses counted:
| Instances/block | Old misses | Tiered misses | Uniform misses |
|---|---:|---:|---:|
| 1/64 | 4 | 20 | 1 |
| 1/127 | 0 | 0 | 5 |
| 1/512 | 0 | 0 | 0 |
| 4/64 | 428 | 231 | 249 |
| 4/127 | 233 | 12 | 14 |
| 4/512 | 14 | 2 | 5 |
Tiered larger FFT bursts worsen one-instance 64 deadline count. Uniform reduces 64 single-instance count but other misses remain. Profiles were on equivalent layout-specific pre-selector builds; final unified selector tested via audio replay and portable regression, not a new timing run. These short diagnostics are not sustained DAW or release gates. Keep both selectable; neither approved for production.

Live Match audit: Preset PR102 remains at 00361e88aa299be3637c5040665c4387a103c170, Core PR55 at 36047bb64e2a51402832b55a587ef4efea6498d8. LiveMatchOptimizer.h blob f08a7c9c37b73fc35951235b476a400bbb87a566 uses rack-based NativeCandidate and full-render safety. New research plans are not compatible with its parameter recipe/schema. Did not bypass worker gates or introduce a shipping loader. Remaining: qualified schema/worker and host PDC/state integration, independent performances, adaptive phase, calibrated multiple sample rates, callback spike reduction, 0.500 target, historical winner reconstruction, VST3/FL Studio tests, cache publication. Production cache last recorded 121/39, private preview 122/41 unchanged. No main merge. Private recordings and fit coefficients excluded from Git.
