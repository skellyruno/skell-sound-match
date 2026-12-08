# R179 recovery — preserve historical and causal research evidence

December 8: recovered original four source archives and R143/R144/R145/R146/R151/R152/R153 private checkpoints. Original dry/reference SHA256 pairing verified for all ten. Exact canonical late-region archived measurements:

| Stage | Historical remeasured | R174/R175 documented native (not rerun) |
|---|---:|---:|
| Passionate Main | .747436 | .751466 |
| Passionate Flangus | 1.562746 | 1.566936 |
| Passionate Full | 1.100580 | 1.203829 |
| SUWOO Main | .956448 | .956443 |
| SUWOO Flangus | 1.121485 | 1.126689 |
| SUWOO Full | 1.087014 | 1.087016 |
| Lonely Main | .918799 | .944362 |
| Lonely Chorus | .992858 | 1.008787 |
| Lonely Full | .970705 | .990356 |
| Poor Main | .829849 | .827942 |

Ten archive scores agree within 2e-6. Complete original-dry historical oracle replays finished five pre-spectral stages, four bit-exact and Lonely Chorus within one PCM24 step. All five nominal/+6 dB stress gates passed. Lonely Full and Poor timed out; SUWOO exact R133 renderer and modulation bridge not restored. The original R153 centered-STFT finish on the frozen historical parent reproduces its 1,151,761-frame saved output bit-exactly. This is historical oracle evidence, not native R175 parity.

[Shared Core research commit 44a19d9](https://github.com/skellyruno/skellcore-vst-template/commit/44a19d9ad6fa0e70875f298d5454625b603cf79f): two tested C++ causal approaches, shelf prototype stored in shared Core research folder, not wired into the production playback or decoder. Frozen R153 coefficients used privately without refit. First late score 1.170648; second 1.109554 vs pre-spectral 1.207521 and historical 1.100580. Second train 5.166810 -> 5.334681 and development 4.388910 -> 4.354466. Actual +6 dB historical dry-chain stress with new finish -0.743262 dBTP fails -1 dBTP, nominal -2.318485. Reject both; no new winner. Six rates standalone strict compilation, allocation/reset/unity/causal-prefix/finite/bypass and UBSan pass. Isolated wall timing does not qualify multi-instance DSP deadlines. R177 CI passed.

Private incremental checkpoint `Skell_Sound_Match_R179_private_recovery_checkpoint.zip`, SHA256 `eb23b6c06214282d01ee1a9ef0a6dfbd28c17868ce6534c1f4ef9348361ec2b0`, 25,731,653 bytes, 28 members, all CRC/internal SHA256 checks passed. Contains exact research source/test, replay scripts, hashes of 17 required older archives, private R153 recipe, rejected stage audio, logs and recovery handoff. Library upload FAILED quota; provided to owner directly. Do not claim remotely restored. Quick4 recovery kit and its pinned SDK/dependency/QA SHA256 recovered. Latest R175 private checkpoint remains absent after previous conversation reached limit. Resume full historical cascades and exact actual native importable preset replay; no production state change, no private audio or coefficients in Git. Preserve all old winners and target <3ms PDC; do not accept stage-only scores or reused late windows as independent validation.
