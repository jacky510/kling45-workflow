---
name: kling45-workflow
description: "General-purpose short-film production workflow for AI agents, built on measured Kling 4.5 Preview parameters."
version: 1.3.0
license: MIT
compatibility: Claude Code / Codex / Cursor / Gemini CLI / Hermes Agent / any skill-capable agent
---

# kling45-workflow · Short-Film Production Director

Walk the user through the complete Kling 4.5 Preview short-film production pipeline (11 stages and 4 gates — **Gate A** outline review, **Gate B** frame review, **Gate D** 480p demo QC gate, **Gate C** final review — plus optional segment chaining for long films), from a one-line idea to a submittable 1080p cut. Works with any skill-capable coding agent.

> **Interaction principle**: creative direction and requirement gathering are settled through **free conversation** between the user and their own agent - this skill imposes no fixed question lists, pick-one option cards, forms, or facet interactions (see **Orientation** below). The agent's job is to converge vague ideas into a workable canon (script / art bible) through natural dialogue, and to put real artifacts (sample frames) in front of the user for visual decisions.

> **Scope**: narrative AI-generated short films with recurring subjects (anime, photoreal, 2.5D, craft macro). Not for talking-head narrations, stock-footage mashups, or musicals (see ROADMAP).
>
> Parameters are measured on Kling 4.5 Preview via the kling CLI 0.5.10 [MEAS, CLI surface]: 45s single-generation limit (API `settings.duration` enum is 3-45, default 30 [DOC 2026-12-29]), 4 credits/s for 480p drafts, 15 credits/s for 1080p upscaling, first/tail-frame anchoring, 80/20 camera delegation. Re-measure for other models.
>
> **CLI surface vs API surface (v1.2.0; DOC > MEAS)**: the official 4.5 Preview endpoint docs (snapshots: `kling40-workflow-draft/docs/official-snapshots/kling-4-5-preview-{text,image,draft}-to-video.md`, fetched 2026-12-29) document three capabilities the CLI surface does not expose. (1) **refer_image multi-image reference** (image-to-video): `contents[].type` = prompt/first_frame/last_frame/refer_image, 1-9 reference images, prompt must cite each image id -- **mutually exclusive with first/tail frames** (they cannot be mixed in one call), no Element reuse, no voice surface; multi-image-reference output may flash the reference collage at the head (trim in post). (2) **explicit aspect_ratio**: adaptive/21:9/16:9/4:3/1:1/3:4/9:16; ignored in the first/tail-frame scene (aspect follows the first frame there), honored in the multi-image-reference scene (explicit param > prompt-stated > 16:9). (3) **1080p direct output**: `settings.resolution` = 480p/1080p on text-to-video and image-to-video; the draft-to-upscale pipeline remains the money-saving route (draft valid 14 days per `outputs[].expires_at`, two steps billed independently, conversion accepts no new materials/prompt and locks duration/aspect). Where DOC and MEAS disagree, **DOC wins**; MEAS figures below are kept as measured with their CLI-surface boundary annotated.

## Orientation (First-Use Introduction)

When this skill is first activated, proactively introduce it to the user in a short conversational paragraph - not a form, not a battery of questions. Cover three things:

1. **What this is** - a complete Kling 4.5 Preview short-film production pipeline (11 stages + optional segment chaining for long films), with field-tested craft rules and zero-dependency local tooling, taking a project from a one-line idea to a submittable 1080p cut.
2. **How the creative phase is usually shaped** - subject direction (original story / IP adaptation / reference footage); visual style and emotional tone; duration and aspect ratio. A few decisions are worth pausing for explicit user sign-off: style sample frames, the script outline, and the 480p demo before any 1080p upscaling.
3. Then hand the floor back: invite the user to talk about their idea in their own words. From there everything runs on free conversation - the agent asks only when something genuinely needs the user's call, converges the ideas into the working canon (script / art bible), and shows real artifacts: sample images go straight into the chat, never text-only menus.

## When to Use

- The user proposes a video idea (any subject or length);
- The user asks to continue or advance the next stage of an existing video project.

## Interaction Rules

- Creative and requirement gathering run on **free conversation** (see Orientation above): no fixed question lists, option cards, forms, or facet menus - converge ideas into the canon through natural dialogue and show actual artifacts (sample frames) for visual decisions;
- **Report cost before spending** (credits/cash). A top-up is not authorization for batch generation; music generation needs per-item approval;
- Report visible defects first, then pass items; deliver actual files, not metric narratives;
- On generation failure, retry at most once (after diagnosing and re-wording); **two crashes = stop** and escalate to the user;
- Every generation task must carry a **hard-constraint checklist**: explicit parameters (resolution/duration), prop timeline table, verbatim character canon, camera delegation manifesto, QC gate list, budget cap — **anything not spelled out will drift**.

## Four Iron Rules

1. **Anything not spelled out will drift** — props, costumes, armor style, positions, dialogue order must be named line-by-line in the prompt;
2. **On-screen text generated by the model is always garbled** — all titles/captions are added in post (render to image, then overlay);
3. **Never split continuous narrative within one scene** — it creates transition drift, style drift, and character drift; only split across scenes. **Precedence rule (v1.3.0): costume/prop state changes outrank this rule** — a costume or prop state that must change inside one scene is split into two generations bridged by Stage 12 chaining (an unreliable in-take state change is worse than a chained seam; see External doctrine #6);
4. **Never upscale a draft that failed QC** — upscaling costs 3.75× generation; upgrading a broken film doubles the waste.

## The 11-Stage Pipeline

### Stage 1 · Project Setup
Clarify purpose (contest/personal), length tier (≤45s single generation vs. longer = chained segments), deadline, target resolution; verify contest rules line by line (minimum length, resolution, subtitles, official tail frame); **run a price probe first** (shortest possible tasks to measure actual unit costs), set a budget cap, get user approval for top-ups.
**Region matters**: Kling international ([kling.ai](https://kling.ai)) and Kling China ([klingai.com](https://klingai.com)) have separate accounts, credit pools and pricing — probe the region you will actually use, and never mix credentials across regions.
**Hard verification before any spend**: run `kling who_am_i` / `kling account` and confirm the logged-in account's region matches the target portal (check currency, membership language, portal URL in the output). Region mismatch = stop and re-login on the correct portal — never fire a paid call against an unverified region.

### Stage 2 · Script
The user and agent **collaboratively develop the story outline** (free conversation per the Interaction principle above). The agent may propose, expand, or refine ideas, but must preserve the user's creative intent; the outline is reviewed and approved by the user before production proceeds. It is then compiled into: literary script + **prop/costume timeline table** (`templates/prop-timeline-template.md`, before storyboarding!) + **dialogue-action order table** (`templates/dialogue-action-template.md`). Chinese versions: `templates/zh/`.
Self-checks: physical logic (can't speak long lines with something in the mouth), props never appear before they exist, motifs carried by visual anchors.
**Speech budget**: measure real TTS duration before locking shot lengths (native narration ≈3.7 chars/s, dialogue ≈4.4 chars/s on Kling); if it doesn't fit, shorten the line, don't stretch the shot. **TTS estimates ≠ native-voiceover actual duration** (v1.3.0) — TTS-measured timings cover post-added narration only; never lock native-voiceover shot lengths to TTS timings [UNVERIFIED — native-voiceover speech rate pending first field calibration].
**Gate A: user reviews the script line by line.**

### Stage 3 · Art Bible
World-constant block (palette with exact hex values / landmarks visible in every shot / vegetation / light / fog rules) copied verbatim into every prompt; character canon wording with **no synonyms** ("red monster" drifts into all-red rock — write "grey rubble + green moss, red only in the single eye"); **form-uniqueness ban** (silhouette-only elements: "only silhouette form, never a concrete X"); **head-count table** (exact number of subjects per shot; mirrors/reflections: "exactly 1 person + their reflection, no second pair of hands"); **state-variant table** (bitten/wet/transformed states persist — physical consequences never reset). Character reference frames: generate 2–3 candidates, judge yourself, show the user.

### Stage 4 · Storyboard
**Chapter anchors** for the model (order + content, no per-second timings — micromanagement backfires); human storyboard table for user rhythm review; transition playbook (occlusion cuts, match cuts, push-in/pull-back, white flash, dissolves — **never hard cuts or instant transformations**); three-layer depth check (far/mid/near in every shot; **shot-size exemption, v1.3.0: close-up/macro shots may drop the far-landmark layer and collapse to two layers** — a close-up physically cannot hold a far landmark; field case: cat10's tail frame is a close-up).
Visualize: `python tools/storyboard_svg.py shots.json -o storyboard.svg`.

### Stage 5 · First & Tail Frames
First frame = opening scene (or a composed reference sheet: multi-character/multi-scene collage, no index badges, project aspect ratio) or a **composed first frame** via multi-reference slots; tail frame = end state (depends on the first frame). **Collage first frame (v1.3.0, fixed caliber)**: the collage sheet IS output frame 0 — the prompt must declare "transition from the collage sheet into the live scene", and the collage head is trimmed in post; never treat the collage as an invisible reference. **Fade-to-black with a tail frame is post-only** (a generation that fades to black on its own erases the tail-frame anchor — zhzhen45 r2 ending case). **Same-framing caveat (v1.3.0)**: External doctrine #5's same-framing/same-angle first-tail pair is the default, not a validated hard gate — field case cat10 succeeded with a wide-shot first frame and a close-up tail; annotate the deviation in the storyboard when deviating. **Gate B: user reviews frames.** CLI face: identity/references enter through the composed first frame. API face [DOC 12-29]: `refer_image` multi-image reference (1-9 images, cite ids in the prompt) carries references without composing a first frame -- mutually exclusive with first/tail frames; head collage flash possible, trim in post.

### Stage 6 · Generation (480p draft first)
**Both parameters must be explicit**: `--resolution 480p --duration N` (defaults burn budgets). CLI face is 480p-draft-only; the API face also accepts `settings.resolution: 1080p` direct output, and `settings.duration` enumerates 3-45 (default 30) [DOC 12-29] -- the 45s ceiling is documented, not just measured.
Prompt six-part structure (v1.3.0; fill-in template: `templates/gen-prompt-template.md` — sectioned skeleton adapted from the sister repo kling40-workflow SKILL §5, reduced to the six parts our 4.5 field runs validated):
1. Style / world-constant block (palette hex + landmark + light/fog rules verbatim from the art bible — every part below renders inside it; if the style deliberately requires FX such as afterimages or torn clouds, name them here and copy the same wording into the QC config's `intended_effects`);
2. Chapter order (story anchors, no per-second timings);
3. Prop/costume timeline (line-item, including "must NOT appear" entries);
4. Character canon wording, verbatim;
5. Camera delegation manifesto (80% freedom);
6. Dialogue lines (native voice + lip-sync) + rhythm rules ("narration finishes before the character speaks"; "no object in the mouth while speaking").
Fixed lines in every prompt regardless of parts: **"no text, no subtitles, no watermarks anywhere in the film"** (iron rule 2) and — for every chapter meant as one take — **"continuous single take, no camera cuts, no scene changes"** (otherwise the model inserts hard cuts at chapter boundaries). Both field prompts (zhzhen45 r2 / cat10) already carried these two lines in practice; the old five-part spec was the outlier, not the prompts.
Discipline: budget cap; retry ≤1 (diagnose, re-word, re-submit); two crashes = stop; log credits per unit.

### Stage 7 · Generation QC
Three layers, none optional: **deterministic checks** (`python tools/video_qc.py qc.json` — duration/resolution/cut count via `expect_cuts` or per-window via `cut_windows` [{start,end,max}] (v1.3.0 — expresses "only chapter 3 is a single take"); scene threshold configurable via `--scene-thresh`; checks that depend on a video stream all FAIL on video-less files instead of being skipped) + **AI vision review** (`--auto-vision`; the review prompts describe the film via the optional `style_desc` config field, default "AI 生成短片", and instruct the model to answer all verdicts and issue descriptions in Chinese; deliberate style FX declared via the `intended_effects` config field are written into the review prompts and exempted from hard-defect keyword matching — v1.3.0) + **watching the entire film continuously** (frame-sampling grids miss low-frequency defects: an extra-legged creature, a character vanishing into thin air).
Defect triage: broken anatomy / broken narrative → re-generate (≤1 retry); ambiguous look → fix in post (zero cost).
**Gate D: 480p demo QC gate.** Verdict semantics (v1.1.6): top-level `status` = **full acceptance state**, `PASS ⇔ upscale_allowed` — requires deterministic=PASS **and** vision ∈ {PASS, SKIPPED} **and** `--human-approved`. **vision=PASS also requires the human confirmation: a passing AI-vision review never authorizes an upscale by itself.** (An agent working from an older document revision may believe vision=PASS alone is enough, hit exit code 2, and be tempted to re-run with `--human-approved` to self-authorize — this clause exists to block exactly that.) Any FAIL → `FAIL` (exit 1); anything incomplete — vision=SKIPPED without human approval, vision=INCOMPLETE (call failure / missing item ids in the model's return / a required check item with no usable frame evidence: every frame NA, UNKNOWN frames present, "PASS with doubtful frames", or frame calls with a non-list `items`/`defects`/`drift`/`continuity` field (v1.1.8; the malformed raw text is preserved in the report instead of being silently dropped), tile calls missing the continuity/drift/defects arrays or an out-of-range score), deterministic failure of a check, tool error — → `INCOMPLETE` (exit 2). Verdict lands in `qc-verdict.json`. `--auto-vision` additionally requires that **this sampling actually yields at least one judgeable frame item** (v1.1.8): with no declarative check item (`prop_timeline` / `text_window` / `extra_checks`) in the QC config, **or** with items declared but this sampling yields no judgeable item at all (empty `sample_times`, declared moments outside the sampled windows / beyond the video, etc.; declared-but-unjudgeable), auto-vision skips with zero calls (vision=SKIPPED; the no-declaration case shipped in v1.1.7, the declared-but-unjudgeable case in v1.1.8) instead of a guaranteed INCOMPLETE; vision responses with a broken structure (non-object payloads / non-list array fields) are quarantined fail-closed instead of being iterated into triage (v1.1.7).
`--human-approved` must only be supplied after the user explicitly approves the actual 480p demo in the current project. The agent must never infer or self-grant this approval.

### Stage 8 · Upscale (480p draft → 1080p final)
`draft_to_final_video` (CLI face -- the only high-res route the CLI exposes; API face also outputs 1080p directly [DOC 12-29], with the draft route staying the money-saving pipeline: draft valid 14 days, two steps billed independently, no duration/aspect change on conversion); **the upscaled output is the raw untitled film** — all post-added text/audio must be redone on it; width may be non-standard (e.g. 1916×1080), probe with ffprobe before concat; finals carry no platform watermark.

### Stage 9 · Sound
Dialogue: native first (lip-sync included); re-record with TTS only for lines you dislike. Narration: TTS + cinematic chain (pitch-down / bass / reverb / limiter). Sync with `adelay`; duck ambient with `sidechaincompress`; native ambient track as the base.
**Audio drift three tiers**: |d| ≤ 0.5s pass / 0.5–1.2s soft-fix (tempo ≤**1.15×** — lowered from 1.30× in v1.3.0 [UNVERIFIED — native-voiceover speech rate pending first field calibration] → freeze tail frame → shorten the line) / >1.2s back to the storyboard.

### Stage 10 · Post
One command: `python tools/assemble_final.py build config.json` (corner crop / audio ducking / title overlay / fade / tail-frame concat — pitfalls built in).
- Titles/subtitles are always overlaid in post (generation prompts must contain no text): `python tools/title_overlay.py build/final.mp4 --chars <title> --font fonts/MaShanZheng-Regular.ttf --out final-titled.mp4` detects freeze points by frame differencing and overlays one calligraphy character per freeze (char count must equal the freeze count; `--start-sec/--end-sec` skip head black / tail fade; `--dry-run` prints the timecode JSON only).
- 480p drafts keep their platform badges (that's normal); 1080p finals have none;
- Titles: render text to PNG (PIL/HTML) + overlay `enable='between(t,…)'` (**fade on a static overlay input never triggers** — its timeline is frozen at t=0);
- Defect repair: delogo / local darkening / close-up cover.

### Stage 11 · Assembly & Delivery
Normalize the official tail frame to pixel-exact geometry (a 1px mismatch breaks concat), fade out 0.9s at the seam; bilingual SRT aligned to the actual audio; final QC (full-resolution single frames); **Gate C: final review**.

### Stage 12 · Segment Chaining (optional, long films)
Films longer than 45s: each segment runs Stages 1–11 independently; after segment N passes QC, extract the tail frame from the **upscaled 1080p clean version** (no subtitles/overlays; never from the 480p draft — platform badges would burn into the next segment's first-frame anchor; `tools/segment_chain.py` refuses inputs below 1080p, v1.3.0) as segment N+1's first-frame anchor; fade-to-black at segment ends is post-only (Stage 5); **states persist across segments** (physical consequences never reset); subtitle and final QC happen once, after full-film assembly. `tools/segment_chain.py` automates the handoff: tail-frame extraction → next segment's first-frame anchor + persistent chain state (`chain-state.json`) + a physical-consequence confirmation checklist for the next segment.

> **v1.0 out of scope: musicals / song-driven films** — sung lip-sync requires audio-first (finalize the song, then generate to its rhythm, lip-sync via web-only features), which inverts this workflow's "audio in post" order. Planned for a future minor release — see ROADMAP.md.

## External 4.5 practice doctrine [EXT 2026-12-29]

> Distilled from practitioner hands-ons (desk research, two rounds, 2026-12-29): kovapi.com / pika.art / recraft.ai / orcarouter.ai / awesome-kling-4.5-prompts (github.com/AndyWolfZwei) / pixeldojo.ai / afterpromptapp.com / apiko.app / studio.oneinfer.ai. **Every point below is [EXT]: external practitioner experience, not yet field-verified on our runs — re-validate with a cheap 480p draft before relying.** Where an [EXT] point tensions with our field-tested doctrine (prompt structure — five-part pre-v1.3.0, six-part since v1.3.0 / 80-20 camera delegation / chapter anchors), our runs win until re-tested; tensions are flagged inline. Sister-repo precedent: kling40-workflow-draft SKILL.md §5.1 (local draft repo, not yet published — the public kling40-workflow repo does not yet contain §5.1).

1. **Timed-beat discipline [EXT; pika.art]**: beat durations must sum to Duration; one primary action per beat + state the beat-end condition explicitly (the next beat starts from there). Buffer rule [EXT; survey-level — convergent practitioner advice, source domain not pinned]: the model tends to run key events ~1s early and stretches preparation moves — leave 1–2s of slack between two key events. ⚠️ **Tension with our doctrine**: Stage 4 / Stage 6 prescribe chapter anchors with **no per-second timings** (micromanagement backfires [FIELD]); external practice converges on explicit timed beats for long takes. Working resolution: timed beats are the external caliber for 30–45s **single takes**; chapter anchors stay our default for multi-shot films — re-validate before switching either way.
2. **One-take camera-route writing [EXT; awesome-kling-4.5-prompts, pika.art]**: for "one continuous shot, no cuts", write the route — start height, spatial openings passed through (doorframes / corridors), relative position to the subject, speed changes, end framing; feed **one tangible spatial landmark every 2.5–4s**; after declaring the single take, let the camera carry every change of place. ⚠️ Tension with 80-20 delegation: route writing is more prescriptive than our camera manifesto; it belongs to single-take long shots — importing it into a multi-shot shot list is a category error (same verdict as kling40-workflow-draft §5.1, not yet published).
3. **Beat-boundary hard-cut risk [EXT; orcarouter.ai]**: measured case — under a one-take requirement the model inserted hard cuts exactly at the timed-block boundaries (10s / 20s of a 30s prompt): block timestamps and the single-take declaration are in tension. Long-take beats should transition with push / orbit / refocus wording, not cut words. **Converges with our Stage 6 field note** ("otherwise the model inserts hard cuts at chapter boundaries") — the same failure on two prompt surfaces (timed blocks vs chapter anchors).
4. **Dialogue four elements [EXT; kovapi.com; pixeldojo.ai]**: which shot + who speaks + which language + the full line verbatim, plus "everyone else keeps their mouth closed" (kovapi) / "only one person speaks at a time" (pixeldojo). Converges with Stage 6 prompt part 5.
5. **First/tail frames, same framing [EXT; kovapi.com]**: both images same aspect and angle; the change in between is written into the prompt; the first frame is the only identity anchor (CLI face has no reference image channel — API face `refer_image` is the exception [DOC 12-29]) — craft it with a clear face and good light. Converges with Stage 5. ⚠️ **Field counter-case (v1.3.0)**: cat10 succeeded with a wide-shot first frame and a close-up tail frame — same-framing is the default, not a validated hard gate; annotate deviations in the storyboard. And when a tail frame is used, fade-to-black belongs to post only (Stage 5).
6. **Costume/state changes: split the generation [EXT; survey field case, source domain not pinned — a raincoat taken off and laid on a chair re-appeared worn]**: unreliable inside one long take; generate two clips instead. Convergent external advice: restate the costume at the exact cut where drift begins [EXT; orcarouter.ai]. Converges with our Stage 12 state-persistence discipline; iron rule 3 precedence updated accordingly (v1.3.0): costume/prop state changes outrank the no-split rule.
7. **Framing/count phrases and draft carryover [EXT; recraft.ai]**: "stays fully in frame" kept the whole figure visible in tests; count bans in the "Never two X" form are reported effective [EXT; survey-level phrasing, domains cited inline — convergent forms: "no duplicate characters" (orcarouter.ai), "Never generate a second shoe" (apiko.app)]; 480p draft timing/blocking carries into the 1080p final (the draft is a fair preview of timing and composition; sound identical) [EXT; recraft.ai + studio.oneinfer.ai] — so fix timing/blocking defects at the draft stage, before paying for 1080p.
8. **Prompt length scales with duration [EXT; afterpromptapp.com]**: a 5s clip takes a few sentences; a 40s one-take takes one beat per change. Prompt-limit calibers coexist and must be quoted with their surface: official API face = pure English ≤52,000 chars / non-English ≤22,000 chars, mixed input must satisfy EN/52,000 + non-EN/22,000 ≤ 1 [DOC, snapshot `kling-4-5-preview-text-to-video.md` L50 — covers the API-face figures only]; app/web release notes = **16,000 tokens** [EXT/SURVEY — practitioner-reported; no official snapshot captured for the app/web surface]. (The survey's "11,000 non-English chars" figure matches the 4.0 Flash omni-reference caliber — EN/26,000 + non-EN/11,000 — likely cross-model carryover; recorded as measured here.) Tokens ≠ characters on either surface.

## Pitfalls (all field-tested — see docs/pitfalls.md)

- Script compression must not be delegated to the agent (it loses narrative logic; the outline is co-developed by user and agent — agent may propose/expand/refine but must preserve the user's creative intent — and approved by the user before production);
- AI-generated on-screen text is always garbled; asking the model to write on-screen text always fails;
- Characters must exit frames naturally (vanishing is a recurring defect);
- Frame-sampling grids and thumbnails cannot justify resolution conclusions; sampled QC misses low-frequency defects;
- Cross-check vision misreads at signal level (pixel sampling / cropped zooms), never by impression.

## Verification

Every stage leaves artifacts on disk; credits are logged per call; the film is done only after Gate C. For key deliverables, use **cross-model independent acceptance** (implementer and verifier on different model families; the verifier never trusts the implementer's self-report).
