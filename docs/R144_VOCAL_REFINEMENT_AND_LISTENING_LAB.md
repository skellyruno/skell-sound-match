# R144: Passionate intake, current-baseline refinement and unified listening lab

Continue PR #2 from R143 1cd98d0987b6eae23e98284ad81b414b3d156987 (CI run 47595092371 passed). Restored and verified current release objects; reused R133 native C++ build on Linux, exact SHA-256 398a719fa2abaeeecfbbb524c4d4f0e6218f227d95b552b4628483cffc23c8e1. Quick4 cached archive CRC passed; no native UI changes. No owner-approved preset or production bank changed.

Four owner archives, 14 stereo 44.1 kHz prints in total. Passionate has dry, main, flangus and full effects. Original float files preserved, including over-range references. New target fitting uses first 45%, selection next 25% (guarded edges), later diagnostics final 30%. Same geometry is not independent take identity evidence; repeated later windows not fresh holdout. Offline source-only conditioned MIMO FIR, multiscale gain regression, bounded broad EQ, stereo calibration, blends and peak-only shaping. No reference samples in runtime. Compared R143 retained audition PCM24 reconstructed to nominal gain; scores reproduce within 0.000004.

| Stage | Prior | Lowest trial | Retained |
|---|---:|---:|---:|
| Passionate main | 4.340365 dry | 0.949143 | 1.086734 |
| Passionate flangus | 8.013753 dry | 1.300045 | 1.562746 |
| Passionate full | 8.207227 dry | 1.410280 | 1.410280 |
| Lonely main | 1.079522 | 1.019198 | 1.079522 |
| Lonely chorus/flangus | 0.992858 | 0.988795 | 0.992858 |
| Lonely full | 1.550811 | 1.026597 | 1.550811 |
| Poor main | 1.806599 | 1.145940 | 1.806599 |
| SUWOO main | 1.587728 | 1.084058 | 1.587728 |
| SUWOO flangus | 1.780458 | 1.253060 | 1.256541 |
| SUWOO full | 1.519564 | 0.927892 | 1.519564 |

Four newly retained research stage outputs exactly replayed from original dry with zero sample difference; +6 dB stress peaks respectively Passionate main -1.200000, flangus -1.198839, full -3.820034, SUWOO flangus -2.688540 dBTP. Component gates prevent promotion of lower aggregate trials; especially crest on Passionate main and SUWOO full, tone on Poor, development/generalization on other trials. Lonely chorus already below one; three lowest numerical trials below one, not all eligible. Stage outputs independently fitted, not one unified realtime rack. No listening approval.

Six modern R132 frozen native styles reproduced on five sources; max descriptor baseline error 1.7853e-5. Five to seven native parameter alternatives per style including baseline, selected using original earlier regions. Adynify existing optional R133 drive variant passes research gates, tone 5.515872 -> 5.468627, envelope 1.723923 -> 1.506923, width 1.426398 -> 1.314416, worst +6 dB peak -2.491302. This verifies Codex's existing challenger, not newly invented improvement. Young Thug trial width 2.500284 -> 0.870952 but tone 4.942265 -> 5.197402: reject. Take 2 trial tone 3.871524 -> 3.837436, width 2.766594 -> 2.168453, envelope 1.716366 -> 1.795264: fails per-source gate. Pray, BabyStayDown, Benjifr select baseline. Different-performance descriptor errors not comparable to paired score. Myers full and Nobody full exact saved-score reproduction 1.117628 and 1.985705, new source-only trials 3.822810 and 5.304591 rejected. No historical downgrade.

Private unified HTML: 49 playable groups (10 new, 39 available older), 176 track slots, 126 unique hash-verified PCM24 FLAC audition assets. All groups share integrated RMS level with >=1.95 dB estimated peak headroom; excerpts <=8 seconds, source timeline for same-take, separate reference clock for different performances. 76 remaining catalog stages explicitly unavailable for comparison in current pack restoration. Three available owner-approved anchors preserved. Blind letter controls, seek, loop, group search, feedback download. Actual Chromium representative audio decode, same-take switching, cross-performance reset, vote/clear/export, desktop/mobile no-overflow passed. Direct file and localhost navigation blocked by administrator policy; extracted exact template with full manifest and representative audio tested, not full standalone navigation. Full HTML 151620662 bytes SHA-256 067880a5b679778c289a877bbe08c6c72c53af0bbe0c6761ac361ca2fb42a29f. Compact new-vocal HTML 45138561 bytes. Private checkpoint SHA-256 a40e45651e143b2c6c6316dd42c73f272e2535846f87b82e34b03eccc62ff8e8 includes reports, scripts, frozen kernels and four retained full renders, not a standalone dependency kit. Private artifacts remain outside Git.

Next: reduce crest mismatch without sacrificing envelope/tone, identify longer wet and ducked parallel paths, recover missing current candidates rather than optimizing superseded versions, actual independent vocal tests, native/VST3 integration, host testing.