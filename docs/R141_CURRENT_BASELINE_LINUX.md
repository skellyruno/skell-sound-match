# R141: restored current vocal baseline, Linux native replay

Use the modular private release source snapshot 4dff36dca397d0c0944d7e085340f91f911f4d2c, not the historical R14/R27 audio used by R134–R140. Continue on existing draft PR #2; latest branch at start 458701cc555b4a04e2d43443073367d32ffbe9a2 documents the modular release.

Built the recovered R133 consumer chain and its actual private modulation and room dependencies with Linux GCC. `bash tools/build_restored_native_style_linux.sh RESTORED_ROOT PRIVATE_OUTPUT.so` produced byte-identical output to the initial local build (SHA-256 398a719fa2abaeeecfbbb524c4d4f0e6218f227d95b552b4628483cffc23c8e1). This build utility does not supply private dependencies; restore and verify them first. No production code, preset or ABI changed.

Thirty R132 frozen style/source combinations rendered freshly from verified dry files, input-only prefix calibration, actual R133 native chain, 127-frame blocks, compensated 20-sample latency. Actual +6 dB input rerenders for all thirty. All thirty original later-descriptor records reproduce within 3.434e-5 (tolerance 1e-3). Maximum amplitude difference 9.686e-7 versus saved PCM24 except final 128 frames; max relative RMS 2.831e-6. Worst stress peak -2.257567 dBTP estimated 4x. This is Linux port agreement, not exact PCM24 identity, independent validation or host testing.

| Frozen style | Mean tone | Mean envelope | Mean width |
|---|---:|---:|---:|
| Adynify | 5.515872 | 1.723923 | 1.426398 |
| Pray | 4.919573 | 2.127839 | 3.833939 |
| BabyStayDown | 4.748571 | 2.104886 | 2.464715 |
| Young Thug | 4.942265 | 2.172380 | 2.500284 |
| Benjifr | 6.120345 | 3.489196 | 3.597537 |
| Take 2 | 3.871524 | 1.716366 | 2.766594 |

Optional R133 Adynify trial not rerendered in this pass; retained separately. No new best candidate assertion.

Young Thug: use R133 selected +3 dB direct input candidate, reduce output trim by 1.5 dB to address the previously known Overtime stress failure (-0.333 dBTP). Rebuild from original dry and score same R133 later windows on five recordings. All five stress renders now <= -1 dBTP, worst -1.832992. Mean tone 4.942266 -> 4.834116; envelope 2.172380 -> 1.925902; side tone 4.947403 -> 5.079362; global-side error 2.525331 -> 2.672263; width 2.500284 -> 2.839295. Tone improves on all five, envelope on four, width regresses on four. Reject promotion: safety fixed for this experimental variant, stereo tradeoff remains. R132 frozen preset and R121 approved anchor unchanged. Previously inspected sources and known failure informed this trial; not independent validation. Private detailed receipts/recipes remain outside Git.

Quick4 existing cached archive CRC passed but does not match this release's pinned checksum; not used for UI. No UI edits, VST3, FL host tests, sustained multi-instance tests or new listening approvals. New preset intake requires separately identified dry/processed pairs and owner-supplied assets. Compare only like metrics and stages.