# Sound Match qualification ledger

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

## Next gates

1. Compare the frozen R213 and separate complete Passionate/SUWOO routes on one renderer and the same archived splits. Inspect Main, modulation and return separately. Do not refit opened later windows or substitute a captured stage for the dry vocal.
2. Finish Lonely's three stages, then evaluate remaining active catalog work without reopening Wobbly or Uhhuh. Zaam/Muffle and older voice diagnostics in R213 remain exploratory.
3. Freeze candidates before a new capture. First useful check: one fresh aligned dry take plus the cumulative output of the original Passionate Full session at matching gain and timeline, with no normalization or limiting. Level-match for listening and capture same-take intermediate taps only as needed.
4. Require true peak, latency/PDC, state recall and sustained host playback checks, then verify the exact Windows build in FL Studio and get owner listening approval before preset integration.

Source context for the Linux experiments: Preset `cdaf4e6`, matched Core `1c75659`, hosted Flangus `760dcc3`. The local research overlays are not present in the official Windows build. This document contains aggregate measurements only; private recordings, fitted coefficients, preset packages and binaries are excluded.
