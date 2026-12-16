# R146 — extended vocal matching pass

Continued the existing draft PR #2 from R145, whose exact-head CI passed (47605818885). Reused the verified private restoration and source-only replay chain. No owner-approved or production preset modified. The Quick4 offline cache was reused; this was audio research, not a UI change.

## Paired diagnostics
All ten R145 baseline scores reproduced before searching. Four passes: 530 broadband EQ/dynamics trials, 225 transient-preserving blend trials, 360 complementary four-band gain/dynamics trials, and 312 loudness-aligned peak-guarded finishing trials. Settings selected from the original training/development regions, followed by actual full-source nominal and +6 dB input renders. The later diagnostics are repeated, not independent held-out performances. The fitted processing uses only source/parent audio at replay, no target audio. Complementary filters and all dynamic corrections are offline implementations; realtime suitability has not been established.

| Stage | R145 retained | R146 retained |
|---|---:|---:|
| Passionate main | 1.086734 | 0.747436 |
| Passionate flangus | 1.562746 | 1.562746 |
| Passionate full | 1.410280 | 1.207521 |
| Lonely main | 1.060143 | 0.961249 |
| Lonely chorus/flangus | 0.992858 | 0.992858 |
| Lonely full | 1.354658 | 1.222955 |
| Poor main | 0.944041 | 0.829847 |
| SUWOO main | 1.259195 | 0.956448 |
| SUWOO flangus | 1.256541 | 1.121484 |
| SUWOO full | 1.317749 | 1.153624 |

Eight stage improvements; mean 1.2244945 -> 1.0756168 (-12.1583%). All four new main stages and five of ten total below one. Eight newly retained full renders reproduce exactly (zero maximum sample difference). All ten retained full-source nominal and +6 dB stress runs passed estimated -1 dBTP ceiling; worst stress -1.189760 dBTP. Final cumulative component regression audit caught SUWOO full 1.069526: width error 0.349885 -> 0.757707 exceeds cumulative 0.3 dB tolerance relative to R145. Retain earlier qualified 1.153624 blend (width increase 0.113 dB), archive the band experiment. This prevents tolerance stacking across successive passes. Other rejected low-score experiments include Passionate main 0.713505, SUWOO main 0.912165, Passionate flangus 1.384189. Keep them separate from selected outputs.

## Six native modern styles
126 completed native parameter evaluations (21 per style including baseline) using the existing R133 native Linux chain. Use R145 retained Adynify and BabyStayDown recipes, previous frozen baselines for other styles. Actual renders on five known recordings per selected recipe; no independent new vocal validation. Distinct cross-performance tone/envelope/width descriptors, not paired composites. Only Adynify qualified: tone 5.305327 -> 4.862674; envelope 1.396730 -> 1.347903; width 1.327265 -> 1.297521; side 4.133699 -> 4.152993 (small within-tolerance regression); worst stress -6.772053 dBTP. Other five retain existing recipes after per-source/component checks. Take 2 trial tone 3.625642 from 3.871524; BabyStayDown trial 4.419563 from 4.622193; Young Thug width trial 1.109792 from 2.500284 with tone regression. Not promoted.

Total 1,553 completed search evaluations across the ten paired stages and six styles. Eight changed paired stages plus one native style qualify as research candidates; no owner listening decision. No new HTML sent before the requested further refinement. Private incremental checkpoint has scripts, recipes, receipts, eight retained stage renders, five Adynify renders; requires prior restoration and R144/R145 checkpoints. SHA-256 f4e65820bc6eb0ab6b52e145cbf03424388f30e03073b46bf4bf6dd16e2eeb80; ZIP CRC verified. Raw vocal audio, private fits and renders remain outside Git. The remaining older catalog (76 previously unavailable comparisons), independent validation, Windows VST3 integration and FL Studio host tests remain outstanding. Next focus: wet-stage modulation, room/dub tails, peak and width preservation, and broader cross-source native validation. Do not claim that every vocal is below one.
