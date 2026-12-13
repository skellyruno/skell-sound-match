# R14 — sound matching, not peak optimization

Owner direction: prioritize actual reference sound. Stop dedicated limiter/peak campaigns. Retain all existing safety, absolute-level, chronological, component and stereo gates as final qualification requirements, not an excuse to optimize peaks instead of sound. No changes to metric, approved presets or native renderer.

Restored prior R9 research and pinned R213 processor (SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685); verified original archive checksums, Quick4 recovery checksums and QA V3 archive hash. Started from the R9 candidates ranked on training only, not R13 peak-focused alternatives. Sound shape proposals fit independent log-smoothed mid/side spectra and causal multiscale envelope features on the archived training prefixes. Native v1 cascade packages implement the proposals; no alternate audio renderer. Tested 36 initial variants, 12 second-stage and 3 further Overtime variants. All 51 native prefix trials returned scores. Each stage's lowest training score was measured on the complete original Main when appropriate; later results did not fit parameters. Repeatedly used archives are not independent validation. Historical best and retained profiles remain unchanged.

| Voice | Starting whole-Main | R14 first challenger | Further challenger | Third challenger |
|---|---:|---:|---:|---:|
| Distortion | 2.577766 | 1.640446 | 1.608225 | — |
| Wait | 1.922716 | 1.646490 | 1.570319 | — |
| Overtime | .581055 | .520959 | .504341 | .496709 |
| Plan | 1.396046 | 1.378864 | 1.457802 | — |
| Myers Angelic | 1.929643 | 1.924081 | — | — |
| Myers | .512650 | .531369 | — | — |
| UP | .334044 | .335720 | — | — |
| Skellian | 1.702194 | 1.728857 | — | — |
| Deep Voice | 2.058347 | 2.267414 | — | — |

Starting points are training-selected archived experiments, not necessarily historical best full-file scores. None passed complete component nonregression versus its starting preset, and multiple failed stereo guards; keep all as research only. The third Overtime variant is below .500 but still fails component and stereo guards. No dedicated peak optimization; full stress/repeat and new-pair validation not run for these challengers. No automatic winner promotion, first-attempt claim, or new production build. Eight synthetic tests passed; reusable generator reproduced all 36 initial rendered packages byte-for-byte. The helpers have not been wired into the generic R13 CLI. Further work should target harmonic/nonlinear coloration, noise and breath response, actual reverb/delay/modulation reconstruction and cold-start accuracy, not more ceiling tuning. Private audio and fitted preset data remain outside Git.
