# R148 — reference-only retrieval and automatic matching research

User's goal: hear an entire song and quickly reconstruct its audible vocal production for their own dry voice. Paired composite below 0.5 remains an objective, not a guarantee of identical sound. A full master does not uniquely identify the original effects. R148 operates on isolated vocal stems only, not full mixes. Pitch correction identification, stem separation, effect order and unseen-style rejection remain necessary. No proprietary source, private audio, fitted data or owner-approved preset changed.

Continue draft PR #2 from 30f8781b1f335c4c5e3817c4dbc9c95f108b6946 (CI run 47609090136 passed). R147 results were reported but no durable checkpoint was located in the restored workspace; do not treat those numerical claims as reproducible or overwrite earlier verified work. Use the restored R146 Adynify / R145 BabyStayDown and R132 frozen others for these six-style tests. Quick4 latest named offline cache retrieved and ZIP integrity verified; not needed for the offline analysis.

## Tested reference-only index

New instant_style module computes gain-normalized eight-band tone and loud/quiet tone contrast, multiscale envelope distributions, mid/side spectral width, relative attacks and crest. Absolute RMS and sample peak reported separately. Explicit stem provenance required (not an automatic contamination detector). 2–12 second mono/stereo excerpts, 32–192 kHz, common 32 kHz analysis. Fixed weighted descriptor distance, recording-group median, optional excluded recording. Separate component/absolute RMS and nominal/actual stress true-peak gate. Initial gain invariance test failed due absolute numerical floors in nearly empty bands; normalize analysis signal separately and use relative band floor. 15 focused unit tests passed in restored package. No real-time callback use.

Known-style retrieval: 30 saved current rendered excerpts, six styles, five known source recordings, 4–6 seconds. Leave query recording out across all styles, not simply same-take exclusion. Tone-only top1 28/30, combined 30/30; both top3 30/30. Actual artist reference queries: tone-only top1 3/6, combined 4/6, both top3 6/6. Benjifr last half used because last quarter too short; Take2 80–86 seconds, other reference last-quarter excerpts. This is a small known library, repeated research recordings, not novel independent singers or arbitrary songs. Median extraction 30.34 ms; median time for both ranking modes together 2.32 ms in local Linux. No separator or complete reconstruction timing included.

## Native shortlist and bounded refinement

Native R133 Linux rebuild SHA-256 398a719fa2abaeeecfbbb524c4d4f0e6218f227d95b552b4628483cffc23c8e1. Rank first reference half against bank excluding both Overtime and Damn Damn. Render top three seeds on Overtime prefix: baseline plus two EQ and two compression perturbations with bounded output trim; 15 variants per query, 90 total. Select using shape and absolute RMS on training only, then test on later Damn Damn region and separate reference region. Compare against both initial retrieved choice and oracle known-style retained recipe. Actual full nominal and +6 dB input stress on both sources. These recordings were used in previous work; this is a source-disjoint search diagnostic, not fresh independent validation.

| Reference | Known-style descriptor error | Trial | Qualified |
|---|---:|---:|---|
| Adynify | 2.437617 | 2.502036 | No |
| Pray | 3.927590 | 3.288507 | No |
| BabyStayDown | 1.806157 | 1.781839 | No |
| Young Thug | 2.150236 | 1.780893 | No |
| Benjifr | 2.417755 | 3.122589 | No |
| Take 2 | 2.151877 | 2.099784 | No |

Four improved numerically relative to the known-style recipe but zero passed all component and safety gates. Median RMS mismatch 8.181403 -> 3.009144 dB, not enough to establish matching loudness or safe gain. Take2 validation stress -0.770521 dBTP fails; other train stress failures also detected. Median complete native demo time 7.77 seconds per query (includes search, repeated full renders, validation and stress). Descriptor distance is not the original paired error; do not compare to paired 0.5 target. No automatic promotion. Next improve safety-first selection of feasible challengers, full-song stem separation and confidence, source/microphone calibration, stage/modulation/decay identification, joint native chain fit, and independent vocal data. Restore R147 checkpoint if available before resuming paired refinement. No new listening lab or Windows VST3.
