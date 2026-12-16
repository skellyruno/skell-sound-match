# Offline vocal matching

[Final results for 16 December 2026](SOUND_MATCH_FINAL_RESULTS_2026-12-16.md)

Use 44.1 kHz mono or stereo WAV files. Each command creates a new output. The
existing modes, preset state and gates are unchanged.

```sh
python -m skell_sound_match render-match style new-vocal.wav style-reference.wav styled.wav
python -m skell_sound_match render-match vocal-states native.wav target-train.wav result.wav --training native-train.wav --dry-training dry-train.wav --dry dry.wav
python -m skell_sound_match render-match one-shot dry.wav target-train.wav scratch.wav --dry-training dry-train.wav
python -m skell_sound_match.song_stems song.mp3 output-folder
```

Style applies a reference profile to a new vocal. The style experiments used
native preset renders as the input. For vocal-states, render the aligned training
take and the new take through the same existing chain. Supply only the training
section of the paired processed reference. One-shot starts from dry audio and
has no saved chain. It can miss pitch effects, modulation, delays and rooms.
The output has a static peak trim using a 4x estimate. Validate before use.
These are offline research paths, with no automatic installation or promotion.

For song estimates, sum lead, harmonies, doubles and adlibs with instrumental.
Alternatively replace instrumental by kick, 808-bass, snare-clap, hi-hats,
percussion and other-music. Analysis is an extra selective vocal estimate.
The separation is heuristic. Roles overlap and may contain accompaniment.
Optionally specify --instrumental START END in seconds to use a known passage
without singing as a backing dictionary at 44.1 or 48 kHz.

## Fast style pass, 2026-12-16

Run `python -m skell_sound_match render-match fast-style source.wav reference.wav new.wav`.
The spectral fit predicts band energies in memory, then applies one stereo FIR.
The phrase path remains available through `render-match style`. Both take the
native preset render as input for the comparisons below. The dry-only cold
start remains experimental and did not match the strongest retained chains.

On the original seven styles and three source takes, the mean different-take
style error was 3.879 before processing, 2.438 with phrase and 2.368 with fast.
All 21 fast trials improved relative to the input renders. Across the wider
16-style set, fast improved 44/48, while phrase improved 46/48. Reused archive
excerpts are development evidence. Near-mono side levels still dominate Deuce.
No listening promotion or independent microphone qualification was made.

For the Overtime take, median of three local fit-plus-apply runs, excluding
native preset rendering and file I/O, took 0.475 s versus 1.209 s on Deuce
and 0.458 s versus 1.211 s on Alchemist for fast versus phrase. These numbers
depend on hardware and load. They do not measure the full plugin pipeline.
