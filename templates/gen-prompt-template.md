# Generation Prompt Template (six-part, v1.3.0)

Fill in every part, then copy the assembled prompt **verbatim** into the generation task. The order is fixed: style / world constants go first — every part below renders inside them. 简体中文：[zh/gen-prompt-template.md](zh/gen-prompt-template.md)

> Sectioned skeleton adapted from the sister repo kling40-workflow SKILL §5 (official seven-section format); reduced to the six parts our Kling 4.5 Preview field runs validated (zhzhen45 r2 / cat10). Two fixed lines ride along in every prompt regardless of parts.

## Part 1 · Style / world constants (verbatim from the art bible)

- Render style: `<style>`
- Palette (exact hex): `<values>`
- Landmark visible in every shot: `<landmark>`
- Light / fog rules: `<rules>`
- Deliberate style FX — name them here, and copy the same wording into the QC config `intended_effects` so vision review exempts them: `<e.g. 多重残影 / 撕裂云海>`

## Part 2 · Chapter order (story anchors, no per-second timings)

- 第一章 `<…>`
- 第二章 `<…>`
- （…；逐章注明哪些章是连续单镜头）

## Part 3 · Prop / costume timeline (iron rule 1: anything not spelled out will drift)

| Prop / costume | Present from | Gone from | Must NOT appear |
|---|---|---|---|
| `<…>` | `<s>` | `<s>` | `<…>` |

## Part 4 · Character canon (verbatim, no synonyms)

- `<character>`: `<canon wording, copied letter-for-letter into the prompt>`

## Part 5 · Camera delegation manifesto (80% freedom)

Allowed: `<moves>`; forbidden: `<hard cuts / instant transformations>`.

## Part 6 · Dialogue + rhythm rules (native voice + lip-sync)

- Lines + speakers (full lines verbatim);
- "narration finishes before the character speaks"; "no object in the mouth while speaking".

## Fixed lines (append to every prompt)

- 全片画面无文字、无印章、无水印（no text, no subtitles, no watermarks anywhere in the film）；
- 连续单镜头章节逐章声明：「连续单镜头，不切镜头，不换场景」（continuous single take, no camera cuts, no scene changes）。

## QC hook (same words, three places)

Deliberate-FX wording in Part 1 == QC config `intended_effects` == what the vision review exempts. Single-take chapters in Part 2 == `cut_windows` [{start,end,max}] windows in the QC config.

Worked examples: `examples/zhzhen45/gen-prompt-45s-r2.txt` (this template realized) / `examples/cat10/script.md`.
