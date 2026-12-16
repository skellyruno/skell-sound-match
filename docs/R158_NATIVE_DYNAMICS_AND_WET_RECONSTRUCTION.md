# R158 — native vocal dynamics and wet-stage reconstruction

Continue R157 at 7225c6e. Reused the latest Quick4 recovery archive (SHA256 e06e571c43853925a516e2b6220db59e0a99ebe4e343d4bb24c49bf26750a533) with all nine internal hashes matching, previous dependency source archive and V3 QA kit. Recovered the four original dry recordings and ten target stages, verifying original file SHA256, stereo frame counts and 44.1 kHz rates against R144. No search for missing historical winner versions.

New research chain exposes the existing raw transfer, aligns the original dry detector through a fixed FIFO, learns a bounded 13-feature causal linked gain correction from training only, optionally shapes transients and adjusts low/high mid/side energy, then applies selectable 16/32/64 sample linked peak lookahead. Does not change existing R157 guarded path. Root cause of first wet run failure: prior length limit counted alignment lead against the 16384 taps; fixed with explicit lead <=512 and length <=16384+lead, regression-tested. Research guard estimates sample peaks, not certified true peaks.

176 candidate evaluations across ten stages (4 main x14 plus 6 wet x20). Selection on existing train/development windows; late window is not used to choose the winner in this pass but has been reused across historical research. Complete C++ source-only render re-evaluates each selected challenger; full input +6 dB stress, component regression, training/development improvement and block invariance gates. Five passed the research-baseline gates:

| Stage | Native baseline | R158 candidate | Retained offline R153 |
|---|---:|---:|---:|
| SUWOO Main | 1.571402 | 0.957174 | 0.956448 |
| SUWOO Flangus | 3.209960 | 1.940938 | 1.121485 |
| SUWOO Full | 4.603576 | 2.866349 | 1.087014 |
| Lonely Full | 7.743616 | 6.350295 | 0.970705 |
| Passionate Full | 3.842359 | 2.539520 | 1.100580 |

The main-stage baselines reproduce R157 scores; wet baselines are new unrefined native-transfer comparisons, not previous winners. Lonely Main 1.410548 -> 1.291218 failed the development-cost gate; Lonely wet and Passionate Flangus failed component/crest gates; Poor Main worsened; Passionate Main had no qualifying peak-safe development candidate. All rejected. None beats the retained offline composite; no 0.500 result, no production promotion. SUWOO Main is within 0.000727 of retained offline error but not equivalent audio or independent validation. Stereo candidates improve aggregate score, not proof of complete modulation or delay identity. No missing historical winner reconstruction completed.

Five accepted native candidates independently re-rendered from original dry with exact saved float PCM and sample-exact blocks 64/127/512/1024 on rebuilt bridge, nominal estimated peaks <= -1.270406 dBTP and +6 dB stress <= -1.249630. All report 160 frames (3.628 ms) versus R157 main chain's 192 frames (4.354 ms). Measured single-process bulk render ratios 5.018–6.662% of audio duration (not DAW CPU or callback timing). Native regression and UBSan passed, including 15 guard rate/lookahead combinations, exact impulse latency, stereo, reset, allocation trap, invalid bounds, wet-length support. R157 tests passed unchanged. Build with g++ -std=c++17 -O3 -ffp-contract=off -Wall -Wextra native/research/test_causal_refined_vocal.cpp -o /tmp/refined && /tmp/refined. Bridge is research C ABI only, not host integration. New transfer still only supports calibrated 44.1 kHz; full host state, PDC, callback deadlines, Windows, FL, independent vocals, existing winner exact port and live Match remain outstanding. All private coefficients, kernels and audio stay out of Git. Keep draft; cache remains 121/39 public and 122/41 private preview.
