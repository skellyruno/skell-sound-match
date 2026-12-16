# R1.20 — return to complete-Main one-shot matching

Owner direction: stop isolated gate optimization; reuse the established gate
implementation and policy. The primary objective is fresh automatic one-shot
matching against the strongest retained complete-Main benchmark, not more
isolated-stage scores. Preserve approved and stronger prior presets, and use
the existing chronological, stereo, repeatability, absolute-level and peak
qualification gates. Do not treat an archival lower score as independent
validation or a production win.

## Experiment

New opt-in structural family tournament uses neutral starts only, conventional
coherent/nonlinear roots, the existing gate proposal helper unchanged, and
physical pitch/room/chorus/drive structures. Each selected physical structure
receives native spectral fitting. Reserve a dynamics proposal for the leading
representative of each family before ordinary tournament refinement. Do not
pass a locked package or holdout audio into search. The pinned R213 native
renderer SHA256 is 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685.
R1.19 private checkpoint SHA256 verified; Quick4 Dec 7 recovery 10/10 verified.
R1.19 exact-head CI passed. 48 maximum native renders per voice, including
final calibration; 232 completed native training renders, five voices.

| Vocal | Retained benchmark | R1.20 one-shot |
|---|---:|---:|
| Club Angelic | 1.760845 | 1.347919 |
| Deep Voice | 1.540839 | 1.365538 |
| Distortion | 1.268007 | 1.516612 |
| Overtime | 0.341836 | 0.439802 |
| Plan | 1.134527 | 1.594023 |

Club Angelic and Deep Voice improve prior R1.18 one-shots 1.503359 and
1.406842 respectively, but neither passes chronological or stereo guard.
Overtime misses stronger R1.15 scratch and retained results; Plan and
Distortion regress against retained benchmarks. All five repeat exactly
with identical nominal/stress latency. All fail chronology and stereo
qualification; Club Angelic, Plan and Overtime also fail stressed peaks.
No new qualified one-shot win and no production replacement. No same-take
validation result is independent. New render allocation is not a speedup
claim: previous campaigns used different budgets. No default search change.

35 focused local tests passed including four new tests; source/test Git blob
hashes match tested files. Local tournament is recovered R1.14 source with
R1.16 final-calibration fix; exact current public-head CI is separate. No
production processor or gate change, no private audio or fitted states in Git.
Private checkpoint SHA256 c584991f1173e1b9fff8410bb930ca3c29b8e03a6d8f2ddef1709072574005bf;
listening lab SHA256 9652390772ce84a5792a2b2ba0c07f43e7ab64d02c825aa4cb018f4073903cbf,
five groups/15 verified FLAC payloads; JS syntax passed, browser interaction
untested. No local campaign remains running. Next: improve cold-start native
root discovery, phrase generalization and complete wet/nonlinear modeling;
retain stronger old algorithms until measured improvement.
