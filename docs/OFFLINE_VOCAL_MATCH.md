# Offline vocal matching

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
