# R1.14 — joint dynamics and cross-performance consensus

Recovered R1.13 exact private checkpoint (SHA256 6f881cd64eccebb52ddaa6abcf59fa7942e5855973ef5022d3b409fb0fc0c208), verified all 35 original audio hashes, 10 Quick4 recovery manifest entries, QA V3 archive hash and pinned R213 native renderer SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685. All scored candidates use actual native processor and unchanged canonical metric and original training windows. Neutral search has no prior fitted preset input.

Source commit a3522f50884502797bb44932fad95b3b12725a0c: a joint envelope/crest proposal approximates the existing causal envelope node's 25ms/10ms measurement moments, optimizes six bounded envelope weights and a linked peak-dependent slope together, then evaluates exact native package through the existing two-survivor tournament. Same 40 scratch /22 current render budgets. No proxy PCM is scored. Mixed benchmark results, so final source exposes experimental_joint=False by default; the native campaign used the equivalent enabled path before the opt-in flag was added. Existing R1.13 default search preserved. Cross-performance style consensus uses only distribution evidence, same-direction curve corrections and averaged tonal proposals with no invented stereo widening. 48 focused Python tests passed (including 12 new cases; two test the diagnostic fold-tone helper retained only in private checkpoint). Exact public source blob hashes checked. No native DSP modification or full Live Match integration this pass.

| Vocal | Locked research | Current trial | Fresh scratch | Retained research |
|---|---:|---:|---:|---:|
| Hop Out | .320279 | .319055 | .324092 | .319055 |
| Overtime | .341836 | .341836 | .371662 | .341836 |
| Speakerz | .488479 | .492228 | .498871 | .488479 |
| SUWOO | .379921 | .377524 | .354969 | .354969 |
| Deep Voice | 1.561792 | 1.540839 | 1.659361 | 1.540839 |

310 primary native training renders, 3 improved current trials and one scratch beating both locked and improved current. Three improved retained research benchmarks, zero protected regressions. Hop scratch improves over previous scratch .331275 but misses current. Overtime/Speakerz regressions rejected, Deep Voice scratch unchanged from prior scratch. Additional multi-fold spectral fit with narrower band transitions: 18 native training renders on three locked current packages; Hop .324240, Overtime .349292, Speakerz .492691 all fail locked benchmark. Rejected diagnostic; private scripts/receipts retained, not integrated. No end-to-end speedup claim; primary budget unchanged but actual elapsed time not comparable with previous shared-worker runs. Other 15 paired voices not retested.

Four lower-error paired candidates repeat sample-for-sample and report identical latency under stress. 16x estimated nominal/stress true peak (dBTP): Hop current -3.0160/-1.1531, SUWOO scratch +5.0413/+6.6663, SUWOO current +5.0676/+6.8569, Deep Voice current -4.6458/+.1922. Hop passes chronology/stereo and nominal/stress archived checks. Both SUWOO trials pass chronology/stereo but fail nominal/stress safety. Deep Voice fails chronology, stereo and stress; do not promote. Independent new pairs absent. No production approval.

Seven recoverable style references, 102 native training renders, training first 60%, reserved last 40% of each source and reference. Descriptor score (not paired canonical score):
| Style | Onoma old/new | Without You old/new | Outcome |
|---|---|---|---|
| Benjifr | 2.2714 / 2.2082 | 2.7683 / 2.7200 | both improve |
| Young Thug | 2.8768 / 2.8478 | 4.3460 / 4.1302 | both improve |
| Adynify | 2.0676 / 1.9585 | 3.6315 / 3.6224 | earlier diagnostic baseline only |
| Deuce | 8.2250 / 8.2250 | 7.6666 / 7.6666 | retained |
| Alchemist | 3.0571 / 3.0571 | 3.3251 / 3.3251 | retained |
| Luh Pray | 2.3690 / 2.3690 | 4.4391 / 4.4391 | retained |
| BabyStayDown | 3.7931 / 3.7931 | 5.7005 / 5.7005 | earlier diagnostic baseline only |

Adynify/BabyStayDown later exact retained states still unavailable; do not replace. Take2 original reference missing. Total 430 native training renders including rejected targeted trials and style screen. No change to approved states, no private recordings or fitted coefficients in Git.

Private lab: 12 groups, 55 entries, 45 unique FLAC payloads, exact decoded quantized PCM and JS syntax verified; browser interaction not tested. HTML SHA256 c67f8af1990afa296ad4a2ffd8af2ab5bf1b1478e91f0fd86f756e552d0431b6. Private checkpoint SHA256 d2d79cb4d047910fc57238f2a5ea9f012aba77f402f9168c4512ab3a07719186. ZIP integrity verified; 20 locked packages, all receipts, challengers, replay scripts, targeted diagnostic, repeat/stress results. No jobs running at handoff. Previous opt-in native seed policy unchanged; exact-head plugin build, full native Live Match parity, independent validation and physical FL Studio remain outstanding.
