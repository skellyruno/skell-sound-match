# R167 — historical parity in the actual native consumer

Owner rule: one engine, one optimization, one winning preset. No second candidate audio renderer. R167 adds versioned capabilities in the authoritative shared SkellCore and real Preset decoder, not in a separate reconstruction pipeline.

- Core draft 49954ddbebbb851a99dd80c709c84055539a3c04: optional complementary three-band mid/side finish, independent frequency gains and stereo-linked signal-dependent gain with smoothed attack/release; reuses existing MatchSparseEcho blob 30b1f6f0f60d7ff10e24b1eb989c4dba4429e9ca (bounded up to six filtered stereo taps). No extra PDC.
- Preset draft 787ff200c4f6c93d0f3800621cc0752b79c0b8ec: module59 versioned v2 recipe, v1 preserved, malformed new fields rejected, old builds reject v2. Both local dependency and CI fetch pins updated to the exact Core commit.
- Latest Quick4 recovery and offline SDK checksums verified. Exact Preset base source cache artifact 16134399017, 1ec2599f9be600b4dc4c36936591c3c49dfa4109, SHA256 1e097e32fce2e3260bb6b3a7f99183f5f455721a0fbaba4696054d00a05162d1. Built actual Linux SkellPresetAlchemistRender with verified pinned JUCE/dependencies and exact tested header/decoder overlays. Final renderer SHA256 da49b644521b36359c6cca5b41f5538605a2e30b35faace62e62b0fb5c55a342. Reconfigured final dependency pin; no work needed, identical binary. Full fresh CI/Windows build remains unverified; prior editor/DSP indentation warnings persist.
- 130 actual package evaluations in train-derived finish sweep; 88 sparse matrix/lag proposals fitted from actual processor output; 110 constrained joint/isolated stereo and compressor trials. 328 total (30 repeated baselines), all nominal and +6dB estimated peak/latency gates pass; first two sweeps no qualified replacements, last sweep 9 research challengers selected using train/development and late veto. No candidate rendered or scored by an alternate audio DSP. Reused historical late windows are not independent recordings.
| Stage | R166/R156 native | R167 native research | Historical offline record |
|---|---:|---:|---:|
| Poor main | 1.777491 | retain 1.777491 | 0.829849 |
| Lonely main | 2.364902 | 2.325203 | 0.918799 |
| SUWOO main | 2.207197 | 2.175208 | 0.956448 |
| Passionate main | 1.853399 | 1.811899 | 0.747436 |
| Lonely chorus/flangus | 3.636254 | 3.194217 | 0.992858 |
| SUWOO flangus | 3.153712 | 2.755938 | 1.121485 |
| Passionate flangus | 2.591839 | 2.282496 | 1.562746 |
| Lonely full | 3.776005 | 3.572994 | 0.970705 |
| SUWOO full | 2.748433 | 2.481659 | 1.087014 |
| Passionate full | 2.374312 | 2.172364 | 1.100580 |

Historical metrics are recorded and need same-window confirmation; no historical parity or 0.500 achieved. All six wet winners are isolated stereo corrections; sparse echo integrated but no sparse challenger won. Three small main improvements. Worst selected estimated stress peak -1.293440 dBTP. Ten existing v1 vocal outputs sample-exact vs previous build. All nine selected actual state/live/non-realtime parity and zero PDC. Standalone finish 6 rates, integrated shared chain 5 rates including saturation, allocation/block/reset/finite tests and UBSan pass. Actual malformed schema tests pass, prior binary rejects v2. No sustained DAW CPU, independent take, FL Studio, new catalog bindings, Live Match integration or qualified publication. No production cache changes; keep v1-only cache validation and standalone v2 private candidates until qualified. No private audio or fitted data in Git.

Private continuation checkpoint Skell_Sound_Match_R167_native_first_checkpoint.zip SHA256 f89085c98b6f04db2cda707ab68746e1e74c83343b5870e81d2216df8f014a6c contains two tested binaries, exact source overlays, parameter proposal scripts, actual receipts and R167_HANDOFF.md. Private candidate package ZIP SHA256 ffe63994bb08973f950b0caf1dfe50de3cd3c377860a43fd5dfcfdde907489d6. Reuse these rather than restart. Next: richer causal shared transfer, transient-aware dynamics, actual modulation phase/tail matching, independent validation, timing, and version-qualified delivery.
