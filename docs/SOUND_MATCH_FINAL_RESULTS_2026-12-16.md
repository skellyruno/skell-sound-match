# Sound Match final results · 16 December 2026

[Draft PR #2](https://github.com/skellyruno/skell-sound-match/pull/2) · [Implementation at 08b7f7a](https://github.com/skellyruno/skell-sound-match/commit/08b7f7a8a27e2eab714f509bce8e319b83de05cf) · [Run the offline tools](OFFLINE_VOCAL_MATCH.md)

**Fast Style reduced mean error from 3.879 to 2.368 across the original seven styles.** All 21 comparisons improved against their native inputs. Alchemist on Wait fell from 7.478 to 2.058. Deuce remained the hardest original style. For paired vocals, Plan and Wait finished below 0.700. Six priority targets still exceeded 0.700.

**The 0.200 goal remains open.** These are experimental results on archived recordings. No candidate received listening approval or replaced a retained preset, protected gate or owner selection. Lower scores are better. Style and paired scores measure different things and should be read separately.

## Vocal Styles

Each row averages three recordings with equal weight. Input is the existing native preset render. Phrase adapts gain across phrases and transients. Fast predicts spectral corrections before applying a single stereo filter. Both use the first 60% of the reference for fitting and the remainder for scoring. Plan and Wait use the last 40% of their selected source excerpts. Overtime uses a separate take. The Hop Out reference was trimmed to its active span.

| Original style | Input | Phrase | Fast |
|---|---:|---:|---:|
| Deuce | 6.228 | 4.721 | 4.705 |
| Alchemist | 5.038 | 3.775 | 2.563 |
| Adynify | 3.397 | 1.702 | 1.917 |
| BabyStayDown | 3.663 | 2.178 | 2.164 |
| Benjifr | 2.221 | 1.554 | 1.550 |
| Luh Pray | 3.204 | 1.674 | 1.717 |
| Young Thug | 3.404 | 1.460 | 1.962 |
| Original seven | 3.879 | 2.438 | 2.368 |

### Deuce and Alchemist by recording

| Style | Recording | Input | Phrase | Fast |
|---|---|---:|---:|---:|
| Deuce | Plan | 6.727 | 5.702 | 5.791 |
| Deuce | Wait | 4.971 | 2.403 | 2.096 |
| Deuce | Overtime | 6.988 | 6.059 | 6.228 |
| Alchemist | Plan | 4.219 | 2.769 | 2.924 |
| Alchemist | Wait | 7.478 | 5.883 | 2.058 |
| Alchemist | Overtime | 3.415 | 2.674 | 2.708 |

The training references had side-to-mid levels of approximately −83 dB for Deuce and −108 dB for Alchemist. At those levels small channel differences can dominate the width term. The original style metric was retained. A lower width error alone does not establish an audible improvement.

### Nine additional transfer experiments

These trials applied existing Main and adlib chains to other performances. They remain separate from the seven original styles.

| Source chain | Input | Phrase | Fast |
|---|---:|---:|---:|
| Club Angelic | 3.432 | 2.414 | 2.465 |
| Club Muffle | 3.126 | 2.569 | 2.494 |
| Deep Voice | 2.601 | 1.323 | 1.493 |
| Distortion | 2.566 | 2.214 | 2.454 |
| Hop Main | 4.203 | 1.137 | 1.462 |
| Myers Angelic | 2.706 | 1.886 | 1.966 |
| Myers Main | 1.702 | 1.286 | 1.630 |
| Skellian | 2.086 | 1.176 | 1.148 |
| Speakerz Main | 2.257 | 0.661 | 0.859 |
| All 16 | 3.240 | 1.983 | 2.034 |

Phrase improved 46 of 48 comparisons. Distortion and Myers Main regressed on Overtime.

Fast improved 44 of 48 comparisons. Distortion and Myers Angelic regressed on Overtime. Myers Main regressed on Plan and Overtime.

## Main and adlib comparisons

Historical is the strongest recorded R1.57 benchmark, including stronger experimental results. Replay is the specific chain rendered for this trial. Trial is the whole-recording paired composite. Late compares the same replay and trial on the later section. These examples were selected after comparing multiple methods on reused material, so they do not estimate performance on new microphones or singers.

### Original recordings with peak checks

Voiced uses separate responses for voiced sounds, sibilants and tails. Guarded applies headroom to a fitted residual response. The last two columns are estimated dBTP at normal input and +6 dB input using 4× oversampling.

| Target | Method | Historical | Replay | Trial | Late replay → trial | Normal | +6 dB |
|---|---|---:|---:|---:|---:|---:|---:|
| Wait | voiced | 0.664674 | 0.670045 | 0.580013 | 0.685162 → 0.661338 | -4.48 | -1.35 |
| Plan | voiced | 0.717627 | 0.770332 | 0.684718 | 0.995313 → 0.809725 | -2.39 | -1.35 |
| Distortion | guarded | 0.898798 | 0.898798 | 0.823549 | 1.091799 → 1.048082 | -7.80 | -4.72 |
| Myers Angelic | voiced | 0.905861 | 0.905861 | 0.859603 | 1.509328 → 1.433577 | -5.11 | -1.35 |
| Deep Voice | guarded | 1.215807 | 1.222081 | 1.062333 | 1.819398 → 1.666836 | -6.98 | -5.69 |
| Club Angelic | guarded | 1.272564 | 1.272564 | 1.182538 | 1.928883 → 1.936298 | -5.65 | -1.35 |
| Club Muffle | guarded | 1.383710 | 1.383710 | 1.251607 | 1.876742 → 1.832306 | -8.04 | -6.25 |
| Skellian | guarded | 1.404842 | 1.404842 | 1.394111 | 1.875848 → 1.833982 | -6.59 | -1.35 |

Club Angelic improved overall but regressed on the late section. Myers Angelic had only about 0.36 seconds of audible training material. Skellian improved by just 0.011. All three need more evidence before promotion.

### Remaining catalog and provisional comparisons

An asterisk marks a restored listening copy without verified original container identity. A dash means no stress measurement. Positive dBTP values indicate overload risk. These trials remain excluded from promotion.

| Target | Method | Historical | Replay | Trial | Late replay → trial | Normal | +6 dB |
|---|---|---:|---:|---:|---:|---:|---:|
| Lonely* | tails | 0.534296 | 0.534295 | 0.522264 | 0.786296 → 0.770823 | -0.37 | — |
| Passionate* | tails | 0.536522 | 0.536558 | 0.483455 | 0.633478 → 0.598133 | 0.44 | — |
| Poor* | tails | 0.693143 | 0.693055 | 0.664910 | 0.799240 → 0.807057 | 3.25 | — |
| SUWOO* | metrics | 0.354969 | 0.752513 | 0.611121 | 0.938661 → 0.819550 | 2.19 | 3.85 |
| Speakerz | metrics | 0.406166 | 0.406166 | 0.351171 | 0.609040 → 0.602192 | 0.37 | 3.07 |
| Hop Out | memory | 0.318609 | 0.318609 | 0.310347 | 0.576380 → 0.523979 | -3.26 | — |
| Myers Main | tails | 0.457040 | 0.457040 | 0.430585 | 0.567195 → 0.528446 | 1.81 | — |
| Nobody | tails | 0.453839 | 0.453839 | 0.444912 | 0.691743 → 0.660227 | 1.44 | — |
| Overtime | tails | 0.341836 | 0.341836 | 0.326777 | 0.564939 → 0.560039 | 2.55 | — |
| Up | tails | 0.293559 | 0.293559 | 0.290142 | 0.315209 → 0.319973 | 0.55 | — |
| Club Zaam | memory | 0.323118 | 0.323118 | 0.316429 | 0.140196 → 0.143656 | -14.36 | — |

SUWOO did not beat its historical result. Free retained its 0.463359 benchmark because the processed reference was unavailable. The separate R128 Alchemist Main excerpt went from 1.009412 to 0.705967, with 0.661283 on the entire candidate and 0.808469 on development. That earlier experiment used a different comparison from Alchemist Vocal Styles.

## Speed, verification and limits

| Overtime input | Phrase | Fast | Speedup |
|---|---:|---:|---:|
| Deuce | 1.209 s | 0.475 s | 2.55× |
| Alchemist | 1.211 s | 0.458 s | 2.64× |

The times are medians of three local reference-fit and processing runs per method, excluding native preset rendering and disk I/O. They say nothing about end-to-end plugin speed. The dry-only one-shot experiment remained weaker than the retained chains. The shared search reused one solve for three compatible filter lengths with identical coefficients in the regression test.

Seventeen focused tests passed. To rerun from the repository root in PowerShell with the project dependencies installed, use the following commands.

~~~powershell
$env:PYTHONPATH = "$PWD;$PWD/tools/native_first"
python -m pytest tests/test_response_match.py tools/native_first/test_unified_search.py -q
~~~

The separate offline separator was tested on two complete mixes. The ten component estimates summed to each mix within 0.00000018 peak absolute sample error. This verifies reconstruction only. Vocal roles and instrumental leakage remain unverified against isolated ground truth. Neither separated mix supplied the paired reference scores above.

Private listening audio, fitted parameters and full trial ledgers remain outside the repository. Independent paired recordings, listening approval and host validation are still needed.
