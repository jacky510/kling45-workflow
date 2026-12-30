# Changelog

All notable changes to kling45-workflow. Version single source: `SKILL.md` frontmatter (`version:`); README badge = major.minor granularity; git tag / GitHub release per `docs/release.md`.

## [1.3.0] — 2026-12-30

### Changed — quality-audit rework (nine findings, all landed)

1. **Tail-frame source hardened**: Stage 12 / pitfalls #11 / `segment_chain.py` now require tail-frame anchors from the **upscaled 1080p clean version** only — 480p demos carry platform badges that would burn into the next segment's first-frame anchor; `segment_chain.py` refuses inputs below 1080p (exit 2, fail-closed; smoke refusal leg added).
2. **Stage 6 five-part → six-part prompt**: new first part "style / world-constant block" (art-bible verbatim); "no text anywhere in the film" and the continuous-single-take declaration are fixed lines in every prompt. New fill-in template `templates/gen-prompt-template.md` (+ zh mirror under `templates/zh/`) — sectioned skeleton adapted from the sister repo kling40-workflow SKILL §5, provenance noted in the file. Both field prompts already carried the fixed lines; the old five-part spec was the outlier, not the prompts.
3. **Deliberate-FX exemption in QC**: new config field `intended_effects` — declared effects are written into the frame / tile / human review prompts and exempted from hard-defect keyword matching (`hard_defect_hits`: keyword hits inside an intended-effect phrase span don't count; hits outside still count, so real defects are never blanket-exempted).
4. **Per-window cut expectations**: new config field `cut_windows` [{start,end,max}] — expresses "only chapter 3 is a single take", which whole-film `expect_cuts` could not; each window judged deterministically. Scene threshold now configurable (`--scene-thresh` / cfg `scene_threshold`, default 0.12 unchanged; getattr-safe for in-process callers). **Threshold review [MEAS, stylized ink-wash FX demo, 45s]**: the scene detector saturates on FX bursts — thresholds 0.08→0.30 report 258→35 "cuts" whole-film and 175→28 inside the declared single-take chapter [19,38]s; at 0.6 only one FX-frame hit remains (12.5s) and the real dissolve/white-flash chapter transitions are never detected at any threshold — single-axis thresholding cannot separate FX bursts from soft transitions; single-take judgment on FX films goes through `cut_windows` + the full continuous watch.
5. **Three-layer depth shot-size exemption**: close-up/macro shots may drop the far-landmark layer and collapse to two layers (a close-up physically cannot hold a far landmark; field case: cat10's tail frame is a close-up).
6. **External #5 conflict annotated**: same-framing first/tail frames is the default, not a validated hard gate — field case cat10 succeeded with wide-shot first → close-up tail; deviations annotated in the storyboard. Fixed rule: **fade-to-black with a tail frame is post-only** (a generation that fades to black erases the tail-frame anchor).
7. **Collage first-frame caliber fixed**: the collage sheet IS output frame 0 — the prompt must declare "transition from the collage sheet into the live scene" and the collage head is trimmed in post (chosen over banning collage first frames: matches the documented multi-reference behavior and the Stage 5 doctrine).
8. **Iron rule 3 precedence rule**: costume/prop state changes outrank the no-split rule — split the generation and bridge with Stage 12 chaining (External doctrine #6 converged).
9. **Speech-pace caliber**: soft-fix tempo ceiling lowered 1.30× → **1.15×** [UNVERIFIED — native-voiceover speech rate pending first field calibration]; Stage 2 budget notes TTS estimates ≠ native-voiceover actual duration.

### Verification (zero credit; GLM vision analysis on the existing 480p demo only — no generation calls)

- **Cut mechanism before/after (same footage, same 0.12 threshold)**: before — whole-film line only, 163 cuts vs `expect_cuts ≤ 4` → FAIL with no localization; after — `cut_windows` added two deterministic lines: window 1 [19,38]s detected 124 cuts (≤0) → FAIL attributed to the FX-saturated single-take window; window 2 [38.5,44.5]s detected 0 (≤0) → PASS. The single-take violation is now localized and the quiet chapter provably clean.
- **FX-exemption before/after**: mechanism probe (old bytes vs new bytes, real wording from the r2 generation prompt) 21/21 — old `issue_level` files a no-level "撕裂云海" accusation as **defect** (misfire), new code exempts the phrase-span hit; hits outside declared phrases and real defects (手指畸形) still count; prompt-declaration lines present in new frame/tile prompts, absent in old. Both live `--auto-vision` runs on the footage (16 calls each, all OK) produced no hard-keyword accusations, so the live misfire path was not triggered — the probe is the misfire record.
- Smoke suite: all pass on the 1.3.0 tree (41 PASS legs), including new `segment_chain` <1080p refusal leg and `cut_windows` windowed-check + config-validation legs; QC fixture upgraded to 1920×1088 for the new refusal contract.

Tool + docs + templates change; 0 credits spent. Local commit only — no push / tag / release (maintainer turn pending).

## [1.2.1] — 2026-12-29

## [1.2.1] — 2026-12-29

### Added — external 4.5 practice doctrine [EXT] (docs-only)

- `SKILL.md`: new section **External 4.5 practice doctrine [EXT 2026-12-29]** between the pipeline and Pitfalls — 8 distilled points from practitioner hands-ons (desk research 2026-12-29; sources: kovapi.com / pika.art / recraft.ai / orcarouter.ai / awesome-kling-4.5-prompts / pixeldojo.ai / afterpromptapp.com / apiko.app / studio.oneinfer.ai; sister-repo precedent kling40-workflow-draft §5.1 — local draft, not yet published). All points tagged [EXT] (not field-verified on our runs; per-point source domains inline, or explicitly marked survey-level / source-domain-not-pinned where no single domain is pinned); tensions with the five-part / 80-20 / chapter-anchor doctrine flagged inline (timed beats vs chapter anchors; camera-route writing vs 80-20 delegation).
- Prompt-limit calibers reconciled, quoted with their surface: official API face (snapshot `kling-4-5-preview-text-to-video.md` L50) pure-English ≤52,000 chars / non-English ≤22,000 chars + mixed formula EN/52,000 + non-EN/22,000 ≤ 1 [DOC]; app/web release notes 16,000 tokens [EXT/SURVEY — practitioner-reported; no official snapshot captured for the app/web surface]. The survey's "11,000 non-English chars" figure matches the 4.0 Flash omni-reference caliber (EN/26,000 + non-EN/11,000) — likely cross-model carryover; recorded as measured (deviation from the source card, noted in the section).
- Version 1.2.0 → 1.2.1 (docs-only, +0.0.1 per `docs/release.md`); README EN/ZH banner `?v=` → `v1.2.1` (checklist item 5); status badge stays `v1.2` (major.minor granularity, patch not shown).
- Banners regenerated from frontmatter (single source): `assets/banner-en.gif` + `assets/banner-zh.gif` re-run on the 1.2.1 tree via `assets/generate_banner.py` — the committed v1.2.1 banners were byte-identical to v1.2.0 (stamp still v1.2.0); now stamped v1.2.1.
- Docs-only: zero code changes, zero generation calls, 0 credits. Local commit only — no push / tag / release (maintainer turn pending).

## [1.2.0] — 2026-12-29

### Corrected — official 4.5 Preview endpoint docs (fetched 2026-12-29) supersede three CLI-measured claims (DOC > MEAS)

Official snapshots (read-only evidence; maintained in the companion repo kling40-workflow-draft):

- `C:/Users/jacky/Projects/kling40-workflow-draft/docs/official-snapshots/kling-4-5-preview-text-to-video.md`
- `C:/Users/jacky/Projects/kling40-workflow-draft/docs/official-snapshots/kling-4-5-preview-image-to-video.md`
- `C:/Users/jacky/Projects/kling40-workflow-draft/docs/official-snapshots/kling-4-5-preview-draft-to-video.md`

| # | Old doctrine (implicit; CLI-measured) | New caliber (official API face) | Evidence (snapshot + line) |
|---|---|---|---|
| 1 | No reference-image channel on 4.5 Preview; identity/references enter only via a composed first frame | image-to-video `refer_image` multi-image reference: `contents[].type` = prompt / first_frame / last_frame / refer_image; 1–9 reference images; prompt must cite image ids; **mutually exclusive with first/tail frames** (cannot be mixed in one call); no Element reuse; no voice surface; head collage flash possible | image-to-video L27, L36, L50, L109, L121–123 |
| 2 | aspect_ratio only auto, always following the first frame | explicit 7-option param adaptive / 21:9 / 16:9 / 4:3 / 1:1 / 3:4 / 9:16; ignored in the first/tail-frame scene (aspect follows the first frame there); honored in the multi-image-reference scene (explicit param > prompt-stated > 16:9); text-to-video honors it outright | image-to-video L30, L33, L53, L127–129; text-to-video L39, L55–56 |
| 3 | 480p draft → 1080p upscale was the only high-res route | `settings.resolution` = 480p / 1080p **direct** on text-to-video and image-to-video; draft→upscale stays the money-saving pipeline (draft valid 14 days per `outputs[].expires_at`; two steps billed independently; conversion accepts no new materials/prompt and locks duration/aspect) | text-to-video L38, L52–54; image-to-video L52, L124–126; draft-to-video L30–39, L52–65 |

Additional: the 45s ceiling moved from MEAS to DOC — `settings.duration` enum 3–45, default 30 (text-to-video L40, L57–60; image-to-video L54, L130–133).

All prior MEAS figures (45s / 4 credits/s / 15 credits/s, drift cases) are retained unchanged, re-labeled as **CLI-surface measurements**: kling CLI 0.5.10 exposes none of the new API capabilities.

### Changed

- `SKILL.md` frontmatter version 1.1.9 → 1.2.0; banners regenerated from frontmatter (single source); README EN/ZH badge → `status-v1.2 validated`; banner `?v=` → `v1.2.0`.
- Docs-only release: zero code changes, zero generation calls, 0 credits spent.
