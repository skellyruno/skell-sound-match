# R163 — common FIR processing efficiency and rejected wet refinements

Resumed R162 4963ad7f95aa9bf91915915ebdfcac494e34fa71. Latest Quick4 recovery archive SHA256 e06e571c43853925a516e2b6220db59e0a99ebe4e343d4bb24c49bf26750a533 and nine internal hashes matched. R162 checkpoint internal hashes verified, reused R144/R158/R160/R161/R162 models and source recordings. No new historical model recovery or independent paired performance.

Optimized the research-only mono partitioned FIR with contiguous duplicated reverse history, eight independent accumulation lanes, explicit complex products, and conditional ring wrap instead of modulo. Shared stereo FFT uses explicit complex products too. No extra latency, unchanged coefficient layout and finite-input sanitation. Float summation order can differ; retain R162 in Git history. No shipping plugin files or presets changed.

New direct double-precision reference regression covers three partition sizes (64/128/256), nine IR lengths (1..4097), 6000 frames each, reset and nonfinite input. Worst absolute error 1.20449346e-7. Native causal transfer, refined vocal, efficient complete chain and stereo-tail tests passed, including existing allocation, impulse and state checks; all five passed UBSan. Complete source-only original-dry render at 44.1k compared against R162 tiered build:
| Stage | score | max sample deviation | +6 dB estimated dBTP |
|---|---:|---:|---:|
| SUWOO Full | 0.723219038 | 1.7881393e-7 | -2.108173 |
| Lonely Full | 3.578310362 | 2.9802322e-7 | -3.632638 |
| Passionate Full | 1.488965920 | 2.3841858e-7 | -1.485815 |
All three sample-exact across blocks 64/127/512/1024; same 304-frame latency, no score promotion. R159 Lonely recorded 1.287483 remains protected; SUWOO still above 0.500.

Controlled short native timing: two interleaved two-second SUWOO source runs per configuration, same compiler/options and input, sequential instances, no DAW. All wall-clock misses counted. Aggregate misses R162 -> R163: 1x64 1->2, 4x64 324->186 (42.59% fewer), 4x127 20->5 (75% fewer). Four-instance 64-frame total measured callback seconds 1.977981201 -> 1.628564364 (17.67% less); 127-frame 1.963104789 -> 1.646476633 (16.13% less). P99 4x64 2.215/2.282 ms -> 1.902/1.858 ms. Misses remain; not sustained host evidence.

Rejected alternatives: scheduled late FFT prototype uses existing 1024-tap onset as scheduling slack; passed synthetic/UBSan and exact three-vocal R162 replay, but 4x64 five-second paired runs regressed from 508 to 692 misses. 4x512 sweep timed out before complete pair. Prototype kept in private checkpoint, not selected or committed. Frequency-dependent sparse echo matrix refit with one/four lowpass bases (3500 or 300/1200/3500/8000 Hz), three regularizations and two mixtures; 36 diagnostic evaluations, all rejected on train/development cost and peak gate. No late evaluation for unqualified trials. No fitted data/audio in Git.

No production cache changes, no live Match schema/host integration, no independent vocals, calibrated rates other than 44.1k, adaptive phase, Windows VST3, physical FL Studio, sustained callback pass or historical winner reconstruction. Draft only; maintain previous approvals. Build tests with g++ -O3 -std=c++17 -ffp-contract=off -Wall -Wextra -I native/shared_match/include native/research/test_fast_partitioned_ir.cpp -o /tmp/fast-test and analogous existing tests; test builds used non-inlined malloc/free overrides to avoid GCC false-positive mismatched-new-delete warnings. 
