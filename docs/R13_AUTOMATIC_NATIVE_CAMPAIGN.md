# R13: bounded one-run native campaign and oversampled peak projection

Owner goal: first automatic matching run below 0.500, accurate absolute loudness, component/stereo nonregression, nominal and +6 dB true-peak safety, exact repeat and independent transfer. Preserve the existing metric, approved presets, history and all release gates. No new DSP renderer.

Restored the latest accessible R9 archive, R1/R6/R7/R8 presets, 34 original recordings (all SHA256SUMS pass), December 7 Quick4 recovery kit (internal SHA256SUMS pass), QA V3 (shared SHA matches), and R213 processor SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685. Current draft heads: Sound Match ed712d6, Preset cdaf4e6, Core 1c75659. No new C++ build.

First twelve curve-node variants failed import due to invalid state geometry; corrected finish and knot geometry. Twelve valid sample-ceiling trials followed, none qualified; one UP variant met both absolute level and peak requirements but worsened matching. Inspected the existing SkellCore PeakProjection4x and Preset v6 serialization. Nine v6 projection variants (three per archived voice) were rendered on native training prefixes; all nine passed level and peak constraints. No component guard passed. The lowest training-score variant meeting numerical level/peak thresholds per voice was frozen for diagnostic full rendering; no candidate was selected by later data. Full original recordings:

| Voice | Whole-Main score | RMS delta dB | LU delta | Nominal / stressed dBTP | Repeat |
|---|---:|---:|---:|---|---|
| UP | .456454 | +.04353 | +.03724 | -1.299 / -1.228 | exact |
| Myers | .603676 | -.10229 | -.10048 | -1.281 / -1.343 | exact |
| Overtime | .694205 | +.06187 | +.13234 | -1.416 / -1.273 | exact |

All three fail overall component nonregression, and UP/Overtime fail the stereo/quiet-frame guard. No promotion. Their scores are worse than the best R9 experiments; the useful result is joint absolute level and peak safety, not an improvement in the historical normalized metric. All are warm-start archived-pair experiments, not first attempts or independent validation.

New automatic_run controller: bounded unique package evaluations, strict training score/level/peak/geometry/component/stereo gates, one frozen winner at most, full validation is a veto not a re-fit. projection_candidates appends v6 projection only to an empty final slot; preserves original package and occupied slots, rejects a downstream mix/stereo transform. Nine generated packages exactly match the earlier trial logical states, but serialization bytes differ. automatic_native_campaign.py binds original pair, processor and packages by hash; uses the existing canonical score and stereo guard, only prefix renders for candidate training, full Main and +6 dB stress/repeat for a frozen finalist. It is a limited research CLI requiring explicit starting packages and baseline, not automatic effect identification or a production pipeline. The 24-proposal/48-attempt limits and 1.5–2.5 dB projection margins are engineering defaults; no relaxation of qualification.

Local 16 controller and 5 projection tests passed. Actual integrated Overtime smoke: four unique packages rendered, scores .444083/.541347/.622467/.670772, zero training hits, zero full-validation calls, controller wall time 7.844 s (not a comparative end-to-end speedup). Used the recovered R213 canonical metric injection; the default repository import and successful full-validation path still require integration testing. No private audio, fitted coefficients or packages committed. No independent new pair or full product release validation. Keep all existing winners and draft PR #2.
