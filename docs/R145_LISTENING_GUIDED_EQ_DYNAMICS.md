# R145: listening-guided EQ and compression refinement

Continue draft PR #2 from R144. Owner reported remaining basic high-frequency and compression differences. Supplied R144 feedback JSON has an empty feedback array; no individual winner was inferred. Preserve approved sounds and all R144 audition choices.

Ten new-target stages: reproduce retained source-only baseline, search restrained broad EQ, stereo width, level-dependent compression and transient finishing using training and development windows; conservative second pass limits correction magnitude. Later diagnostic window remains the established repeated window, not fresh independent validation. Selection retains previous sound unless component tolerances and nominal/+6 dB true-peak gates pass. Four original source recordings, no reference audio in runtime.

| Stage | R144 | R145 retained | Lowest measured R145 or unchanged baseline |
|---|---:|---:|---:|
| Passionate main | 1.086734 | 1.086734 | 0.748842 |
| Passionate flangus | 1.562746 | 1.562746 | 1.562746 |
| Passionate full | 1.410280 | 1.410280 | 1.410280 |
| Lonely main | 1.079523 | 1.060143 | 0.910489 |
| Lonely chorus/flangus | 0.992858 | 0.992858 | 0.992858 |
| Lonely full | 1.550811 | 1.354658 | 0.941532 |
| Poor main | 1.806602 | 0.944041 | 0.944041 |
| SUWOO main | 1.587727 | 1.259195 | 0.988896 |
| SUWOO flangus | 1.256541 | 1.256541 | 1.165755 |
| SUWOO full | 1.519564 | 1.317749 | 1.188408 |

Five newly retained stages reproduced exactly with zero max sample difference on source-only replay. Worst +6 dB estimated true peak -1.186744 dBTP. Poor intermediate 1.036099 then conservative 0.944041. Lower-score rejected candidates stay available for listening, not automatic promotion. Passionate flangus/full searches found no qualifying development alternative and did not produce a fresh later-window trial. Lonely chorus retains R144. These separately fitted offline stages are not a completed real-time rack.

Six modern styles: twelve bounded native variants per style including baseline; five recorded source diagnostics per selected style and actual stress rerenders. Adynify baseline is the verified optional R133 drive variant, not the older R132 style. Adynify tone 5.468627 -> 5.305327, level 1.506923 -> 1.396730, width 1.314416 -> 1.327265; BabyStayDown tone 4.748571 -> 4.622193, level 2.104886 -> 2.008903, width 2.464715 -> 2.525665. Both pass declared per-source research tolerances and safety, with small mean width tradeoffs. Other four styles retain baseline: Pray candidate 4.913763 tone, Benjifr 6.164773, Take 2 3.821495, Young Thug baseline 4.942265. Cross-performance descriptors cannot be compared to paired composites. No owner approval or production bank change.

Listening lab preserves 49 groups with 212 tracks and 166 lossless assets, all embedded hashes verified; older catalog 76 stages still need asset restoration. R145 player autosaves selected letter and notes before export; tested actual representative audio playback, synchronized switching, different-performance reset, JSON download without clicking Save, desktop/mobile no overflow. Full standalone navigation blocked by browser policy; tested exact template and complete manifest with representative audio subset. Full HTML SHA-256 08a313963c3efe18f0bda31ae3e9b745765e600edbdd0b84259047b0d64a2da9. Compact new-vocals HTML 57304740 bytes. Private incremental checkpoint includes research scripts, fitted settings, reports and selected renders, depends on previous R144 checkpoint, original vocal uploads and restored kit. ZIP integrity passed; SHA-256 71ffe61718c67f6d73177287f5884a01c033e1c4a9e67c3000d5a172cd2a5696. Private audio and fit data remain outside Git. No new Windows VST3, FL Studio host validation, independent take tests or full remaining-catalog replay.

Next: listening review of rejected sub-one alternatives; target individual tone/crest/envelope deficits instead of optimizing only aggregate. Preserve current winning baseline. Restore remaining catalog audio on demand.
