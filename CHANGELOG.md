# Changelog

All notable changes to kling45-workflow. Version single source: `SKILL.md` frontmatter (`version:`); README badge = major.minor granularity; git tag / GitHub release per `docs/release.md`.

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

- `<本地路径>/Projects/kling40-workflow-draft/docs/official-snapshots/kling-4-5-preview-text-to-video.md`
- `<本地路径>/Projects/kling40-workflow-draft/docs/official-snapshots/kling-4-5-preview-image-to-video.md`
- `<本地路径>/Projects/kling40-workflow-draft/docs/official-snapshots/kling-4-5-preview-draft-to-video.md`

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
