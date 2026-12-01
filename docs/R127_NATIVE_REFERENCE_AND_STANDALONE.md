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

## Standalone DSP implemented and rendered

The subsequent work renders new challengers through Skell research processing without FL Studio or original-plugin binaries at runtime. The FL scores above remain separate.

| Preset | Earlier standalone composite | R127 standalone composite |
|---|---:|---:|
| Angelic | 2.599675 | **1.368296** |
| Muffle | 3.351730 | **2.317067** |

These use the established repeated same-take diagnostic at 5.94–9.94 seconds. Selection uses the earlier development region. They are numerical improvements and listening challengers, with no new owner approval. Muffle's envelope and stereo errors improve, while its band error worsens to 3.839975 dB. A bounded colour-EQ follow-up did not win development selection and is archived.

The native stereo response processor retains all four L/R paths. Its nonuniform 256/1024/8192-sample partitions preserve zero added latency beyond the response itself. Preparation allocates memory, and processing/reset allocate none. Exact-zero direct-head taps are skipped. The offline bridge and Python identity/geometry checks allow dry-source replay without loading an external effect.

The recovered Gridline Studio reverb research now has a static native adapter with preparation outside processing, bounded settings and saved slot wet mixing. On the tested Angelic state, isolated native reverb output versus the original-effect capture has relative waveform RMS about 5.8e-8 on both Club and DAMN DAMN. Fresh repeat and 127/256 block results are identical. The 24-second test processed in 0.231 seconds in the observed run. This is component evidence for that static state, not general reverb parity or a production performance guarantee. The upstream dependency remains pinned at bc857c1808378410420cdd40d8585b0be6fbfbb4, FullReverbRef.h blob 418b59cd3f1ec24863ded5df1056f4d546e53f86.

Angelic's full challenger uses its previous fitted direct foundation, recovered native Chorus/Flangus, a four-path saved-delay response model and the compact native reverb. Its direct foundation still includes offline oversampled saturation. Muffle rebuilds from the original input-stage print with a settled filter response, two native compressor stages, the convolver response, native Flangus and an approximate wet response. It also has a full DAMN DAMN transfer render with input-only calibration.

Angelic's nominal, +6 dB and unrelated-input estimated 4x peaks are -5.730, -1.500 and -4.208 dBTP. Its block replay maximum difference is 5.96e-8. Muffle's corresponding peaks are -9.120, -5.712 and -6.195 dBTP, with exact block replay. Its DAMN DAMN transfer peaks at -6.089 dBTP. These are offline reconstruction estimates, not certified true-peak measurements.

## Rejected models and remaining gaps

The first float export profile bypassed insert effects. Dry-only captures were detected and rejected before model acceptance. Repeated captures explicitly enabled effects and restored the prior export preferences afterward.

Muffle's cold-start filter response initially failed. A one-second silent preroll resolved the startup-settling problem. The resulting standalone filter has relative waveform RMS 0.000542 on Club and 0.000369 on DAMN DAMN. Muffle's convolver model measures approximately 6.1e-7 on both recordings. Angelic's delay response measures 0.000065–0.000074.

Zaam's EQ model still has about 0.105–0.108 relative waveform error after preroll and is rejected as a faithful linear clone. Muffle's combined reverb/Delay 3 response has about 0.157–0.160 error. Recovered compact reverb/Delay 3 code reduces those component errors to about 0.113–0.149, which remains insufficient for parity. Delay modulation/nonlinearity remains unresolved. A new Angelic two-compressor reconstruction failed during parameter search when attack exceeded release. That bound was corrected, and the delivered Angelic challenger instead preserves the earlier direct foundation.

Wobbly, the rejected modern-main targets, Take 2/KTK style matching, missing original main-effect dependencies and exact historical vote-to-hash gaps remain open. Presets with no new verified gain retain their earlier candidates. The full production Skell Preset rack integration, remaining offline DSP ports, packaging of private settings/responses, live callback timing and owner listening approval are still required. No claim is made that all errors are below 1.

Native checks cover 35 stereo-matrix convolution/block/reset cases, seven nonuniform partition boundary/reset cases, and four static reverb rates from 44.1 to 192 kHz with zero measured callback allocations. The Python bridge also checks independent convolution, cross-channel routes, input immutability, silence, gain stress and invalid inputs. CI now builds these native checks against the pinned public source. Exact-commit CI status must be checked after pushing.

The private R127 self-contained lab retains all 37 active groups and replaces the third Angelic/Muffle slots with these standalone challengers. It includes the new-mic Muffle transfer. Lossless payload hashes and JavaScript syntax are verified during assembly. All prior labs and audio remain preserved.

59 focused Python tests passed with the actual tone, Flangus and matrix native libraries enabled. The lossless R127 lab is 175,515,975 bytes, SHA-256 404959df4d0425a9040eb4ee8fa9e225ffdfe3cf168b638db7a1c70c6a68053c.

## Runtime and promotion boundary

FL output may provide isolated-effect targets for diagnosis and independent comparison. A delivered recreation must render from the original input using Skell code and frozen settings, pass deterministic replay and safety checks, and be evaluated on separate recordings. Captured linear responses, where valid, must be distinguished from complete nonlinear or modulated effect models. The original plugin binary must not be required by the standalone replay.

Private original audio, generated audio, FST/FLP states, fitted parameters and listening labs remain in the ignored workspace. No FL replay result changes an owner-approved historical selection.

Primary references used for host diagnostics: [Image-Line command-line export documentation](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/fformats_save_export.htm), [Panagement 2 guide](https://www.auburnsounds.com/downloads/Panagement%202%20User%27s%20Guide.pdf), and [Pedalboard state/processing API](https://spotify.github.io/pedalboard/reference/pedalboard.html).

