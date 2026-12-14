# R1.4 — recovered reference styles and paired gate audit

Owner requested reusing the available dry vocals instead of leaving profiles unworked solely because their original dry take was unavailable. All prior user preferences, approved presets and Club Gate exclusion preserved. Existing native renderer R213 SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685, original archive SHA256 bindings for all 35 distinct WAVs underlying 20 paired profiles verified. Quick4 recovery internal manifest and QA V3 archive hash checked. No new native binary. Parallel numerical renders, not AI subagents or scheduled jobs.

Seven processed reference excerpts recovered from the private R122 listening archive; archive payload hashes verified. Used the archived Onoma and Without You dry excerpts, not the same performance as the style references. In the first 60% of the source and reference excerpts, proposed bounded gain, independent mid/side spectral shape and (for applicable native style recipes) wet/drive alternatives. Fit one train-selected package and assess reserved excerpt and second dry source; these are reused archival excerpts, not independent reference pairs. The experimental descriptor score is .42 spectral shape MAE + .15 capped side/mid error + .10 crest error + .18 active-envelope distribution error + .15 absolute LUFS error; not the historical aligned Main score. Actual Skell Preset processor rendered every scored package. Preserve the retained package bytes.

| Profile | Previous reserved excerpt | R1.4 reserved excerpt | Previous second dry | R1.4 second dry |
|---|---:|---:|---:|---:|
| Deuce | 4.888 | 4.457 | 5.099 | 4.672 |
| Alchemist | 2.996 | 2.384 | 3.251 | 2.625 |
| Adynify | 3.622 | 1.665 | 4.057 | 2.951 |
| BabyStayDown | 4.222 | 3.066 | 3.954 | 3.543 |
| Benjifr | 5.100 | 2.710 | 4.302 | 2.867 |
| Luh Pray | 4.303 | 2.344 | 3.822 | 3.052 |
| Young Thug | 5.037 | 2.741 | 5.213 | 4.234 |

Take2 rerendered on both dry recordings, with exact prior package and reference checksum recovered from R151; the matching reference audio bytes remain unavailable, so no new match score. Initial long style campaign timed out after six complete results; recovered Young Thug using its already generated calibrated gain/shape packages, four training evaluations and one frozen selection. No promotion or reference-free transfer claim.

## Gate audit

All 20 paired profiles evaluated (44 native gate training trials). Train-only dry-frame threshold evidence from reference quiet/active frames, gentle/deep alternatives and off where appropriate; score/component/active/loudness/leakage training guards preserved. Eight finalists evaluated on whole originals; seven lower whole-Main error:
- Muffle 1.474551 -> 1.465306
- Club Angelic 1.905968 -> 1.871968
- Distortion 1.549789 -> 1.542546
- SUWOO .975167 -> .953993
- Plan 1.378864 -> 1.346978
- Myers .512650 -> .490927
- UP .308261 -> .306276
Poor .693143 -> .726232 rejected. Nobody's previous gate remained stronger; other candidates failed the training guard. Long gate campaign timeout recovered last three cases from prefix receipts and rerenders. All finalists failed at least one chronological or stereo guard. No full stress/repeat qualification or independent take; no changes to approved states.

SkellCore shared C++ policy 60cf62b0ec2a8f8ce6b89dafae5c58324c3000ff compiled and tested standalone at 44.1/48/96/192 kHz, preserving legacy defaults. Preset draft bfb91c6f0f9f1c60993f44a7fd0187254e0ec86e wires gate choice into recipe, scoring, cache identities and rack serialization; full consumer compilation and host parity pending. The archived native research does not validate the new C++ live implementation. No complete optimizer unification or new first-run qualification.

Private R1.4 handoff: 15-group standalone HTML with 81 tracks (74 unique FLAC payloads), exact frame/decoded PCM checks, shared group attenuation, JS syntax check. Browser interaction not retested. Private research ZIP preserves prior and challenger packages separately, 20 gate and eight style receipts. No private audio, package bytes, fitted coefficients or HTML committed. Keep draft PRs; no public release.