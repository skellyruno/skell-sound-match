# R1.12 — evidence-driven pitch/room identification and earlier dynamics

Recovered exact R1.11 checkpoint SHA256 3203048e848e79ba50f528553c4ebdb5c5a79be2237f1df4216f084dc53c4f02, 35/35 original WAV hashes across the 20 paired catalog, all 10 Quick4 recovery manifest entries and QA V3 archive checksum. Pinned R213 actual Skell Preset preview renderer SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685. Existing score and training windows unchanged. No previous fitted preset bytes passed to scratch search.

Source commits 1201795358c3c679fc7ee91b3fa68c664e218a8a and 36c501cea90c7a4230a26f287dc10192bf1597fc. Add conservative paired voiced-frame YIN-style pitch evidence with temporal consistency, explicit native type-30 pitch/formant starts (parameter mapping checked against Skell Preset source), and earlier active curve/envelope/band-node strength proposals with preserved topology and slot identities. Strong pitch evidence plus a large target side-energy increase opens a native type-18 room lineage (generic bounded parameters, not recovered fitted state), followed by spectral and envelope correction. All candidates use the same tournament and native renderer. Hard budget 40 scratch, 22 current, no independent solvers in the final engine. 27 focused synthetic/orchestration regression tests passed; committed blob hashes equal tested source. The final room-evidence helper additionally rejects complex input; the native paired run used real PCM and was launched before this last validation-only check.

## Three-result report

| Vocal | R1.11 locked | Retained/improved current | Fresh unified scratch |
|---|---:|---:|---:|
| Hop Out | .334327 | .334327 | .331275 |
| Overtime | .341836 | .341836 | .357709 |
| Speakerz | .488564 | .488564 | .491757 |
| SUWOO | .410124 | .410124 | .683198 |
| Deep Voice | 1.795348 | 1.789969 | 1.659361 |

Primary earlier-dynamics campaign on five pairs, subsequent evidence-gated pitch-room search for Deep Voice. Current Deep Voice winner is from the first pitch-aware pass. Preserve all other prior current winners. Two scratch wins against both locked and separately refined benchmark; one new current challenger lower by >.001. Speakerz current .488479 differs by less than .001; retain .488564. Hop current .341714 and SUWOO current .417655 rejected. Overtime current reproduces .341836. SUWOO scratch improves over R1.11 .733083 but misses .410124. Other 15 paired voices and eight unpaired styles not retested. 423 native training renders total including rejected retries (297 in five-pair earlier-dynamics campaign, 55 first pitch-only Deep Voice, 11 focused pitch-room diagnostic, 60 integrated pitch-room Deep Voice). No end-to-end speedup claim.

Deep Voice training pitch evidence: -12 semitones, 118 joint voiced frames, 88.14% support, median absolute deviation .2286 semitones; five other priority recordings abstained. Pitch-only native candidates lost the tournament due to stereo and envelope error. First fresh trial 5.413995, subsequent earlier-dynamics fresh 5.720565; both rejected. Focused pitch-room diagnostic 1.827945 selected on training only. Integrated unified search chooses pitch-room/0.0/0.65/spectrum+room-curve+spectral, 1.659361 complete score, 38 training renders. Its separate current trial 1.797121 rejected, retain first current 1.789969. This is archived research, not an unseen independent transfer result.

## Native repeat/stress qualification

Three selected candidates repeat sample-for-sample and retain the same latency under +6 dB stress. Hop Out fresh .331275, LU -.008611, nominal/stress 16x true-peak estimate -3.0081/-1.1741 dBTP, chronology and stereo fail. Deep Voice current 1.789969, LU -.012375, -6.8083/-5.4471 dBTP, chronology and stereo pass. Deep Voice fresh 1.659361, LU +1.063580, -3.6334/+2.0380 dBTP, chronology fails, stereo passes. No independent new pair or installation approval; preserve all safeguards and prior approved packages.

Private lab: five groups, 20 track entries, 16 distinct FLAC payloads, exact decoded PCM checks after quantization, common group attenuation, JavaScript syntax checked; browser interaction unverified. HTML SHA256 9826b8f640cccc74a581be8759216732712180c880afdc92dd94184f698480e6. Private ZIP SHA256 0e88460ccd5831f191078e5fa3459d101c672bdba1c93e2749aaae0ae07b8fa1; ZIP integrity passed, exact locked benchmark packages and frozen research receipts plus all rejected retries and scripts. Ledger package paths point to separate campaign subdirectories. No private audio, fitted coefficients, package bytes or HTML in Git. No jobs left running. Live Match built-in integration, exact-head plugin build, independent pairs and physical Windows/FL Studio remain outstanding.
