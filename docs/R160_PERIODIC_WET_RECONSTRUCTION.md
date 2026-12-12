# R160 — periodic wet modulation and joint native stereo refinement

Resumed actual draft head R159 bb6d5509763147b4ec3790ebb2ea9cc9a754b7bd (not R158). R159 private fitted plans were not recovered; R159 comparisons use its recorded results, not a fresh replay. Recovered R144/R153/R157/R158, all four original vocal sets; verified all ten dry/target WAV SHA256 and frame counts against R144. Quick4 recovery archive e06e571c43853925a516e2b6220db59e0a99ebe4e343d4bb24c49bf26750a533, all nine internal hashes passed. Reused exact R158 native source and existing Core sparse-echo blob 30b1f6f0f60d7ff10e24b1eb989c4dba4429e9ca. No historical winner search.

New bounded periodic mid-to-stereo FIR identifies sparse lag taps and sinusoidal coefficient variation from training-only isolated modulation prints. Joint regression adapts coefficients to the actual native main output; training-derived two-band side correction restores missing stereo energy with existing native refinement. Candidate selection uses training/development windows only within each search. All late windows have been reused in historical research and across this campaign, not independent validation. Frozen modulation phase and mono-input reconstruction are limitations, not an exact Flangus emulation or cross-performance match. Full native research chain composes main, periodic modulation, aligned refinement/guard, optional existing Core filtered echoes and final guard with explicit latency. No reference audio at runtime. New code is independent of shipping state.

348 recorded candidate evaluations: 24 isolated modulation, 54 guard, 90 joint, 84 stereo, 36 full echo, 60 completed multiband main. Poor multiband run timed out; its partial trials are excluded. Complete integrated original-dry renders, fixed late-window paired metric:

| Stage | Retained native R158/R159 | R160 | Offline R153 |
|---|---:|---:|---:|
| SUWOO Flangus | 1.940938 | 1.001927 | 1.121485 |
| Lonely Chorus | 1.956624 | 1.330834 | 0.992858 |
| Passionate Flangus | 2.187073 | 1.460282 | 1.562746 |
| SUWOO Full | 0.758935 | 0.892495 | 1.087014 |
| Lonely Full | 1.287483 | 3.625926 | 0.970705 |
| Passionate Full | 2.539520 | 1.509413 | 1.100580 |

SUWOO modulation width error 0.150780 dB, crest error 0.593115 dB, absolute RMS error 0.030240 dB, gain-matched residual 0.332673, LR correlation error 0.001029. Numerically promising relative to R153 offline (1.121485); envelope error rises 0.045016 dB. Passionate modulation has lower composite but 3.966049 dB crest error versus offline 0.343410; do not promote. No candidate reached 0.500. SUWOO full and Lonely full retain R159; Passionate full still loses to offline. No production replacement, no automatic cache change.

All six integrated renders were sample-exact across blocks 64/127/512/1024. Stage 2 nominal/+6 dB estimated peaks: SUWOO -2.50755/-2.40914, Lonely -3.64576/-2.50785, Passionate -1.98055/-1.17272. Full chains nominal and stress pass -1 dBTP estimated threshold, worst full stress -1.38450. Stage 2 latency 320/352/352 samples; full 352/384/384 (7.98–8.71 ms). This is increased latency, not a latency improvement. Sequential stage-2 bulk render ratio 4.96–9.49% of audio duration; not deadline/DAW CPU evidence. Portable C++ and UBSan periodic and integrated-chain tests passed, including exact impulse, phase, one-second echo, reset, allocation trap and invalid state. R157/R158 portable regression tests passed. Build with g++ -I native/shared_match/include -std=c++17 -O3 -ffp-contract=off -Wall -Wextra native/research/test_periodic_chain.cpp -o /tmp/periodic-chain; analogous test_periodic_wet.cpp. Exact source blob checks before commit.

Main side research: SUWOO multiband 1.170068 worse than 0.957174; Lonely 1.280116 vs 1.410548 but crest 3.519649 worse than 3.475942 and still loses offline. Passionate had no qualifying development peak candidate. Poor timed out; its reference estimated peak +3.5049 dBTP, late sample peak +3.16908 dBFS and RMS -19.70915 dBFS. Even allowing 0.2 dB RMS error, sample ceiling -1 dB requires at least 3.969 dB crest error relative to that late reference. No score or safety gate changes. Multiband trial source and private results remain in checkpoint, not repository; no new main-vocal promotion.

Scope: 44.1 kHz research only, fixed phase on reset, mid-only modulation input, no independent performance or cross-rate calibration, no full live Match/state/VST3/Windows FL/host verification, no production cache publication, no main merge. Existing approved presets unchanged. Prior recorded catalog generation 121/39, private 122/41. Keep draft. Private fitted coefficients and audio excluded from Git.
