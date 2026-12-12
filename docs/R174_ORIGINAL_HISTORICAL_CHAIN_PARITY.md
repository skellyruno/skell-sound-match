# R173–R174 — reproduce the original offline winners, not weaker approximations

Owner direction: recover complete original winning chains and port the original processing rules and frozen coefficients to shared Core, under 3 ms. No new offline fitting; no high-latency mode. No release promotion without component/safety/independent/host gates.

Historical oracle reproduction on original verified recordings: Passionate Main R146 0.747436, SUWOO Main R146 0.956448, Lonely Main R151 0.918799; each original offline render reconstructed sample-exactly from archived recipes.

Actual Linux SkellPresetAlchemistRender built with tested local Core/decoder overlays (not yet committed to Core/Preset branches). R173 adds original R146 parallel blend, EQ, envelope and transient expansion, saved R144 finish, causal minimum-phase EQ substitution and linked zero-lookahead sample guard. R174 adds original R143 85 ms mono basis, R145 conservative primary branch, R151 five-band finish, versioned historical-model resources v3/v4. No new fit. Actual same late-window composite results:

| Stage | Prior native | Offline original | Native historical parity candidate | PDC @44.1k | +6dB stress estimated dBTP |
|---|---:|---:|---:|---:|---:|
| Passionate Main | 1.811899 | .747436 | .751466 | 128 | -1.274574 |
| SUWOO Main | 1.700770 | .956448 | .956443 | 64 | -1.350488 |
| Lonely Main | 2.325203 | .918799 | .944362 | 64 | -1.253951 |

SUWOO original-level nominal replay historical distance .000008, but original-level stress failed ceiling; fixed -0.978512 dB output trim retains shape and introduces ~.979 dB level offset. Passionate late historical distance .006351; Lonely .11382. Scores measure shape, not exact waveform or absolute level. All three selected packages pass actual state restoration/live/offline parity delta zero and tested stress gate. Six old-package comparisons R173 and two R174 legacy comparisons sample-exact. Portable tests 32–192k, finite/reset/allocation/UBSan passed. Sustained CPU, independent takes, Windows VST3, physical FL Studio and stricter component nonregression remain unverified or veto promotion. No incumbents replaced.

Private verified checkpoint Skell_Sound_Match_R174_native_first_checkpoint.zip SHA256 1eababccc285ae840dfe9dcee68b1cb6216416b17684fcc0e4f12872e31c3ace includes exact tested sources, Linux renderer, historical reproduction scripts, candidate packages, receipts, build and test evidence. R174 renderer SHA256 8b781ea54df079c53fb9034827d4fea67acfc080dce62edbf8cbd1fb2927fcf4. Exact source overlay Git blob IDs: HistoricalR146Blend.h 6539c0d4edc2b85bae4556519e0e1b105ea9ef4e; HistoricalR143Finish.h f5ad7eccbf57fd42a8ee557f0b75d0d7a900b35d; MatchedHistoricalModel.h 86ad745d6772802b3f2952ee935344ec26997305; NativeMatchedVocalSerialization.h 22bf9c3e09a50bf4844c92facf054246c1b34064. Do not claim source integration until exact overlays are committed and tested. Base Core 751adea09284a8577d27c02d786ddb4c5f4d24b4; Preset 1db71e424f950b2de1531eada865b1564b8b12b8. No private fitted coefficients or recordings committed.

Next: port Poor Main and all six remaining wet-stage chains directly from exact historical recipes. Recover original modulation phase, echo, room, finishing and protected branch mixes. Improve causal safety/crest behavior with measured accuracy and performance, not another weaker candidate sweep. Keep original archived winners and retained native presets.
