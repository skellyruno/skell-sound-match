# R1.9 — spectral balance, gain staging and adaptive gate benchmark

Owner's dual-track policy remains active. Recover exact R1.8 package hashes and lock the lower experimental current-preset benchmark from R1.8 versus its earlier current anchor. No change to approved production packages. Previous scratch results are informational only. Recovered all 35 original WAV hashes underlying 20 paired profiles, Quick4 recovery kit checksums and QA V3 archive hash. R213 native renderer SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685. All score measurements use actual native processor and unchanged historical metric.

New bounded seven-band spectral balance and side-level proposal, root gain staging before new downstream dynamics, and aligned training-only gate evidence. Alternate two spectral and temporal passes, fitting and ranking only on predeclared training intervals. New scratch models begin from neutral with no prior fitted package; current-preset scores are read for reporting only, not scratch selection. Adaptive-gate retry uses shorter 2049-tap variants derived from the fresh 4097-tap fit, adaptive thresholds and three refinement passes. The in-place compact search scales only the last nontrivial curve/envelope coefficients or timing within existing bounds, avoiding additional slots. Thirteen new analysis/parameter regression tests passed, exact Git blob hashes matched the tested source. No new native binary or live optimizer integration.

| Profile | Locked R1.8 current | R1.9 current trial | R1.9 fresh trial(s) |
|---|---:|---:|---:|
| UP | .306276 | .306276 | not run |
| Hop Out | .343472 | .334327 | .367141, .339663 adaptive retry |
| Zaam | .324851 | .324851 | not run |
| Myers | .490927 | .486367 | not run |
| Overtime | .494191 | .472434 | .415794 |
| Nobody | .556384 | .552489 | 1.399905 adaptive retry |
| Passionate | .536522 | .540872 | .591187 |
| Lonely | .534296 | .575832 | .854772 |
| Free | .493478 | .493478 | not run |
| Poor | .693143 | not run | not run |
| Speakerz | .663788 | .599588 | .530509 |
| SUWOO | .583062 | .517817 | .735507 |
| Wait | 1.258580 | 1.265677 | not run |
| Plan | 1.134527 | 1.145647 | not run |
| Muffle | 1.465306 | not run | not run |
| Distortion | 1.268007 | 1.274294 | not run |
| Skellian | 1.600620 | not run | not run |
| Club Angelic | 1.760845 | not run | not run |
| Myers Angelic | 1.877277 | not run | not run |
| Deep Voice | 1.811286 | not run | not run |

351 actual native training renders across 22 paired experiments (14 current, eight fresh attempts on seven distinct voices), no candidate errors. Six current scores lower than locked benchmark by >.001. Three fresh attempts beat locked R1.8 benchmark, two also beat the new R1.9 current challenger (Overtime and Speakerz). Hop Out's .339663 adaptive retry beats .343472 but misses .334327; this is not a win against the newly improved current. Three fresh attempts below .500, corresponding to two distinct voices (Hop Out and Overtime); old historical automatic results remain separately protected. Speakerz .530509 also beats previous .535349 extended result. No automatic promotion. Fifteen of the 22 paired outputs exceed nominal full scale (4x estimate). Preserve all prior better versions.

Seven selected native rerenders repeat exactly, with equal latency under stress. Overtime scratch .415794 LU delta +.300, 16x estimated nominal/stress +.156/+6.987 dBTP; Speakerz scratch .530509 LU delta +.071, +.481/+4.387 dBTP; Hop Out retry .339663 LU delta +.010, -2.954/-.956 dBTP; all three fail strict chronology/stereo and existing peak or stress qualification. Hop Out current .334327 nominal/stress -2.725/-2.328 dBTP but chronology/stereo fail. No independent new pair, no production approval. Compact current results are experiments, not verified releases.

Three different-performance style experiments (Deuce, Alchemist, Young Thug) used hash-verified R1.7 style references and both Onoma/Without You archived excerpts. Fit on first 60%, reserve last 40%. Deuce and Alchemist did not select any improved candidate; Young Thug's candidate regressed both reserved descriptors (2.8768->2.8877; 4.3460->4.4172). Retain previous states. Other five styles unchanged; Take2 target unresolved.

Outside research reviewed: differentiable black-box/gray-box nonlinear audio effects modeling (Frontiers 2025, DOI 10.3389/frsip.2025.1580395), DiffVox vocal-effects modeling (DAFx 2025), reverse engineering recording mixes with differentiable DSP (PMID 34340521). These motivate hybrid identification and native parameter refinement; no third-party neural weights or code incorporated.

Private R1.9 HTML: eight focused comparison groups, 32 distinct FLAC audio payloads, exact decoded quantized PCM checks, JavaScript syntax check passed. Chromium file URL blocked by administrator; alternate page load timed out. Browser interaction not verified. Private ZIP contains 20 locked benchmark packages and 25 receipts, research scripts, exact frozen challengers, ledger and repeat/stress receipts; ZIP integrity passed. HTML SHA256 4b8c86704ee76955cad0367b916786f23cc88e53f46d4723861efcbc558b571e, ZIP SHA256 d10e2226d6945779afa8f3eddbdfd11c63b166722c1ac945f04b0c86a413ae7a. No private audio, model coefficients, package bytes or HTML in Git. No jobs left running. Full native Live Match integration, Windows/FL Studio and independent qualification remain outstanding. Code commit d2f20a2293edeb9f7974c40b20acf24a754cc72c.
