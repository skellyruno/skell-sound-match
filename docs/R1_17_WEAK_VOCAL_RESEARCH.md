# R1.17 — weak-vocal cascade and anchor-aware selection research

Preserve all existing benchmark winners. The public R1.16 exact-head Python workflow 49232319505 completed successfully before this campaign. Reused the recovered R1.14 checkpoint (SHA256 d2d79cb4d047910fc57238f2a5ea9f012aba77f402f9168c4512ab3a07719186), Quick4 Dec 7 recovery (all 10 manifest entries passed), and actual R213 native renderer (SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685). The R1.15 private checkpoint is still unavailable; no stronger prior research states are replaced. Initial missing Club source hashes were resolved from the original Club archive and matched exactly.

## Scope and results

Training-only coordinated shrinkage of existing native curve/envelope/band corrections, then existing fold-tone, stereo-tone and transient proposals: 118 native training renders across all eight weak voices. A second anchor-aware selection experiment used 64 native training renders across four voices, including final exact rerenders. It tracks the best training-eligible candidate independently of the exploration champion. No holdout coefficients, no alternate renderer, no production DSP or canonical score change, no new peak-optimization campaign. All results remain archival same-take research, not independent validation.

| Voice | Retained | Cascade trial | Guarded trial |
|---|---:|---:|---:|
| Wait | 1.258580 | 1.110861 | 1.258580 |
| Plan | 1.134527 | 1.042121 | 0.985227 |
| Club Angelic | 1.760845 | 1.594730 | — |
| Deep Voice | 1.540839 | 1.569997 | 1.561293 |
| Distortion | 1.268007 | 1.430066 | — |
| Muffle | 1.465306 | 1.673033 | — |
| Skellian | 1.600620 | 1.670617 | — |
| Myers Angelic | 1.877277 | 2.061497 | 1.877277 |

All changed final candidates failed chronological nonregression; some additionally failed stereo and/or peak safety. Plan guarded 0.985227 failed chronology, stereo and peak safety (+0.921 nominal, +2.401 dBTP stress). Wait cascade failed chronology, stereo and peaks. Club Angelic cascade passed stereo but failed chronology and stress. All ten changed candidates repeated exactly with equal latency across nominal/stress renders. No new qualified preset, no new one-shot win, no promotion. The guarded experiment preserved the locked Wait and Myers Angelic instead of choosing overfitted exploration leaders. Deep Voice still needs a better native model, not more layered corrections.

## Implementation and checks

The two new opt-in research helpers preserve source, topology, existing filter coefficients and canonical metric. Anchor-aware selection uses the same training folds with explicit component tolerances, a .025 internal score tolerance and exact final rerender; it skips post-selection gain mutation rather than silently changing eligible bytes. External qualification is unchanged. No default search or production changes. 24 focused local tests passed against the recovered source with the R1.16 final-calibration method; exact public-head CI is separate. Tests include immutable topology, stage locality, invalid inputs, locked anchor, rejection of scalar-only gains, exact final bytes and invalid-metric survivor rollback. Neither helper is activated by default.

Private research checkpoint SHA256 e158163db7b99477391ba1f19e2d38c1a89b1a48fe59b6484fdf8dfc47dbf577; ZIP integrity checked. Private listening lab SHA256 0615c310872f0826b5abc35593775c9269fc83665b9a6795f9677e06cda68a61: 8 groups, 28 track entries, 26 distinct FLAC payloads, all decoded quantized PCM verified, JS syntax checked, browser interaction untested. No private audio or fitted preset bytes in Git. No jobs running locally. Do not merge unverified changes. Next prioritize actual effect-family reconstruction, direct/wet separation, pitch/formant and phrase-independent wet decay rather than layering additional broadband corrections.
