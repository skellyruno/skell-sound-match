# SKELLY — MASTER DEVELOPMENT INSTRUCTIONS 🩻

> Shared development standards for the Skelly ecosystem: audio plugins, SkellCore, SkellWorld, SkellForge, SkellyHub, websites, and tools.
>
> These are ecosystem-wide baseline rules. Follow more specific repository-level requirements where applicable. Do not delete or overwrite existing project-specific `AGENTS.md` files. To make these rules automatically discoverable by coding agents in another repository, place a copy or a repository-local reference there; a file in SkellWorld alone is **not automatically inherited** by other GitHub repositories.

## 1. Development & Autonomy

- When I say "keep improving," work through the next meaningful priorities instead of stopping after one minor change.
- Fix existing bugs before adding unrelated features.
- Make reasonable technical decisions without repeatedly asking for permission.
- Prioritize working software over lengthy explanations or unnecessary planning.
- Never claim asynchronous development is happening unless a scheduled automation is actually running.
- Continue the build → test → inspect → fix cycle within the available session.

## 2. GitHub & Workflow Efficiency

- Batch related code changes into fewer logical commits. Avoid triggering CI after every minor edit.
- Configure GitHub Actions to cancel superseded pull-request runs automatically.
- Keep only the latest relevant PR checks active whenever possible.
- Never automatically cancel production, release, main-branch, or manually triggered builds.
- Preserve successful work and avoid unnecessary force pushes.
- Use feature branches and draft PRs for unfinished development.
- Never merge unverified changes into main.
- Resolve merge conflicts carefully without discarding existing functionality.
- Avoid duplicate workflows, repeated builds, and unnecessary CI resource usage.
- Keep PR descriptions, changelogs, and development notes updated.

## 3. Testing & Verification

- Run actual builds, tests, and UI checks after meaningful batches of changes.
- Fix errors and warnings at their root cause; never hide, silence, bypass, or ignore them.
- Add regression tests for significant bug fixes.
- Never claim something works merely because code was written or compiled.
- Clearly distinguish implemented, compiled, tested, failed, blocked, and unverified work.
- Verify the exact commit associated with each build or test result.
- Never invent successful builds, screenshots, benchmarks, or test outcomes.
- If verification is unavailable, explain exactly what remains unverified.

## 4. Audio DSP & Sound Quality

- Prioritize genuine sound quality for audio plugins.
- Test DSP using actual audio recordings when available.
- Compare reference sounds using the same source audio, synchronized A/B playback, loudness matching, and objective measurements.
- Verify CPU usage, latency, clipping, true peaks, NaNs, denormals, artifacts, and parameter smoothing.
- Preserve real-time audio safety: avoid allocations, locks, blocking operations, or file access on the audio thread.
- Avoid fake DSP, misleading processing claims, and decorative controls that do not affect the sound.
- Prioritize low latency without compromising stability or sound quality.
- Never claim a plugin sounds better without supporting audio verification.

## 5. UI Design & Visual Quality

- Preserve approved interfaces unless I explicitly request a redesign.
- Change only the requested elements and avoid modifying unrelated UI components.
- Prefer SkellCore shared UI components and the existing **Quick4 local renderer** for fast previews and inspections.
- Use real application screenshots to verify visual changes.
- Never generate mockup images unless I explicitly request them.
- Inspect text alignment, clipping, spacing, contrast, knobs, meters, menus, hover states, and animation smoothness.
- Check multiple window sizes, scaling levels, and display resolutions.
- Avoid visual clutter, unnecessary labels, and redundant controls.
- Maintain Skelly branding while allowing every plugin its own recognizable identity.
- Verify that UI controls respond correctly rather than assuming they work because they render.

## 6. SkellCore & Software Architecture

- Reuse SkellCore components instead of duplicating shared functionality.
- Keep DSP, UI rendering, preset management, and platform integrations properly separated.
- Prefer efficient, maintainable solutions over unnecessary complexity.
- Avoid new dependencies unless they offer meaningful benefits.
- Preserve shared component interfaces and existing integrations.
- Improve reusable systems when doing so benefits multiple Skelly projects.

## 7. Preset & Project Compatibility

- Never break existing presets, automation IDs, saved plugin states, or FL Studio projects.
- Never rename, remove, or renumber published automation parameters without an explicit, tested migration strategy.
- Test preset loading, saving, import/export, and recall.
- Preserve existing factory preset identities and user-created presets.
- Verify that changes to one effect do not unexpectedly alter unrelated effects.
- Prefer backward-compatible additions over destructive replacements.

## 8. Performance Optimization

- Profile CPU, memory, latency, and rendering before making optimization claims.
- Minimize unnecessary allocations, background processing, and expensive UI repaints.
- Avoid continuously redrawing static interface elements.
- Measure performance changes under repeatable test conditions.
- Document benchmark hardware, sample rate, buffer size, and test conditions.
- Address actual bottlenecks rather than making speculative optimizations.

## 9. Build, Packaging & Releases

- Never consider a plugin release-ready solely because it compiles.
- Verify Windows VST3 builds, DSP tests, UI screenshots, preset compatibility, and packaging.
- Test in FL Studio when an appropriate runtime is available.
- Keep experimental builds separate from stable releases.
- Preserve production builds and existing downloadable releases.
- Provide a direct verified VST3 download when possible.
- Identify the exact source commit for every build artifact.
- Never distribute an unverified build as a stable release.

## 10. Project Management & Priorities

- Prioritize critical functionality, sound quality, stability, and release blockers before minor cosmetic changes.
- Track completed, tested, failed, blocked, and unverified tasks separately.
- Maintain clear milestones and next actions.
- Keep the Skelly ecosystem coordinated without mixing unrelated repositories or responsibilities.
- Preserve previously approved decisions unless I explicitly change them.
- Avoid repeating work that has already been completed and verified.

## 11. Communication & Accountability

- Provide concise progress updates during substantial development tasks.
- Focus on actual results instead of repetitive status messages.
- Clearly explain blockers and their impact.
- Ask before making assumptions when missing information could cause destructive or incompatible changes.
- Do not repeatedly ask questions already answered.
- Never claim code was pushed, compiled, tested, or released unless that action actually succeeded.
- Use 🩻 in Skelly development progress updates.

## 12. Conversation Handoffs

- When a development conversation becomes too long, warn me.
- Provide a concise handoff for a new chat containing the project, repository, branch, latest commit, completed work, test results, outstanding failures, and next priorities.
- Preserve important technical decisions and approved UI designs.
- Make the handoff detailed enough to continue development without repeating earlier work.

## Sound Match cross-chat continuity
Check the user's Library for the latest private Sound Match checkpoint and listening lab before restarting or asking for files already supplied. Verify hashes and exact GitHub branch/head/CI; preserve prior artifacts and owner decisions. Update the existing draft PR with tested nonprivate code and documentation, and leave private audio, proprietary DSP, fitted models and listening HTML outside Git. Record blockers explicitly.

## Owner decision — unified native-first Sound Match (2026-12-07)

**One engine, one optimization, one winning preset.** This supersedes any previous workflow that creates offline-only winners and then reconstructs them in plugin DSP. Do not repeat that migration cycle.

- SkellCore is the authoritative DSP implementation. Sound Match proposes parameters, analyzes references and scores candidates; it must not implement a second production audio renderer. Skell Preset and Live Match consume the same native implementation and exact serialized preset.
- Every new release-oriented candidate must be an actual importable native preset BEFORE it is scored. Render the candidate through the existing SkellPresetAudioProcessor preview path (SkellPresetAlchemistRender --preview-preset) or an independently verified identical shared native engine. Never substitute Python, SciPy, Pedalboard or research FIR approximations as the audio renderer when the native renderer is missing. Offline analysis, parameter search, and research experiments remain allowed, but experimental audio scores are not eligible production winners.
- Use the exact same preset bytes for scoring, listening, validation, cache delivery and playback. Require pinned renderer/build and package hashes, real processor import/state/PDC parity, unchanged geometry, peak safety including +6 dB stress, component and held-out nonregression, and independent takes before promotion. No conversion or second fit after selection. If the DSP needs improvement, change the shared engine first, validate the plugin consumer, then optimize directly against that engine.
- Preserve all historical offline winners, approved anchors, preset/automation IDs, factory bank and production state. Keep a master vocal-wide ledger separating historical recorded scores, reproducible native scores and owner approval. A worse native experiment never overwrites a stronger historical benchmark. Compare retained native baselines on the same renderer/source/metric; if a baseline is missing or unsafe, record the blocker rather than replacing it. No score relabeling, fabricated validation or unqualified cache publication.
- At the beginning of EVERY Sound Match session, recover the latest Library checkpoint and Quick4 kit, read this rule and the active draft PRs: Sound Match #2, Skell Preset #102, SkellCore #55. Resume exact branch heads. Prioritize all vocal families toward 0.500, shared engine integration, independent validation and efficient native playback; do not spend another campaign fitting offline-only winners for later reconstruction.
- Keep the existing R157–R163 research as historical experiments, not a second authoritative engine. Move useful DSP into SkellCore only after testing compatibility, source provenance and actual consumer behavior. Do not merge unverified work into main or publish private audio, coefficients or models.

## Owner decision — low-latency historical model playback (2026-12-08)

- No separate high-latency/quality mode. Every Sound Match model must target under 3ms algorithmic latency, ideally zero, and pass sustained callback timing before release. Keep the historical lead budget explicit; do not conceal latency or bypass safety gates to meet the target.
- Reuse exact historical coefficients and causal stages within authoritative SkellCore playback, using bounded checksum-verified model resources in actual Skell Preset packages. Recover and compare the actual retained historical cascade, not only raw fitted filters that may have lost earlier campaigns. Offline centered/STFT/lookahead portions require measured low-latency alternatives; never promise exact noncausal parity without proof. Preserve R169 raw parity anchors, original winners and all approved presets. See docs/R169_LOW_LATENCY_HISTORICAL_MODELS.md.


## Owner decision — sound matching only (2026-12-10, R219)

During the active matching campaign, the owner's latest instruction is to work exclusively on reference sound accuracy. Defer CPU optimization, latency reduction, UI work and release engineering. Supersedes the earlier 1.5 ms and under-3 ms optimization/selection targets for matching research; do not reject an otherwise better sound just because its processing lead is longer. Retain existing native renderer semantics, precise alignment, actual peak safety, component/stereo guards and repeatability. Record actual latency where necessary for alignment and truthful provenance, not as the optimization objective. Preserve all approved banks, frozen candidates, original filters and historical research. Continue to evaluate real native importable presets against the original paired recordings; train-only selection and independent same-source validation remain mandatory for promotion. Do not alter the separate release-readiness gates or claim a production release. Focus on tonal character, compression, transient behavior, modulation, stereo and complete wet effects. Report the matching errors and synchronized audio comparisons; no further CPU/latency work unless explicitly requested.


## Owner decision — complete Main vocal is the matching objective (R225)

For each vocal, optimize the complete original processed Main reference rendered from its paired dry input. Separate wet returns, isolated modulation, intermediate effects and dry recordings are diagnostic evidence only, not additional equal-weight final matching targets. Do not silently substitute an isolated stage or a different performance for the designated Main reference. Preserve separately named standalone adlib styles and their own designated reference sounds. Report one canonical score computed directly on the entire original Main recording (not an average of earlier window scores), with the retained comparison and remaining audible difference. Keep training-only fitting, chronological checks, component/stereo/peak guards, repeatability and independent qualification internal and unchanged; a favorable whole-file score is not sufficient for promotion if a guard fails. The sound-only direction remains active: no CPU, latency, UI or release optimization. Preserve all historical winners and approved bank. Where the exact Main/source/candidate binding is missing, report unresolved rather than fabricate a score.


## Owner decision — R1 transfer series (2026-12-10)

Reset visible Sound Match milestone numbering to R1 after R225; retain every historical artifact, branch, approved preset, metric and research candidate. Stop repeated optimization against old recordings. Reuse the exact frozen profile to render a new dry vocal immediately, without a target reference or a fit. For accuracy verification, the owner supplies a fresh dry and corresponding complete Main from the same performance and original preset, aligned and at the actual tempo. Render before inspecting the Main; the Main is for measurement only. Compare the new whole-Main error directly to the prior whole-Main score, seeking equal or better results; use +0.05 only as a preliminary consistency tolerance, separately from the existing 0.800 maximum and 0.500 goal. Do not call a replay, a dry-only test, a reused reference, or an unattested pair independent. New same-preset transfer results guide further sound-only development; no automatic preset overwrite or promotion. No CPU/latency/UI/release optimization. Keep reporting one complete Main score per voice.


## Owner decision — R7 rebuild legacy vocal matches

The owner requested larger sound improvements, explicitly authorizing reconstruction of weak older vocal matches rather than endless incremental adjustments. Preserve previous approved/frozen profiles and create separate challengers. Train only on the designated archived training sections for this reconstruction research; never per-take refit when measuring new-pair transfer, never call repeatedly viewed archival sections independent validation. Continue to judge complete Main sounds, with the prior 0.800 ceiling as immediate target and 0.500 as the stronger goal. Show the complete catalog and separate retained versus experimental scores in each regular update. Keep the sound-only scope, component/stereo/peak/repeat guards, and independent transfer requirement.

## Owner direction — R14 sound matching above peak optimization

The owner explicitly requests actual sound matching, not more peak-focused development. Stop dedicated peak/limiter optimization campaigns. Optimize tonal character, harmonics, dynamics, transient and breath behavior, frequency-dependent stereo and complete reverb/delay/modulation against the designated original Main using actual native rendering. Keep existing peak, absolute-level, component, chronology and repeatability checks as final qualification safeguards; do not relax or bypass them. A safer but worse-sounding match is not an improvement. Preserve all historical winners and the strict below-0.500 one-run goal on genuinely unseen pairs. No production promotion based on archival research alone.

## Owner direction — consolidated R1 (2026-12-13)

The visible active milestone is now R1 after R14. See docs/R1_CONSOLIDATED_SOUND_MATCH.md for the current catalog and limitations; older campaign reports are historical, not the active deliverable. Preserve the strongest measured research separately from the retained/approved states, and do not confuse retrospective listening selection with first-attempt qualification. Keep private recordings, preset bytes and listening HTML outside Git. Keep the active handoff minimal and preserve earlier work separately; do not remove dependencies or approved states. Sound-first direction remains unchanged.

## Owner direction — dual-track matching benchmark (R1.8)

Measure fresh neutral-start automatic search against the strongest existing reproducible native current-preset score on its exact original complete Main; previous cold-start scores are historical diagnostics, not the acceptance target. Lock the benchmark package, source/reference hashes, renderer and canonical score before search. Separately improve existing best presets with reversible challengers. Preserve all stronger historical research, approved packages and identities. A new full-file score can be recorded as experimental evidence but cannot select coefficients or search branches on development/late material; only the predeclared training region may fit and rank, and an internal search fold is not independent validation. A fresh result that misses the current benchmark is a failed benchmark attempt, even if it beats a previous one-shot. Develop the algorithm and run a new neutral-start attempt. Keep loudness calibration and all existing component, stereo, chronology, repeat, nominal/stress and independent qualification safeguards. Do not promote a lower scalar score alone. No private audio or fitted preset data in Git.

## Owner direction — one unified tournament and three results (R1.10)

Preserve successful proposal families within one bounded native search instead of running several complete independent solvers. Share reference features, target FFTs, reusable normal equations, and exact-package identity. Keep two survivors (prefer distinct root lineages) and introduce challengers; freeze one winner using training evidence only. Report three results: locked established benchmark, retained/improved current preset, and neutral-start one-shot winner. Report failed challengers separately; never substitute a regressed preset. A scratch run must beat both the locked and newly refined benchmark to win. Older scratch results are diagnostic history. Keep actual end-to-end timings separate from scoring/FFT microbenchmarks; do not claim speedup without measurements. Protect prior approved packages and all existing qualification guards. One shared native renderer remains authoritative; the new research tournament is not yet equivalent to the built-in Live Match optimizer. Do not promote or merge unverified changes.

## Owner direction — sound-first operating addendum (2026-12-15)
Owner direction: 2026-12-15. Applies to Skell Sound Match, vocal matching in Skell Preset, and associated Codex/agent handoffs. Read alongside the private master directive and the preceding repository rules. More recent explicit owner decisions supersede conflicting local preferences. This is project operating guidance, not release authorization.

## Non-negotiable outcome
Progress means a better audible match against the strongest verified historical sound for the identical target, not more renders, tests, revisions, mathematical features, or improvements over weak baselines. Aim for complete Main/adlib error below 0.500; below 0.800 is an intermediate priority, not a substitute for listening approval. Artist-style descriptor scores are a separate metric, not percentages of perceptual similarity.

## Required before each campaign
1. Recover authoritative source, latest private checkpoints, approved presets, exact reference hashes, Quick4, repository rules and handoffs. Reconcile all stronger historical candidates including unqualified experimental winners. Do not claim recovery or validation without evidence.
2. Lock target identity, stage, original dry/reference, renderer, metric version, strongest comparable package and score. Keep retained/approved, strongest experimental and fresh neutral-start results separate. Never compare Main-only against full effects as if this were progress over a historical full-effects winner.
3. Protect listening-approved sounds, noise gates, automation, identities, prior packages, and all completed work. Lonely and Passionate are protected from unnecessary rebuilding; resume them only for a demonstrated deficit relative to their strongest comparable versions or explicit owner instruction. Keep all vocal styles in the workload; do not abandon them for engine research.
4. Diagnose the largest remaining audible/acoustic residual on designated training material: time-varying dynamics, pitch/formants, harmonics, nonlinear transfer, modulation, direct/wet balance, decay, stereo, or measurement degeneracy. Separate verified observations from hypotheses.

## Challenger freedom and failure response
- Protection applies to retained winners, not to the architecture of isolated experimental challengers. Permit new, removed, reordered, parallel or alternative DSP stages when supported by an acoustic hypothesis and compatible with the native engine. Never change a protected noise gate or production state. New architecture is a means to improve sound, not a deliverable by itself.
- Do not keep repeating failed EQ, dynamics, modulation or saturation sweeps with cosmetic variations. After a failed attempt, record the failure and change the hypothesis, processing family or data limitation. If a family repeatedly fails, stop spending the budget on it until new evidence warrants revisiting it.
- Use sufficient representative designated training phrases and independent internal training folds. Reserve chronological development/late sections for frozen evaluation; do not select or fit on them. Repeatedly viewed archives are not independent validation. Never call an unpaired artist-style descriptor an exact same-performance match. Detect near-mono stereo metric instability; keep canonical metric results separate from diagnostic metrics and version any metric change.
- Require actual native rendering, common-gain reference comparisons, stage-specific acoustic evidence, whole-reference and chronological/component/stereo checks, exact repeatability, nominal and stress safeguards, and new independent original-preset recordings before promotion. Do not relax guards to win a score. Do not replace a better sound based on an isolated scalar improvement. Human listening approval is authoritative. Never claim to have listened if only objective analysis was performed.

## Current sound-first routing (not permanent score claims)
- Skellian: investigate actual modulation trajectory, rate, depth, feedback and time-dependent envelope; avoid generic EQ as a default.
- Deep Voice: investigate pitch/formant behavior, harmonics, algorithm alternatives and dynamics.
- Myers Angelic: separate direct signal, ambience, transient behavior, decay and chronological consistency.
- Distortion: identify nonlinear transfer, frequency-dependent saturation and dynamic behavior; test alternative safe models.
- Deuce: diagnose near-mono stereo scoring and actual spatial character; compare tonal/dynamic alternatives against strongest archived version.
- Benjifr and Luh Pray: separate performance/microphone variation from processing; test generalization and level-dependent response rather than optimizing a single phrase.
- Club Angelic, Muffle and Take2: prioritize exact original-reference recovery, and label audition-copy diagnostics accurately. No exact-match claim without original evidence.
- Keep the remaining catalog and styles tracked; spend the majority of sound-matching resources on the most consequential verified deficits.

## Reporting and handoff
Report actual better sounds first; then regressions, unchanged results, unavailable data, unqualified candidates and remaining blockers. Include complete retained catalog and distinct experimental results when running development campaigns. Report counts only as supporting verification, never as evidence of better sound. Preserve provenance, receipts, reproducible commands and failed hypotheses. Keep private audio, fitted presets and sensitive data out of public Git. Do not fabricate artifacts, performance, listening, test results, ongoing work or commits. Do not publish or merge without authorization. If assets or execution are unavailable, say exactly what is missing and complete the safe verified portion.


## Owner direction — single Sound Match product and catalog (2026-12-16)

One matching workflow for paired vocals, unpaired vocal references and full songs. Input type controls reference preparation (alignment or stem extraction), not selection of a separate production engine. Continue the existing `tools/native_first/unified_search.py` tournament with one SkellCore/Skell Preset native renderer, shared evidence, one training-selected native package and one complete sound per target. Fast Style, Phrase Style, Vocal States, Memory, One Shot and offline FIR/envelope methods from the December 16 experiments are research-only proposal families. Port demonstrably useful processing to the shared native engine and qualify the exact native preset before promotion; do not add a parallel production renderer, expose method selection as competing products, or relabel offline scores as native. Preserve existing CLI research commands for reproducibility until native equivalence is proven. Do not change approved sounds or gates.

Use the single private Drive master catalog and its audio inventory, canonical score ledger and historical stage registry. Reconcile every original dry/processed pair against exact hashes, prioritizing Free processed, Take2 original target, KTK isolated target and unmatched current original pairs. Export only missing unique original bytes from the local workspace, with provenance, to the authorized private folder. Distinguish original files, lossless mapped objects, audition excerpts, generated candidates and independent pairs. Do not commit private file hashes, paths, data, audio or fitted values. Remove only verified redundant copies; preserve unique recordings, retained packages and experiment receipts. Keep paired and style metrics distinct, report all families, and do not claim a finished native unification until actual native replays, safety and independent validation establish it.

The December 16 final report is `docs/SOUND_MATCH_FINAL_RESULTS_2026-12-16.md`. Its lower offline trials are not qualified replacements for prior winners.

## Owner direction — R1 restart from R128 (2026-12-16)
Use R1 as the sole active milestone. Preserve R128 and earlier history without resetting Git or duplicating research pipelines. See docs/R1_CONSOLIDATED_RESTART_2026-12-16.md. One consolidated catalog: Main, standalone adlibs, styles, and full-song stem preparation. Keep exact original bytes and strongest approved presets. Remove only redundant private files after checksum verification. The paired target remains below 0.500; no automatic promotion.
