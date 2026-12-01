# R128: original main vocals, rejected styles and Take 2

This pass continues the standalone objective across main vocals and Take 2. No original plugin or FL Studio runtime is required by the rendered candidates. Numerical errors remain supporting diagnostics and do not establish audible similarity or owner approval.

## Repeated-processing regression

The older private original-main fitting helpers used ascontiguousarray on a transposed source before an in-place native call. For Fortran-layout audio, that transpose can already be contiguous, so the native operation can change the cached input. A reproduced EQ trial changed the input by up to 0.066701, and a compressor trial by 0.116285. Repeated optimization calls could therefore process previously processed cached samples.

Those helpers now allocate owned planar buffers. The same checks on a read-only Fortran input report zero input change. The shared owned_audio.planar_copy helper is used by the current public dry chain and stereo response bridge. Tests cover C, Fortran, strided and read-only arrays, independent buffer ownership and repeated-trial stability.

Existing historical audio, states and measurements are preserved. A search-history bug does not automatically invalidate a measurement of a saved recording. New fits replay from original input through fresh state and assert that source arrays remain unchanged. The R126 public dry-chain path already copied its input through gain multiplication and did not share this private-helper aliasing bug.

## Original main-vocal work

A bounded eight-bell retune preserved the established native EQ/dynamics recipe, rebuilt each trial from its original input, and selected strength on the earlier development region.

| Original main | New paired composite | Disposition |
|---|---:|---|
| Alchemist | 1.009385 | New standalone challenger, previous best 1.059878 |
| Speakerz | 0.721961 | Retain earlier 0.687464 |
| Hop Out | 1.348433 | Retain earlier 0.947195 phase/peak-shaping candidate |

The repeated diagnostic frame boundaries remain those declared in the previous main-vocal replay plans. A separate Alchemist compressor search did not beat the new baseline in development selection. Alchemist's documented input is already REC-printed. No claim is made that applying MAIN alone to untreated dry vocals recreates the entire recording chain.

Adynify, Pray, StayDown, I Guess I'm In Love and Audio Vocals were also rendered and measured in the bounded main-style study. Adynify, Pray, StayDown and Audio Vocals did not justify replacing their earlier candidates. I Guess's new tone diagnostic is 7.741592 dB, which is still far from the requested target. Historical owner rejections are unchanged. Blank votes remain no decision.

## Take 2 across dry recordings

The Take 2 pairing remains the owner-confirmed isolated vocal stem from the new upload, with the song and KTK retained separately. The similarly named older vocal asset is not substituted.

The first EQ-only retune failed development selection. The established calibrated-space route carried forward.

The next experiment replaces the earlier four-band conditioning model with one shared eight-band model. It uses the same DAMN DAMN and Onoma training prefixes, frozen input-only gain calibration, separate development regions and the earlier later-section diagnostics. It does not stack a second conditioning model on top of the first. The public fitter now accepts bounded explicit band edges, with its original four-band default preserved. A synthetic unseen-recording test checks that the fitted eight-band colour transfers.

| Dry recording | Prior calibrated-space tone, dB | Eight-band challenger tone, dB |
|---|---:|---:|
| DAMN DAMN | 3.000267 | 2.959549 |
| Onoma | 4.399925 | 4.306583 |
| Without You | 5.730589 | 5.745821 |
| Wait | 3.926901 | 3.894293 |
| Overtime | 3.056361 | 3.197387 |

The result is mixed. Some tone and width diagnostics improve, while level distribution worsens on several recordings and Overtime tone regresses. This is a genuinely different listening challenger, not a demonstrated general improvement or a match below 1. All five renders passed fixed-prefix replay and nominal/+6 dB estimated 4x peak checks.

These cross-performance tone errors are in dB and are different from the original-main paired composite. Neither metric measures perceptual similarity. Matching microphone level alone does not establish microphone-response or DAW-host parity.

## Verification and listening delivery

83 focused Python tests passed with actual tone, Flangus and stereo-response native libraries enabled. Coverage includes buffer ownership, calibrated replay, dynamics fitting, eight-band transfer, matrix convolution, preserved FL event boundaries and listening export. The combined offline lab has 38 active groups, embeds lossless audio, and passes payload checksum checks and JavaScript syntax validation. Its size is 176,943,941 bytes and SHA-256 is 265034d7a246c0f044ca47988d942da8558b1ffc879da0f8ce78586ae139d936.

The Take 2 groups retain Clear and CalibratedSpace and add the eight-band challenger. A separate Alchemist MAIN group uses exact aligned diagnostic frames and labels the input as REC-printed. Earlier owner comparisons and the R127 adlib challengers remain present. Regressed main-style experiments are kept in the private archive.

## Carry-forward and remaining work

R127's standalone Angelic 1.368296 and Muffle 2.317067 challengers remain available, with their documented tradeoffs. The native reverb and four-path response code, original sources, frozen settings, failed trials and prior survivors are preserved.

Most sounds remain above the requested error target. The modern rejected main styles need more than the tested EQ retune. Exact nonlinear dynamics, moving-delay character, Wobbly history, KTK vocal isolation and production Skell Preset rack integration remain unresolved. Earlier owner-approved Young Thug, Alchemist and Benjifr sounds are unchanged.

