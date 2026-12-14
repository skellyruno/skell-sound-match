# R1.11 — compact cascade refinement and bounded tournament continuation

Resume R1.10 private checkpoint (ZIP SHA256 14d4f6e62afc0be25e74afc3b4dfc5a135556fd9a48881fb6eddae1a38b190fc) and draft PR #2. Verified Quick4 recovery manifest, QA V3 archive and R213 native renderer (SHA256 556580b027f28cf4e8099c0e4594b48c5878d5a9ca6350449a18d650e6e36685). Recovered Nobody's missing exact dry/reference WAVs from Library archive "i dont see nobody here main preset with delay3 and dub and reverb sidechain .zip"; hashes 2c28fe5be24f8bbd7326e5a58b099acfe8f9526742cf3b768e5e8fdc0f103059 and aba7d33182ad81c8e6c02b29ce2e70a938b0b3cb85393c2233aa19f50cdfb786. All 35 distinct source/reference WAV bindings for the 20 paired catalog are now recovered. No substitutes.

Source: 644a71cef095417d96b00840f4169e5ba7120b6d. Keep one tournament, cache original reference evidence, retain two surviving lineages, and extend the earlier search only within a strict render budget. Add bounded local last-node strength/timing proposals and 5/80 ms window dynamics trials. Preserve the existing independent-slot proposal when space is available. For a full rack, append only a curve or output-dependent envelope to the last fully wet compatible native cascade, with no post-wet processing and at most 12 nodes. No reordering or slot identity change. Reject partial-wet/dry-dependent compact changes. Tests: 17 passed (10 existing tournament + 7 compact/budget). Native research uses the same pinned renderer, not a replacement DSP implementation. Full built-in Live Match integration remains outstanding.

| Vocal | R1.10 locked | R1.11 current trial | R1.11 fresh trial | Retained research best |
|---|---:|---:|---:|---:|
| Hop Out | .334327 | .341714 | .339607 | .334327 |
| Overtime | .357709 | .341836 | .357709 | .341836 |
| Speakerz | .491757 | .488564 | .491757 | .488564 |
| SUWOO | .410124 | .462047 | .733083 | .410124 |
| Zaam | .324851 | .323118 | 1.297794 | .323118 |
| Deep Voice | 1.811286 | 1.795348 | 5.438176 | 1.795348 |
| Lonely | .534296 | .550993 | .566327 | .534296 |
| Passionate | .536522 | .579866 | .652105 | .536522 |
| Nobody | .552489 | .524400 | 1.172673 | .524400 |

471 actual native training renders across nine paired experiments and two independent search modes per pair (40 scratch / 22 current per-pair budget). No prior fitted package supplied to scratch search. All candidates selected exclusively from designated training section; original complete Main scored after freeze. Five lower current scores, zero fresh wins against new benchmarks. Overtime and Speakerz reproduce R1.10 scratch scores. No protected preset worsened; all prior states retained. Other 11 pairs and eight unpaired styles not retested. All 20 exact locked packages preserved in private checkpoint. The extended search uses more renders than R1.10; no new speedup claim. Prior R1.10 50.99% scoring-only CPU reduction is unchanged as historical evidence.

Five current champions repeated sample-for-sample with equal nominal/stress latency. Nominal/+6dB stress true-peak estimate (16x): Overtime +2.536/+7.211 dBTP, Speakerz +1.401/+4.785, Nobody +.234/+1.534, Deep Voice -6.793/-5.437, Zaam -14.579/-9.720. All five fail the strict chronological nonregression guard; Zaam and Nobody additionally fail stereo guard. Therefore no production qualification. Deep Voice/Zaam pass peak gates only. No independent take, exact-head Windows VST3, or FL Studio qualification.

Private deliverables: R1.11 HTML 9 groups / 36 track entries / 30 distinct FLAC payloads, exact quantized PCM decode check and JS syntax pass, browser interactions unverified. HTML SHA256 01149d99de3d74f410e12303720a2efb6dc3eb40b6c10da1e40b313b581c524a. Private research ZIP SHA256 3203048e848e79ba50f528553c4ebdb5c5a79be2237f1df4216f084dc53c4f02, ZIP integrity check passed. All paired receipts and exact packages, repeat/stress results, scripts and source tests, benchmark ledger. No private audio or fitted coefficients in Git. No running jobs left at handoff. Prioritize pitch/formant identification for Deep Voice and improve neutral wet reconstruction, gate behavior, and training/generalization tradeoff; preserve strong Overtime, Speakerz and SUWOO. Keep draft PRs and native-first workflow.
