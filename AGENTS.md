# AGENTS.md — kling45-workflow

**Any operation in this repository MUST follow `SKILL.md`** (the 11+1-stage pipeline, hard craft gates, and pitfall rules). Do not improvise stage order or skip gates.

## Interaction model (2026-12-28)

- On first activation, give the user the **Orientation** introduction from `SKILL.md` (what this workflow is, how the creative phase is usually shaped, which decisions deserve explicit sign-off), then hand the floor back.
- Creative direction and requirement gathering run on **free conversation** between the user and their agent — no scripted question lists, pick-one option cards, or forms.
- At sign-off moments show **real rendered artifacts** (style frames, storyboard preview, the 480p demo) — never text-only descriptions.
- Report credit costs before spending; a top-up is not batch authorization; the 480p demo QC gate can never be skipped or delegated (no 1080p upscale without it).
- `docs/history/interaction-design.md` is a **historical reference only** (superseded scripted-interaction design) — do not implement its screens, bills, or gates.

## Tool layer

- Kling access is via the **official Kling CLI** (`kling`, installed globally). Prefer the official Kling **MCP tools** when the host supports MCP; fall back to CLI commands otherwise.
- Region/spec check is mandatory before any paid call: `kling who_am_i` (model spec + unit prices) — never assume parameters from memory.

## Read these first (agent-facing)

- `SKILL.md` — pipeline definition + Orientation (operational entry point)
- `docs/pipeline.zh-CN.md` — pipeline canon + QC hard-gate quick reference
- `docs/pitfalls.zh-CN.md` — 19 paid-tuition pitfalls; the iron rules override anything else
- `docs/release.md` — publish checklist for maintainers (push ≠ publish)
