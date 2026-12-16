# R1.13 — transient character, room coordinates and native seed policy

Recovered R1.12 private checkpoint SHA256 0e88460ccd5831f191078e5fa3459d101c672bdba1c93e2749aaae0ae07b8fa1; verified all 35 original audio hashes, Quick4 recovery manifest and QA V3 archive. Native renderer SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685. Actual native processor renders; predeclared training windows and canonical score unchanged. No fitted preset supplied to scratch search. Preserve all prior approved states.

Character-refinement source commit 63c84e735d22f5691346346660ae56d7225f8f6d. Fit reference crest using bounded linked peak-dependent transfer moments at two active-peak percentiles. Only propose native envelope node coefficients, never use proxy audio for scoring. Native room wet, decay and size coordinates within same tournament. Preserve existing budget 40 scratch, 22 current. 36 focused Python tests passed; exact source blob hashes checked.

| Vocal | Established research | Current trial | Fresh one-shot | Retained research |
|---|---:|---:|---:|---:|
| Hop Out | .331275 | .320279 | .331275 | .320279 |
| Overtime | .341836 | .341836 | .357709 | .341836 |
| Speakerz | .488479 | .488479 | .491757 | .488479 |
| SUWOO | .410124 | .417655 | .379921 | .379921 |
| Deep Voice | 1.659361 | 1.561792 | 1.659361 | 1.561792 |

Speakerz uses the lower recoverable R1.12 current trial .488479 rather than the previously retained .488564 (difference <.001); this is a stricter research comparison, not a production replacement. 297 actual paired native training renders. One fresh run beats both locked and separately refined current; two separate current improvements. SUWOO selects transient-95. Three improved research bests; zero retained research regressions. Hop Out, Overtime, Speakerz and Deep Voice scratch reproduce earlier scratch scores. Other 15 paired voices not retested.

Repeat/stress verification: all three winners repeat sample-for-sample and have identical reported nominal/stress latency. Hop Out current LU -.009, nominal/stress -3.0178/-1.1544 dBTP (16x estimate), chronology and stereo pass. SUWOO scratch LU +.014, +4.9919/+7.1318 dBTP, chronology and stereo fail. Deep Voice current LU +.517, -4.4130/+.6534 dBTP, chronology fails, stereo passes. No independent qualification or production promotion.

Style screen, seven available processed references, two different dry performances (Onoma, Without You). Archive clip payload hashes verified. Fit first 60% only, measure reserved last 40%. 78 actual native training renders. Descriptor scores (different from paired canonical score):
| Style | Onoma old/new | Without You old/new | Outcome |
|---|---|---|---|
| Benjifr | 2.6221 / 2.2714 | 3.8416 / 2.7683 | improved both |
| Adynify | 2.2234 / 2.0676 | 3.8036 / 3.6315 | diagnostic earlier baseline only |
| Deuce | 8.2250 / 8.0400 | 7.6666 / 8.9019 | rejected |
| Young Thug | 2.8768 / 2.5251 | 4.3460 / 4.3950 | rejected |
| Alchemist | 3.0571 / 3.0571 | 3.3251 / 3.3251 | unchanged |
| Luh Pray | 2.3690 / 2.3690 | 4.4391 / 4.4391 | unchanged |
| BabyStayDown | 3.7931 / 3.7931 | 5.7005 / 5.7005 | diagnostic earlier baseline only |

Adynify/BabyStayDown exact later retained package hashes unavailable; use R1.5 exact packages for diagnostic comparison only. Take2 original target missing; no invented comparison. Preserve all prior preferred states.

Performance commit 97f4228e744e953d5282e01e0c19ba0cd4ade897: bounded 256-window RMS extraction batches, unchanged per-window reduction/dtype/scalar sqrt/floor. Exact equality of all extracted features in 20 archived comparison runs and 30 synthetic cases (32–192 kHz, float32/64, short/normal). Median extractor CPU 60.8612 -> 52.8174 ms (~13.2% lower) on local benchmark. Original metric used for paired experiment. Not a measured end-to-end speedup. Public regression test staged; equivalent local extracted-feature checks passed, not a full repo suite.

Live Match source-level integration: SkellCore f2b6173756302789bd7bd23cd0d1b07bc64c1624 adds fixed-size two-survivor seed policy, standalone C++17 test compiled -Wall -Wextra -Werror and passed five cases. Skell Preset 2f46b8abb2a8056cb5bf4efd3bea2125fd39fd15 adds byte-identical helper and opt-in SKELL_LIVE_MATCH_EXPERIMENTAL_SEED_TOURNAMENT consumer. Reuses previously measured seed in existing alternative modulation budget; default behavior unchanged. Current native scorer differs from research engine. No exact-head plugin build, no opt-in consumer verification, no full unification or release claim.

Private HTML SHA256 e423cd850f537a9c542e03f42692a712f0c3bc812b1345599d0ccb5846b8e2a8, 12 groups, 55 tracks, 44 unique FLAC payloads. Shared per-group attenuation, exact decoded quantized audio verified, JS syntax checked; browser interaction unverified. Private ZIP SHA256 6f881cd64eccebb52ddaa6abcf59fa7942e5855973ef5022d3b409fb0fc0c208, integrity passed, all 20 locked benchmark packages, frozen candidates, receipts, style diagnostics, replay scripts and metric microbenchmark. No private audio or fitted coefficients committed. No running jobs at handoff. Remaining objectives Hop Out/Overtime <.300, Speakerz <.400, Deep Voice <.800, remaining styles, full native search parity and independent qualification.
