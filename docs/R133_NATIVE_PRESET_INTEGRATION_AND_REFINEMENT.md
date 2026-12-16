# R133: native presets and continued matching

December 2, 2026. Owner listening remains authoritative. No new listening approval
or production replacement is recorded. Alchemist/Angelic DSP and historical approved
audio remain preserved.

## Native playback implemented

The six frozen R132 styles now run inside Skell Preset through shared SkellCore:
Adynify, Pray, BabyStayDown, Young Thug, Benjifr and Take 2. This ports the previous
offline direct stage as well as native wet engines. Playback uses native high-pass,
eight-band EQ, compression, split de-essing, oversampled coloration, optional causal
conditioned bands, native Flangus, filtered stereo feedback delay, wet ducking,
Studio room and wet-only stereo width. No Python, original FL plugins or reference
recordings are used during playback.

- [SkellCore draft PR #55](https://github.com/skellyruno/skellcore-vst-template/pull/55):
  `ea87e7896b7189289bd363798310f3364f48ff3f`.
- [Skell Preset draft PR #102](https://github.com/skellyruno/skell-preset-vst/pull/102):
  `b6c3f1d06774335e743ff0baa8c642bc111da938`.

The consumer merges preview-base audio-export fixes through
`aa41dea15cd4a625b2822838921b0f1822ccc40e`, retaining matching restoration and latency
accounting for live/offline preparation. Bounded data-only imports, host-state
recall, prepared engine publication and deferred reclamation are implemented.
Input, motion, delay and room controls affect real processing. The oversampled
residual path reports/compensates 20 samples of latency. Send filters are redesigned
at the host rate, agreeing with an independent SciPy oracle within 6.7e-16 across
five rates/two cutoffs.

The private builder verifies frozen-plan hashes and adds six trials to the previous
39 unchanged bank entries. Public default builds do not obtain the private fitted
bank. The local owner test build embeds 45 entries and includes importable presets.
Main/Favorites displays one managed Alchemist and hides the older factory preview;
its DSP and archived algorithms were not changed.

## Verified and unverified

- Windows x64 VST3 compiled with cached JUCE 8.0.12 and pinned native dependencies.
- Actual native Flangus/room chain passed 32/44.1/48/96/192 kHz tests: zero measured
  block-size differences, 20-sample PDC, preset roundtrip and invalid/wrong-type/deep
  recipe rejection. Bounded +6 dB/alternating-return-control stress passed with
  finite output below full scale and zero measured callback C++ allocations.
- Twelve complete native-chain comparisons (six styles on Onoma and different-mic
  DAMN DAMN) differed from R132 by at most 7.83e-7 samples, excluding final padding.
  This measures port agreement, not artist similarity.
- Six full DAMN DAMN renders through the actual SkellPresetAudioProcessor passed
  finite/true-peak checks. Relative RMS against R132 after the first second was
  below 5.17e-5. All six import/state/live/offline checks passed with zero measured
  difference and 20-sample PDC after the base merge.
- Local real JUCE Quick4: four scenes, zero interaction failures including the
  canonical Alchemist count. The loaded Sound Match face was inspected. No browser
  verification or screenshot workflow was used.
- The optional Adynify trial also passed actual processor Onoma/DAMN DAMN
  nominal/+6 dB renders, state/live/offline parity and challenger agreement.

Private receipts are under `private_workspace/recovery/R133/`. FL Studio scan,
project reload/listening, sustained multi-instance CPU and genuinely independent
processed validation remain unverified. Callback allocation testing measures C++
allocation calls, not every possible allocator. No new Core/consumer Actions success
is claimed; exact-head PR workflow queries returned no runs.

## Further matching from original dry

Further native-compatible direct recipes retained R132 wet settings. Onoma/Without
You/Wait development sections selected alternatives; later portions plus Overtime
and DAMN DAMN provided repeated diagnostics. These recordings/references have been
examined before and are not a fresh holdout. No reference audio entered output.

Take 2 tested baseline plus eight bounded EQ changes. Adynify tested nine
evaluations across direct gain/high-pass/compression/de-essing/drive. One negative
gain trial was clamped to baseline by that experimental script: eight distinct
recipes, not nine. The subsequent four-style sweep deduplicated recipes and allowed
negative input gain correctly: eleven distinct trials each for Pray, BabyStayDown,
Young Thug and Benjifr, including gentler EQ and slower dynamics. The original study
is preserved rather than rewritten to hide its duplicate.

Mean errors on the five later repeated source diagnostics:

| Style | Tone R132 -> trial | Level-envelope R132 -> trial |
| --- | ---: | ---: |
| Adynify | 5.515872 -> 5.468627 | 1.723923 -> 1.506923 |
| Pray | 4.919572 -> 5.086453 | 2.127838 -> 2.051065 |
| BabyStayDown | 4.748570 -> 4.960328 | 2.104885 -> 1.957608 |
| Young Thug | 4.942265 -> 4.837304 | 2.172379 -> 1.925904 |
| Benjifr | 6.120344 -> 6.101729 | 3.489197 -> 3.470203 |
| Take 2 | 3.871524 -> 3.884929 | 1.716366 -> 1.667381 |

These descriptor units are not a common perceptual error scale. Adynify's modest
+2 dB direct-drive trial improves envelope measurements on five sources and tone
on four, with a small Without You tonal regression. Benjifr's small mean gains hide
individual regressions. Pray/BabyStayDown/Take 2 development gains did not generalize
to mean later tone. Young Thug's selected +3 dB trial failed the +6 dB Overtime gate
at -0.333 dBTP; its unsafe render was withheld. It does not replace R132.

The six R132 profiles remain retained. One separate **Adynify R133 Drive Trial**
provides an optional importable A/B without claiming approval. Actual processor
Onoma nominal/+6 dB peaks were -7.961/-5.252 dBTP; DAMN DAMN -5.887/-3.189 dBTP.
The change is +2 dB before direct dynamics/coloration, rebuilt from dry.

## Local delivery and open work

The owner-local development ZIP includes the complete VST3 bundle, six R132 presets,
optional Adynify trial, readme, exact source/dependency archives, licenses, build
manifest, file checksums and test receipts. The private packager checks ZIP CRCs,
contained hashes and x64 PE/module identity. Personal fitted data is not published.

Default input is calibrated for DAMN DAMN. Other recording levels require global
input adjustment; no automatic live gain rider was added. R131 paired original
FIR/limiter research remains separate from these six live styles. Exact modern wet
states, Take 2 character, several original complete chains, Wobbly winner recovery,
missing assets and owner listening remain open. Errors are not all below one or
zero. Lower descriptor measurements alone do not establish audible improvement.
