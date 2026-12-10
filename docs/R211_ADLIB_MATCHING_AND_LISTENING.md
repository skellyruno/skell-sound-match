# R211 — prioritize vocal matching, not general engineering

Owner direction: focus Sound Match on vocal accuracy, actual rack settings, audible comparisons and complete preset playback; shared performance engineering belongs primarily to Core/Preset. No changes to shipping DSP or bank in this round.

Recovered verified Club and Myers originals and R165/R166/R167/R200 research packages. Actual archived SkellPresetAlchemistRender R167 (receipt: 1ec2599f9be600b4dc4c36936591c3c49dfa4109 plus local overlay, executable SHA256 da49b644521b36359c6cca5b41f5538605a2e30b35faace62e62b0fb5c55a342) rendered every scored proposal at 44.1 kHz. Club tempo 130 from verified FLP, Uhhuh 134 inferred; Uhhuh base excludes formant and delay. Identical original hashes and R166 evaluation windows; prior safety research baselines except Zaam retained R200. No current-head renderer or independent take assertion. The first 84 malformed generated active-slot-count packages were refused by the actual loader; corrected by retaining the original rack size. These failures are archived and excluded from the scored count.

84 corrected initial proposals (80 scored; four 152-sample Uhhuh latency rejects), 36 original-mixer proposals, 19 Muffle dynamics proposals, 53 calibrated actual rerenders. Train/development selection and historical late veto, reused historical windows, not independent. All three retained component-gated candidates reproduced exactly on a new full render.

| Stage | Baseline late | R211 research late | Strict stereo gate |
|---|---:|---:|---|
| Wobbly | 5.068361 | 4.932767 | pass |
| Zaam | 4.613844 | 2.961704 | one development dropout |
| Muffle | 3.625984 | 2.548217 | one training and two development dropouts |
| Uhhuh base | 5.029003 | unchanged | no new candidate |

Zaam improves width error 6.577236 to .557709 dB and crest 4.030251 to 1.205887 dB through stereo separation and gate corrections. Muffle's recovered mixer separation, refined tonal balance and actual room/compressor adjustments reduce width error 5.061038 to .571727 dB and crest 1.668741 to .351399 dB. Muffle's train/development scores from 4.202671/3.559470 to 1.979801/1.658549. Wobbly improved envelope slightly; stronger 4.090101 late alternative failed crest budget and remains rejected. Uhhuh has very quiet development reference and large gain mismatch; do not fake formant using EQ or chase clipping. Both Zaam and Muffle fail canonical R177 stereo dropout gate (no frequency-band descriptor regression); listening candidates only. 16x estimated true-peak nominal/+6dB for Wobbly -6.204825/-2.038160, Zaam -12.157200/-6.157207, Muffle -8.390251/-4.878122 dBTP. Score is not perceptual similarity. No new owner approval.

Private checkpoint Skell_Sound_Match_R211_adlib_matching_checkpoint.zip (235310 bytes, 184 members, SHA256 6a6c7a1413e73bbb00291dc74d9ad71691f6f711b709f7c68e4e00bc33d18d23): ZIP CRC and all payload hashes verified, saved in Library. Separate private listening ZIP with matched-level reference/previous/new samples and exact research packages; original audio and fitted data excluded from Git. Latest R210 Preset Windows CI 48448770128 passed independently; does not qualify these R211 packages on the latest processor. Next focus: correct actual low-energy stereo dropouts, Wobbly envelope/crest, Uhhuh direct dynamics and genuine low-latency formant/spatial processing, then complete wet chains and other older families. Listen and validate latest processor before bank promotion. Keep draft.
