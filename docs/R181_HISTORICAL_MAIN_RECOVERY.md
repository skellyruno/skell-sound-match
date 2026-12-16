# R181 historical Main recovery and callback measurements

Continue R180; Quick4 recovery kit SHA256 e06e571c43853925a516e2b6220db59e0a99ebe4e343d4bb24c49bf26750a533 reverified locally. All ten historical chain references remain recovered. Six native stage reconstructions stress-safe, five of six reproduce R174/R175 reported score to six decimals; the Lonely Main reconstruction differs and is not promoted.

| Stage | R174/R175 reported | R181 native consumer late score | PDC samples at 44.1 kHz | +6 dB input estimated dBTP |
|---|---:|---:|---:|---:|
| Poor Main | 0.827942 | 0.827942 | 128 | -1.289830 |
| SUWOO Main | 0.956443 | 0.956443 | 64 | -1.350003 |
| Lonely Main | 0.944362 | 0.901666 | 64 | -1.631960 |

No fitting or selection by late score. Original frozen R143 mono 85ms detector basis restored, R146 four linked bands and R151 five M/S bands restored in shared Core. Original output guards alone did not pass SUWOO/Lonely stress. SUWOO fixed documented R174 trim -0.978512 dB; Lonely fixed -1.25 dB trim chosen for peak margin before evaluating late. Lonely late scalar is below historical 0.918799, but not proof of exact reconstruction, independent validation or component/loudness nonregression. SUWOO training crest error 7.131447 dB; Poor late absolute gain mismatch 5.836873 dB. Do not promote. The original R175 source and exact package bytes are missing. Causal Passionate Full finishing and Flangus refinement unchanged in this pass.

[Core f8a51cb](https://github.com/skellyruno/skellcore-vst-template/commit/f8a51cb8dc007bf61241580b0799561e6cc9a9ce) and [Preset be61d41](https://github.com/skellyruno/skell-preset-vst/commit/be61d4163bac2d3ecc0f2ec47ab596816e78616a) exact tested source hashes matched, drafts preserved. R180 Core Windows and portable CI succeeded, Sound Match Python succeeded; Preset Windows build failed C2220 on C4458/4459/4457 shadowed locals in HistoricalMatrixIR. R181 renames the offending identifiers without arithmetic changes. New Windows build remains unverified. Local direct actual nativeMatch JUCE-core decoder/consumer bridge rebuilt; renderer SHA256 50df483f9992f577cbef7f796fcae57c5fb6ae4bc52c7a0ff76a73adc44c03ba. Reverified all three full original recordings, nominal/+6dB stress. Each 127 vs 512 block exact; 18 six-rate short synthetic comparisons exact, six prior native packages bit-exact on one-second input. Six-rate native detector finite, independent oracle at 44.1k, band unity/analytic common gain, reset/invalid parameters/allocation and UBSan passed. Initial test incorrectly expected identity after nonnative rate IR resampling; restricted independent analytic oracle to native rate and retained finite checks at all rates. No full processor/host state or FL Studio testing.

Four actual native instances (SUWOO Main, Lonely Main, Poor Main, Passionate Full), sequential callbacks, 10 seconds synthetic audio per configuration, isolated Linux container without full DAW:
| Rate | Block | Misses / callbacks | P99 ms | Maximum ms |
|---:|---:|---:|---:|---:|
| 44100 | 64 | 40/6891 | 0.840755 | 4.561897 |
| 44100 | 512 | 0/862 | 4.627855 | 5.500637 |
| 96000 | 64 | 139/15000 | 0.650904 | 4.630278 |
| 96000 | 512 | 11/1875 | 4.591731 | 7.967842 |
These short tests establish deadline misses, not sustained real-time qualification or attributable per-stage CPU speedup.

Private incremental ZIP Skell_Sound_Match_R181_private_incremental_checkpoint.zip, 760802 bytes, 29 members, SHA256 b440e2e298f8cf2b109073c34b9028083480a9221853740000560ff0a83343bb, verified CRC and all payload hashes. Requires R179/R180 private archives and exact R171 source cache; selected packages, native binary, scripts, source/test/logs. No private recipe coefficients or recordings in Git. No approved presets or factory bank changes. Next restore four wet stages (Lonely Chorus/Full: serial FIR and sparse delay; SUWOO Flangus/Full: exact modulation clock, sparse delay and legacy finish), causal Passionate Full and Flangus, then genuine independent matching improvement toward .500. No new fitting of weaker root models.
