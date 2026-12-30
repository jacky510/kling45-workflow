[简体中文](pitfalls.zh-CN.md) | English

# Pitfalls

All from real production (Dec 2026: a 45s contest film + an end-to-end pipeline validation). Ordered by how much each one cost. 简体中文：[pitfalls.zh-CN.md](pitfalls.zh-CN.md)

## Workflow

### 1. Segment generation + splice = loss of coherence (the most expensive lesson)
Splitting a script into N shots, generating each independently, and splicing produces three structural failures at once: style drift across cuts, character appearance jumps, and abrupt transitions. Editing cannot fix them, and rework burns credits per segment.
**Fix**: compress continuous narrative into a single generation (Kling 4.5's 45s limit fits a complete micro-narrative); only split across scenes.
(Field data: the same script as a 19-segment splice ≈470 credits, rejected; the 45s single-take version ≈722 credits, accepted.)

### 2. Anything not spelled out will drift
Observed drifts: character leaves home with no backpack (carries one at school), an extra pair of hands in the mirror, breakfast table outdoors, armor style changed, speaking with an object in the mouth, stopping in the middle of the road.
**Fix**: name every item in the generation task — prop timeline (entry/exit seconds), costume table, dialogue-action order, head-count table ("exactly 1 person"). QC verifies each item frame by frame.

### 3. Chapter anchors are interpreted as shot-change instructions
Three chapter anchors without a continuity constraint → the model inserts hard cuts at chapter boundaries and flips the camera to the other side.
**Fix**: for continuous takes, lead the prompt with "continuous single take, no camera cuts, no scene changes", and verify with deterministic cut detection (`video_qc.py`'s `expect_cuts`; per-window single-take declarations go through `cut_windows` [{start,end,max}] — v1.3.0). [MEAS v1.3.0, stylized ink-wash FX film]: the scene detector saturates on FX bursts — thresholds 0.08→0.30 still leave 175→28 "cuts" inside the declared single-take chapter ([19,38]s), and no threshold recovers the real dissolve/white-flash transitions (at 0.6 only one FX-frame hit remains in the whole film); judge single takes by windowed expectation + the full continuous watch, calibrate the threshold only on low-FX styles.

### 4. Script compression must not be delegated to the agent
Compressing 97s → 45s, the agent's compressed script failed narrative logic review and was fully rejected; the user's hand-written outline passed on the first generation.
**Fix**: **the user and agent co-develop the outline (agent may propose/expand/refine while preserving the user's creative intent; approved by the user before production); the agent compiles prompts and QC checklists**. Compression is a creative decision, not a compilation task.

### 5. Overlapping voices
Narration and character dialogue playing on top of each other.
**Fix**: put rhythm rules in the prompt ("narration finishes before the character speaks"); order dialogue and actions in a table first (can't deliver long lines with something in the mouth).

## Technical

### 6. AI-generated on-screen text is always garbled
Asking the model to write (Chinese) text on screen always fails.
**Fix**: always add text in post — render with PIL/HTML to an image, then ffmpeg `overlay`.

### 7. ffmpeg drawtext crashes on some Windows setups
Bare drawtext (via fontconfig) → "Cannot load default config file" or a segfault; FONTCONFIG_PATH does not help (build defect).
**Fix**: always pass an explicit `fontfile='C\:/Windows/Fonts/msyh.ttc'` (verified working); for multi-line layouts, render a PNG with PIL and overlay it.

### 8. fade on a static overlay input never triggers
`fade=t=in:st=42` uses the **static input's own timeline** (a single frame is always t=0), so text stays fully transparent — nearly invisible in review.
**Fix**: use overlay's `enable='between(t,START,END)'`, which reads the main video's timeline.

### 9. concat requires pixel-exact resolution on both sides
1916×1080 and 1920×1080 fail to concat (upscaled width may be non-standard).
**Fix**: ffprobe both sides before concat; scale the tail to match exactly.

### 10. The upscaled output is raw untitled footage
Titles/audio added in post on the low-res draft **disappear** after upscaling — post must be redone on the upscaled version.
**Fix**: upscale before post, or budget post twice.

### 11. 480p drafts carry platform badges; finals do not
Do not crop badges off demos (6.5% crop leaves residue; 10.8% removes it but damages composition).
**Fix**: review 480p with badges; 1080p finals are badge-free. Crop only when a draft is published directly. Tail-frame anchors: extract only from the upscaled 1080p clean version — a 480p draft's badges would burn into the next segment's first frame (`segment_chain.py` refuses inputs below 1080p, v1.3.0).

### 12. Frame-sampling QC misses low-frequency defects
Sampled frames + per-frame review + small grids all missed: hard cuts, a single-frame flicker, a character vanishing into thin air.
**Fix**: three layers — deterministic auto-checks (cut count/duration/specs via `video_qc.py`) + **watching the entire film continuously** (human) + cross-model independent acceptance.

### 13. Speech budgets need measured speeds, not reading-speed ceilings
At an assumed 7.5 chars/s the shots were half the real narration length (TTS measured 4.8 chars/s; 92 chars took 19s).
**Fix**: native narration ≈3.7 chars/s, dialogue ≈4.4 chars/s; synthesize and measure real durations before locking shot lengths; shorten lines instead of stretching shots. Soft-fix tempo ceiling lowered 1.30× → **1.15×** (v1.3.0) [UNVERIFIED — native-voiceover rate pending first calibration]; TTS-measured durations never stand in for native-voiceover timing.

### 14. Vision models both over- and under-report
Thumbnail grids get judged "not HD enough" (resolution conclusions need full-resolution single frames + ffprobe); vision models misread (one eye read as two; fur length unstable).
**Fix**: cross-check at signal level (pixel sampling, cropped zooms, multiple model families); settle key decisions with reproducible numbers. `video_qc.py`'s vision prompts instruct the model to answer all verdicts and issue descriptions **in Chinese** — the hard-defect keywords (`HARD_DEFECT_KEYS`) are Chinese, so English defect wording would never match and would silently degrade to "review". Deliberate style FX (afterimages, torn clouds…) must be declared via the QC config's `intended_effects` (v1.3.0): the keywords include 重影/撕裂, so intentional effects worded that way would be misfiled as hard defects; the declaration exempts phrase-span keyword hits (hits outside the declared phrases still count).

## Cost

### 15. Run a price probe before committing
The planning assumption (2 credits/s) was refuted by measurement (4).
**Fix**: measure unit costs with the shortest possible tasks before setting budgets and top-up decisions.

### 16. A top-up is not batch-generation authorization
Music was generated "while we were at it" after a top-up and had to be stopped.
**Fix**: report cost before every spend; music generation needs per-item approval.

## Case layer: zhzhen45 "Real vs Fake Monkey King" (2026-12-27, first real user, full run)

### 17. Action-film time budget — immortal scenes / narration crowding out the fight gets the whole cut rejected
The r1 six-chapter draft stuffed the standoff buildup, the Guanyin/Diting/Tathagata scenes and a lyrical narration into 45s; the fighting ended up under half the runtime. The user rejected the entire cut and reshot from scratch (180 credits of tuition). Patching shots cannot fix a structural imbalance.
**Fix**: in action films the fighting (including stylized action beats) should take **≥80% of the runtime**: open mid-battle with no buildup ("no setup at all"); cut immortal/narration scenes wherever possible — let the action itself and one closing line carry the story. Post-mortem: `examples/zhzhen45/README.md`.

### 18. Stylized-FX wording — translating style language into effect physics beats listing effect nouns
r1 used style descriptors ("ink clouds of broken light and dark, fierce brush strokes") with weak on-screen effects; r2 switched to "ink IS energy — shockwaves are bursting ink waves, heavy blows raise pillars of ink from the ground, the earth splits open into ink abysses", which measurably worked. The style was the same; the wording was not.
**Fix**: when writing prompts, give the style a "physical avatar": ask "in this style, what do energy / impact / speed look like?", then write the answer as directly renderable phenomena (metaphor structure: "X is Y", "Z takes the form of W") instead of listing effect nouns.

### 19. Titles/subtitles are always overlaid in post (no on-screen text + freeze-point detection + OFL calligraphy fonts bundled)
On-screen text always garbles (see #6), yet action films need titles most — and subtitles are only readable when the frame is relatively still.
**Three-part fix**:
1. Forbid all text/seals/watermarks in the prompt for the entire film, and **design freeze points into the storyboard** (r2's five-hit combo freezes ~1s after each hit — those are the title slots);
2. `detect_freezes.py` (prototype in `_build/zhzhen/`, field-verified on this case) locates static segments by frame differencing — the five detected points matched the design exactly (5.5/8.5/11.5/14.5/17.5s); post-production reads the JSON directly;
3. Overlay text with OFL redistributable calligraphy fonts bundled with the tool: Ma Shan Zheng (Google Fonts) + LXGW WenKai (GitHub Releases); acquisition channels in `examples/zhzhen45/README.md`.

## Caliber layer: API surface vs CLI surface (added v1.2.0, 2026-12-29)

### 20. Official docs expose capabilities the CLI hides — every MEAS claim is a CLI-surface measurement
The official 4.5 Preview endpoint docs (2026-12-29) document `refer_image` multi-image reference (1-9 images, exclusive with first/tail frames), an explicit `aspect_ratio` (7 options; ignored in the first/tail-frame scene), 1080p direct output and a `duration` enum of 3-45 (default 30) — none of which kling CLI 0.5.10 exposes.
**Fix**: read all measured prices/limits in this handbook as CLI-surface figures; before planning, check whether the API face offers a cheaper/more direct route (e.g. 1080p direct vs draft-to-upscale). Multi-image-reference videos may flash the reference collage at the head — trim it in post.
