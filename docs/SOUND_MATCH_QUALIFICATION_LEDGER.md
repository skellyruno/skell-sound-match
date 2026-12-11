# Sound Match qualification ledger

**Owner status: reopened on 2026-12-10.** Continue the ten priorities, keep PR #2 in draft and preserve the approved bank, original references and all research baselines. The pause handoff below is retained as history.

Status as of 2026-12-10. This is the consolidated engineering handoff for the ten-stage campaign, not a ranking of sounds or a promotion record. The [R213 processor report](R213_CURRENT_PROCESSOR_MATCHING.md) remains the record of that run. Earlier offline winners, the wider historical catalog, and the approved bank remain unchanged.

**Target:** 0.500 preferred; 0.800 maximum **per stage** on an independent, same-source dry/reference pair, with safety, timing, compatibility and owner listening checks. Archived training, development and later windows are from the original recording. They are not independent takes, even when replayed through the current processor.

## Ten-stage status

| Stage | Archived evidence | Open gate |
|---|---|---|
| Passionate Main | R213 later 0.751466. A separate Linux research route measured 0.653466 development. | The R213 candidate failed +6 dB peak stress. The separate route does not qualify or replace it. |
| Passionate Flangus | R213 later 0.779180; exact repeat and stressed peak passed. | Independent capture, owner listening and FL Studio unverified. |
| Passionate Full | R213 later 1.112965 versus 1.119162 previous native; original offline winner 1.100580. Separate coherent-return research: 0.709840 train / 0.633004 development. | The R213 candidate did not beat the offline winner or reach 0.800. The separate candidate has no independent result and high-rate CPU is open. |
| SUWOO Main | R213 retained the existing candidate; no strict challenger qualified. | Match active vocal dynamics without reproducing over-range reference transients. |
| SUWOO Flangus | Preserved wet stage closely reproduces the recorded stage when fed the captured Main. | A recorded Main input is a diagnostic, not a dry-input pass. |
| SUWOO Full | R213 later 1.069741 versus 1.087016 previous native. Separate saved-slot Linux route: 1.124738 train / 0.508141 development. | Saved-slot route fails the training crest gate; neither route is independently qualified. |
| Lonely Main | R213 retained; isolated B-lane research reached 0.942366 development. | B-only route failed the crest guard and exceeds 0.800. |
| Lonely Chorus | Historic Linux experiment reached 1.000514 development. The captured-Main diagnostic was closer, but is not a dry-input result. | Recover Main-to-Chorus timing and dynamics; sustained CPU unresolved. |
| Lonely Full | Earlier frozen room research: 0.962533 later versus 0.970705 original offline. R213 retained its incumbent. | Separate FIR at 0.799256 development failed the train guard; do not promote. |
| Poor Main | R213 stock later 0.799284. Mono-room and adaptive-air research previously reported 0.707333 later; the current isolated Linux replay is 0.857454 development. | Development exceeds 0.800, high-rate CPU fails, and no independent/FL Studio gate passed. |

R213 reproduced three archived later scores below 0.800; one of those candidates (Passionate Main) failed peak stress. **Zero of ten stages are independently qualified.** No factory replacement is approved or implied here.

## Consolidated findings

- **Poor Main, processor parity verified.** The stock Linux processor rejects the frozen experimental v9/v10 states. The isolated test build accepts them without modifying the packages: stock 0.738612 train / 1.170604 development; dry-keyed mono room 0.686833 / 0.940016; mono room with adaptive brightness 0.677195 / 0.857454. Same archived splits, fixed scorer, no later window rerun. Full-prefix delta from the reference native bridge was below 8.3e-7 per sample. Six rates checked; disabled stages and silence exact, 128 samples of unchanged compensation at 44.1 kHz, zero restore/live/offline difference, four legacy cases bit-identical, eight malformed states rejected. Worst of eight nominal/+6 dB probes was −1.028 dBTP (16× estimate). A four-instance, 256-frame Linux fixture missed 54/100 callbacks before and 112/141 after at 96 kHz (two runs per arm, 1,125 callbacks/run); both variants missed all callbacks at 192 kHz. The optional stages remain research-only.
- **SUWOO saved stages and restart verified separately.** The fixed Flangus and Delay 2 states load and recall in the isolated processor; the saved-slot route reproduced the portable bridge within 1.17e-6 per sample on the archived prefix, with unchanged 64-sample compensation at 44.1 kHz and a worst stress peak of −1.763 dBTP. On four prepared engines at 192 kHz, the explicit Delay 2 restart fell from 0.326 to 0.056 ms (Linux thread CPU time), with bit-exact output. Standalone equality covered 28.09 million stereo frames across 60 configurations. This did not add host transport resets, prove faster initial callbacks everywhere, or fix sustained high-rate playback.
- **SUWOO score diagnosis, not a threshold pass.** The same two over-range samples appear first in the recorded Main and carry through the later stages. A scratch-only sensitivity check isolated their influence on the training crest term. The original reference, scorer and official 1.124738 training score remain unchanged. Do not target those samples as a sound-design goal.
- **Passionate and Lonely stage isolation.** Feeding the recorded Passionate Main into the unchanged native Flangus and return reduced Full development error to 0.350775 (diagnostic only), versus 0.633004 from dry through the local native chain. The Main feed matters more than another broad return adjustment. Lonely's B lane beat its A lane on selected training onsets, but did not recover the development crest deficit. Small gain/brightness experiments that missed component guards were not accepted.

## Qualification gates (reopened)

1. Compare the frozen R213 and separate complete Passionate/SUWOO routes on one renderer and the same archived splits. Inspect Main, modulation and return separately. Do not refit opened later windows or substitute a captured stage for the dry vocal.
2. Finish Lonely's three stages, then evaluate remaining active catalog work without reopening Wobbly or Uhhuh. Zaam/Muffle and older voice diagnostics in R213 remain exploratory.
3. Freeze candidates before a new capture. First useful check: one fresh aligned dry take plus the cumulative output of the original Passionate Full session at matching gain and timeline, with no normalization or limiting. Level-match for listening and capture same-take intermediate taps only as needed.
4. Require true peak, latency/PDC, state recall and sustained host playback checks, then verify the exact Windows build in FL Studio and get owner listening approval before preset integration.

Source context for the Linux experiments: Preset `cdaf4e6`, matched Core `1c75659`, hosted Flangus `760dcc3`. The local research overlays are not present in the official Windows build. This document contains aggregate measurements only; private recordings, fitted coefficients, preset packages and binaries are excluded.


## R214 — full current-processor replay and safety coverage (2026-12-10)

Recovered the exact R213 private checkpoint (SHA-256 `df3be44ecb06def1d470629337b752224ab6e5f68648c2f87e620b45436575a5`), verified the preserved native renderer (`556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685`, Preset `cdaf4e6`, Core `1c75659`), verified the Quick4 recovery archive's internal checksums and QA V3 archive hash, and matched the four private dry/reference recordings against all ten R213 source/target receipts. Replayed the exact incumbent packages, including the R213 research selections for Passionate and SUWOO Full. All 30 archived split scores matched to six decimal places; no new renderer or metric used. Full-file nominal and +6 dB input true peaks measured with the existing 16× estimate. Latency is reported by the processor at 44.1 kHz, not host round-trip latency.

| Stage | Train | Development | Later | Nominal dBTP | +6 dB dBTP | PDC samples |
|---|---:|---:|---:|---:|---:|---:|
| Passionate Main | .632290 | .822731 | .751466 | -1.692975 | -0.871204 | 128 |
| Passionate Flangus | .684618 | .745908 | .779180 | -3.002052 | -1.021635 | 128 |
| Passionate Full | 1.148167 | 1.289388 | 1.112965 | -3.640087 | -1.280702 | 128 |
| SUWOO Main | 1.141118 | .434142 | .956443 | -3.562063 | -1.349687 | 64 |
| SUWOO Flangus | 1.108769 | .471300 | 1.126689 | -3.148820 | -1.249682 | 64 |
| SUWOO Full | 1.205763 | 2.051427 | 1.069741 | -3.077881 | -1.249083 | 64 |
| Lonely Main | .644405 | .997817 | .901666 | -2.066985 | -1.597405 | 64 |
| Lonely Chorus | .858971 | 1.206078 | .992367 | -1.918166 | -1.224154 | 128 |
| Lonely Full | 1.748684 | .824190 | .982926 | -2.539514 | -1.240556 | 128 |
| Poor Main | .735945 | 1.153311 | .799284 | -1.818993 | -1.693515 | 128 |

Nine incumbent stages pass the -1 dBTP safety gate. Passionate Flangus has only .021635 dB of estimated stress margin. A fixed -0.35 dB output trim in an actual importable Passionate Main package improves the stressed true peak from -0.871204 to -1.221204 dBTP (nominal -2.042976). Later score remains .751466, 128 samples PDC (2.902 ms), repeated output bit-exact; maximum residual against a simple gain-scaled incumbent is 1.1921e-7. The development stereo guard veto remains: one 100 ms frequency-band frame fell below its absolute power floor, zero descriptor-regression bands and zero new leakage frames. Do not weaken or silently bypass that veto; the trial is research-only and the actual level difference must be considered in listening. No qualification or promotion. Archived windows have already been opened and are not independent validation.

Private incremental checkpoint `Skell_Sound_Match_R214_private_checkpoint.zip`, SHA-256 `83a97d8d43274b5f4c3b0db14275081955149319f8d86dbc7f92a24c7bba3853`, 48,563 bytes, contains replay script, full private results, and the research package, without raw recordings. No private coefficients or audio committed. No source DSP changes, new Windows build, UI changes, sustained CPU or independent recording checks. Wobbly/Uhhuh and approved bank untouched. Zero of ten independently qualified; preserve draft. Priority remains a true native Main-feed/return comparison for Passionate and SUWOO, recovery of high-rate CPU headroom, Lonely dynamics, and new frozen same-source captures.



## R215 — 1.5 ms native latency research (2026-12-10)

Owner target is now <=1.5 ms algorithmic latency, without a separate high-latency quality mode or changing approved sounds. Reused R213 renderer SHA-256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685 (Preset cdaf4e6, Core 1c75659), verified R214 checkpoint and existing Quick4/QA kit checksums. Four incumbent stages already report 64 samples at 44.1 kHz. The other six have 128 total samples, due to root lead or combined root and serial lead. No new source renderer compilation.

Corrected native package transform removes pre-lead tap rows in actual Core [tap][basis][output] order; does not relabel PDC or move the surviving lags. An initial experimental script mistakenly assumed channel-major coefficients; its results are invalid and excluded from selection. The corrected public helper passed 14 local tests and reproduced the six corrected research package byte strings exactly. Original models untouched.

| Stage | R214 later | Corrected 64-sample later | Corrected nominal/+6 dB dBTP | All archived stereo guards |
|---|---:|---:|---|---|
| Passionate Main | .751466 | .764676 | -2.016/-1.219 | No |
| Passionate Flangus | .779180 | .791260 | -3.000/-1.130 | No |
| Passionate Full | 1.112965 | 1.126610 | -3.629/-1.268 | No |
| Lonely Chorus | .992367 | 1.084263 | -1.934/-1.269 | Yes |
| Lonely Full | .982926 | 1.046283 | -2.551/-1.248 | Yes |
| Poor Main | .799284 | .792672 | -1.816/-1.705 | No |

All six actual processor outputs report 64 samples (1.451247 ms) and pass nominal/stressed peak gates. Passionate Main includes -0.35 dB fixed output headroom. These are opened archived windows, not independent validation, and none of the six simple truncations is promoted.

**Causal predictive compensation:** for kind-1 root models only, use train-window input basis and regularized linear fitting to approximate the omitted pre-lead contribution using 96 available lag rows; adjust retained tap-major coefficients, then score the serialized native preset through the existing real processor. No alternate audio renderer or future audio required at playback. Nine proposals, three ridge strengths per family/stage; choose on development with stereo guards. Passionate Main has no strict qualified selection. Passionate Flangus ridge .001: .683375 train / .743524 development / .781689 later; Poor Main ridge .05: .726529 / 1.158887 / .794857. Both report 64 samples in nominal/stress/repeat, full stereo guards pass, output repeats bit-exact, +6 dB peaks -1.117233 / -1.704701 dBTP. Flangus later regresses by .002509 versus incumbent; Poor development regresses and exceeds .800. Keep both as research, not new approved winners.

Actual Flangus predictive package replay of a two-second source excerpt at 32/44.1/48/88.2/96/192 kHz reports 46/64/70/128/139/279 samples respectively, finite output and correct sample rate/frame counts. Range 1.4375–1.458333 ms. This is not multi-rate full-song matching or host qualification. Short end-to-end wall times are mixed (e.g., 192 kHz ~0.985s incumbent vs ~1.208s candidate on this fixture); no CPU speedup is claimed. Existing sustained high-rate deadline failures remain open.

**Other archived train/development trials:** four Passionate Main headroom/dynamic slope variants (best train .550172 but dev .830395 and component veto); four SUWOO Full root-slope variants (best train .905384, dev 2.365619; none qualified); three Passionate Full return-scale trials (best development 1.196787 with +20% return; train component veto); six Lonely Chorus/Full serial-trim trials (best dev 1.149980 / .760644 respectively, training gates fail); four Poor Main band strength trials (best dev 1.156852; no strict qualification). These are diagnostic parameter changes, not claimed new adaptive-air/return DSP. Do not select from the previously opened later windows. No independent dry/reference pairs recovered or evaluated in this run; 0/10 independently qualified.

Private checkpoint Skell_Sound_Match_R215_low_latency_research.zip, 2,278,697 bytes, SHA-256 f1b0104a7d0d1ca27f6a4f41f2e994cae6910242f17d6d51e710670f2d7203b1: 63 entries, archive integrity passed; scripts, private preset trials, JSON receipts and public helper/tests, no raw audio. No new fitted values or packages in public Git. Approved bank, automation, Wobbly and Uhhuh untouched. Keep PR draft. Next: train-bounded Main dynamics and stereo-floor diagnostics, actual coherent Main-to-return routing, restore Lonely crest, qualify adaptive-air shared DSP and sustained high-rate CPU, independent same-source captures and physical FL Studio. No production migration until these gates pass.

## Consolidated pause handoff (2026-12-10)

Aggregate Linux evidence only. None of these experiments changes the approved bank, raises the independently qualified count above **0/10**, or establishes physical FL Studio readiness.

| Workstream | Verified result | Disposition |
|---|---|---|
| Passionate Main, shorter causal path | Actual crop and peak projection reached 1.438–1.458 ms across six rates, with exact recall/repeat. Archived development score 0.822728 → 0.829446; +6 dB development peak −0.871 → −1.250 dBTP. The separate 4,096-sample-collar score also worsened (0.739254 → 0.745944). | Rejected for replacement. Preserve stock plus prior separate research route. |
| Passionate Flangus, R215 predictor | Same-prefix development 0.745909 → 0.743526; 64 samples at 44.1 kHz. Exact repeat at six rates and state recall; all 24 short +6 dB probes passed (worst −2.128 dBTP). R215 archived later 0.781689, not rescored here and worse than the incumbent 0.779180. | Research only. Four native instances at 192 kHz/256 missed all 3,000 callback deadlines per run for both variants. 96 kHz results were mixed. |
| Passionate Full, coherent return | Same-renderer, same-window comparison: archived train/development 1.148167/1.289352 → 0.708037/0.674886. The strict stereo floor vetoed the challenger. | No promotion. Captured-stage feeds diagnose the Main-to-return mismatch; they are not passes from dry. |
| SUWOO Full, recovered saved slots | Same-renderer train/development 1.205763/2.051427 → 1.163772/0.499196, with training crest and stereo leakage vetoes. Isolated return waveform residual 0.562 → 0.346 on development with the recovered Delay 2; feeding the captured Flangus into that same Delay 2 yields a residual of about 0.000013. | Preserve the saved return and focus on the upstream feed only if reopened. This isolation is not a full-chain 0.500 pass. |
| SUWOO Main-to-Flangus follow-up | Mid/high-band median offset was zero on both archived splits. A bounded, train-only upstream level correction improved Full envelope error 1.279 → 0.819 dB and score 1.164 → 1.099, but crest error worsened 7.060 → 7.712 dB and a new stereo-floor dropout appeared. | Rejected before candidate development was opened. No global timing shift, no weakened guards, and no attempt to recreate the recorded over-range transients. |

The archived references and prior approved presets are unchanged. Fresh aligned vocal/reference pairs, owner A/B listening, physical Windows FL Studio and sustained high-rate performance remain unverified. Private recordings, fitted coefficients, packages and binaries remain outside the repository.


## R216 — owner resumed the ten priorities (2026-12-10)

The owner reopened matching following the pause handoff. Restored R213/R214/R215 and latest separate evidence, verified the Quick4 recovery and QA V3 checksums, original dry/reference receipts and existing native renderer SHA-256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685 (Preset cdaf4e6, Core 1c75659). No native source patch, no renderer rebuild, no private data in Git. Separate latest coherent/saved-slot checkpoints contained evidence and scripts, not their importable preset packages or isolated renderer binaries; R216 measured the R213 stock route and R215 low-latency packages, not those separate routes.

49 actual native proposals across all ten stages, selected on training only (11 passed strict training gate). Train/development prefixes include a fixed 4096-sample collar; the original comparison windows, scorer, guards and peak threshold remain unchanged. Seven selections failed one or more qualification gates. Three passed training/development nonregression, full-file later nonregression, strict stereo guards, nominal/+6 dB 16x peak, 64-sample PDC and bit-exact repeat. They are archived research candidates, not independent or owner-qualified winners.

| Stage | Previous / new train | Previous / new development | Disposition |
|---|---|---|---|
| Passionate Main | .632290 / .625559 | .822731 / .812677 | One development dropout; peak -1.219 dBTP; rejected |
| Passionate Flangus | .684618 / .682116 | .745908 / .731085 | Archived gates pass |
| Passionate Full stock | 1.148167 / 1.169246 | 1.289388 / 1.289253 | Rejected; coherent route remains separate |
| SUWOO Main | 1.141118 / 1.091137 | .434142 / .433515 | Strict component/improvement gate fails |
| SUWOO Flangus | 1.108769 / 1.086551 | .471300 / .471116 | Strict component/improvement gate fails |
| SUWOO Full stock | 1.205763 / 1.179744 | 2.051427 / 2.023156 | Archived gates pass; still too inaccurate |
| Lonely Main | .644405 / .636713 | .997817 / .975586 | Archived gates pass; still >.800 |
| Lonely Chorus | .858971 / .790215 | 1.206078 / 1.113399 | Stereo floor dropout veto |
| Lonely Full | 1.748684 / 1.828449 | .824190 / .858188 | Rejected |
| Poor Main | .735945 / .712295 | 1.153311 / 1.166227 | Rejected; adaptive-air port remains open |

Frozen full-file later comparisons: Passionate Flangus .779180 -> .758770, stressed peak -1.116627 dBTP; SUWOO Full stock 1.069741 -> 1.045775, -1.245934 dBTP; Lonely Main .901666 -> .899973, -1.588691 dBTP. All 64 samples (1.451247 ms at 44.1k), strict all-window stereo/component guards and bit-exact repeated output. Flangus active two-second nominal/repeat/+6 dB native probe at 32/44.1/48/88.2/96/192k: 46/64/70/128/139/279 samples, 1.4375–1.458334 ms; all six pass, worst stressed peak -2.155666 dBTP. No late-window selection or adjustment. SUWOO saved slots' .499196 development and Passionate coherent return's .674886 development remain separate stronger research results; do not overwrite with stock-route trials.

**CPU resource experiment (separate from matching selections):** generic bounded L1 FIR tail trimming for root/finishing and wet EQ resources, without changing surviving lags or PDC. Initial no-collar pruning reduced a near-identity Poor pre-EQ from 513 to one tap but clipped the windowed-sinc interpolation tail at non-native rates (max sample error .035480); rejected. Read the actual Core regrid, retain a 16-sample original collar after the significant FIR tail, and test six synthetic regrid geometries. Corrected three stock-package trials trim Passionate pre/post 513 -> 296/284, Poor 513 -> 17/284, Lonely wet 513 -> 272, with <=1e-5 removed L1 per FIR. Nine actual two-second native A/Bs at 44.1/96/192 kHz, ABBA, two process CPU measurements per arm. All repeats exact, PDC unchanged, max waveform delta 9.536743e-7, max relative RMS 2.740495e-6. High-rate process CPU ratios (trim/baseline) Passionate .938/.944, Poor .952/.907, Lonely .940/.921; 44.1k 1.165/1.060/1.015 respectively. This includes startup/import and is short-run evidence, not sustained callback performance. Do not auto-apply or claim a real-time win. Shared source-level convolution optimization and four-instance paced deadline gate remain outstanding. Public generic helper and 32 focused tests locally passed; the coefficient sample-rate bound alone is not a cascade/multi-rate proof.

**Independent and release gates:** zero independently qualified stages. No fresh paired same-source recordings recovered in the checked latest Library listing. Freeze the exact candidate SHA before capturing a new dry take and cumulative original Main/modulation/Full taps with identical timeline, sample rate, gain and no normalization. Assess every stage against <=.800 (preferred .500), +6 dB peak <= -1 dBTP, <=1.5 ms, strict components/stereo, state recall and sustained callback deadlines, then owner blind A/B. Exact existing Preset cdaf4e6 Windows CI run 48448770128 and Core 1c75659 Windows/portable runs 48448642840/48448642748 passed; Windows artifact metadata confirmed, not a new candidate build or physical FL Studio validation. No factory replacement or merge until all independent/host/owner gates pass. Wobbly/Uhhuh remain paused.

R216 private research checkpoint `Skell_Sound_Match_R216_native_research.zip`, 3,191,423 bytes, 80 entries, SHA-256 `96fe12603a2466a670d1f9d0b14602d033f9c0f6e2f9715696bf8ace48e3fb4b`; archive integrity verified. Contains private experimental presets, aggregate receipts and research reproduction scripts, not raw vocals or native source overlays. Public commit contains generic helper, synthetic tests, aggregate documentation only. Resume from this branch; preserve approved bank.


## R217 — saved-route recovery, dynamics and measured CPU investigation (2026-12-10)

R216 exact-head Python CI passed (run 48653909455). Recovered matching source cache from Preset artifact 16356096233, SHA-256 53bc01e9582a87d0fca2804e91d458a5f44c560b0251e88868d3c2f65036ed1d, with JUCE 8.0.12, Preset cdaf4e6 and Core 1c75659. Verified Quick4 recovery manifest and native renderer SHA-256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685. No new full renderer build.

**Passionate Main:** 20 native train-only proposals across nine stages, including two additional peak-projected variants for Passionate. Only Passionate Main produced training-eligible selections. Selected curve train .632290 -> .552885, development .822731 -> .756943, envelope error 1.701634 -> 1.433385 dB. Both stereo guards pass, but crest error 1.168188 -> 1.335138 dB fails the .10 dB regression limit. Prefix +6 dB peak -1.159 dBTP, exact repeat. Six short-rate stress probes pass with exact repeats, 1.4375–1.458334 ms, worst stress peak -1.210072 dBTP. Reject promotion; no opened later window. No eligible selection for other eight stages.

**SUWOO saved route:** restored original saved Flangus/Delay 2 state from verified FST and assembled supported stock cascade.v4 post-wet modulation and native rack Delay 2. Original Main retained. Stock native processor reproduces historical saved-slot Full train 1.163772 and development .499196 to six decimals; incumbent train 1.205763/development 2.051427. Development stereo passes, training has two leakage frames and crest veto. Nominal/stress peaks -4.673837/-2.175013 dBTP, 64 sample PDC, repeat exact. Recovered Flangus train 1.144076/development .522669, four train leakage frames, dev stereo pass. Both research only. Four train-only upstream Main challengers rejected, none reached development. Generic saved route assembly helper reproduces both private package byte strings exactly; 15 synthetic tests pass, including protections against overwriting existing effects. No fitted state or recordings committed.

**CPU:** three convolution alternatives tested on six actual root coefficient sets at 44.1/96/192 kHz, four isolated roots, 256 samples, ABBA. FFT traversal and zero-branch shortcut slower; SSE2 spectral multiply bit-exact but inconsistent timing and misses. All rejected. Inactive-band specialization tested on seven actual band settings at three rates (21 bit-exact comparisons), ABBA thread CPU. Isolated Lonely Main band-stage reductions 38.2%, 43.5%, 38.7% at 44.1/96/192 kHz; dense cases mixed and SUWOO up to 11.6% slower at 192 kHz. Initial band variant passed six portable Core test executables; final specialized variant lacks complete processor and host validation. No native source patch integrated. No sustained callback improvement or overall CPU reduction claimed.

**Windows baseline recovered:** verified existing CI artifact 16356612987, run 48448770128, commit cdaf4e6, ZIP SHA-256 e6edb5b6dd586406d3ea7fc4ae563ba2e5bf1822aa7269354980dd37e5773c2e, manifest binary SHA-256 2e9979ac74512dd3cd3fede08a05c77859fcd97d6548df6a3cd8c33649d2b460. This is the existing Windows preview, not a new candidate build or physical FL Studio pass.

Private checkpoint Skell_Sound_Match_R217_verified_research.zip, 255606 bytes, SHA-256 ef7d3425c6c4dfa48edb68ee4b329878446f0107bbc72d0e5193196380751c5e, 41 entries, contains six research packages, receipts and reproducible analysis scripts; no raw vocals or native source overlays. Historical Passionate coherent-return, Poor adaptive-air and Lonely room exact resources remain missing; recovering source cache is not equivalent to recovering fitted resources. Fresh independent paired takes not found in checked Library listing; 0/10 independent qualification remains. No new approved presets, no private patches, no merge. Preserve R216 frozen candidates, R217 rejected-but-useful research, Wobbly/Uhhuh pause and prior approved bank. Next: crest-aware upstream optimization without train leakage, recover remaining original private assets, profile sustained callback deadlines, independent pairs and physical Windows/FL Studio validation.


## R218 — robust training selection and Passionate Main archived pass

R217 exact-head Python CI passed, run 48659606718. Restored and checked R217 private checkpoint ef7d3425c6c4dfa48edb68ee4b329878446f0107bbc72d0e5193196380751c5e, Quick4 recovery manifest, QA V3 cache ccc9cff6b7acef681275f3c8726f896de77347d0bf06e8dba72e5f3b538f9114, source cache 53bc01e9582a87d0fca2804e91d458a5f44c560b0251e88868d3c2f65036ed1d, and stock renderer 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685 (Preset cdaf4e6 / Core 1c75659). Original input and target receipts verified. No new full processor build.

22 actual native proposals: Passionate Main ten, SUWOO Full recovered route eight, Lonely Chorus four. Retain unchanged canonical training component and stereo guards, and add two chronological halves of training with score <= incumbent+.05 and crest error <= incumbent+.10 dB. Choose by worst relative half-window score then full training score; freeze exact preset before development replay. The new public selector rejects non-training metric windows, invalid/nonfinite measurements, malformed SHA and invalid latency, and implements <=1.5 ms without rounding the boundary. 29 local tests passed; all 22 previously measured eligibility decisions and frozen selection SHA reproduced exactly. These same recording windows are already opened; no claim of new independent validation.

**Passionate Main:** three eligible train proposals, selected slower bounded dynamics curve rather than extra limiting. Archived train .632290 -> .585808, development .822731 -> .777384, late .751466 -> .689878. Development crest error 1.168188 -> 1.261504 dB (within existing .10 dB tolerance; not an absolute crest improvement); development envelope 1.701634 -> 1.509636 dB. Full-file nominal/+6 dB estimated true peak -1.615287/-1.158165 dBTP, 64/64/64 PDC, all three unchanged stereo/component guards pass, bit-exact full repeat. Selected preset SHA-256 7af3310fca5a95d8052cbadf427a44e5ee4d51a07b2378d5bf7bf9dc53181629. Six actual short active nominal/repeat/stress rate probes passed at 32/44.1/48/88.2/96/192k, PDC 46/64/70/128/139/279, 1.4375–1.458333 ms, worst stress peak -1.125558 dBTP. Archived research pass only; no owner/factory promotion.

SUWOO Full recovered saved route: best new training 1.141857, three new leakage frames, rejected; no development opened for any challenger. Preserve recovered .499196 development route and R216 stock alternative. Lonely Chorus: best training .897901 versus incumbent .858971, one dropout, rejected before development. Existing Lonely room v8 package located in R210; stock decoder does not support room_tail, so cannot claim latest processor parity. Historical coherent return and adaptive air remain unqualified.

**CPU investigation:** new side-inactive specialized stage with unchanged complementary splits, omitted unused M/S dry detector and zero-slope shortcut. 21 actual isolated band comparisons at 44.1/96/192k, four instances, ABBA thread CPU, all bit-exact. Lonely Main isolated stage ratios .605/.586/.594 (39.5%/41.4%/40.6% reduction). Other dense timings mixed; Lonely Full linked at 44.1k ratio 1.378 and M/S at 96k ratio 1.073. Reject source integration; no sustained callback or total plugin improvement claim. No private source overlay delivered, no new native commit/pin or Windows build. R217 existing Windows baseline remains available, physical FL Studio and independent captures outstanding, 0/10 independently qualified. Preserve all prior approved sounds and paused Wobbly/Uhhuh.

Private R218 verified research checkpoint `Skell_Sound_Match_R218_verified_research.zip`, 56915 bytes, 14 entries, SHA-256 58605dedc8783edd274f416cd9f1e120182a74dd5e8702b04d076808792c26f0. Includes exact frozen preset, receipts, reproduction scripts, generic selector/tests; no raw vocals, binaries or native source patches. Continue with missing coherent-return/room/air resources, SUWOO upstream crest/leakage and sustained callback performance, then independent pairs and physical Windows/FL Studio.


## R219 — matching only; owner deferred CPU and latency optimization

R218 exact-head Python CI passed (run 48662324961). Latest R218 private checkpoint and matching Quick4 recovery verified; existing native renderer SHA-256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685 (Preset cdaf4e6 / Core 1c75659). Original source/target SHA-256 mapped to every archived R213 receipt. No new engine source, CPU tests, latency-reduction targets, renderer builds or UI changes. Preserve actual alignment and peak protection. Existing 128-sample filter geometry tried on Passionate Main/Flangus, both rejected on training accuracy. No maximum latency used in selection.

106 actual native parameter proposals across all ten active stages (42 eligible on training; all imported/rendered), and 12 further training-only energy-curve proposals across Poor Main, Passionate Full and Lonely Chorus (none eligible). Fit only the original training window; use fixed canonical scoring, both chronological training halves, stereo and component guards. Freeze one candidate per stage before development/later checks. Residual tone correction uses the native seven-band curve EQ, with native dynamics/transient/return parameter trials; no alternative audio renderer. R217 saved routes for SUWOO Flangus/Full use 155 BPM; other stock stages use their recorded R213 120 BPM replay. Same-anchor comparisons below, not a ranking across routes or a claim of independent qualification. All ten selected proposals rendered full recording, repeated and stress-tested.

| Stage | Previous / new training | Previous / new development | Previous / new later | Disposition |
|---|---|---|---|---|
| Passionate Main (R218 anchor) | .585808 / .583116 | .777384 / .777363 | .689878 / .678566 | Development improvement below strict .001 gate; retain R218 |
| Passionate Flangus (R216) | .682116 / .676336 | .731085 / .734130 | .758770 / .761246 | Reject |
| Passionate Full stock | 1.148167 / 1.109763 | 1.289388 / 1.310852 | 1.112965 / 1.162138 | Reject; stronger separate coherent research retained |
| SUWOO Main | 1.141118 / 1.081768 | .434142 / .438809 | .956443 / .865290 | Reject |
| SUWOO Flangus recovered | 1.144076 / 1.085747 | .522667 / .522171 | .985302 / .885955 | Reject; dev improvement below strict gate |
| SUWOO Full recovered | 1.163772 / 1.068317 | .499193 / .548649 | .850619 / .779777 | Reject; preserve strongest recovered route |
| Lonely Main (R216) | .636713 / .591161 | .975586 / .998684 | .899973 / .894767 | Reject |
| Lonely Chorus | .858971 / .794938 | 1.206078 / 1.239643 | .992367 / 1.021565 | Reject |
| Lonely Full | 1.748684 / 1.701270 | .824190 / .768420 | .982926 / .975226 | Reject; +6 dB stress -0.734518 dBTP |
| Poor Main | .735945 / .730160 | 1.153311 / 1.145546 | .799284 / .797067 | Archived gates pass |

Poor Main: preserve node mix 0.9 -> 1.0, exact native preset SHA-256 dca14a4eafbbedfefc4b4134e9da515c17b07d34f41bf7fb42d6ff78056dc678; nominal/+6 dB stress -1.815657/-1.702026 dBTP, all three stereo/component gates pass, repeated render bit-exact. Small improvement, development remains above .800. The 12 extra energy-curve proposals were all rejected on training, no development replay. One archived candidate, zero independently qualified. No factory replacement. No fresh recordings or physical listening evidence.

Private checkpoint Skell_Sound_Match_R219_sound_only.zip, 684799 bytes, SHA-256 e92aefe6722382f8aa309ad516c3fc91c9b25f14264c9e3029383a66d94ac855, 31 files; exact frozen packages, receipts and reproduction scripts, no audio. Separate owner-private synchronized Poor Main A/B archive Skell_Sound_Match_R219_Poor_Main_AB.zip, 9777328 bytes, SHA-256 9b4d210232d9c0beffad4ecb768421063f7c06d74d9f398b2236d6b4c495d6e9. Original reference has over-range samples; corrected listening exports use level matching and common attenuation without clipping, full original frame geometry, exact measured preset output before listening-only gain. First unattenuated FLAC previews discarded; no original data changed. Archive integrity passed. Public Git only aggregate ledger and owner direction, no audio, fitted state or private source patches. Next matching focus: coherent full returns, train-only voice-specific compression behavior, residual transient and stereo accuracy; continue existing strongest presets, no CPU or latency optimization.


## R220 — frequency-dependent matching and staged return research

Owner reaffirmed sound-only R219 direction. Recovered R219 checkpoint e92aefe6722382f8aa309ad516c3fc91c9b25f14264c9e3029383a66d94ac855, R213 native renderer 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685, exact prior R217/R218 anchors, original reference pairs and Quick4 recovery checksums (all nine passed), QA V3 ccc9cff6b7acef681275f3c8726f896de77347d0bf06e8dba72e5f3b538f9114. Preset cdaf4e6 / Core 1c75659 unchanged. No CPU, latency-reduction, UI or release work. Training-only parameter proposals with original unchanged scorer, both chronological training halves, component, stereo and full-file safety guards; no independent take. Six active stages tested, others preserved.

129 total package attempts, 117 actual scored native training renders; 12 initial two-slot assemblies failed import because cascade.v1 requires a root finish object. Corrected to supported native-model.v1, all 12 imported and rendered, but matching was worse (best Passionate Full train 6.552737; Lonely Chorus 2.207957), no eligible candidate. This was a new approximation fitted from actual rendered Main output, not recovery of the historical coherent return, and must not replace that result. 34 proposals eligible on training; four frozen selections completed full-file repeat, nominal/+6 dB peaks and stereo verification; none passed all matching windows.

| Stage | Anchor train | Best relevant scored trial train | Disposition |
|---|---:|---:|---|
| Passionate Full stock, echo matrix | 1.148167 | .999760 | Frozen development 1.289388 -> 1.192553, later 1.112965 -> 1.113848. All stereo guards pass; repeat bit-exact; peaks -3.640087/-1.280702 dBTP. Reject late regression. Preserve separate stronger coherent research. |
| Passionate Full echo/duck refinement | 1.148167 | .997449 (frozen by training folds) | Dev 1.200291, later 1.146882; same peak/repeat/stereo pass, reject. |
| SUWOO Flangus recovered | 1.144076 | 1.113473 | Training fold/other gates fail; preserve saved modulation. |
| SUWOO Full recovered | 1.163772 | 1.135578 | Training fold/other gates fail; retain .499196 historical development route. |
| Lonely Chorus | .858971 | .816481 | Frozen development 1.206078 -> 1.208841, later .992367 -> 1.006516; all stereo guards, repeat and stress pass; reject. |
| Lonely Full | 1.748684 | 1.751552 | No improvement/gate pass. |
| Poor Main R219 | .730160 | .604307 | Strong frequency correction lowers train band error .397901 -> .122078, but crest/fold and level guards fail. |
| Poor Main gentler correction | .730160 | .709902 (frozen) | Development 1.145546 -> 1.155459, later .797067 -> .801506, all stereo guards, repeat and peaks -1.817248/-1.684728 dBTP pass; reject. |

Frequency-dependent native M/S band stages used train-only Welch residual estimates and bounded coefficients, plus actual saved modulation/delay wet, return dynamics, echo matrix and ducking experiments. All full-recording selections were frozen from training before replay. Archived sections were previously opened; no new independent evidence. Preserve all existing frozen research, approved bank and Wobbly/Uhhuh pause. No production replacements. Future sound-only work: diagnose per-phrase envelope residual before the wet effect and reconstruct the coherent return on the actual native engine, avoid broad global tone adjustments that worsen crest/transients. Historical exact room/air/coherent resources remain unresolved.

Private checkpoint Skell_Sound_Match_R220_sound_research.zip: 158 entries, 13868636 bytes, SHA-256 d94cfeefd802631010ac1bd8af95b307984b2baa2a3abc5628b28af877889bcf, all attempted packages, receipts and reproduction scripts, no raw vocals. Private listening archive Skell_Sound_Match_R220_Passionate_Full_AB.zip: 14712695 bytes, SHA-256 9d45ebc019e4c1ad7ac11b302d1469c178674332ec75f8d16a3685568856dfb9, actual reference, retained anchor and explicitly rejected echo experiment, synchronized full-file RMS-matched with common attenuation to avoid clipping. Both ZIP integrity checks passed. No fitted coefficients, private audio, source overlays or packages published to Git.


## R221 — expanded sound-only vocal catalog

Owner requested all vocals. Recovered the private 2026-12-05 modular reference collection from the existing owner Drive folder, verified all 25 downloaded reference-pack SHA-256 receipts and 88 reconstructed original reference object SHA-256 hashes (lossless original WAV/FLAC bytes, not substitute recordings). Exact release index SHA-256 6b4c4acc75d9952cd52f87dbc0904c2a48082f60ed2b576aff823078678a3ab4. Recovered older original archives and R165/R166, R151, R211/R212, R213–R220 checkpoints. All 32 R166 archived older stage input/reference hash bindings restored, in addition to the ten newer stage pairs. Historical R166 take correspondence remains provisional except previously verified pairs; no fresh independent take. R220 archive SHA-256 d94cfeefd802631010ac1bd8af95b307984b2baa2a3abc5628b28af877889bcf; nine Quick4 recovery files pass their checksum manifest. Pinned stock renderer SHA-256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685, Preset cdaf4e6/Core 1c75659. No CPU/latency optimization, engine/UI or release changes.

42 archived stages revisited, including read-only Wobbly/Uhhuh replay (prior pause retained). 226 package attempts, 199 actual scored native training trials (includes six repeated linear trials after correcting the unsupported standalone kind3 schema); 27 invalid schema or coefficient-bound rejections, not scored. Four groups: existing-chain parameter search 128 attempts/127 scored across 22 stages; initial direct fits 16/6 scored; corrected standalone kind0/kind1 fit 58/46 scored across 29 nonpaused older stages plus three read-only anchor replays; focused train-only headroom/fit variants 24/20 scored. Actual stock processor was the sole audio renderer; train-only parameter selection uses unchanged scorer, components, stereo and chronological folds. Native direct models fitted from dry training sections and serialized before render; no alternative audio renderer used. All 32 older full anchors replayed, 13 frozen candidate full comparisons completed, zero new archived passes. Retain original stronger historical/approved sounds and all prior R216–R219 frozen research.

| Stage | Retained native training anchor | Best relevant trial training | Disposition |
|---|---:|---:|---|
| Myers Main | 1.881189 | .653099 | Full dev 1.721433 -> 1.305032, later 2.378708 -> 1.445680; all stereo guards pass, but development band error +.664022 dB and peak +.410930/+1.391079 dBTP. Reject. |
| Nobody Main | 1.410821 | .919797 | Training leakage/dropout veto; no full selection. |
| Overtime Main | 1.252674 | .665417 | Training gate fails; no full selection. |
| Speakerz Main | .840189 | .679803 | Focused train-only fit with fixed headroom; stereo/component/fold veto; no full selection. |
| Free Main | 7.281973 | 3.483190 | Training dropout/other stereo veto; no full selection. |
| Passionate Full stock | 1.148167 | 1.138975 | Frozen dev 1.289388 -> 1.273236, later 1.112965 -> 1.084370; nominal/stress -3.664176/-1.296686 dBTP, exact repeat; one new dropout each in dev and late. Reject. |

Other newer and older rack candidates did not pass unchanged all-window guards. The Myers follow-up used training-prefix +6 dB render to set a fixed output trim targeting -1.8 dBTP; all 20 scored focused trials meet prefix peak safety but none pass all training selection gates. Do not select from previously opened later windows. Preserve exact SUWOO saved route and stronger separate coherent return research, and every approved anchor. Old R166 safety anchors are separately named research packages, not recovered historical offline winners or new factory versions.

Six modern styles (Adynify, BabyStayDown, Benjifr, Luh Pray, Take 2, Young Thug) restored exact R151 research packages or previously reconstructed R213 packages with matching receipts. Recovered Take 2 reference alias Take2-Onoma-reference/Take2-Without_You-reference (bb1625c4012b...), used only for different-performance descriptor analysis. 36 native descriptor renders: each of six styles anchor + two modest Onoma-derived tone corrections, measured on Onoma and Without You. Larger tone-correction hypothesis reduced mean band-shape error on both sources for five styles: Adynify 4.088->3.706 / 6.540->6.301 dB; BabyStayDown 2.756->1.851 / 4.962->4.672; Benjifr 4.015->3.661 / 5.070->4.826; Take2 3.242->2.773 / 3.838->3.632; Young Thug 2.460->1.967 / 5.926->5.452. Pray Onoma 2.559->2.267, Without You 4.218->4.344. Mixed other descriptors, no same-take composite, no full-stress qualification, no promotion. Deuce/Alchemist and other legacy reference objects restored, but exact paired stage binding or current native candidate remains unresolved for several catalog styles; do not infer pairing from file name/length alone.

Private R221 catalog archive Skell_Sound_Match_R221_catalog_research.zip, 6,343,054 bytes, 371 entries, SHA-256 52a2ddb6de55ac7a3aa169c7a0634e3505f718bb6cdfc26794dc04639465d52f. Includes receipts, research presets and campaign/recovery scripts; excludes original raw vocals and native source patches. Private listening archive Skell_Sound_Match_R221_listening.zip, SHA-256 c3fb09b87aae4f420ee94d90777b0866a9d065731bae1eb37f46336d1281c47a: Myers Main and Passionate Full original, retained anchor and explicitly rejected R221 candidate, full matching frame geometry, RMS level-matched with common attenuation to avoid clipping in audition exports. Both ZIP integrity tests pass. Public Git contains aggregate evidence only. Independent qualification remains 0; no new preset approved. Next matching-only work: improve actual native dynamics/tonal generalization for Myers/Nobody/Speakerz/Overtime and coherent wet returns, recover exact historical candidate bindings for remaining legacy styles, use independent same-source pairs when available. No CPU/latency work.


## R222 — sound-only residual EQ and direct dynamics refinement

R221 exact-head CI passed (run 48690189124). Resumed verified R221 archive 52a2ddb6de55ac7a3aa169c7a0634e3505f718bb6cdfc26794dc04639465d52f and original restored reference bindings. Nine Quick4 recovery checksums passed; native renderer SHA-256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685. No CPU, latency, UI or release optimization. Retained paused Wobbly/Uhhuh and approved sounds. Historical older-stage bindings remain provisional where not previously verified.

102 actual native scored training proposals across 12 distinct stages: 60 residual corrections (five per stage) and 42 direct-model dynamics variations (six per seven older stages). No alternate audio renderer. Residual corrections used median active training-frame spectral power ratios, smoothed across frequency, bounded to +/-3 dB before applying conservative depth; serialized symmetric 257-tap M/S FIR in spare native slot, preserving prior enabled chain. Direct-model trials reused the best R221 direct fit selected by training score alone and varied existing native dynamics slope, limiter ceiling and release. Both campaigns used unchanged component, stereo and chronological training-half guards; 13 training-eligible proposals and three frozen full-file comparisons. None passed all archived gates.

| Stage | Anchor train | Best relevant R222 train | Result |
|---|---:|---:|---|
| Myers Main | 1.881189 | .721571 | Frozen conservative trial .733455 train, 1.313601 dev vs 1.721433, 1.449097 late vs 2.378708. All three stereo guards and exact repeat pass; peak -1.069893/-0.053093 dBTP and component veto. Reject. |
| Speakerz Main | .840189 | .648343 | Training dropout/component guard, reject. |
| UP Main | 1.853521 | .755353 | Training leakage guard, reject. |
| Overtime Main | 1.252674 | .696138 | Training component guard, reject. |
| Free Main | 7.281973 | 3.197143 | Three training dropouts, reject. |
| Plan Main direct | 4.914715 | 2.182049 | Training dropout, reject. |
| Nobody Main | 1.410821 | 1.014561 | Training stereo veto, reject; R221 better train trial preserved. |

Frozen Plan residual: train 4.914715 -> 4.808247, dev 5.118110 -> 5.219226, late 5.722853 -> 5.800955, peaks -4.037375/-3.569076 dBTP, all stereo/repeat pass; reject. Frozen Wait residual: train 2.351483 -> 2.331654, dev 2.425996 -> 2.372532, late 1.444859 -> 1.459113, peaks -4.779043/+1.220954 dBTP, stereo/repeat pass; reject. Remaining residual corrections not eligible (including Passionate Full, SUWOO Full, Lonely Chorus and Poor Main). No development/late-based fitting or promotion. No independent take or listening approval; all prior anchors, research and original references preserved.

Private R222 research archive Skell_Sound_Match_R222_research.zip: 129 entries, 3761496 bytes, SHA-256 37cd0f8309220728e6d77854969a475889c394e957dd3bad7116cb0213ae6f82, contains packages, receipts and scripts; no vocals, engine binaries or native source overlays. Separate Myers audition archive Skell_Sound_Match_R222_Myers_AB.zip: 9594054 bytes, SHA-256 66ea263df771c296ec90fc665d49729ed2cc055a3e25cc85b07f9f34906bdded, original reference, retained anchor and explicitly rejected R222 candidate, aligned and RMS-matched with common attenuation for safe listening. Both ZIP integrity tests passed. Next sound-only priority: reduce transient/crest error without compromising broad tonal improvements, diagnose old direct-model side leakage and dropouts on training frames, recover historical reference/anchor bindings. No new qualified replacement.
