# v1.1.9 Release Notes（本地预置稿，供 default 在 jacky 在场回合 push + `gh release create` 使用）

> 基线 main @ `2097360`（v1.1.8）。本卡 t_68407c95：workbuddy Round-5 外审 P3-A + verifybot 快门复验
> （t_05dd79dc）MINOR 披露 O1-O5，经 jacky 拍板收口。tag v1.1.9 打在最终 commit；本文件即
> `--notes-file` 素材，沿用双语格式（What's new / Validation / Notes / compare）。

## What's new

Code:

- **P3-A frame schema quarantine extended to items aggregation.** v1.1.8 validated frame responses
  for triage but still aggregated a schema-broken response's `items` verdicts into the summary —
  measured on v1.1.8: a quarantined reply's pure-PASS items made `overall=PASS` while the response
  itself was INCOMPLETE (evidence leak; fail-closed only via the separate `n_frame_schema_incomplete`
  forcing). Aggregation now runs after schema validation and excludes `frame_schema_missing`
  responses (mirroring the tile side's `tiles_summary` exclusion). Verified on the v1.1.8 baseline
  with the same fixture: `items={"extra:1": PASS}, overall=PASS` → v1.1.9 `items={}, overall=INCOMPLETE`.
- **M2 declaration missing-key = friendly early failure.** `prop_timeline` entries missing `name`,
  `text_window` missing `start`/`end`/`text` (and missing `video`) now fail fast via
  `validate_declarations()` naming the entry index and the missing key (rc=2, no traceback);
  previously bare `KeyError: 'name'` mid-flow. 8/8 missing-key cases verified; normal paths unaffected.
  **Behavior change disclosure (O1):** a previously-silently-ignored `text_window: {}` (empty dict,
  treated as undeclared) now hard-fails — fail-closed direction; templated configs carrying empty
  declaration objects must be updated.
- **M3 doc wording aligned to code.** The F4 precondition wording in SKILL Gate D / pipeline EN+ZH /
  README EN+ZH (and code docstrings) now reads "this sampling yields no judgeable item at all",
  matching the implemented predicate verbatim (wording only, behavior unchanged).

Docs / packaging:

- **Banner camo cache-busting (operator-found).** README banner `<img src>` gained `?v=v1.1.9`:
  GitHub's camo CDN caches README images aggressively for constant filenames, so visitors kept
  seeing stale GIFs after pushes even though the committed bytes were correct (verified
  byte-identical local vs raw). `docs/release.md` checklist gains item 5 so every future bump
  updates the `?v=` parameter.
- Banners regenerated from `SKILL.md` frontmatter (now `version: 1.1.9`; corner OCR EN/ZH both
  show v1.1.9; regenerated GIF sha256 byte-identical to committed file).

## Validation

- Independent read-only fast-gate re-verification (separate dual-tree clone, own fixtures + mock
  dispatcher, real ffmpeg 8.1.2, 0 real model calls): 7-point checklist all PASS, 0 P0/P1/P2.
- Smoke suite **39 legs all green** (37 previous + 2 new, measured PASS-line counts); falsification:
  the 2 new legs fail on the v1.1.8 baseline (literal copy hits AssertionError at the P3-A leg;
  soft-assert breakdown 2 PASS/4 SOFTFAIL on baseline vs 6/6 on v1.1.9).
- F1 scaling spot re-check via the shipped `_data_uri()` path: 848×480 → unchanged, 1080×1916 →
  722×1280 (identical on baseline). Pure-audio short-circuit unchanged (rc=1 FAIL,
  `--human-approved` does not authorize).
- 4 MINOR + 1 INFO disclosures recorded for backlog (non-blocking): early failures no longer write
  `qc-verdict.json` to disk (stdout verdict JSON unchanged; consistent with existing extra_checks
  convention); a quarantined reply's `items=FAIL` is visible only in `qc-vision-report.json` raw
  (top-level verdict unchanged); the "empty sample_times" doc parenthetical holds conditionally
  (an in-clip prop declaration still derives sample times and calls the model).

## Notes

- Requires Python 3.10+ and ffmpeg for the tools (render-text additionally uses Pillow)

**Full changelog**: https://github.com/jacky510/kling45-workflow/compare/v1.1.8...v1.1.9
