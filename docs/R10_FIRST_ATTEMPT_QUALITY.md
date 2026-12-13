# R10: one automatic run, absolute loudness and safe selection

Owner target: one automatic matching run, below 0.500 on an unseen same-take Main. Internal proposals are allowed within a bounded run; no repeated owner listening rounds. Keep canonical historical score and all frozen/approved profiles unchanged. 0.800 remains a development fallback, not a first-run pass. Suggested separate gates: absolute RMS and integrated loudness differences each at most 1 dB/LU, actual nominal and +6 dB stressed true peaks at most -1 dBTP, existing component/stereo/chronological nonregression, exact repeat. Never score a listening-normalized archive as a raw-level original, select on holdouts, or call a warm start independent.

R10 adds a reusable absolute-level and frequency-dependent mid/side diagnostic, including integrated LUFS, mid/side level differences and band correlation. The training selector requires explicit guard and nominal/stress peak measurements, and prefers candidates meeting all three numerical first-run thresholds. Nine synthetic regression tests passed locally. It is a helper for native campaigns, not a new full automatic matcher. Existing R9 diagnostics and canonical metric are not replaced.

Recovered the December 7 Quick4 recovery archive (internal SHA256SUMS verified), QA V3 archive (hash matches shared AGENTS), R9 research and R213 renderer (SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685), and all 34 original WAVs. R8 listening copies are RMS-matched and attenuated; the preliminary UP trial on those copies is excluded from original-level evidence. Exact source and target hashes and retained anchor scores were reproduced for the original-pair campaign. Four bounded native peak/dynamics variants per voice were evaluated on training only, beginning from the R9 warm-start curve; final diagnostics are not new winners.

| Archived voice | Evaluated whole-Main error | RMS delta dB | LU delta | Nominal/stress dBTP | Exact repeat | Qualification |
|---|---:|---:|---:|---|---|---|
| Overtime | .928591 | -.427 | -.306 | -1.828 / -1.500 | yes | rejected |
| Myers | .868044 | -1.599 | -1.648 | -1.261 / -1.232 | yes | rejected |

UP's training candidates all failed the existing guard (best train score .439276, loudness delta -1.629 LU); full test timed out. All 12 training candidates failed existing qualification. No fallback is promoted. No independent new pair, no verified end-to-end speed improvement, no new native build, no production change. Private source recordings, renders, fitted coefficients and recipes must remain outside Git. Next work: joint dynamics/true-peak and level search, frequency-dependent spatial fitting, automatic effect routing, cold-start protocol on genuinely unseen pairs. Keep PR #2 draft.
