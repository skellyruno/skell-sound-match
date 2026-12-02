# Opt-in Sound Match fine-alignment diagnostic

The two vendored headers are exact copies of the SkellNative shared code at b67e57ef23698670745c1734bf76894f78ab0084, not third-party source. This tool is intentionally not an automatic correction or proof of take identity. No existing pipeline, presets or audio assets are modified. Use only with known coarse alignment within 63 samples, not a 10ms coarse offset assumed exact.

Build: cmake -S native/spatial -B build/spatial -DCMAKE_BUILD_TYPE=Release
       cmake --build build/spatial --config Release

Use skell_sound_match.spatial_alignment.fine_alignment(source, candidate, sample_rate, coarse_offset_samples, executable=path_to_probe). Arrays are frames by channels. Positive offset means candidate arrives later. The native probe receives bounded interleaved float32 pairs via stdin; no disk audio or network. Require consensus across windows; abstain on ambiguous results. Never use this to override verified take metadata or force an alignment. No default audio changes.

Local Linux GCC Release build warnings-as-errors and 5/5 pytest checks passed, including three noisy signed lags within 0.08 samples, independent noise/silence/stereo antiphase rejection and invalid inputs. Run with SKELL_PAIR_PROBE pointing at the built binary. Windows and full pipeline validation remain outstanding.
