# R1.8 — established-preset benchmark and dual-track research

Owner direction: a fresh automatic run must beat the strongest existing current-preset error, not just an earlier one-shot. Separately improve current presets; retain stronger research and approved packages. Full-file measurements must not select coefficients or branches. Read AGENTS.md.

Recovered R1.2/R1.4 current benchmarks, 35 distinct original WAVs for 20 exact pairs, R1.7 checkpoint and verified Quick4 recovery/QA V3 checksums. Renderer SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685; every scored package used actual native processor. Benchmark hashes verified and current baseline rerenders reproduced the stored canonical score within .001. No new binary or release promotion.

Main pass: 231 current-preset and 460 neutral-start native training renders. Native temporal envelope features with robust window-aware fitting, tone/band/curve proposals, larger root model menu; selection exclusively in designated training section, separate final LU calibration. New temporal fitter and guarded fold-selection helper pass 13 regression tests. Coherence-weighted stereo residual proposal passes 11 more. No proxy audio scored. All current and scratch frozen receipts preserve renderer, dry, reference, package hashes and complete score. Old cold-start scores are informational only.

| Profile | Established current | R1.8 current challenger | R1.8 scratch |
|---|---:|---:|---:|
| UP | .306276 | .310959 | .785929 |
| Hop Out | .343472 | .393489 | .514910 |
| Zaam | .469716 | .324851 | 2.277109 |
| Myers | .490927 | .498768 | 1.586073 |
| Overtime | .494191 | .580332 | .503721 |
| Nobody | .556384 | .585500 | .930287 |
| Passionate | .562927 | .536522 | .958135 |
| Lonely | .648320 | .534296 | .567163 |
| Free | .658062 | .493478 | 1.536051 |
| Poor | .693143 | .767174 | .852499 |
| Speakerz | .697140 | .663788 | .585578 |
| SUWOO | .953993 | .583062 | .777460 |
| Wait | 1.258580 | 1.333911 | 1.338004 |
| Plan | 1.346978 | 1.134527 | 2.561162 |
| Muffle | 1.465306 | 1.467304 | 2.511853 |
| Distortion | 1.542546 | 1.268007 | 1.643669 |
| Skellian | 1.663897 | 1.600620 | 1.722582 |
| Club Angelic | 1.871968 | 1.760845 | 1.729002 |
| Myers Angelic | 1.877277 | 2.052523 | 2.188158 |
| Deep Voice | 2.045561 | 1.811286 | 4.559512 |

11/20 current challengers and 4/20 scratch runs beat established scores by >.001. Of main scratch runs, 6/20 below .800, 0/20 below .500; mean absolute LU delta .545. 14/20 improved over previous R1.7 scratch (where available) or R1.5 scratch, informational only. Prior automatic research results remain separately protected, e.g. Hop Out .409 extended/.418 scratch, Speakerz .535 extended, Wait .800103 extended and Zaam 1.548 prior neutral-start continuation. Earlier approved bank not replaced. No automatic promotion of new lower score. Only Passionate among lower current challengers passed both chronological and stereo guards; its nominal peak failed safety. Twelve scratch and ten current candidates exceed nominal full scale (4x estimate). Seven selected candidates exact native rerender passed (current Zaam, Free, Lonely, Passionate; scratch Lonely, Speakerz, SUWOO). No +6 dB stress or independent new take qualification.

Two new retry strategies (90 native training renders combined): fit 72% of training section, use remainder as search-fold veto with component guards and separate fit-fold calibration; current Hop Out and Overtime retained benchmark unchanged, scratch .708132 and .666228 respectively. Coherence-weighted residual correction plus temporal proposals, fresh neutral start: Hop Out .649391, Overtime .655122. Both retries failed established benchmark and worse than R1.8 primary scratch. Reject changes, record failures. Later search fold is not independent validation. No further retries running at handoff.

Private R1.8 checkpoint: 46 receipts, exact frozen package and benchmark hashes checked, ZIP integrity passed; includes full catalog ledger and research scripts requiring prior private checkpoints and renderer. Focused R1.8 HTML: 13 groups, 52 unique FLAC tracks, exact decoded PCM after quantization verified, common group attenuation, JS syntax checked, browser interactions not retested. No private recordings/coefficients/packages/HTML in Git. No new unpaired-style refinement this pass; all prior styles protected and Take2 reference unresolved. Native Live Match integration, independent pairs, exact-head build and FL Studio remain outstanding. Source helper commits ea3ee16992fb11d5f9ca0b80c7f5ca7a4bce507a and 95f94feb52523079541dccd4387e2ac99283cc0b.
