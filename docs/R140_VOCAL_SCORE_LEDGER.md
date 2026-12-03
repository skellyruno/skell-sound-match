# R140 vocal-wide tracking and paired reconstruction

R139 exact-head CI passed (46985336155). Focus on vocal outcomes, not isolated DSP additions. Do not replace any owner-selected preset.

## Latest located baseline ledger (not a new rerender)

| Voice/stage | Paired composite | Source |
|---|---:|---|
| Speakerz main | 0.641528 | R129 |
| Myers main | 0.780287 | R130–132 |
| Hop Out main | 0.878555 | R129 |
| Nobody main | 0.945571 | R130–132 |
| Alchemist main | 1.009385 | R128 challenger |
| Angelic adlib | 1.368296 | R127 challenger |
| Muffle adlib | 2.317067 | R127 |
| Uhhuh base | 2.523653 | R92 |
| Wobbly adlib | 3.709060 | R129 hypothesis; exact C missing |
| Zaam adlib | 3.980 | R125 |
| Deuce | unavailable | protected v2.5; disputed 5.642175 is not its score |
| Myers complete | 1.117628 | R130–132 |
| Nobody complete | 1.985705 | R130–132 |

| Style | Tone | Envelope | Width |
|---|---:|---:|---:|
| Adynify | 5.515872 | 1.723923 | 1.426399 |
| Pray | 4.919572 | 2.127838 | 3.833938 |
| BabyStayDown | 4.748570 | 2.104885 | 2.464714 |
| Young Thug | 4.942265 | 2.172379 | 2.500283 |
| Benjifr | 6.120344 | 3.489197 | 3.597537 |
| Take 2 | 3.871524 | 1.716366 | 2.766599 |

These six rows are retained R132 baselines; R133 optional Adynify drive trial tone/envelope 5.468627/1.506923, width not newly measured. Different-performance errors are not paired composites. Young Thug R133 trial failed +6 dB peak gate. I Guess last located tone 7.784 (R124), Audio Vocals 5.366 (R125), Deep Voice last located historical R27 10.955667 on older metric, no verified current score. KTK isolated vocal missing; Free missing. R132 private catalog records 30 identities/25 families, audio for 29/24. Complete current ledger and private R132/R133 assets not recovered here. No missing score interpreted as zero. Future rounds report old/new errors on same source, same stage and same metric, individual gates and owner status. No percentage similarity claim.

## R140 actual audio experiment

Recovered R14 historical FLAC crops, not new independent recordings. R14 pair audit recorded user-reported likely same take and equal geometry for UP/Myers/Plan/Overtime/Wait; not independent proof. 60% training, 20% selection and 20% later diagnostic (1.06–1.60 seconds), six FIR support/regularization trials per eligible vocal. Source-only four-feature short centered FIR (dry stereo plus input-envelope-conditioned stereo). A linked offline peak protector is a separate downstream stage; initial fixed stress trim worsened level accuracy and was discarded. No reference samples during replay. Use a new experimental diagnostic, not comparable with the above ledger: relative active 20 ms band MAE + 0.35 absolute envelope MAE + 0.08 stereo ratio MAE (floor -80 dB) + 2 normalized waveform residual. Baseline chosen between R14 old/new renders on development only. Nominal and actual +6 dB input rerender peaks measured at 4x. Final gate requires >=0.05 composite improvement, per-component nonregression within 0.1 dB and waveform within 0.005, estimated peak <=-1 dBTP. No new approved winners.

| Historical vocal | Prior excerpt | Trial | Decision |
|---|---:|---:|---|
| UP | 7.198825 | 5.231589 | pass exploratory |
| Myers | 7.016789 | 5.768053 | reject tone/envelope |
| Plan | 14.924763 | 9.429432 | pass exploratory |
| Overtime | 6.913367 | 5.480905 | reject envelope |
| Wait | 12.088765 | 5.826054 | reject envelope |

Myers Angelic and Uhhuh base clips too short; Uhhuh native insufficient active evidence. No modern R132/R133 scores updated. All five trial nominal/stress estimated peaks <= -1 dBTP. UP and Plan private A/B archived. 10 focused module tests passed; cleaned fit/render reproduces the exploratory nominal output exactly on five excerpts. Full suite, Windows/native host, subjective listening, independent validation and latest private baseline rerenders pending. Offline centered FIR is not real-time ready. Quick4 cache ZIP CRC verified, no UI change. No raw audio or fitted coefficients in Git.
