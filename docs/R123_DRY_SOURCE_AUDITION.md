# R123 dry-source audition

Parent revision `d63b2ca02ada4091f257e22b06e8899d341fd1a8`. This is an offline listening round. Owner decisions still govern promotion. The native processing bridge and lab generator are reusable; recordings, render plans, IRs, coefficient files, vote exports and audio-bearing HTML stay in the ignored workspace.

## Source and DSP

R122 joint fitting loaded prior processed anchors as its input. The R123 jobs use verified dry listening excerpts for the modern references and authenticated full original input stages for the local archive groups. The Alchemist source already contains printed REC effects. Nine archived target excerpts were compared against their declared full recording at the declared offset after a scalar level adjustment. The R12 Speakerz comparison has a separate source and reference.

The direct route calibrates input trim from active training frames, fits bounded bell gains, and runs the existing linked native compressor. High-band gain reduction acts on the sibilant band; nonlinear coloration uses a 2× oversampled difference path. The R114 native Flangus bridge uses the pinned Skell Flang source. Enabled FL Flangus states were decoded for Angelic, Muffle and Zaam. Two local Club FSTs supplied actual convolver impulses. Gate processing uses the recovered native renderer and fit. Additional experiments fit short causal direct filters and isolated delay returns. Estimated room, echo, Panagement-like motion and mix levels still require listening. No VST3 or FL Studio host parity was established.

Build the direct bridge with a C++17 compiler as a shared library from `native/research/OfflineCompressorBridge.cpp`. For MSVC use `cl /std:c++17 /O2 /EHsc /LD OfflineCompressorBridge.cpp` from its directory. Build the separate Flangus bridge using the pinned dependency in the R114 documentation. Set `SKELL_MATCH_TONE_LIBRARY` and `SKELL_MATCH_FLANGUS_LIBRARY` to the corresponding full library paths before running the native tests.

## Listening and evaluation

The private ledger binds 17 groups to the R122 feedback, with 74 embedded clip hashes checked. Preserve Young Thug B, Alchemist D and Benjifr E byte-for-byte. All presented R122 Adynify, Pray and StayDown choices were rejected. Blank votes carry no decision. The new HTML has 38 blind candidate slots across 17 groups, source-stage and reference playback, synchronized switching, optional level matching and JSON export. Deuce's disputed MAIN excerpt permits diagnostic playback only.

The best new Club MIC Gate result was **0.094747** on the existing seven-band, envelope, width and crest composite for the matching excerpt. The established gate fit had already seen part of this recording. New Alchemist and Deuce trials failed to improve their relevant baselines. Among the new Adynify, Pray and StayDown alternatives, the lowest active-frame tone errors on the final excerpt quarter were respectively **5.42, 5.45 and 6.25 dB**. These last three are cross-performance diagnostics. They cannot be compared with the paired composite or with the frozen R100 benchmark, whose complete inputs were unavailable.

Wait dry was used for development headroom checks and Overtime dry for transfer checks. No identically processed independent target exists for those performances. Deterministic replay, change of native block size, +6 dB input, decoded payload identity and estimated 4× true peak were checked. The original Muffle pass missed the −1 dBTP stress ceiling; the revised pass uses a fixed additional 3 dB attenuation. Independent perceptual quality and exact host settings remain open.

## Historical recovery

Of the 71 canonical index entries, five were restored by exact identity, including the nested V2 and V3 Flangus engine archives. The 74-clip R122 listening ZIP is a separate supplement. The public archive restored and verified all 74 of its own assets. The local historical inventory preserves 5,262 additional source paths, including earlier laboratories, native research, FL states and a Windows JUCE cache. That cache does not establish identity with the indexed Quick4 offline kit.

All 25 manifest entries in the nested private R5 Chorus archive verified, including the actual Wobbly Vintage Chorus trial and its fitted settings. Its experimental pass has no corresponding owner vote in that package. The historical Wobbly record includes the moving-delay C pick, the actual-IR B pick and later rounds without a winner. Speakerz has documented R6 C and B identities and later stage-specific picks. The recovered stereo trial still lacks the exact R6 vote-to-audio hash link. Deuce v2.5 remains protected. No new original-preset approval is inferred.
