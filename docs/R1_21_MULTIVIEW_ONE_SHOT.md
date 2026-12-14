# R1.21 — independent multiview M/S tone proposals in one-shot matching

Owner direction: complete-Main neutral-start matching, beat the retained
benchmarks; stop gate research and leave the established gate policy intact.
Recovered R1.20 checkpoint SHA256 c584991f1173e1b9fff8410bb930ca3c29b8e03a6d8f2ddef1709072574005bf;
pinned native R213 renderer SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685;
Quick4 Dec 7 recovery manifest 10/10 passed. R1.20 CI 49244627831 passed.

New stationary minimum-phase independent mid and side spectral proposals
jointly fit canonical band powers, width and supported M/S band shapes in
the whole training region and its chronological subregions. Bounded
regularization and unsupported-bin masking; the analysis does not render
proxy audio or synthesize a new stereo channel. Every candidate is scored
using the actual native processor, canonical metric and existing train
windows. The experimental option is false by default. Existing structure
families and gate helper remain unchanged. No retained package or holdout
audio supplied to the search. Campaign used the equivalent separate
one_shot_multiview research script, preserved in the private checkpoint;
public opt-in integration tested locally. No default algorithm replacement.

| Vocal | Locked benchmark | R1.20 one-shot (if available) | R1.21 one-shot |
|---|---:|---:|---:|
| Deep Voice | 1.540839 | 1.365538 | 1.314387 |
| Distortion | 1.268007 | 1.516612 | 1.155596 |
| Club Angelic | 1.760845 | 1.347919 | 1.599211 |
| Muffle | 1.465306 | — | 1.599127 |
| Plan | 1.134527 | 1.594023 | 1.151943 |
| Overtime | 0.341836 | 0.439802 | 0.563409 |

280 native training renders across six cold starts, 48 maximum per voice.
All six repeat sample-exact with equal nominal/stress latency. Deep Voice and
Distortion pass existing stereo and nominal/stress peak safeguards but fail
chronological component nonregression. Deep Voice canonical scores improved
on development 1.803273 -> 1.471960 and late 1.998128 -> 1.910744; training
1.308936 -> 1.381237 regressed and width/dynamics components also regress.
Whole crest error 1.907567 -> .064123 dB; band .750718 -> .532779 dB;
envelope 3.100472 -> 2.956738 dB. Distortion does not beat prior R1.18
refinement 1.125097. Club Angelic is worse than R1.20; Plan still misses
the retained benchmark; Overtime and Muffle regress. No qualified new
one-shot winner, no independent-take qualification. Preserve all existing
stronger research and approved presets. Do not relax gates.

34 focused local tests passed, including five new tests. Three source/test
blob hashes match locally tested files; exact-head CI separate. No processor,
gate, canonical metric or factory bank change. Private checkpoint SHA256
1e4f4e4cfebf5c8cc049137696e52c203a0ff22517b200ddcfed93e561541518;
lab SHA256 262d09d32fa3cea6bb50b779108d443c4850b5ed38372597a8e951e7db230c90,
six groups/23 FLAC payloads verified against quantized PCM, JS syntax passed,
browser interaction untested. No local jobs running. No private data in Git.
Next: preserve independent M/S fitting as a competing option, not a universal
replacement; address source-dependent dynamics and effect-order selection.
