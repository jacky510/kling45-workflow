# v1.1.8 Release Notes（本地预置稿，供 default 在 jacky 在场回合 push + `gh release create` 使用）

> 基线 main @ `a06388b`（v1.1.7）。本卡 t_ee93bebc：verifybot 独立复验（t_7aa7688c）+ workbuddy Round-5
> 双方发现，经 jacky 拍板全收（P2×5 + P3×1 代码 / P3×4 文档）。tag v1.1.8 打在最终 commit；本文件即
> `--notes-file` 素材，沿用双语格式（What's new / Validation / Notes / compare）。

## What's new

Code (P2×5 + P3×1):

- **F1 review-image scaling: no more small-image upscaling.** v1.1.7's `scale=1280:1280:force_original_aspect_ratio=decrease`
  is a two-sided stretch: PNG frames smaller than 1280 px were upscaled before being sent to the vision model
  (848×480 → 1280×724, ×2.28 pixels / ×1.73 bytes — blurrier + higher image-token cost). Now capped with
  `scale='min(1280,iw)':'min(1280,ih)'` — downscale-only. Measured three tiers: 848×480 → **848×480 (unchanged)**,
  1080×1916 → 722×1280, 1920×1080 → 1280×720 (last two unchanged from v1.1.7).
- **F3 frame-response schema validation (fail-closed, with trace).** Tile calls had schema validation since
  v1.1.5; frame calls had none — a malformed `{"items":[...],"defects":"多余手指畸形"}` was silently swallowed
  (`review=0`, top-level PASS / `upscale_allowed=true`). Frame-side `items`/`defects`/`drift`/`continuity`
  non-list fields now quarantine that response (INCOMPLETE) and **the malformed raw text is preserved in the
  report** instead of being dropped without a trace.
- **F4 `--auto-vision` precondition = "actually judgeable this sampling", not "config declares items".**
  Declared-but-unjudgeable configs (prop_timeline moments all outside the video, extra_checks/text_window
  outside the sampled windows → `items=[]`) no longer end in a guaranteed INCOMPLETE: auto-vision skips with
  zero calls (vision=SKIPPED), same as the `--human-approved` path. Documented in SKILL Gate D, pipeline EN/ZH,
  README EN/ZH. Fail-closed unchanged: no key still means SKIPPED, never an upgrade.
- **P2-A render-text EN font lazy-loaded.** `assemble_final.py render-text` resolved the EN font unconditionally,
  so a pure-Chinese render still hit the EN font chain and exited on non-Windows (repo `fonts/` has no Latin
  font). The EN font is now resolved inside the `--en` branch only; pure-Chinese rendering never touches it.
- **F2 `_vision_list` element guard.** `{"items":["extra:1"]}` crashed with `AttributeError` (`it.get("id")`).
  Non-dict elements are now skipped at the two id-consuming sites (deviation from the card's "filter inside
  `_vision_list`": a blanket filter would also drop *string* defect entries at the triage sites, reintroducing
  a fail-open hole — `defects:["多余手指"]` as bare strings is a legitimate accusation shape and keeps being
  triaged).
- **F5 `segment_chain` duration-less media.** `float(d["format"]["duration"])` raised a bare `KeyError` +
  traceback on PNG-like media; it now exits via the unified `ProbeError` path (friendly message, rc=2).
  Same bare-access class fixed in `video_qc.py ffprobe()` (friendly rc=2 instead of `KeyError`).

Docs (P3×4):

- **F7** README rc=2 attribution fixed (EN+ZH): the sample command has no `--auto-vision` flag, so
  `vision=SKIPPED` is because of the missing flag, not a missing API key.
- **P3-B** "Five zero-dependency tools" now notes the one exception: `render-text` needs Pillow (`build` and
  the other four tools stay pure stdlib + ffmpeg).
- **P3-C** `docs/release.md` §0 states the badge caliber: README badge = major.minor granularity
  (`status-v1.1 validated`), patch versions do not enter the badge.
- **F6+F8** caliber corrections ride in these notes (see below).

## Validation

- Full smoke suite: **37 legs, all green** (`env -u PYTHONPATH python tests/smoke_test.py`, measured `PASS`
  line count: 37 = 30 previous + 7 new). New legs: ① three-tier no-upscale scaling (848×480 → 848×480 exact;
  1080×1916 → 722×1280; 1920×1080 → 1280×720), ② frame malformed `defects` → INCOMPLETE + raw keyword
  traced into the MD report, ③ declared-but-unjudgeable → vision=SKIPPED zero calls (counting mock, PENDING
  and APPROVED), ④ pure-ZH render-text succeeds in an off-Windows env (fake WINDIR + empty K45W_FONT_DIRS)
  while `--en` fails there with the explicit font error, ⑤ `items:["extra:1"]` no-crash (missing-item
  fail-closed intact), ⑥ segment_chain on duration-less media → ProbeError rc=2 no traceback, ⑦ video_qc on
  duration-less media → friendly rc=2 no KeyError.
- One existing leg re-baselined to the new F4 semantics: the `--profiles-dir` e2e leg (empty `sample_times`)
  now correctly expects SKIPPED-before-cred-probe (approved → PASS) instead of the old guaranteed-INCOMPLETE.
- F1 pre/post measured numbers (probe on v1.1.7 code then on v1.1.8 code, identical fixture PNGs):
  848×480: 1280×724 (13186 B) → **848×480 (4994 B)**; 1080×1916: 722×1280 → 722×1280; 1920×1080:
  1280×720 → 1280×720.

## Notes

- **F6 correction to the v1.1.7 release notes**: "landscape unchanged" there holds **only for 1920×1080**.
  Small images of the 848×480 class (PNG frames) *were* upscaled in v1.1.7 (to 1280×724) — that regression is
  what v1.1.8 F1 fixes.
- **F8 leg-count caliber**: smoke leg counts must always be **measured assertion/leg counts** (count of
  `PASS` lines). v1.1.7 was actually **30 legs (24 previous + 6 new)**; the `# 1.~# 19.` comments in
  `tests/smoke_test.py` are section numbering, not leg counts, and must never be cited as counts again.
- Same-pattern repo sweep (card's 举一反三): ① two-sided-stretch semantics — remaining `scale=` sites are
  intentional and different in kind (tile mosaic row height `scale=-2:{th}` = fixed row height for mosaic
  readability; `assemble_final` target `scale={TW}:{TH}` = the product's purpose is upscaling to 1080p;
  `title_overlay` probe `scale=PROBE_W:PROBE_H` = detection-resolution normalization); ② frame/tile
  validation asymmetry — resolved by F3 (tile additionally checks `score`, frame additionally checks `items`;
  bare-string defect elements are a legitimate shape and stay triaged); ③ declared-vs-actual preconditions —
  all other gates judge actual probe results (`has_video`, resolved key, measured freezes); F4 was the only
  instance.

## Compare

compare link（发布时补）：`https://github.com/jacky510/kling45-workflow/compare/v1.1.7...v1.1.8`
