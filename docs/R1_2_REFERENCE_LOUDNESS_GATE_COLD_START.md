# R1.2 reference level, gate and cold-start research (2026-12-13)

Research only. Preserve all approved presets. Do not publish private audio or fitted packages.

- Audit: 28 active packages, 20 exact archived dry/reference pairs; eight lack verified pairs. Mic gate state: 24 false, three absent, one true. Historical reason for disabled gate unverified.
- Final output trim uses training-only integrated LU error; gate toggles are separately tested using native renders, shape score and quiet/active-frame guards. Whole recordings are veto evidence. Preserve normalized historical shape score separately from absolute loudness.
- Absolute mean LU error 2.540396 to 0.231878; 20/20 within 1 LU, 18/20 within 0.5 LU. Gain-only changes preserve shape. Ten calibrated float renders exceed 0 dBTP estimate; these are audition research, NOT install/release candidates. No additional limiting or compression to force loudness.
- Gate improvements on Lonely (.681204 to .64832), Wait (1.452427 to 1.25858), Skellian (1.691424 to 1.663897). Retain Nobody R1.1 .556384. Poor gate rejected on full recording; gain-only preserved.
- Fresh neutral-start native research on all 20 archived pairs: Hop Out .730845, Overtime .753708, Speakerz .766341, UP .768577. Four below .800, none below .500. No independent take or full qualification. Longer phase-coherent nonlinear-basis fit and training-only corrections improved cold start but still trail retained winners.
- Reference calibration helper: eight local pytest cases passed with recovered native_package_io decoder on PYTHONPATH. Generic automatic CLI integration and C++ Live Match parity remain pending. No new native build.
- Private R1.2 lab/checkpoint contains exact research receipts, preserved packages and cold-start experiments. Club Gate remains excluded. No private payload committed.
