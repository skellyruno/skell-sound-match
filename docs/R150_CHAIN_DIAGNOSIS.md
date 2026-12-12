# R150 — effect-control diagnosis and editable chain proposals

Continue existing draft PR #2 from R149 5806f7d7c17af15e3a2d3e8d6074f2aebb7e4157 (CI 47729990950 passed). Verified latest named Quick4 archive CRC, read restored AGENTS.md, reused verified R133 native Linux renderer (SHA-256 398a719fa2abaeeecfbbb524c4d4f0e6218f227d95b552b4628483cffc23c8e1). No production presets or native DSP changed.

Implement bounded recipe probing of EQ bell gains, compressor reduction slope, de-essing, saturation drive, modulation mix, echo mix, room mix. Preserve other settings and native raw states. This is sensitivity analysis of an existing candidate, NOT unique identification of the original effect, and not unconstrained native recipe validation. Native renderer validates candidate settings. Canonical JSON digest, engine/reference hashes and seed provenance in private editable proposal; not a host plugin state or listening approval. 22 new unit tests; 46 combined focused tests passed.

Six styles; use R149 full-peak-safe research recipes as search seeds except BabyStayDown, which uses retained R145 known-style recipe instead of failed R149 proposal. Evaluate factors .75/1.25 on each of seven control groups, 84 native nominal probes on Overtime prefix. Nominate top three per reference on first selection recording, rerender actual nominal/+6 dB stress on Overtime and Wait prefixes and choose with R149 component gates. Later Damn_Damn diagnostic and separate reference section do not influence initial nomination. All recordings previously used, not independent. Reference-only descriptor errors separate from paired composite. 18 nominated trials evaluated, five selected, two qualify on later diagnostic. Actual complete nominal/stress rerenders of both qualifying recipes on all three sources, 12 full renders. No full-length descriptor validation.

| Reference | Previous descriptor | Trial | Result |
|---|---:|---:|---|
| Adynify | 2.234828 | 2.181107 | EQ 1.25 qualifies |
| Pray | 3.233450 | 3.167344 | RMS regression, reject |
| BabyStayDown | 2.106103 | 2.106103 | No eligible change |
| Young Thug | 1.885524 | 1.898244 | Reject |
| Benjifr | 3.446204 | 3.261750 | Modulation mix 1.25 qualifies |
| Take 2 | 2.253192 | 2.251390 | Reject |

Adynify RMS mismatch .156848 -> .039932 dB, worst full stress -2.462476 dBTP. Benjifr RMS mismatch 7.069093 -> 7.048497 dB, worst full stress -2.554679 dBTP. Large absolute mismatch remains for Benjifr despite better descriptor. Qualification is relative to research seed, not necessarily the best known style (R149 Benjifr seed was weaker than known-style recipe). All six proposal JSON roundtrips reproduced exactly on first selection excerpt; rejected proposals remain in diagnostic report, only two qualifying proposals included in separate qualified file. No automatic promotion.

Private checkpoint SHA-256 93cfd3d044229ec9e2018d2b3601245bb27ba48c6202cf22d8356002471d8713, ZIP CRC passed. Requires original authorized audio and prior restored R148/R149 environment. Private recipes and recording hashes not committed. Next: joint stage refinement beyond scaling, comparison against strongest known-style baseline, song separation model weights, unknown-style calibration, independent recordings, native host export and integration. No new VST3 or listening lab. R147 not recovered.
