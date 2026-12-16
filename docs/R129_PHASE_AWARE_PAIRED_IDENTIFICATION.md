# R129: phase-aware paired identification

The owner requested stronger dry-to-processed identification and standalone recreation. Alchemist and Angelic were frozen throughout this round. No owner approvals were changed.

## Implemented and measured

Speakerz and Hop Out now have new challengers rebuilt from their authenticated original inputs: a frozen four-path stereo response, followed by the existing independent native linked compressor. These replace the previous candidate chain for this experiment; they do not process an archived candidate recording. Response coefficients, compression settings, input/reference hashes, fitting trials and audio remain private.

The response was fitted only on the established training prefix. Six response configurations were compared on the existing development region using gain-matched waveform residual. Compression search used training evidence, with development selection among a bounded shortlist. The established later excerpt was evaluated after those choices. These excerpts have been used in earlier rounds, so they are later diagnostics, not a newly independent validation set.

| Main | Earlier best paired composite | New native composite | New gain-matched waveform relative RMS | New waveform cosine |
|---|---:|---:|---:|---:|
| Speakerz | 0.687465 | 0.641528 | 0.190506 | 0.981854 |
| Hop Out | 0.947195 | 0.878555 | 0.283541 | 0.959802 |

The earlier **direct** native candidates had waveform relative RMS 1.150458 / 1.365740 and cosine 0.338223 / 0.067378 for Speakerz / Hop Out respectively. Those waveform comparisons are against the direct candidates, not the separate historical phase alternatives. The table's earlier composite column uses the best established composite for each main. A cosine is not a perceptual similarity percentage. Owner listening is still required.

`NativePairedTransfer` replays the response through the existing native stereo convolution bridge, followed by eight-control native compression. It uses no reference samples, FL process, original effect binaries or learned neural runtime. Its fixed response is specific to 44.1 kHz. There are 64 samples (1.45 ms) of explicit lookahead, compensated in offline exports. A streaming integration must report that latency. This is a standalone offline take renderer, not completed Skell Preset rack integration or an exact original-plugin clone.

`tools/replay_paired_transfer.py` checks the frozen model and native-library hashes, rejects incompatible input rates, refuses output overwrites, rechecks dependencies after rendering and publishes only finite audio passing the estimated 4x peak limit. Its plan schema is `skell.native-paired-transfer.v1`; the private NPZ contains `impulse[taps,input,output]`.

## Audio and stress verification

Both full takes rendered through the native path. Repeating at block sizes 256 and 127 gave exactly identical output. The file replay utility matched the checked render within 1e-6. Nominal, +6 dB, Wait, Overtime, DAMN DAMN and silence passed finite-output and estimated peak checks. Safety trim was frozen from the training prefix and Wait stress input before checking the later inputs.

| Main | Full take peak | +6 dB peak | Overtime peak | DAMN DAMN peak |
|---|---:|---:|---:|---:|
| Speakerz | -6.138 | -3.531 | -7.419 | -8.016 |
| Hop Out | -6.272 | -5.776 | -8.819 | -7.171 |

Peaks are estimated dBTP using 4x resampling. Silence remained zero. Speakerz processed 1,058,188 frames in 2.27 s; Hop Out processed 2,268,179 frames in 4.92 s, measured once under concurrent Windows research workloads, not a real-time CPU guarantee. Independent source recordings were rendered, but corresponding processed target prints are unavailable; cross-microphone matching accuracy remains unverified.

## Wobbly and failed experiments

Local stereo tracking now measures interchannel level, apparent correlation lag, confidence and level over time. Correlation lag can be ambiguous with periodic vocals, polarity, reflections and multiple wet paths; it does not uniquely reveal a delay setting. Silence is confidence-gated. Periodic gain fitting produces frozen harmonic controls without storing reference audio at replay.

A Wobbly 8.7 Hz gain hypothesis reduced the later composite from 4.017852 to 3.709060. However waveform relative RMS changed only from 1.299447 to 1.296410, and cosine from 0.155719 to 0.159660. A 90-degree phase ablation worsened the composite to 4.754927. This supports a useful timing hypothesis but falls far short of recovering the whole modulation chain. It stays experimental and does not replace the survivors.

Fresh dry-to-processed sparse periodic models also failed to improve Wobbly, Zaam and Muffle: later composites 6.628254, 5.795506 and 4.755392. They were archived. A static Deuce response plus input-conditioned dynamics achieved 5.642175 against the disputed later MAIN reference; it is diagnostic only and was not promoted. These results reinforce the need for the correct time-varying and nonlinear stage architecture, not more EQ corrections.

## Reusable bug fix and tests

The existing FIR fitter mishandled `lead=0`: Python's `[-0:]` selected the entire impulse, and zero-length fades could fail. Zero-lookahead fitting now retains the direct tap, returns the requested causal support and validates evidence/support. Existing positive-lookahead fading is preserved. A synthetic unseen-input transfer and causal-prefix regression exercise this path.

The full Python suite passed: **1,079 passed, 27 skipped**. Focused native/FIR/movement/dynamics checks passed **45 tests**. After adding file-replay/hash/overwrite coverage, the native paired-transfer file passed **6 tests**. Optional native tests used the actual built matrix and compressor libraries. These are implementation and signal checks, not listening approval.

The new private offline lab retains all 38 comparison groups and 121 unique lossless payloads. Speakerz and Hop Out each retain two native survivors and add the new challenger; Wobbly's gain trial is explicitly experimental. All embedded hashes and lossless signatures, the loudness-matched playback peak bound and JavaScript syntax were checked. The HTML is 176,735,798 bytes, SHA-256 `f7f82389954bef09163f98881d383be4eaf300ca113ef78b0aa595ed3a6f692d`. Alchemist and Angelic group definitions are unchanged from R128.

## Research used and next constraints

[Differentiable All-pole Filters for Time-varying Audio Systems](https://diffapf.github.io/web/) demonstrates recursive time-domain models for phasers and compressors. It motivates identifying Wobbly's moving filter and dynamics separately, rather than treating a whole recording as a static spectrum. No code or pretrained weights from that project were incorporated.

[ST-ITO](https://csteinmetz1.github.io/st-ito/) separates production style from performance content using an audio style representation and inference-time parameter search. [DeepAFx-ST](https://github.com/adobe-research/DeepAFx-ST) also estimates interpretable effect controls from input/reference audio. These are relevant to Take 2's different-performance problem; neither establishes sample-exact recreation of our presets. No claims are made that these systems were installed or evaluated here.

Zero paired waveform error remains an exact-reproduction target, not an achieved result. Missing nonlinear stages, time-varying phase, modulation state, routing and latency still need recovery. Take 2 remains on its separate cross-performance protocol. Alchemist, Angelic, owner winners and all earlier audio/states remain preserved.
