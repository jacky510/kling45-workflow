# v1.2.0 Release Notes（本地预置稿，供 default 在 jacky 在场回合 push + `gh release create` 使用）

> 纯文档 + 版本号发布（0 代码改动、0 灵感值）。依据 2026-12-29 抓取的可灵官方 4.5 Preview
> 端点文档快照，把三处「CLI 实测学说」修正为「DOC > MEAS」口径（t_c96775f5）。tag v1.2.0
> 打在最终 commit；本文件即 release notes 草稿。

## What's new

**Corrected (DOC > MEAS, 2026-12-29)** — three claims previously backed only by CLI measurements
are now corrected against the official 4.5 Preview endpoint docs (snapshots live in the companion
repo `kling40-workflow-draft/docs/official-snapshots/`):

1. **refer_image multi-image reference exists** (image-to-video): `contents[].type` =
   prompt/first_frame/last_frame/refer_image, 1–9 reference images, prompt cites image ids;
   mutually exclusive with first/tail frames; no Element reuse, no voice surface. The CLI-only
   reading "references enter only via a composed first frame" is now scoped to the CLI face.
   (image-to-video snapshot L27/L36/L50/L109/L121–123)
2. **Explicit aspect_ratio**: adaptive/21:9/16:9/4:3/1:1/3:4/9:16 — ignored in the first/tail-frame
   scene (follows the first frame there), honored in the multi-image-reference scene; text-to-video
   honors it outright. (image-to-video L30/L33/L53/L127–129; text-to-video L39/L55–56)
3. **1080p direct output**: `settings.resolution` = 480p/1080p on both text-to-video and
   image-to-video. The draft→upscale pipeline remains the money-saving route (14-day draft validity
   per `outputs[].expires_at`, two steps billed independently, conversion locks duration/aspect).
   (text-to-video L38/L52–54; image-to-video L52/L124–126; draft-to-video L30–39/L52–65)

Also: the 45s ceiling moved from MEAS to DOC (`settings.duration` enum 3–45, default 30).

**All measured figures are retained** (45s limit / 4 credits/s drafts / 15 credits/s upscale /
drift cases) and re-labeled as CLI-surface measurements — kling CLI 0.5.10 exposes none of the
new API capabilities.

## Validation

- Docs-only diff: SKILL.md / README EN+ZH / docs/pipeline EN+ZH / docs/pitfalls EN+ZH / CHANGELOG.md (new) / this file / regenerated banners.
- Smoke suite: `env -u PYTHONPATH python tests/smoke_test.py` — all legs PASS (docs change, no code touched).
- Residue check: legacy doctrine identifier strings grep-cleaned to zero across templates/docs/README (EN+ZH).

## Notes

- 修正前后逐处对照（文件:行 → 改前/改后）见 `CHANGELOG.md` v1.2.0 节与本仓 commit message。
- 纯文档发版按 `docs/release.md` 触发规则第 2 行（不强制发版，但版本徽章/README 功能描述已改 → 走第 2 步核对）。

**Full changelog**: https://github.com/jacky510/kling45-workflow/compare/v1.1.9...v1.2.0
