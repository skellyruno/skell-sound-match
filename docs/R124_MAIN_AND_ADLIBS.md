# R124 main vocals and adlibs

Continues draft PR 2 from b346fa6. The listening package focuses on main vocals and adlibs. The immutable R122 Young Thug, Benjifr and Alchemist choices remain available. No new owner votes were received.

## Implemented

The new calibration helper fits the cascaded bell response jointly and includes a bounded fourth-order high-pass. Independent band differences previously became overlapping bell gains. The matched main chain now exposes all eight controls of the existing native linked compressor, including knee, peak blend, parallel wet and makeup. Its original four-control ABI and replay defaults are preserved. Optional high-pass support in the offline dry renderer reproduces the saved modern-vocal recipes.

New original MAIN renders fit the verified input stage, native EQ, native dynamics and a final native EQ stage. Alchemist input has printed REC processing. Hop Out and Speakerz MAIN have dedicated references and excerpts in the listening file, separate from full-effects comparisons. A fixed causal phase hypothesis for Hop Out passes the earlier development guards and is available as a second choice. The other phase hypotheses failed those guards and remain archived.

Adlibs start from the authenticated original Club input-stage print. Saved native Chorus and Flangus states and actual embedded IRs run in recovered order where supported. Angelic and Zaam have bounded tail alternatives; Angelic uses an echo identified from its isolated no-delay/full pair. Wobbly also has the previously researched native MovingWobble engine from Core df9e7ccd3e0083fd222d7839dcafd045b73c5287, with source blob identities recorded privately. Flanger/Phaser, HRTF and original reverb parity remain unresolved.

## Measured audio

The paired error uses the existing weighted band, envelope, width and crest measure. Cross-performance tone error uses active level-group spectral descriptors on the previously inspected final quarter. The two measures have different units and scales. These figures establish diagnostic changes. Owner listening is pending.

| Main stage | R124 paired error |
|---|---:|
| Speakerz MAIN | 0.988295 |
| Hop Out MAIN | 1.076978 |
| Hop Out MAIN causal phase alternative | 1.012708 |
| Alchemist MAIN native direct | 1.253061 |

Alchemist's preserved R121 choice measures about 1.28 on the matching excerpt. Its new direct chain still has a large phase-dependent waveform residual. Speakerz and Hop also retain substantial waveform differences despite low composite scores.

| Modern main | Prior best tone error, dB | Best new tone error, dB |
|---|---:|---:|
| Adynify | 5.423 | 5.095 |
| Pray | 5.449 | 4.775 |
| StayDown | 6.247 | 5.336 |
| Audio Vocals | 7.624 | 6.738 |
| I Guess | 7.784 | 9.259 |

I Guess's new trial regressed and is archived. Adynify and Pray also have drier alternatives with lower envelope error but larger tone error. Neither is promoted by its score.

| Adlib | Prior paired error | New paired error |
|---|---:|---:|
| Muffle | 3.961 | 3.409 |
| Zaam | 6.384 | 4.218 |
| Angelic | 3.349 | 2.977 |
| Wobbly | 7.344 | 4.483 |

Wobbly's envelope error remains about 10.56 dB. Its historical exact winner hash remains unresolved. Deuce's disputed MAIN trial failed and stays outside voting. Its established v2.5 preference remains protected.

## Verification and delivery

All ten modern exports replay from saved recipes after high-pass integration within PCM24 quantization. Native dynamics match the existing Python research law across five rates and preserve legacy ABI output. Original main native replay matches the Python law sample-for-sample. Saved Chorus tests cover silence, stressed input, rate and block changes. Wobbly motion replay is block-exact at 32, 44.1, 48, 96 and 192 kHz, and preserves digital silence. New eligible audio underwent +6 dB input and unrelated-input transfer peak checks. Wait and Overtime are development and transfer recordings already inspected in R123; they do not supply independent matched target prints.

Private manifests preserve every source, reference, engine, fitted state, offset, selection window, failure and emitted-audio hash. The R124 self-contained file has 18 groups, 40 candidate slots and 67 exact lossless payloads, with synchronized switching, loudness matching and feedback export. It retains archived full-effects comparisons and a reference-only Deuce diagnostic. Rejected historical R122 choices are archived. Audio, proprietary engines, fitted parameters and generated HTML remain in the ignored workspace.
