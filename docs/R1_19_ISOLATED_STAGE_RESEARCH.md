# R1.19 — isolated-stage evidence and shared-transfer research

Opt-in research; no production/default algorithm changes. Recovered the
R1.18 checkpoint and verified the pinned R213 native renderer and Quick4
recovery checksums. R1.18 exact-head CI succeeded.

## Isolated gate reconstruction

The original dry and isolated gated Club recordings are aligned, with training
waveform correlation 0.999906 and open gain 1.654601 dB. Train-only bounded
native gate search (24 completed training renders, plus an aborted initial
attempt with an invalid release coordinate) compared a measured gain-only
control against gate candidates. Absolute-level 20 ms envelope MAE:
training 5.574162 -> 0.797102 dB; whole take 6.544220 -> 0.515043 dB;
remaining section 7.322500 -> 0.288547 dB. Whole normalized sample RMS
residual 0.0145294 -> 0.0140002. This is an isolated-stage diagnostic, not
the canonical Main score or a claim of near-perfect waveform similarity.
The frozen candidate repeats exactly. Same archived take, not independent
validation; not a production promotion.

The public stage measurement helper reproduces the recorded training rank
and whole metric, and adds scalar-gain/alignment abstention. The original
search script and private receipts remain in the incremental checkpoint.
Substitution into pre-existing Club Angelic and Muffle chains worsened
training rank, with or without a native open-gain stage. Those chains were
fitted around different inputs. Do not transplant the gate into approved
presets or claim end-to-end improvement. Rebuild downstream effects from the
calibrated input before attempting qualification.

## Shared-transfer research

Regularized cross-phrase stationary FIR proposals with explicit fold support
and disagreement shrinkage recovered a known delayed stereo synthetic
response. 131 native training renders over seven voices; none of the new
long-transfer roots won. Two additional Club stage-transfer campaigns used
28 training renders. All nine changed full candidates repeated with identical
latency; all failed chronological nonregression, some also stereo/stress.
Best trials of this pass: Club Angelic 1.760845 -> 1.731016 (ordinary tonal
refinement, not gate transplantation); Plan 1.134527 -> 1.042093; Distortion
1.268007 -> 1.260684; Wait 1.258580 -> 1.257242. Other trials regressed.
Prior stronger experimental candidates and retained/approved states preserved.
No changes to default search, canonical metric or production bank. No fresh
independent pair, no qualified new complete-Main winner.

37 focused local tests passed, including six new tests. Public source/test
blobs match locally tested content. Exact-head CI separate. No private
recordings or fitted coefficients in Git. No Windows/FL Studio release claim.
