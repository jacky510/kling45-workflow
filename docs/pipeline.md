[简体中文](pipeline.zh-CN.md) | English

# Pipeline Reference V1.1

> The agent-facing definition is [SKILL.md](../SKILL.md). This is the human-readable version with measured baselines. 简体中文：[pipeline.zh-CN.md](pipeline.zh-CN.md)

## Overview

```
idea → ① setup → ② script → ③ art bible → ④ storyboard → [Gate A outline review]
     → ⑤ first/tail frames → [Gate B frame review] → ⑥ generation (480p draft) → ⑦ generation QC [Gate D 480p demo QC gate]
     → ⑧ upscale to 1080p → ⑨ sound → ⑩ post → ⑪ assembly & delivery → [Gate C final review] → submit
     (⑫ segment chaining, optional for long films)
```

Roles: user = outline / approvals / final review; agent = script compilation / prompt engineering / task dispatch / QC execution.

Iron rules: (1) anything not spelled out will drift; (2) model-generated on-screen text is always garbled — add text in post; (3) never split continuous narrative within one scene (precedence, v1.3.0: costume/prop state changes outrank this rule — split the generation and bridge via Stage 12 chaining); (4) never upscale a failed draft.

## Stage notes

① **Setup**: length tier, contest rules line-by-line, price probe before committing, budget cap.
② **Script**: the user and agent co-develop the outline (agent may propose/expand/refine while preserving the user's creative intent; the outline is approved by the user before production); agent compiles the literary script + prop timeline table + dialogue-action table; speech budget (measure real TTS duration first; TTS estimate ≠ native-voiceover actual duration — soft-fix tempo ceiling 1.15× [UNVERIFIED], v1.3.0); Gate A.
③ **Art bible**: world-constant block verbatim into every prompt; canon wording without synonyms; form-uniqueness bans; head-count and state-variant tables; reference frames judged from 2–3 candidates.
④ **Storyboard**: chapter anchors (order, no per-second timings) + human storyboard table + transition playbook; three-layer depth check (close-up/macro exempt: two layers, no far landmark — v1.3.0).
⑤ **Frames**: first frame = composed opening or reference sheet; tail frame depends on the first frame (same-framing is the default, not a hard gate — cat10 wide-shot→close-up succeeded; fade-to-black with a tail frame is post-only; a collage first frame IS output frame 0: prompt declares "transition from collage into live scene", trim head in post — v1.3.0); Gate B. API face: `refer_image` multi-image reference (1-9; exclusive with first/tail frames) [DOC 12-29].
⑥ **Generation**: explicit `--resolution 480p --duration N` (CLI face; API face: resolution 480p/1080p direct, duration enum 3-45 default 30 [DOC 12-29]); prompt six-part structure (style/world constants first / chapter anchors / prop timeline / canon / camera delegation / dialogue + rhythm rules; fixed "no text" and single-take lines; template `templates/gen-prompt-template.md` — v1.3.0); budget cap, retry ≤1, per-unit credit log.
⑦ **QC**: deterministic checks (`expect_cuts` whole-film or `cut_windows` per-window; scene threshold `--scene-thresh`) + AI vision (deliberate style FX declared via `intended_effects` are exempted from defect matching) + full continuous watch (v1.3.0); defect triage (broken anatomy → re-generate ≤1; ambiguous look → post-fix at zero cost).
⑧ **Upscale**: QC-passed drafts only (15 credits/s); upscaled output is raw untitled footage — post must be redone; probe width before concat. API face: 1080p direct output exists; the draft route stays the money-saving pipeline (14-day validity, independent billing, no duration/aspect change on conversion) [DOC 12-29].
⑨ **Sound**: native dialogue first; TTS + cinematic chain for narration; adelay + sidechain ducking; drift tiers ≤0.5s / 0.5–1.2s (soft-fix tempo ≤1.15× [UNVERIFIED]) / >1.2s.
⑩ **Post**: `assemble_final.py` one command; 480p demos keep platform badges (1080p finals have none); titles via PNG + overlay `enable='between(t,…)'`; repair via delogo/local darkening/cover shots.
⑪ **Delivery**: pixel-exact tail-frame concat; 0.9s seam fade; bilingual SRT aligned to actual audio; final QC on full-resolution frames; Gate C.
⑫ **Segment chaining**: upscaled 1080p clean-version tail frame → next segment's first-frame anchor (`segment_chain.py` refuses inputs below 1080p — v1.3.0); states persist across segments; subtitles and final QC once, after full assembly.

## QC gate checklist

- [ ] Duration / resolution / audio present; cut count = expected (0 for single takes; per-window expectations via `cut_windows` [{start,end,max}]; deliberate style FX declared via `intended_effects` — v1.3.0)
- [ ] Chapter order; prop timeline verified frame by frame
- [ ] Character consistency across shots and worlds (costume/canon)
- [ ] Three-layer depth (close-up/macro exempt: two layers, no far landmark — v1.3.0); palette without drift; no anatomy breakage
- [ ] Natural exits (no vanishing); dialogue-action order
- [ ] **Watch the entire film end to end**
- [ ] `video_qc.py` verdict: top-level PASS ⇔ upscale_allowed — deterministic=PASS **and** vision ∈ {PASS, SKIPPED} **and** `--human-approved`; **vision=PASS also requires the human watch/approval — a passing AI-vision review never authorizes upscaling by itself**; any FAIL → exit 1; anything incomplete (vision=SKIPPED without human approval, missing vision item ids, a required item with no usable frame evidence: all NA or UNKNOWN/doubtful frames present / frame calls with a non-list `items`/`defects`/`drift`/`continuity` field (v1.1.8, raw text preserved in the report) / tile calls missing the continuity/drift/defects arrays or an out-of-range score, tool error) → INCOMPLETE, exit 2 (`qc-verdict.json`); `--human-approved` may only be supplied after the user explicitly approves the actual 480p demo in the current project — the agent must never infer or self-grant this approval (v1.1.6); `--auto-vision` requires that this sampling actually yields at least one judgeable frame item (v1.1.8): with no declarative check item (`prop_timeline` / `text_window` / `extra_checks`), or with items declared but this sampling yields no judgeable item at all (empty sample_times, declared moments outside the sampled windows, etc.), it skips with vision=SKIPPED (zero calls) instead of a guaranteed INCOMPLETE (v1.1.7 no-declaration case; v1.1.8 declared-but-unjudgeable case)

## Measured price baseline (Kling SVIP, Dec 2026)

480p generation 4 credits/s · 1080p upscale 15 credits/s · 2k images 2 credits each · full 45s film (generate + upscale) ≈855 credits (excluding rework)
