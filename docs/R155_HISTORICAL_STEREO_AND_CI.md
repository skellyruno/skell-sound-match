# R155 — historical stereo correction and native consumer CI repair

Verified available 36 modular packs: 1448 exact decoded asset identities, 1770 paths; no missing history packs recovered. Retrieved latest named Quick4 cache and verified Quick4 and VST3 QA SHA256. R154 Core and Preset recorded CI passed; Sound Match Linux and Windows failed solely because test_native_consumer required SKELL_SPARSE_ECHO_LIBRARY without building it (1228 passed, 86 skipped, 1 failed per job). R155 test fixture builds pinned portable native source with CMake when no library supplied; does not skip or remove the failing test. Six focused native consumer tests passed locally with environment variable absent using restored R123 source plus exact R154 sparse adapter path; full current suite/Windows CI remains unverified.

Completed three previously unfinished stage searches using their frozen R154 kernels: 14 scored trials total. UP separation with flangus original-26 qualifies 1.244833 -> .933348 relative to safety-trimmed unprocessed stage input. UP flangus with separation original-27 baseline 3.997527, no qualified development candidate; UP delay without flangus/separation original-28 baseline 5.764684, no qualified development candidate. No historical owner winner overwritten.

32 further training/development two-band stereo trials across four reconstructed historical stages. Fixed causal 1800 Hz first-order side split, train-derived low/high side gains, bounded strength and output trim, no reference audio in render. All four qualify, including cumulative component and absolute RMS tolerance checks against initial stage input on repeated later diagnostic. Full source-only replay exactly repeats; nominal and actual +6 dB peaks pass.

| Stage | Previous | New paired score | Absolute RMS mismatch |
| --- | ---: | ---: | ---: |
| Wait Delay original-12 | .571381 | .365521 | 7.658642 dB |
| Wait Flangus/separation original-13 | 2.190851 | 1.133542 | 6.505423 dB |
| Plan combined original-15 | .702743 | .485435 | 6.637755 dB |
| UP separation with Flangus original-26 | .933348 | .163871 | 8.377768 dB |

All stress estimated true peaks <= -1.249998 dBTP. These are isolated-stage research candidates; not new full-chain scores or verified improvements over historical owners' winners. Earlier Wait .432 is protected; comparable protocol/history not established. Substantial absolute-level mismatch persists; no fresh independent takes. Newer stages not rerun during this batch. Three new sub-.5 stage candidates do not establish full-catalog sub-.5.

Core 36047bb64e2a51402832b55a587ef4efea6498d8 adds fixed causal MatchStereoFinish header and native_stereo.py binding; portable C++17 release test passed at five sample rates, four actual vocal stage replay comparisons at nominal and +6 dB, max absolute difference 2.4051e-33. Offline parent FIR (Wait Flangus and UP) still research, sparse parent stages can use Core echo. Native correction available as explicit library call; no plugin rack insertion or full shared live optimization integration. CMake fixture compiles hash-pinned vendored source, matching Core blobs; native source snapshot is not an independent implementation. Update pin from Core. Private fits and audio excluded from Git. No production preset or state IDs changed.
