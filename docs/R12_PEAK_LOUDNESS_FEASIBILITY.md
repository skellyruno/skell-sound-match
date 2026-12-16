# R12 — loudness/true-peak feasibility before native optimization

Continue the R11 branch without modifying approved models, historical scores, or release gates. Reused verified December 7 Quick4 recovery kit, QA V3 archive, R9 original recording bindings and exact R213 native renderer (SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685). All three original WAV pairs matched archived SHA256 receipts. The new training-only helper computes the intersection of gain, LUFS, measured nominal and stressed true-peak constraints and bounded trim. A conflict routes research toward nonlinear/dynamic peak control instead of repeatedly trying static output gain. A 0.25 dB planning margin is proposed; actual native renders are always required. No DSP implementation or change to native code is included. The default trim limits are conservative research bounds, not an assertion of the native parameter range.

Six native candidate variants were rendered at nominal and +6 dB stress on the archived training prefixes. Results are training diagnostics only, not complete Main scores or independent first attempts.

| Vocal | Training score after trim | Stressed peak before / after dBTP | LU delta after | Peak/loudness feasibility gap dB |
|---|---:|---|---:|---:|
| UP | .295917 | +1.273 / -1.250 | -2.335 | 1.335 |
| Myers | .668147 | +4.190 / -1.250 | -6.023 | 5.070 |
| Overtime | .451799 | +4.749 / -1.250 | -8.502 | 7.558 |

All three trim-only trials passed the prefix peak requirement but failed level matching. The unchanged normalized score cannot establish raw loudness accuracy. UP passed the existing training component guard; Myers and Overtime did not.

UP dynamic control experiment: relocated global output trim inside existing native curve node and varied its sample ceiling. No new engine implementation. The -2 dB setting scored .495917 with -.046 LU but stressed true peak -.161 dBTP. The -3 dB setting scored .605136 with -.288 LU and -1.081 dBTP stress. The -4 dB setting scored .728919 with -.570 LU and -1.935 dBTP stress. Last two meet prefix loudness/RMS and peak targets, but all three fail existing component/score improvement guards versus starting score .297144. None qualifies. Sample ceiling does not reliably guarantee true peak; a proper linked dynamic solution needs native-engine work and preservation of transients. No held-out optimization or new full-file score was attempted.

Ten new synthetic tests and 43 total diagnostic regressions passed locally. Initial combined test collection needed the R9 archive module directory on PYTHONPATH; rerun passed. No independent first-run results, no measured optimization speedup, no remote CI or new Windows build. The helper is not yet integrated into the production automatic matcher. Preserve all private audio, fitted parameters, candidate packages and historical winners outside Git. Keep PR #2 draft.
