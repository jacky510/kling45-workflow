[简体中文](ROADMAP.zh-CN.md) | English

# ROADMAP

[简体中文](ROADMAP.zh-CN.md)

## Future-release candidates (unscheduled)

### Musical / song-driven variant (audio-first)

v1.0 explicitly excludes musicals: sung lip-sync requires audio-first — the inverse of v1.0's "audio in post" order — and lip-sync alignment depends on the Kling web app's lip-sync feature, which the CLI channel does not expose.

Design draft (to be field-tested before promotion):

1. Stage 2 script includes lyrics → song generation (per-item approval) → **finalize the song and lock its exact timeline** (phrase lengths become shot lengths);
2. Stages 3–5 unchanged;
3. Stage 6 generation: feed the music structure into the prompt (BPM / section positions / action amplitude per section);
4. Edit with the music as the master track;
5. Lip-sync: Kling web app lip-sync (upload audio as post-processing), or generate open-mouthed and hide it with beat-matched editing;
6. Stages 10–11 unchanged.

Open question: quality and duration limits of web lip-sync on generated footage.

### Other candidates

- **Tooling for segment chaining (Stage 12)** — ✅ promoted (2026-12-28): `tools/segment_chain.py` extracts the last frame of segment N's clean version (window adjustable, default final 1s) as segment N+1's first-frame anchor (`seg{N+1:02d}-first-frame.jpg`), updates the persistent chain state (`chain-state.json`: segment no., source video, tail-frame timecode, anchor path), and prints the physical-consequence confirmation checklist for the next segment (`--dry-run` prints the plan without writing). Regression: smoke-tested on synthetic clips (anchor written / state updated / duplicate segment refused / dry-run zero-write).
- Adaptive cut-detection threshold (fixed at 0.12 today; could scale with subject motion);
- Multi-provider vision review for `video_qc.py` (currently probes GLM/ZAI keys only).
- **Freeze detection + calligraphy title-overlay tooling** — ✅ promoted (2026-12-27): `tools/title_overlay.py` detects freeze points and overlays one calligraphy character per freeze in a single command (ffmpeg drawtext; strict char-count vs freeze-count check; `--dry-run` prints the timecode JSON only). OFL fonts bundled under `fonts/` (MaShanZheng preferred / LXGW WenKai fallback). Remaining candidate resolved (2026-12-28): static-segment detection folded into `video_qc.py`'s deterministic checks — every run now emits `outdir/qc-freezes.json` (same schema as `examples/zhzhen45/qc-freezes.json`; reuses `title_overlay.py`'s single implementation; thresholds `--freeze-fps 4 / --freeze-thresh 0.008 / --freeze-min-dur 0.5` per the prototype, CLI-adjustable). Regression on the zhzhen45 sample matches the recorded five storyboard freeze points exactly. Original record: `detect_freezes.py` locates static segments by frame differencing (prototype in local `_build/zhzhen/`; real run output in `examples/zhzhen45/qc-freezes.json`).
