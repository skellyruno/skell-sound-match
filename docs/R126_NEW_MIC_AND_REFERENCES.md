# R126 new microphone, song references and error work

Continues draft PR 2 from e2b8ea2. The owner confirmed that the new audio [vocals].wav is the isolated vocal from Take 2, with Take 2 and KTK as the two song references. DAMN DAMN is the new dry vocal recorded with another microphone.

## Intake and test boundaries

All four original WAVs were copied byte-for-byte into the ignored R126 workspace and verified by SHA-256. DAMN DAMN is 21.028 seconds at 44.1 kHz stereo PCM24. Take 2 and its vocal stem have matching 124.366-second frame counts. KTK is a 121.649-second stereo full mix. The new vocal stem has a different checksum and duration from the older similarly named catalog asset, and its identity stays separate.

Take 2 target sections were frozen at 10–30 seconds for training, 40–55 seconds for development and 80–100 seconds for validation. DAMN DAMN uses 0–8 seconds for training/calibration, 8–13 for development and 14 seconds onward for the later diagnostic. Onoma contributes its first four seconds to the shared style fit and 4–7 seconds to development. The remaining Onoma section, Without You, Wait and Overtime test transfer. Without You and the two four-second stress excerpts have no same-performance processed target.

The shared style sees a calibration prefix from the new microphone. The later new-mic diagnostic is held apart. This protocol measures prefix-calibrated transfer across performances. A matched simultaneous recording on both microphones is still needed to isolate microphone response from delivery and room differences.

## Implemented and rendered

New input-only level calibration measures active 20 ms frames through a 60 Hz detector high-pass. It freezes a bounded scalar gain before rendering. The detector filter leaves the rendered waveform to the actual processing chain.

The shared Take 2 native EQ/dynamics route was fitted from DAMN DAMN and Onoma training audio. Clear, Space and CalibratedSpace variants run unchanged across five dry recordings after their input calibration. The final route adds the existing source-conditioned dynamics and one fixed stereo gain learned from training. The wider route reduces the DAMN DAMN side/mid error to 0.821 dB. Ten existing main/adlib experimental routes were also rendered on the new dry take with frozen effects and input-only calibration.

A bounded three-bell colour calibration toward older dry recordings was tested as another microphone hypothesis. It worsened several later tone diagnostics, including DAMN DAMN and Overtime. It is archived. Gain calibration remains the delivered default.

KTK currently has a full mix available. Three bounded mix-colour prototypes were rendered, using the Take 2 vocal dynamics foundation and limited broad mid/high colour from KTK. The lab explicitly labels those full-mix experiments. An isolated KTK vocal is required for a vocal-target error score and reliable identification of its wet stages.

## New-reference measurements

These are active spectral tone, level-distribution and side/mid diagnostics across different performances. They use a different measure from the established paired composite.

| Dry recording, Take 2 CalibratedSpace | Tone error, dB | Level-distribution error, dB | Global side/mid error, dB |
|---|---:|---:|---:|
| DAMN DAMN later section | 3.000 | 0.554 | 0.821 |
| Onoma later section | 4.400 | 2.832 | 1.383 |
| Without You later section | 5.731 | 4.128 | 0.822 |
| Wait transfer excerpt | 3.927 | 2.929 | 0.133 |
| Overtime transfer excerpt | 3.056 | 2.295 | 0.492 |

The original Space route measures 2.963 dB tone error on the DAMN DAMN later section. The calibrated route trades a small tonal change for much lower stereo-width error. Neither establishes an exact audible match or a universal error below 1.

## Existing preset error work

A bounded phase/dynamics study selected a static peak-expansion hypothesis on the earlier development region. Hop Out MAIN's established paired composite falls from 1.013 to **0.947195**, with gain-matched relative waveform RMS 0.530 and waveform cosine 0.859. This remains an offline phase hypothesis with explicit alignment latency.

Muffle's actual embedded IR was tested at six input gains with dual-mono and mono-to-stereo routes. The selected dual route at twice the raw IR gain measures **3.351730**, compared with the earlier 3.408782 composite. Envelope error worsens while band, width and crest components change, so this is a listening challenger. Wobbly's selected IR route measures 6.160 and regresses against 4.018. Its earlier candidate carries forward.

Alchemist's new phase/dynamics trial measures 1.316 and regresses against 1.060. Recalibrated Adynify, Pray and StayDown original-take trials also regress against their earlier best tone diagnostics. Those original-take trials stay archived. Their separate new-mic transfer renders are explicitly labelled experiments.

The target of 1 remains unmet for most sounds. Established owner picks continue to govern listening decisions.

## Reproducibility and delivery

The new replay tool loads a frozen calibrated-chain plan and explicit native libraries, verifies their identities, computes only input gain from the declared prefix, and renders a float WAV with peak checks. It supports the existing frozen conditioning and width stages. It refuses source, plan and renderer identity changes during replay and existing output collisions. The plan contains no target recording.

Run from the checkout using Python with the project dependencies:

    python -m tools.replay_calibrated_chain DRY.wav PRIVATE_PLAN.json OUT.wav TONE_LIBRARY FLANGUS_LIBRARY --block 127

The actual DAMN DAMN calibrated-space render was replayed through this entry point. Float and PCM24 exports of the same dry samples produce identical Clear-route output. A +6 dB recording followed by input recalibration also produces identical output. PCM16 produces a measured relative RMS output difference of 0.000610. These tests establish file-format and gain stability in the offline engine. Actual cross-DAW plugin-host validation remains open.

61 focused tests passed with the actual native libraries, including calibration, new-take replay, output failure cleanup and existing DSP checks. PCM payload hashes are recorded separately from WAV file hashes because container metadata can vary between exports.

All delivered new renders passed nominal and +6 dB finite/estimated 4x peak checks and native block replay. The immutable private intake, source/reference windows, native engine identities, complete settings, rejected attempts and full-length renders remain in the checkout. The self-contained R126 lab contains 37 groups, 75 candidate slots and 119 verified lossless payloads. It includes original-song context, the Take 2 stem, new-mic and older-dry comparisons, and retained historical anchors. Owner audition and independent matched target recordings remain outstanding.
