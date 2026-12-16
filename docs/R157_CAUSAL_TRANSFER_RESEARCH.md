# R157 — causal transfer and native loudness experiment

Resumed exact R156 branch head f15db2743b9cf7d15b49f4bb11f3e98725d46a1a. Recovered R156 checkpoint (SHA256 8c4e6765697e7a40833e1b151496d9921e8fdc22df1f7e33f109195185bb2449), R144 frozen filters and all four original authorized dry/main pairs, with original WAV hashes verified against R144. Latest Quick4 recovery archive internal checksums passed; pinned dependency and QA archives matched their recorded SHA256. No search for missing historical winners.

New standalone research processor reuses the exact existing PartitionedIR blob 11afb8396cb93d90bd1182ec3fedddaa3297d14c. It renders the R144 frozen dynamic basis and partitioned filters causally, with explicit lead compensation and a bounded 64-frame linked sample-peak guard instead of severe static stress trim. The candidate replaces neither the complete R144-R156 offline research chain nor the existing native module-59 chain. Coefficients remain private. Only 44.1 kHz calibrated models are accepted; no new host state or preset schema. Total candidate latency is 192 frames (4.35 ms at 44.1 kHz). The guard has no certified true-peak guarantee.

Four-family main-stage campaign: preliminary six trials per family (24 total; only Lonely qualified); second 18 trials per family (72 total) selected by training/development only, with reused historical final windows, not independent vocal validation. Measured final native C++ outputs (score formula reproduced from existing paired metric, absolute RMS separately, 4x polyphase peak estimates):

| Family | Score | Absolute RMS error dB | Nominal dBTP | +6 dB dBTP |
|---|---:|---:|---:|---:|
| Poor | 1.755466 | 0.681580 | -2.197416 | -1.237131 |
| Lonely | 1.410548 | 0.364125 | -2.583932 | -1.565276 |
| Passionate | 1.371501 | 0.853534 | -1.749690 | -0.960724 |
| SUWOO | 1.571402 | 0.111466 | -2.519217 | -1.248339 |

Poor R156 trial 1.777491 / 12.209963 dB RMS mismatch; Lonely 2.364902 / 2.905017 dB. These are different research architectures, not direct equivalence to module 59. Poor and Lonely still lose to the retained offline 0.829849/0.918799; Passionate still fails the -1 dBTP stress gate and its score is slightly worse than its R156 diagnostic 1.339767. SUWOO has no qualified prior native R156 candidate and does not beat its retained offline 0.956448. Poor crest error 5.487505 dB; Lonely 3.475942 dB. Do not promote. No retained winner improved.

Actual complete source-only native C++ replays at blocks 64/127/512/1024 were sample-exact across block sizes; maximum difference from hybrid reference after initial 100 ms was 1.58e-6. Local sequential bulk-render times 3.04–4.95% of audio duration, not DAW callback timing. Portable regression and UBSan runs passed: five-rate sample-peak guard, exact impulse latency, stereo preservation, reset, callback allocation trap, invalid bounds, nonfinite coefficients, unsupported transfer rate and both nonlinear bases. Build: g++ -std=c++17 -O3 -ffp-contract=off -Wall -Wextra native/research/test_causal_vocal_transfer.cpp -o /tmp/test-transfer && /tmp/test-transfer. No warnings in that local test build. Full processor import, host PDC, realtime deadlines, high-rate transfer, independent vocals and Windows/FL Studio remain unverified.

Next: improve transient recovery and fit actual whole causal chain on multiple independent takes; compare against the existing recovered limiter rather than automatically adopting the experimental guard. Add host-rate validated implementation and versioned recipe format only if quality gates pass. Live Match still uses its legacy worker candidate, not this prototype. Public bank remains untouched (R156 recorded generation 121/39; private 122/41). No new production preset, public cache, main merge or VST3.
