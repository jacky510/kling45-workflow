# kling45-workflow

**Turn any coding agent into a Kling 4.5 Preview short-film director.** Kling-exclusive by design: it does not adapt to other video models — every parameter and craft rule is calibrated against real 4.5 Preview runs.

> A battle-tested production workflow for AI agents: story → art bible → storyboard → frames → generation → QC → upscale → sound → post → delivery, with quality gates, zero-dependency tools, and a pitfall handbook written in real credits.

English | [简体中文](README.zh-CN.md)

![License](https://img.shields.io/badge/license-MIT-blue) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![Platform](https://img.shields.io/badge/platform-Windows%20tested%20%C2%B7%20macOS%2FLinux%20untested-lightgrey) ![Status](https://img.shields.io/badge/status-v1.3%20validated-green)

<p align="center"><img src="assets/banner-en.gif?v=v1.3.0" alt="kling45-workflow — 11-stage AI short-film pipeline, cyberpunk info-flow animation" width="900"></p>

From a one-line idea to a submittable 1080p film. Your agent runs the whole pipeline; you make the calls at four gates.

[Workflow definition](SKILL.md) · [Pipeline](docs/pipeline.md) · [Pitfalls](docs/pitfalls.md) · [End-to-end example](examples/cat10/)

---

## Not another prompt collection

Kling repos on GitHub almost all answer "how do I write this prompt". This repo answers a different question:

**How does an AI agent reliably turn an idea into an actual film?**

Prompting is maybe 5% of the work. The other 95% — how to structure a script so it stays coherent, how to keep characters from drifting, how to prevent camera cuts, how to spend credits wisely, how to accept a generated result — is what blocks an agent from finishing a film alone. That is everything this repo contains.

## Three things, all field-tested

### 1. An agent-first, 11+1-stage workflow

Idea → project setup → script → art bible → storyboard → first/tail frames → generation → QC → upscale → sound → post → delivery (plus a segment-chaining mechanism for long films).

Every stage = executable instructions + verifiable completion criteria + a decision checklist for you. Four acceptance gates (Gate A outline / Gate B frames / Gate D 480p demo QC / Gate C final review) lock quality down layer by layer. [SKILL.md](SKILL.md) is the full operational definition for your agent.

### 2. Five zero-dependency tools

Pure Python standard library + ffmpeg. No npm, no rendering stack, no hard API dependency
(one exception: the `assemble_final.py render-text` subcommand needs [Pillow](https://pypi.org/project/pillow/)
for PNG title-card rendering; the `build` subcommand and the other four tools are pure stdlib + ffmpeg):

| Tool | What it does |
|---|---|
| `storyboard_svg.py` | Shot JSON → visual SVG storyboard (auto pagination, camera glyphs, embedded frame thumbnails) |
| `video_qc.py` | Film acceptance: deterministic checks auto-passed (duration/resolution/cut count incl. per-window `cut_windows`/freeze segments) + optional AI vision review with deliberate-FX exemption (`intended_effects`) (degrades gracefully without an API key) |
| `assemble_final.py` | One-command finishing: audio ducking / title cards / fade-out / tail-frame concat |
| `title_overlay.py` | Freeze-point detection + calligraphy title overlay at freeze points (ffmpeg drawtext; `--dry-run` prints the timecode JSON only) |
| `segment_chain.py` | Long-film segment chaining (Stage 12): upscaled 1080p clean-version tail frame (inputs below 1080p refused) → next segment's first-frame anchor + persistent chain state + physical-consequence checklist (`--dry-run` prints the plan only) |

Bundled fonts (used by `title_overlay.py`, both SIL OFL 1.1, free for commercial use): `fonts/MaShanZheng-Regular.ttf` (preferred, Google Fonts "Ma Shan Zheng") and `fonts/LXGWWenKai-Medium.ttf` (fallback, GitHub [lxgw/LxgwWenKai](https://github.com/lxgw/LxgwWenKai)); see [fonts/README.md](fonts/README.md) for license sources.

### 3. A nineteen-entry pitfall handbook

Each entry cost real credits: [docs/pitfalls.md](docs/pitfalls.md). Three samples —

- **Anything not spelled out will drift**: without line-item constraints, generation produces "leaves home with no backpack, an extra pair of hands in the mirror, a breakfast table outdoors";
- **Continuous single-take must be declared explicitly**: chapter anchors get interpreted as shot-change instructions — the model inserts hard cuts at t=3s and t=6.5s;
- **fade on a static overlay frame never triggers**: the static input's timeline is frozen at t=0, so text stays fully transparent — nearly invisible in review.

## Quick start

### Give your agent the workflow (recommended)

- **Skill-capable hosts** (Claude Code, OpenClaw, Hermes Agent, …): drop [SKILL.md](SKILL.md) into the skills directory (Claude Code: `.claude/skills/kling45-workflow/`; OpenClaw uses the same Agent Skills format);
- **AGENTS.md-native hosts** (OpenAI Codex, OpenCode, Cursor, …): point the agent at [AGENTS.md](AGENTS.md) — it bridges straight into SKILL.md and the docs.

Then say:

> I want a 10-second short film: a tabby cat on a windowsill watching the sunrise

The agent runs the whole pipeline, asking for your sign-off at each gate. The complete end-to-end record is in [examples/cat10/](examples/cat10/).

### Use the tools directly

```bash
# SVG storyboard: shot JSON -> visual storyboard
python tools/storyboard_svg.py examples/cat10/storyboard.json -o storyboard.svg

# Film QC (deterministic checks auto-passed; --auto-vision needs a GLM API key AND a sampling that
# actually yields at least one judgeable frame item (v1.1.8): this sampling yields no judgeable
# item at all (none declared, empty sample_times, declared moments outside the windows, etc.)
# -> it skips with vision=SKIPPED, zero calls)
python tools/video_qc.py examples/cat10/qc-r2.json
# ^ exit code 2 (INCOMPLETE) is EXPECTED here: no --auto-vision flag -> vision=SKIPPED -> top-level
#   INCOMPLETE (fail-closed, rc=2). It becomes rc=0 (PASS) only with --human-approved after the human
#   has watched/approved the actual 480p demo.

# Finishing: fade-out (paths resolve relative to the config's directory), one command
python tools/assemble_final.py build examples/cat10/assemble-r2.json

# Calligraphy title overlay: detect freeze points, then overlay one character per
# freeze (hard gate: freeze count must equal --chars count; the demo clip has 1 head freeze, hence the single char)
python tools/title_overlay.py examples/cat10/qc-r2-out/cat10-r2-assembled.mp4 --chars 猫 \
    --font fonts/MaShanZheng-Regular.ttf --out final-titled.mp4
```

Requirements: Python 3.10+ standard library + [ffmpeg](https://ffmpeg.org) on PATH.

ffmpeg install:

- **Windows**: download a build from [ffmpeg.org](https://ffmpeg.org) (or `winget install Gyan.FFmpeg`), then add its `bin` folder to PATH manually; verify with `ffmpeg -version` in a new terminal.
- **macOS**: `brew install ffmpeg`.
- Linux: not yet validated by this project — a distro ffmpeg package should work.

## Host capability matrix

This project is agent-first, but hosts differ in what they can do:

**Hard requirement — your agent must be able to execute local commands** (`ffmpeg` + the official Kling CLI). Hosts that cannot run commands cannot produce a film with this workflow.

| Host | Skill entry | Runs local commands | Shows generated images |
|---|---|---|---|
| Claude Code | SKILL.md (`.claude/skills/`) | ✔ | File paths — open them locally to review frames |
| OpenAI Codex | AGENTS.md (native) | ✔ | File paths |
| OpenCode | AGENTS.md (native) | ✔ | File paths |
| Cursor | AGENTS.md (native) | ✔ | File paths |
| OpenClaw | SKILL.md (same Agent Skills format) | ✔ | Host-dependent (paths or inline) |
| Hermes Agent | SKILL.md | ✔ | Embedded inline (best) |

Chat-only hosts **without local execution** (e.g. the ChatGPT web app) cannot produce a film with this workflow — at most script/plan assistance.

Tooling note: generation goes through the official Kling CLI; if your host supports MCP, prefer the Kling MCP tools.

## Scope & measured parameters

**In scope**: narrative AI-generated short films with recurring subjects — anime, photoreal, 2.5D, craft macro.
**Out of scope (v1.0)**: talking-head narrations and stock-footage mashups (no narrative structure); musicals/song-driven films (lip-sync requires audio-first; see [ROADMAP.md](ROADMAP.md)).

**Kling-exclusive**: all parameters and craft rules are measured on Kling 4.5 Preview real runs; they do not transfer to other models (a port means re-measuring from zero):

| Item | Measured |
|---|---|
| Single-generation limit | 45 seconds |
| 480p draft | 4 credits/second |
| 1080p final upscale | 15 credits/second |
| Native narration speed | ≈3.7 chars/second (dialogue ≈4.4) |
| 45s full film (generate + upscale) | ≈855 credits (excluding rework) |

> Prices above are CLI-surface measurements [MEAS]. API face (official docs, 2026-12-29): 1080p direct output, `refer_image` multi-image reference and an explicit aspect_ratio exist but are not exposed by kling CLI 0.5.10; `settings.duration` enum 3-45 (default 30).

**Platform portals**: Kling international = [kling.ai](https://kling.ai) · Kling China = [klingai.com](https://klingai.com). Accounts, credit pools and pricing are separate per region — probe the region you will actually publish in.

## End-to-end validation

[`examples/cat10/`](examples/cat10/): one-line idea → three-chapter script → SVG storyboard → first/tail frames → 10s generation → two-layer QC → final cut. Total cost 84 credits, including a real defect loop: hard cuts found by human review → root cause → workflow fix → regeneration with zero cuts, confirmed by independent cross-model acceptance.

## Documentation

| Document | Contents |
|---|---|
| [SKILL.md](SKILL.md) | Full workflow definition (agent entry point) |
| [docs/pipeline.md](docs/pipeline.md) | Pipeline reference + QC gate checklist |
| [docs/pitfalls.md](docs/pitfalls.md) | 19 pitfalls |
| [templates/](templates/) | Prop timeline / dialogue-action / world bible (fill-in ready) |
| [templates/zh/](templates/zh/) | Chinese versions of the templates |
| [ROADMAP.md](ROADMAP.md) | Future-release candidates |

## Disclaimer

- This project is **not affiliated with** Kuaishou Kling. "Kling" is used descriptively; all trademarks belong to their owners. Parameters are third-party independent measurements — platform rules prevail.
- Follow your platform's AI-content labeling rules when publishing.
- The sample film in [`examples/cat10/`](examples/cat10/) is AI-generated, for workflow demonstration only.

## License

[MIT](LICENSE)
