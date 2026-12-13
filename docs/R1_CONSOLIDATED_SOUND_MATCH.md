# R1 consolidated sound-matching research (2026-12-13)

Active visible milestone R1, predecessor R14 f628f31fb2a4d1cf9b4abb05bbe0cac6e7f2694b. This is a listening/research consolidation, not production approval. Preserve all historical commits, archived metrics, original recordings and approved/frozen states. Stop dedicated peak campaigns; sound matching is the objective. Existing qualification gates remain unchanged.

Recovered all 21 documented exact dry/reference pairs from original private archives (including the formerly missing Speakerz, Free, Nobody, Club, Passionate, Poor, Lonely, SUWOO, and Hop Out material). Checked hashes against R1 pair bindings. Reused verified Quick4 recovery kit and QA V3, R213 native preview renderer SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685. No new native binary built.

Native research: R14 shape/envelope proposals plus robust level-dependent dynamics curves and regularized phase-coherent stereo residual corrections. 187 successful training evaluations including 123 new proposals across the 21 paired profiles. Training-ranked candidates only for full evaluation; retrospectively consolidated the best measured archival listening versions, NOT a promotion or an untouched holdout. Eight synthetic regression tests passed for the new extracted helper. The new helper is not yet wired into the generic first-attempt CLI. All 12 improvements are experimental.

| Voice | Previous best archived | R1 best archived |
|---|---:|---:|
| UP | .334044 | .308261 |
| Hop Out | .343472 | .343472 |
| Zaam | 1.491627 | .469716 |
| Overtime | .496709 | .494191 |
| Myers | .512650 | .512650 |
| Passionate | .562927 | .562927 |
| Free | .658062 | .658062 |
| Lonely | .770748 | .681204 |
| Poor | .693143 | .693143 |
| Speakerz | .697139 | .697139 |
| Nobody | .894391 | .796248 |
| SUWOO | 1.018744 | .975167 |
| Club Gate | 1.654513 | 1.207101 |
| Plan | 1.378864 | 1.378864 |
| Wait | 1.570319 | 1.452427 |
| Muffle | 1.474551 | 1.474551 |
| Distortion | 1.608225 | 1.549789 |
| Skellian | 1.702194 | 1.691424 |
| Myers Angelic | 1.877277 | 1.877277 |
| Club Angelic | 2.078391 | 1.905968 |
| Deep Voice | 2.058347 | 2.045561 |

12 improved, nine retained stronger previous research results, four below .500 and eleven below .800. The eight remaining profiles (Deuce, Alchemist, Adynify, BabyStayDown, Benjifr, Luh Pray, Take2, Young Thug) were rendered on a shared dry vocal without verified corresponding Main; no match score or improvement claim.

Private handoff: Skell_Sound_Match_R1_Listening_Lab.html (29 entries, 91 embedded MP3 full tracks, shared attenuation preserving relative levels; optional RMS audition mode), Skell_Sound_Match_R1_Private_Checkpoint.zip (active research packages, distinct retained states, receipts). All 91 encoded clips verified frame count via FFmpeg and payload hashes. File navigation blocked by environment; full-catalog Chromium tests timed out. Targeted Chromium test with actual selected payloads passed 29-entry DOM, synchronized switch and dry-only playback, vocal reset, mobile width; desktop/mobile captures inspected. Remaining browser features not fully exercised. No original audio, model coefficients, private packages or listening HTML in Git. No old Library files or repository dependency files deleted; current handoff excludes stale builds and duplicate trial audio. No new independent validation, first-attempt success, complete stress/repeat qualification or production promotion; no remote CI evidence. Preserve draft PR #2.
