# R127: native reference recovery and standalone recreation

The deliverable is Skell DSP that recreates the sound without FL Studio or the original plugins at runtime. Replaying an existing FL preset is a reference check. Its errors must never be presented as errors of the standalone Skell recreation.

## Corrected interpretation of the low errors

R125 Speakerz MAIN's 0.687464 and R126 Hop Out MAIN's 0.947195 established paired composite came from the offline Skell research path. That path uses native EQ/compression, and Hop Out also uses fitted phase and bounded peak shaping. It runs without FL Studio. These are repeated same-performance diagnostics, and the complete paths are not integrated into the Skell Preset production rack.

R127's initial Muffle 0.415034, Angelic 0.491787 and Zaam 0.751919 came from running the original saved chains in FL Studio 25.2.5.5319. They are **FL reference-replay results**, not standalone improvements. The corresponding earlier standalone bests remain 3.351730, 2.599675 and 3.980114. The FL Wobbly replay measures 4.153182 and does not beat the earlier standalone 4.017853. Owner approval remains separate from every numerical result.

The supplied FST files were already available. What changed was the ability to render the installed complete effect chains, with saved slot wet mixes, mixer level and stereo separation. Earlier research reconstructed unsupported parts using fitted native processing. Having the preset state alone did not supply those original effect implementations.

## Implemented parser correction

The observed FL 26.1.6.5639 prefix stores three bytes in event 172. Reading four bytes consumes the following event tag, breaks the event boundary and can lose the first effect. A bounded shared event decoder now recognizes only the verified version/build/flag prefix and keeps plugin state payloads opaque. The original Alchemist state now parses all seven effects, including both EQs. Regression tests cover first-effect identity, raw-state preservation, invalid flags and opaque payload boundaries.

This fixes state recovery. It is not a newly matched audio algorithm.

## Native reference checks and limits

The isolated dry fixture reproduced the original source with zero sample offset, fixed gain approximately 0.707085 and relative residual 0.000150 at 16-bit export. Removing the diagnostic export override enabled the saved 32-bit float export profile. No source file, original FST, historical candidate or owner vote was overwritten.

The installed Panagement 2 VST3 loaded the exact 202-byte recovered component state. All 44 exposed control values matched exactly and state readback was byte-identical. Fresh fixed-block renders repeated exactly. Changing the block size from 256 to 127 changed output by up to 0.025238 before output trim. Adding that plugin to the earlier incomplete Wobbly approximation regressed the result. That trial stays archived.

The original main-preset FL batch encountered a missing WaveShell1-VST3 15.0_x64 dependency. The batch was stopped instead of accepting output with an ignored effect. Main-chain native parity is therefore unverified.

## Standalone work boundary

FL output may provide isolated-effect targets for diagnosis and independent comparison. A delivered recreation must render from the original input using Skell code and frozen settings, pass deterministic replay and safety checks, and be evaluated on separate recordings. Captured linear responses, where valid, must be distinguished from complete nonlinear or modulated effect models. The original plugin binary must not be required by the standalone replay.

Private original audio, generated audio, FST/FLP states, fitted parameters and listening labs remain in the ignored workspace. No FL replay result changes an owner-approved historical selection.

Primary references used for host diagnostics: [Image-Line command-line export documentation](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/fformats_save_export.htm), [Panagement 2 guide](https://www.auburnsounds.com/downloads/Panagement%202%20User%27s%20Guide.pdf), and [Pedalboard state/processing API](https://spotify.github.io/pedalboard/reference/pedalboard.html).

