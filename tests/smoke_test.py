# -*- coding: utf-8 -*-
"""Smoke tests: run each tool on synthetic data. Zero network, zero credits."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOOLS = os.path.join(ROOT, "tools")
PY = sys.executable

def sh(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, f"FAIL {' '.join(cmd[:3])}…: {r.stderr[-400:]}"
    return r

def main():
    tmp = tempfile.mkdtemp(prefix="k45w-smoke-")
    # 1. storyboard_svg: synthetic 3-shot JSON -> SVG
    shots = os.path.join(tmp, "shots.json")
    json.dump({"title": "smoke", "shots": [
        {"id": f"S{i}", "start": i * 2, "end": i * 2 + 2,
         "visual": f"测试画面 {i}", "camera_move": "push_in",
         "sound": "环境音", "dialogue": ""} for i in range(3)]},
        open(shots, "w", encoding="utf-8"))
    svg = os.path.join(tmp, "storyboard.svg")
    sh(PY, os.path.join(TOOLS, "storyboard_svg.py"), shots, "-o", svg)
    assert os.path.getsize(svg) > 2000, "SVG too small"
    print("PASS storyboard_svg ->", svg)

    # 2. assemble_final render-text (PIL)
    title = os.path.join(tmp, "title.png")
    sh(PY, os.path.join(TOOLS, "assemble_final.py"), "render-text",
       "--w", "320", "--h", "100", "--out", title, "--cn", "测试标题")
    assert os.path.getsize(title) > 500, "title png too small"
    print("PASS assemble_final render-text ->", title)

    # 3. video_qc deterministic checks on a tiny synthetic clip (no vision)
    color = os.path.join(tmp, "clip.mp4")
    sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi",
       "-i", "testsrc=size=320x180:rate=24:duration=2",
       "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
       "-c:v", "libx264", "-c:a", "aac", "-shortest", color)
    qcfg = os.path.join(tmp, "qc.json")
    json.dump({"video": color, "outdir": os.path.join(tmp, "qc"),
               "expect": {"duration": [1.5, 2.5], "min_resolution": [300, 160], "audio": True},
               "expect_cuts": None, "sample_times": [0.5, 1.5]},
              open(qcfg, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfg],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "ALL PASS" in r.stdout, f"QC smoke FAIL: {r.stdout[-400:]}"
    # verdict（v1.1.4）：纯确定性 QC（vision=SKIPPED）且未 --human-approved → 顶层 INCOMPLETE（PASS ⇔ upscale_allowed）
    vd = json.loads(r.stdout.strip().splitlines()[-1])
    assert vd == {"status": "INCOMPLETE", "deterministic": "PASS", "vision": "SKIPPED",
                  "human_review": "PENDING", "upscale_allowed": False}, f"verdict mismatch: {vd}"
    vf = json.load(open(os.path.join(tmp, "qc", "qc-verdict.json"), encoding="utf-8"))
    assert vf == vd, f"qc-verdict.json != stdout last line: {vf}"
    # --human-approved（v1.1.4）：人工看过 480p demo = 铁律 4 的真实闸 → vision=SKIPPED 也放行（合法路径）
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfg, "--human-approved"],
                       capture_output=True, text=True)
    assert r.returncode == 0, f"human-approved run FAIL: {r.stderr[-400:]}"
    vd2 = json.loads(r.stdout.strip().splitlines()[-1])
    assert vd2 == {"status": "PASS", "deterministic": "PASS", "vision": "SKIPPED",
                   "human_review": "APPROVED", "upscale_allowed": True}, \
        f"human-approved verdict mismatch: {vd2}"
    print("PASS video_qc deterministic + verdict full-acceptance semantics")

    # 3b. cut_windows 分窗判定（v1.3.0）：连续 testsrc → 窗口内 0 切点 → 分窗 PASS；缺键配置早失败 rc=2
    qcfg3 = os.path.join(tmp, "qc3.json")
    json.dump({"video": color, "outdir": os.path.join(tmp, "qc3"),
               "expect": {"duration": [1.5, 2.5]},
               "expect_cuts": 99,
               "cut_windows": [{"start": 0, "end": 2, "max": 0}]},
              open(qcfg3, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfg3],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "切点窗口 1 [0, 2]s 检出 0 处" in r.stdout, \
        f"cut_windows leg FAIL: {r.stdout[-400:]}"
    qcfg4 = os.path.join(tmp, "qc4.json")
    json.dump({"video": color, "outdir": os.path.join(tmp, "qc4"),
               "cut_windows": [{"start": 0}]},
              open(qcfg4, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfg4],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "cut_windows" in (r.stdout + r.stderr), \
        f"cut_windows validation FAIL: {r.stdout[-200:]} {r.stderr[-200:]}"
    print("PASS video_qc cut_windows windowed check + config validation")

    # 4. title_overlay: 合成带定格段测试视频（纯本地 lavfi，零积分）→ 检测静止段 → dry-run JSON
    tvid = os.path.join(tmp, "freeze.mp4")
    # 前 2s = 时变噪声画面（保证帧间有运动），后 1.5s = 纯色静帧（定格段）
    sh("ffmpeg", "-y", "-v", "error",
       "-f", "lavfi", "-i",
       "color=c=0x223344:size=320x180:rate=8:duration=2,noise=alls=40:allf=t",
       "-f", "lavfi", "-i", "color=c=0x223344:size=320x180:rate=8:duration=1.5",
       "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]",
       "-map", "[v]", "-c:v", "libx264", tvid)
    r = subprocess.run([PY, os.path.join(TOOLS, "title_overlay.py"), tvid],
                       capture_output=True, text=True)
    assert r.returncode == 0, f"title_overlay detect FAIL: {r.stderr[-400:]}"
    det = json.loads(r.stdout)
    assert det.get("statics"), "no static segment detected"
    print("PASS title_overlay detect ->", len(det["statics"]), "static(s):",
          [(s["start"], s["end"]) for s in det["statics"]])

    n = len(det["statics"])
    r = subprocess.run([PY, os.path.join(TOOLS, "title_overlay.py"), tvid,
                        "--chars", "测" * n, "--dry-run"],
                       capture_output=True, text=True)
    assert r.returncode == 0, f"title_overlay dry-run FAIL: {r.stderr[-400:]}"
    plan = json.loads(r.stdout)
    assert len(plan["plan"]) == n and plan["plan"][0]["char"] == "测"
    print("PASS title_overlay dry-run ->", plan["plan"])

    # 字数与定格段数不一致必须报错（exit != 0），并列出两侧清单
    r = subprocess.run([PY, os.path.join(TOOLS, "title_overlay.py"), tvid,
                        "--chars", "测" * (n + 1), "--dry-run"],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "定格段" in (r.stderr + r.stdout), \
        f"mismatch case FAIL: rc={r.returncode} {r.stdout[-200:]} {r.stderr[-200:]}"
    print("PASS title_overlay mismatch error")

    # 5. segment_chain --dry-run：只出计划，不写锚图、不写状态文件
    seg_chain = os.path.join(TOOLS, "segment_chain.py")
    seg = os.path.join(tmp, "seg01-clean.mp4")
    # v1.3.0：尾帧锚只许从 1080p 截取 → 夹具升到 1920x1088（min(w,h)>=1080）
    sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi",
       "-i", "testsrc=size=1920x1088:rate=24:duration=2", "-c:v", "libx264", seg)
    # 拒绝腿：低分辨率输入必须拒（rc!=0 + 提到 1080p），且零写入
    seg_lo = os.path.join(tmp, "seg01-lo.mp4")
    sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi",
       "-i", "testsrc=size=320x180:rate=24:duration=2", "-c:v", "libx264", seg_lo)
    state_lo = os.path.join(tmp, "chain-state-lo.json")
    r = subprocess.run([PY, seg_chain, seg_lo, "--state", state_lo, "--dry-run"],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "1080p" in (r.stderr + r.stdout), \
        f"segment_chain <1080p refusal FAIL: rc={r.returncode} {r.stderr[-300:]}"
    assert not os.path.exists(state_lo), "refused run wrote state file"
    print("PASS segment_chain <1080p refusal (fail-closed)")
    state_dry = os.path.join(tmp, "chain-state-dry.json")
    anchor_dry = os.path.join(tmp, "seg02-first-frame.jpg")
    r = subprocess.run([PY, seg_chain, seg, "--state", state_dry, "--dry-run"],
                       capture_output=True, text=True)
    assert r.returncode == 0, f"segment_chain dry-run FAIL: {r.stderr[-400:]}"
    assert not os.path.exists(state_dry), "dry-run wrote state file"
    assert not os.path.exists(anchor_dry), "dry-run wrote anchor image"
    assert "DRY-RUN" in r.stdout and "尾帧" in r.stdout
    print("PASS segment_chain dry-run (zero-write)")

    # 6. segment_chain 正式：尾帧锚图 + 状态更新 + 重复段号拒绝
    state = os.path.join(tmp, "chain-state.json")
    anchor = os.path.join(tmp, "seg02-first-frame.jpg")
    r = subprocess.run([PY, seg_chain, seg, "--state", state],
                       capture_output=True, text=True)
    assert r.returncode == 0, f"segment_chain FAIL: {r.stderr[-400:]}"
    assert os.path.isfile(anchor), "anchor not written at default path"
    assert os.path.getsize(anchor) > 500, "anchor image too small"
    r = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "stream=width,height",
                        "-print_format", "csv=p=0", anchor], capture_output=True, text=True)
    assert r.stdout.strip().startswith("1920,1088"), f"anchor dims mismatch: {r.stdout!r}"
    st = json.load(open(state, encoding="utf-8"))
    assert st["segments"][0]["segment"] == 1 and st["next_segment"] == 2, f"state wrong: {st}"
    assert st["segments"][0]["anchor"] == os.path.abspath(anchor), "state anchor path wrong"
    assert 1.5 <= st["segments"][0]["tail_time"] <= 2.1, f"tail_time odd: {st['segments'][0]['tail_time']}"
    print("PASS segment_chain -> tail t=%ss, next_segment=%s" %
          (st["segments"][0]["tail_time"], st["next_segment"]))
    r = subprocess.run([PY, seg_chain, seg, "--segment", "1", "--state", state], capture_output=True, text=True)
    assert r.returncode != 0 and "已登记" in (r.stderr + r.stdout), \
        f"duplicate segment case FAIL: rc={r.returncode}"
    print("PASS segment_chain duplicate refusal")

    # 7. video_qc 冻结段检测：qc-freezes.json 输出（复用第 4 腿的定格样片）
    qcfg2 = os.path.join(tmp, "qc2.json")
    json.dump({"video": tvid, "outdir": os.path.join(tmp, "qc2"),
               "expect": {"duration": [3.0, 4.0]}, "sample_times": []},
              open(qcfg2, "w", encoding="utf-8"))
    # v1.1.4：纯确定性（vision=SKIPPED）且未 --human-approved → 顶层 INCOMPLETE，退出码 2；冻结报告照常落盘
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfg2],
                       capture_output=True, text=True)
    assert r.returncode == 2, f"video_qc freeze FAIL: {r.stderr[-400:]}"
    assert "冻结段" in r.stdout, "no freeze line in output"
    fz = json.load(open(os.path.join(tmp, "qc2", "qc-freezes.json"), encoding="utf-8"))
    assert set(fz) >= {"video", "duration", "fps_probe", "thresh", "statics"}, f"schema mismatch: {sorted(fz)}"
    assert fz["statics"], "no static segment detected by video_qc"
    assert fz["fps_probe"] == 4.0 and fz["thresh"] == 0.008
    print("PASS video_qc freeze ->", len(fz["statics"]), "static(s):",
          [(s["start"], s["end"]) for s in fz["statics"]])

    # expect_freezes 超限必须判 FAIL（QC FAIL → 退出码 1；verdict fail-closed）
    qcfg3 = os.path.join(tmp, "qc3.json")
    json.dump({"video": tvid, "outdir": os.path.join(tmp, "qc3"),
               "expect": {"duration": [3.0, 4.0]}, "expect_freezes": 0, "sample_times": []},
              open(qcfg3, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfg3],
                       capture_output=True, text=True)
    assert r.returncode == 1 and "DETERMINISTIC: FAIL" in r.stdout and "预期 ≤0" in r.stdout, \
        f"expect_freezes case FAIL: rc={r.returncode} {r.stdout[-400:]}"
    vd3 = json.loads(r.stdout.strip().splitlines()[-1])
    assert vd3["status"] == "FAIL" and vd3["deterministic"] == "FAIL" \
        and vd3["vision"] == "SKIPPED" and vd3["upscale_allowed"] is False, \
        f"expect_freezes verdict mismatch: {vd3}"
    print("PASS video_qc expect_freezes FAIL (exit 1)")

    # 视觉调用失败 → vision=INCOMPLETE → status=INCOMPLETE，退出码 2（fail-closed，不许当 PASS）
    # 假 key + 指向本机拒连端口的 base URL：零外呼、零积分，纯本地触发传输失败
    # （必须同时清掉 ZAI_API_KEY/ZAI_BASE_URL——key 探测 ZAI 优先，不清会打到真实付费端点）
    qcfg4 = os.path.join(tmp, "qc4.json")
    # v1.1.8：auto-vision 前置条件——本次抽样须实际产出可判 item（声明 + 落在抽样窗内）才真正调用；
    # 此腿钉「传输失败 → INCOMPLETE」，extra_checks 无窗口 = 全程适用（无判定项/全窗外的 SKIPPED
    # 语义由下方 v1.1.7 腿 16 与 v1.1.8 腿 22 承担）
    json.dump({"video": tvid, "outdir": os.path.join(tmp, "qc4"),
               "expect": {"duration": [3.0, 4.0]}, "sample_times": [0.5],
               "extra_checks": ["画面中有角色"]},
              open(qcfg4, "w", encoding="utf-8"))
    env_fail = dict(os.environ, GLM_API_KEY="smoke-dummy-not-a-key",
                    GLM_BASE_URL="http://127.0.0.1:9")
    env_fail.pop("ZAI_API_KEY", None)
    env_fail.pop("ZAI_BASE_URL", None)
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfg4, "--auto-vision",
                        "--vision-workers", "2", "--vision-timeout", "5"],
                       capture_output=True, text=True, env=env_fail)
    assert r.returncode == 2, f"INCOMPLETE case rc={r.returncode}: {r.stdout[-300:]} {r.stderr[-300:]}"
    vd4 = json.loads(r.stdout.strip().splitlines()[-1])
    assert vd4["status"] == "INCOMPLETE" and vd4["vision"] == "INCOMPLETE" \
        and vd4["deterministic"] == "PASS" and vd4["upscale_allowed"] is False, \
        f"INCOMPLETE verdict mismatch: {vd4}"
    print("PASS video_qc vision INCOMPLETE (exit 2, fail-closed)")

    # v1.1.4 语义与完整性：mock 视觉调用（进程内替换 call_vision_with_retry，零外呼零积分）
    sys.path.insert(0, TOOLS)
    import argparse as _ap
    import importlib
    vqc = importlib.import_module("video_qc")
    _real_call = vqc.call_vision_with_retry

    def _mock_call(ids):
        def _f(key, base_url, model, prompt, images, max_tokens, timeout):
            # v1.1.5 起 tile 回包须带全 continuity/drift/defects 数组（schema 校验）——
            # 成功形态 mock 一并补齐，缺数组由 v1.1.5 专项腿用 _mock_call_v115 构造
            txt = json.dumps({"frame": "0.5s",
                              "items": [{"id": i, "verdict": "PASS", "note": "mock"} for i in ids],
                              "defects": [], "continuity": [], "drift": [],
                              "score": 9, "summary": "mock tile"})
            info = {"finish_reason": "stop", "prompt_tokens": 10, "completion_tokens": 20,
                    "reasoning_tokens": 0, "content_len": len(txt), "length_retried": False,
                    "transport_retries": 0, "max_tokens": max_tokens, "max_tokens_final": max_tokens}
            return txt, None, info
        return _f

    def _qc_args(cfg, approved):
        return _ap.Namespace(config=cfg, auto_vision=True, vision_model="mock", vision_workers=1,
                             vision_max_tokens=512, vision_timeout=5, vision_max_side=1280,
                             no_tile_vision=False, outdir=None, profiles_dir=None, no_freeze=False,
                             freeze_fps=4.0, freeze_thresh=0.008, freeze_min_dur=0.5,
                             scene_thresh=0.12, human_approved=approved)

    os.environ["GLM_API_KEY"] = "smoke-mock-not-a-key"
    os.environ.pop("ZAI_API_KEY", None)
    for tag, ids, approved, want_rc, want_status, want_vision, want_up in [
            ("qc6", ["extra:1"], False, 2, "INCOMPLETE", "INCOMPLETE", False),
            ("qc7", ["extra:1", "extra:2"], False, 2, "INCOMPLETE", "PASS", False),
            ("qc7", ["extra:1", "extra:2"], True, 0, "PASS", "PASS", True)]:
        od = os.path.join(tmp, tag)
        qcfgx = os.path.join(tmp, tag + ".json")
        json.dump({"video": tvid, "outdir": od,
                   "expect": {"duration": [3.0, 4.0]}, "sample_times": [0.5],
                   "extra_checks": ["画面中有角色", "背景无文字"]},
                  open(qcfgx, "w", encoding="utf-8"))
        vqc.call_vision_with_retry = _mock_call(ids)
        rc = vqc.main(qcfgx, _qc_args(qcfgx, approved))
        vdx = json.load(open(os.path.join(od, "qc-verdict.json"), encoding="utf-8"))
        assert rc == want_rc and vdx["status"] == want_status and vdx["vision"] == want_vision \
            and vdx["deterministic"] == "PASS" and vdx["upscale_allowed"] is want_up \
            and vdx["human_review"] == ("APPROVED" if approved else "PENDING"), \
            f"{tag} verdict mismatch (ids={ids}, approved={approved}): rc={rc} {vdx}"
        if tag == "qc6":
            rep = json.load(open(os.path.join(od, "qc-vision-report.json"), encoding="utf-8"))
            assert rep["missing_items"] == {"frame@0.5": ["extra:2"]} and rep["n_missing_items"] == 1, \
                f"missing_items mismatch: {rep.get('missing_items')}"
            md = open(os.path.join(od, "qc-vision-report.md"), encoding="utf-8").read()
            assert "缺 1 项：extra:2" in md and "返回项完整性" in md, "md missing-item section absent"
    # 部分调用失败（其余调用成功且 overall=PASS）+ --human-approved 也必须 INCOMPLETE——
    # 守卫「INCOMPLETE 被 overall 覆盖回 PASS」的 fail-open 回归（v1.1.3 语义，v1.1.4 重构后仍须承重）
    def _fail_tile(key, base_url, model, prompt, images, max_tokens, timeout):
        if "横向拼图" in prompt:
            return None, "mock tile transport failure", {"finish_reason": "error",
                "prompt_tokens": None, "completion_tokens": None, "reasoning_tokens": None,
                "content_len": None, "length_retried": False, "transport_retries": 0,
                "max_tokens": max_tokens, "max_tokens_final": max_tokens}
        return _mock_call(["extra:1", "extra:2"])(key, base_url, model, prompt, images,
                                                  max_tokens, timeout)
    od8 = os.path.join(tmp, "qc8")
    qcfg8 = os.path.join(tmp, "qc8.json")
    json.dump({"video": tvid, "outdir": od8,
               "expect": {"duration": [3.0, 4.0]}, "sample_times": [0.5],
               "extra_checks": ["画面中有角色", "背景无文字"]},
              open(qcfg8, "w", encoding="utf-8"))
    vqc.call_vision_with_retry = _fail_tile
    rc = vqc.main(qcfg8, _qc_args(qcfg8, True))
    vd9 = json.load(open(os.path.join(od8, "qc-verdict.json"), encoding="utf-8"))
    assert rc == 2 and vd9["status"] == "INCOMPLETE" and vd9["vision"] == "INCOMPLETE" \
        and vd9["deterministic"] == "PASS" and vd9["upscale_allowed"] is False \
        and vd9["human_review"] == "APPROVED", f"partial-fail verdict: rc={rc} {vd9}"
    vqc.call_vision_with_retry = _real_call
    print("PASS video_qc v1.1.4 semantics (mock: missing->INCOMPLETE, PASS+PENDING->INCOMPLETE, PASS+approved->PASS, partial-fail->INCOMPLETE)")

    # v1.1.5 判定收紧 + 拼图 schema 校验：mock 视觉调用逐场景体检（零外呼零积分）
    def _mock_call_v115(frame_verdicts, tile_payload=None):
        def _f(key, base_url, model, prompt, images, max_tokens, timeout):
            if "横向拼图" in prompt:
                body = dict(tile_payload) if tile_payload is not None else {
                    "continuity": [], "drift": [], "defects": [], "score": 9, "summary": "mock tile"}
                txt = json.dumps(body)
            else:
                txt = json.dumps({"frame": "0.5s",
                                  "items": [{"id": i, "verdict": v, "note": "mock"} for i, v in frame_verdicts],
                                  "defects": [], "score": 9, "summary": "mock tile"})
            info = {"finish_reason": "stop", "prompt_tokens": 10, "completion_tokens": 20,
                    "reasoning_tokens": 0, "content_len": len(txt), "length_retried": False,
                    "transport_retries": 0, "max_tokens": max_tokens, "max_tokens_final": max_tokens}
            return txt, None, info
        return _f

    def _v115_cfg(tag, times):
        od = os.path.join(tmp, tag)
        qcfgx = os.path.join(tmp, tag + ".json")
        json.dump({"video": tvid, "outdir": od,
                   "expect": {"duration": [3.0, 4.0]}, "sample_times": times,
                   "extra_checks": ["画面中有角色"]},
                  open(qcfgx, "w", encoding="utf-8"))
        return qcfgx, od

    def _v115_run(tag, times, mock, approved):
        qcfgx, od = _v115_cfg(tag, times)
        vqc.call_vision_with_retry = mock
        rc = vqc.main(qcfgx, _qc_args(qcfgx, approved))
        vdx = json.load(open(os.path.join(od, "qc-verdict.json"), encoding="utf-8"))
        rep = json.load(open(os.path.join(od, "qc-vision-report.json"), encoding="utf-8"))
        md = open(os.path.join(od, "qc-vision-report.md"), encoding="utf-8").read()
        return rc, vdx, rep, md

    # ① 必需项全 NA（无可适用帧证）→ 整体 INCOMPLETE（不可见 ≠ 检查过）
    rc, vdx, rep, md = _v115_run("qc-na", [0.5], _mock_call_v115([("extra:1", "NA")]), True)
    assert rc == 2 and vdx["status"] == "INCOMPLETE" and vdx["vision"] == "INCOMPLETE" \
        and rep["overall"] == "INCOMPLETE" and rep["n_items_na"] == 1 \
        and vdx["upscale_allowed"] is False, f"all-NA case: rc={rc} {vdx} overall={rep.get('overall')}"
    assert "不可见 ≠ 检查过" in md, "md NA note absent"
    # ② 含 UNKNOWN 帧（PASS+UNKNOWN →「PASS（含存疑帧）」）→ INCOMPLETE（存疑不并入 PASS）
    rc, vdx, rep, md = _v115_run("qc-unk", [0.5, 1.5],
                                 _mock_call_v115([("extra:1", "PASS"), ("extra:1", "UNKNOWN")]), True)
    assert rc == 2 and vdx["vision"] == "INCOMPLETE" and rep["overall"] == "INCOMPLETE" \
        and rep["items"]["extra:1"]["verdict"] == "PASS（含存疑帧）", f"UNKNOWN case: rc={rc} {rep.get('overall')}"
    # ②b 全 UNKNOWN（项级「存疑」）→ INCOMPLETE
    rc, vdx, rep, md = _v115_run("qc-unk2", [0.5], _mock_call_v115([("extra:1", "UNKNOWN")]), True)
    assert rc == 2 and rep["overall"] == "INCOMPLETE" and rep["items"]["extra:1"]["verdict"] == "存疑", \
        f"all-UNKNOWN case: rc={rc} {rep.get('overall')}"
    # ③ 拼图缺 continuity 数组 → 该次 INCOMPLETE（缺哪个键写进报告）
    rc, vdx, rep, md = _v115_run("qc-tile", [0.5],
                                 _mock_call_v115([("extra:1", "PASS")],
                                                 {"drift": [], "defects": [], "score": 9, "summary": "mock"}), True)
    assert rc == 2 and vdx["vision"] == "INCOMPLETE" \
        and rep["n_tile_schema_incomplete"] == 1 and rep["tile_schema"] == {"tile@0.5": ["continuity"]} \
        and "continuity" in md, f"tile-missing-key case: rc={rc} {rep.get('tile_schema')}"
    # ③b score=11 越界 → INCOMPLETE
    rc, vdx, rep, md = _v115_run("qc-score", [0.5],
                                 _mock_call_v115([("extra:1", "PASS")],
                                                 {"continuity": [], "drift": [], "defects": [], "score": 11,
                                                  "summary": "mock"}), True)
    assert rc == 2 and rep["tile_schema"] == {"tile@0.5": ["score"]}, f"score=11 case: {rep.get('tile_schema')}"
    # ③c summary 缺失不致命：结构完整即通过（approved + 纯 PASS → 顶层 PASS，报告注明缺 summary）
    rc, vdx, rep, md = _v115_run("qc-nosum", [0.5],
                                 _mock_call_v115([("extra:1", "PASS")],
                                                 {"continuity": [], "drift": [], "defects": [], "score": 9}), True)
    assert rc == 0 and vdx["status"] == "PASS" and vdx["vision"] == "PASS" \
        and rep["tile_schema"] == {} and rep["tile_summary_missing"] == ["tile@0.5"] \
        and "未返回 summary" in md, f"summary-missing case: rc={rc} {vdx} {rep.get('tile_summary_missing')}"
    # ④ 正常全 PASS（无 UNKNOWN/存疑）+ 人工验收 → 顶层 PASS（既有 qc7 腿同语义，这里再钉一次 vision 层）
    rc, vdx, rep, md = _v115_run("qc-ok", [0.5], _mock_call_v115([("extra:1", "PASS")]), True)
    assert rc == 0 and vdx["status"] == "PASS" and rep["overall"] == "PASS" \
        and rep["n_tile_schema_incomplete"] == 0, f"normal-PASS case: rc={rc} {vdx}"
    vqc.call_vision_with_retry = _real_call
    print("PASS video_qc v1.1.5 semantics (all-NA / UNKNOWN / 存疑 -> INCOMPLETE; tile missing key & score=11 -> INCOMPLETE; summary-missing tolerated; pure PASS -> PASS)")

    # ffprobe 失败分支（v1.1.3）：素材缺失/损坏 → 友好报错（含路径）+ 退出码 2，禁止裸 traceback
    qcfg5 = os.path.join(tmp, "qc5.json")
    json.dump({"video": os.path.join(tmp, "missing.mp4"), "outdir": os.path.join(tmp, "qc5"),
               "expect": {"duration": [1.0, 2.0]}, "sample_times": []},
              open(qcfg5, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfg5],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "missing.mp4" in (r.stdout + r.stderr) \
        and "Traceback" not in r.stderr, f"ffprobe-fail case rc={r.returncode}: {r.stderr[-300:]}"
    vd5 = json.loads(r.stdout.strip().splitlines()[-1])
    assert vd5["status"] == "INCOMPLETE" and vd5["deterministic"] == "INCOMPLETE", vd5
    print("PASS video_qc ffprobe failure (exit 2, friendly error)")

    # 8. assemble_final build 边界：①仅输入/输出（无任何效果，fc 为空）→ 正常产出、退出码 0
    #    （cwd=tmp：默认 workdir final/build 落在 tmp，config 保持纯 main+output）
    out1 = os.path.join(tmp, "af1-out.mp4")
    cfg1p = os.path.join(tmp, "af1.json")
    json.dump({"main": {"path": color}, "output": out1}, open(cfg1p, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "assemble_final.py"), "build", cfg1p],
                       capture_output=True, text=True, cwd=tmp)
    assert r.returncode == 0, f"assemble passthrough FAIL: {r.stderr[-400:]}"
    assert os.path.getsize(out1) > 1000, "assemble passthrough output too small"
    pa = json.loads(subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "stream=codec_type",
                                    "-print_format", "json", out1],
                                   capture_output=True, text=True).stdout)
    kinds = {s.get("codec_type") for s in pa.get("streams", [])}
    assert "audio" in kinds, f"passthrough lost audio: {kinds}"
    print("PASS assemble_final passthrough (no effects, audio kept)")

    # ②无音轨输入 → 纯视频输出、退出码 0；有旁白叠加需求则必须报清晰错误
    noaud = os.path.join(tmp, "noaud.mp4")
    sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi",
       "-i", "testsrc=size=320x180:rate=24:duration=2", "-c:v", "libx264", noaud)
    out2 = os.path.join(tmp, "af2-out.mp4")
    cfg2p = os.path.join(tmp, "af2.json")
    json.dump({"main": {"path": noaud}, "output": out2}, open(cfg2p, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "assemble_final.py"), "build", cfg2p],
                       capture_output=True, text=True, cwd=tmp)
    assert r.returncode == 0, f"assemble no-audio FAIL: {r.stderr[-400:]}"
    assert os.path.getsize(out2) > 1000, "assemble no-audio output too small"
    pa2 = json.loads(subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "stream=codec_type",
                                     "-print_format", "json", out2],
                                    capture_output=True, text=True).stdout)
    kinds2 = {s.get("codec_type") for s in pa2.get("streams", [])}
    assert kinds2 == {"video"}, f"no-audio output should be video-only: {kinds2}"
    cfg2b = os.path.join(tmp, "af2b.json")
    json.dump({"main": {"path": noaud}, "output": os.path.join(tmp, "af2b-out.mp4"),
               "audio": {"overlays": [{"path": color, "start": 0.0}]}},
              open(cfg2b, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "assemble_final.py"), "build", cfg2b],
                       capture_output=True, text=True, cwd=tmp)
    assert r.returncode != 0 and "无音轨" in (r.stderr + r.stdout) and "配音" in (r.stderr + r.stdout), \
        f"no-audio + overlays case FAIL: rc={r.returncode} {r.stderr[-300:]}"
    print("PASS assemble_final no-audio (video-only out; overlay demand -> clear error)")

    # ③ 仅淡出（README 示例形态）：fc 非空且音轨走 fc 标签链（[0:a]afade）→ 正常产出含音轨
    out3 = os.path.join(tmp, "af3-out.mp4")
    cfg3p = os.path.join(tmp, "af3.json")
    json.dump({"main": {"path": color}, "output": out3,
               "fade_out": {"video_start": 1.2, "dur": 0.6}}, open(cfg3p, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "assemble_final.py"), "build", cfg3p],
                       capture_output=True, text=True, cwd=tmp)
    assert r.returncode == 0, f"assemble fade-only FAIL: {r.stderr[-400:]}"
    pa3 = json.loads(subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "stream=codec_type",
                                     "-print_format", "json", out3],
                                    capture_output=True, text=True).stdout)
    kinds3 = {s.get("codec_type") for s in pa3.get("streams", [])}
    assert "audio" in kinds3, f"fade-only lost audio: {kinds3}"
    print("PASS assemble_final fade-only (fc audio label chain, audio kept)")

    # 9. title_overlay 损坏/截断视频 → 明确报错、非零退出（解码进程退出状态检查）
    bad = os.path.join(tmp, "corrupt.mp4")
    with open(bad, "wb") as f:
        f.write(b"not-a-video-file-header" * 64)
    r = subprocess.run([PY, os.path.join(TOOLS, "title_overlay.py"), bad],
                       capture_output=True, text=True)
    assert r.returncode != 0, "corrupt video must exit non-zero"
    assert "解码" in (r.stderr + r.stdout), f"corrupt video error unclear: {r.stderr[-300:]}"
    # 直接打解码进程层：iter_gray_frames 必须抛 RuntimeError 且带 stderr 摘要（不经 ffprobe 前置）
    sys.path.insert(0, TOOLS)
    import title_overlay as _to
    try:
        for _ in _to.iter_gray_frames(bad, 4.0):
            pass
        raise AssertionError("iter_gray_frames on corrupt video did not raise")
    except RuntimeError as e:
        assert "解码失败" in str(e), f"unexpected error: {e}"
    print("PASS title_overlay corrupt video -> clear error (non-zero exit)")

    # ---------- v1.1.6 ----------
    # 10. 纯音频文件 → 视频流依赖检查（分辨率/切点/冻结段）一律 FAIL：退出码 1、upscale_allowed=false，
    #     --human-approved 也不放行（此前 PASS 且 upscale_allowed=true 的误放行回归）；
    #     v1.1.6 补丁 main() 全流程级：非空 sample_times 强制走到此前必崩的抽帧阶段（ffmpeg 对无流
    #     文件 -frames:v 1 报 CalledProcessError → 顶层被覆盖为 INCOMPLETE），FAIL 不得被降级
    audio = os.path.join(tmp, "audio45.m4a")
    sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
       "-c:a", "aac", audio)
    qcfga = os.path.join(tmp, "qc-audio.json")
    json.dump({"video": audio, "outdir": os.path.join(tmp, "qc-audio"),
               "expect": {"duration": [2.5, 3.5], "min_resolution": [300, 160], "audio": True},
               "sample_times": [0.5, 1.5, 2.5]},
              open(qcfga, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfga],
                       capture_output=True, text=True)
    assert r.returncode == 1, f"pure-audio case rc={r.returncode}: {r.stdout[-400:]} {r.stderr[-300:]}"
    assert "TOOL ERROR" not in r.stderr and "CalledProcessError" not in (r.stdout + r.stderr), \
        f"pure-audio must short-circuit before sampling, not crash: {r.stderr[-300:]}"
    assert "SHORT-CIRCUIT" in r.stdout, "short-circuit marker missing in output"
    vda = json.loads(r.stdout.strip().splitlines()[-1])
    assert vda == {"status": "FAIL", "deterministic": "FAIL", "vision": "SKIPPED",
                   "human_review": "PENDING", "upscale_allowed": False}, f"pure-audio verdict: {vda}"
    for needle in ("无视频流", "分辨率检查 FAIL", "镜头切点检测 FAIL", "冻结段检测 FAIL"):
        assert needle in r.stdout, f"pure-audio output missing {needle!r}"
    # --human-approved 也不放行：FAIL 是决定性的，不因人工确认翻面
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfga, "--human-approved"],
                       capture_output=True, text=True)
    assert r.returncode == 1, f"pure-audio approved case rc={r.returncode}: {r.stdout[-400:]}"
    vda2 = json.loads(r.stdout.strip().splitlines()[-1])
    assert vda2 == {"status": "FAIL", "deterministic": "FAIL", "vision": "SKIPPED",
                    "human_review": "APPROVED", "upscale_allowed": False}, \
        f"pure-audio approved verdict: {vda2}"
    vfa = json.load(open(os.path.join(tmp, "qc-audio", "qc-verdict.json"), encoding="utf-8"))
    assert vfa == vda2, f"qc-verdict.json != stdout last line: {vfa}"
    print("PASS video_qc pure-audio full-main() -> FAIL (exit 1; sampling short-circuited; --human-approved does not authorize)")

    # 11. --profiles-dir 传目录 → 自动拼 /.env，不再 IsADirectoryError
    cred_dir = os.path.join(tmp, "fakeprofiles")
    os.makedirs(cred_dir, exist_ok=True)
    with open(os.path.join(cred_dir, ".env"), "w", encoding="utf-8") as f:
        f.write("GLM_API_KEY=smoke-dir-key-not-real\n")
    # 先摘掉 env 里的 key（上方 mock 腿设过 GLM_API_KEY），否则 key 探测 env 优先、打不到目录分支
    _env_glm = os.environ.pop("GLM_API_KEY", None)
    _env_zai = os.environ.pop("ZAI_API_KEY", None)
    _env_hh = os.environ.get("HERMES_HOME")
    os.environ["HERMES_HOME"] = os.path.join(tmp, "no-such-hermes")   # 断掉 profile .env 回退（防真 key 入断言）
    try:
        k, b, src = vqc.resolve_vision_cred(cred_dir)
        assert k == "smoke-dir-key-not-real" and ".env" in src, f"resolve_vision_cred(dir) mismatch: {src!r}"
        empty_dir = os.path.join(tmp, "emptyprofiles")
        os.makedirs(empty_dir, exist_ok=True)
        # 空目录（无 .env）：不再 IsADirectoryError，探测链正常走完
        # （后续回退可能命中 env/HERMES/~/secrets 的真 key，断言只钉「不炸」，不钉「无 key」）
        k2, _b2, _s2 = vqc.resolve_vision_cred(empty_dir)
        assert isinstance(_s2, str) and _s2, f"empty dir reason missing: {_s2!r}"
    finally:
        if _env_glm is not None:
            os.environ["GLM_API_KEY"] = _env_glm
        if _env_zai is not None:
            os.environ["ZAI_API_KEY"] = _env_zai
        if _env_hh is not None:
            os.environ["HERMES_HOME"] = _env_hh
        else:
            os.environ.pop("HERMES_HOME", None)
    # 端到端：--auto-vision + --profiles-dir 目录 → 走正常 SKIPPED/INCOMPLETE 判定，
    # 不再 IsADirectoryError 整体 INCOMPLETE（零视觉调用，零外呼零积分）
    qcfgpd = os.path.join(tmp, "qc-pd.json")
    # v1.1.8（F4）：sample_times=[] → 声明式判定项存在但本次抽样无可判项（declared-but-unjudgeable）
    # → 在 cred 探测之前就 SKIPPED（此腿 e2e 钉「目录探测不炸 + SKIPPED 判定」；
    #   cred 解析单元断言见上方 resolve_vision_cred 直调；带可用抽样的调用失败 INCOMPLETE 语义见 qc4 腿）
    json.dump({"video": tvid, "outdir": os.path.join(tmp, "qc-pd"),
               "expect": {"duration": [3.0, 4.0]}, "sample_times": [],
               "extra_checks": ["画面中有角色"]},
              open(qcfgpd, "w", encoding="utf-8"))
    env_pd = dict(os.environ)
    env_pd.pop("GLM_API_KEY", None); env_pd.pop("GLM_BASE_URL", None)
    env_pd.pop("ZAI_API_KEY", None); env_pd.pop("ZAI_BASE_URL", None)
    env_pd["HERMES_HOME"] = os.path.join(tmp, "no-such-hermes")   # 断掉 profile .env 回退（防真 key）
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfgpd, "--auto-vision",
                        "--profiles-dir", cred_dir, "--human-approved"],
                       capture_output=True, text=True, env=env_pd)
    assert "IsADirectoryError" not in (r.stdout + r.stderr) \
        and "PermissionError" not in (r.stdout + r.stderr), \
        f"profiles-dir still crashing: {r.stderr[-300:]}"
    vdpd = json.loads(r.stdout.strip().splitlines()[-1])
    assert vdpd["deterministic"] == "PASS" and vdpd["status"] == "PASS" \
        and vdpd["vision"] == "SKIPPED" and vdpd["upscale_allowed"] is True \
        and "error" not in vdpd, \
        f"profiles-dir e2e verdict mismatch: {vdpd}"
    print("PASS video_qc --profiles-dir directory (auto /.env, no IsADirectoryError; "
          "empty sample_times -> declared-but-unjudgeable SKIPPED, approved -> PASS)")

    # 12. style_desc 注入：prompt 题材描述走配置（默认「AI 生成短片」），「3D 卡通儿童动画成片」清零；
    #     两处 prompt 显式含中文回答要求
    cfg_style = {"style_desc": "赛博朋克实验短片", "extra_checks": ["画面中有角色"]}
    pf, _items = vqc.build_frame_prompt(cfg_style, 0.5, "f.png")
    pt = vqc.build_tile_prompt(cfg_style, [0.5, 1.5])
    assert "赛博朋克实验短片" in pf and "赛博朋克实验短片" in pt, "style_desc not injected"
    assert "3D 卡通儿童动画成片" not in pf and "3D 卡通儿童动画成片" not in pt, "hardcoded style remains"
    zh_rule = "请用中文回答所有 verdict 与 issue 描述"
    assert zh_rule in pf and zh_rule in pt, "chinese-answer rule missing in prompts"
    pf_d, _ = vqc.build_frame_prompt({"extra_checks": ["画面中有角色"]}, 0.5, "f.png")
    pt_d = vqc.build_tile_prompt({"extra_checks": ["画面中有角色"]}, [0.5, 1.5])
    assert "AI 生成短片" in pf_d and "AI 生成短片" in pt_d, "default style_desc missing"
    assert "横向拼图" in pt_d, "tile prompt marker (mock discriminator) must survive rewording"
    print("PASS video_qc style_desc injection + chinese-answer rule (default + override)")

    # 13. 切点检测 ffmpeg 非零退出 → RuntimeError → INCOMPLETE（杜绝 cuts=[] → expect_cuts=0 误 PASS）
    _real_run = vqc.subprocess.run

    class _SceneFail:
        returncode = 1
        stdout = ""
        stderr = " mock: scene-detect died "

    def _scene_fail_run(cmd, **kw):
        if any("gt(scene" in str(a) for a in cmd):
            return _SceneFail()
        return _real_run(cmd, **kw)

    vqc.subprocess.run = _scene_fail_run
    try:
        qcfgc = os.path.join(tmp, "qc-cutfail.json")
        json.dump({"video": tvid, "outdir": os.path.join(tmp, "qc-cutfail"),
                   "expect": {"duration": [3.0, 4.0]}, "expect_cuts": 0, "sample_times": []},
                  open(qcfgc, "w", encoding="utf-8"))
        rc = vqc.main(qcfgc, _qc_args(qcfgc, True))
        vdc = json.load(open(os.path.join(tmp, "qc-cutfail", "qc-verdict.json"), encoding="utf-8"))
        assert rc == 2 and vdc["status"] == "INCOMPLETE" and vdc["deterministic"] == "INCOMPLETE" \
            and vdc["upscale_allowed"] is False and "镜头切点检测失败" in vdc.get("error", ""), \
            f"cuts-fail case: rc={rc} {vdc}"
    finally:
        vqc.subprocess.run = _real_run
    print("PASS video_qc cuts ffmpeg-failure -> INCOMPLETE (fail-closed)")

    # 14. 冻结段提示行条件化：设了 expect_freezes 不再输出「（未设 expect_freezes，仅报告）」
    qcfgf2 = os.path.join(tmp, "qc-f2.json")
    json.dump({"video": tvid, "outdir": os.path.join(tmp, "qc-f2"),
               "expect": {"duration": [3.0, 4.0]}, "sample_times": []},
              open(qcfgf2, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfgf2, "--human-approved"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "未设 expect_freezes，仅报告" in r.stdout, \
        f"report-only suffix missing: rc={r.returncode} {r.stdout[-300:]}"
    qcfgf3 = os.path.join(tmp, "qc-f3.json")
    json.dump({"video": tvid, "outdir": os.path.join(tmp, "qc-f3"),
               "expect": {"duration": [3.0, 4.0]}, "expect_freezes": 99, "sample_times": []},
              open(qcfgf3, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfgf3, "--human-approved"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "未设 expect_freezes" not in r.stdout and "预期 ≤99" in r.stdout, \
        f"expect_freezes suffix not conditionalized: rc={r.returncode} {r.stdout[-300:]}"
    print("PASS video_qc freeze hint line conditional on expect_freezes")

    # ---------- v1.1.7 ----------
    # 15. 异常回包隔离（#2）：拼图回包 continuity 为 str → schema 判缺 → 该回包跳过全部 triage。
    #     旧 bug 形态：str 被逐字符 triage，产生垃圾「待复核」条目（「场」「景」「突」「换」各一条）。
    def _mock_tile_badfield(frame_verdicts, tile_payload, frame_payload=None):
        def _f(key, base_url, model, prompt, images, max_tokens, timeout):
            if "横向拼图" in prompt:
                txt = json.dumps(tile_payload)
            else:
                body = frame_payload if frame_payload is not None else {
                    "frame": "0.5s",
                    "items": [{"id": i, "verdict": v, "note": "mock"} for i, v in frame_verdicts],
                    "defects": [], "score": 9, "summary": "mock tile"}
                txt = json.dumps(body)
            info = {"finish_reason": "stop", "prompt_tokens": 10, "completion_tokens": 20,
                    "reasoning_tokens": 0, "content_len": len(txt), "length_retried": False,
                    "transport_retries": 0, "max_tokens": max_tokens, "max_tokens_final": max_tokens}
            return txt, None, info
        return _f

    rc, vdx, rep, md = _v115_run("qc-quarantine", [0.5],
                                 _mock_tile_badfield([("extra:1", "PASS")],
                                                     {"continuity": "场景突换", "drift": [], "defects": [],
                                                      "score": 9, "summary": "mock"}),
                                 True)
    assert rc == 2 and vdx["vision"] == "INCOMPLETE" \
        and rep["tile_schema"] == {"tile@0.5": ["continuity"]} \
        and rep["n_tile_schema_incomplete"] == 1 \
        and rep["defects"] == [] and rep["review"] == [], \
        f"quarantine case: rc={rc} tile_schema={rep.get('tile_schema')} review={rep.get('review')!r}"
    assert "拼图返回完整性" in md and "continuity" in md, "md quarantine section absent"
    print("PASS video_qc v1.1.7 quarantine (str array field -> schema-flagged; triage skipped; review/defects garbage-free)")

    # 15b. 回包非 JSON 对象（list）→ 按调用失败处理，不带病下流（旧代码 data.get 直接 AttributeError）
    rc, vdx, rep, md = _v115_run("qc-nonobj", [0.5],
                                 _mock_tile_badfield([("extra:1", "PASS")],
                                                     {"continuity": [], "drift": [], "defects": [],
                                                      "score": 9, "summary": "mock"},
                                                     frame_payload=[1, 2, 3]),
                                 True)
    assert rc == 2 and vdx["vision"] == "INCOMPLETE" \
        and any("非 JSON 对象" in e for e in rep["errors"]), \
        f"non-object case: rc={rc} errors={rep.get('errors')!r}"
    print("PASS video_qc v1.1.7 non-object response -> call failure (no AttributeError)")

    # 16. --auto-vision 空声明式项（#3）：cfg 无 prop_timeline/text_window/extra_checks → 跳过、零调用、
    #     vision=SKIPPED（与同配置 --human-approved 的放行路径一致；旧形态空 items 恒 INCOMPLETE）
    _calls = {"n": 0}

    def _counting_no_call(*a, **k):
        _calls["n"] += 1
        raise AssertionError("auto-vision must not call the model without declarative items")

    vqc.call_vision_with_retry = _counting_no_call
    od_skip = os.path.join(tmp, "qc-skip")
    qcfgs = os.path.join(tmp, "qc-skip.json")
    json.dump({"video": tvid, "outdir": od_skip,
               "expect": {"duration": [3.0, 4.0]}, "sample_times": [0.5]},
              open(qcfgs, "w", encoding="utf-8"))
    rc = vqc.main(qcfgs, _qc_args(qcfgs, False))
    vds = json.load(open(os.path.join(od_skip, "qc-verdict.json"), encoding="utf-8"))
    assert rc == 2 and vds["status"] == "INCOMPLETE" and vds["vision"] == "SKIPPED" \
        and vds["deterministic"] == "PASS" and vds["upscale_allowed"] is False \
        and "error" not in vds, f"empty-declarative PENDING case: rc={rc} {vds}"
    rc = vqc.main(qcfgs, _qc_args(qcfgs, True))
    vd0 = json.load(open(os.path.join(od_skip, "qc-verdict.json"), encoding="utf-8"))
    assert rc == 0 and vd0["status"] == "PASS" and vd0["vision"] == "SKIPPED" \
        and vd0["human_review"] == "APPROVED" and vd0["upscale_allowed"] is True \
        and "error" not in vd0, f"empty-declarative APPROVED case: rc={rc} {vd0}"
    assert _calls["n"] == 0, f"model must not be called, got {_calls['n']} calls"
    vqc.call_vision_with_retry = _real_call
    print("PASS video_qc v1.1.7 empty declarative -> vision=SKIPPED, zero calls (--human-approved authorizes)")

    # 17. 竖屏缩放（#4）：1080x1916 送审必须缩到 ≤1280 边且保比例（修前实测原样 1080x1916 送审）
    import base64 as _b64
    import struct as _st

    def _jpeg_dims(raw):
        i = 2
        while i < len(raw) - 8:
            if raw[i] != 0xFF:
                i += 1
                continue
            m = raw[i + 1]
            if m in (0xC0, 0xC1, 0xC2, 0xC3):
                h, w = _st.unpack(">HH", raw[i + 5:i + 9])
                return w, h
            if m == 0xD8 or 0xD0 <= m <= 0xD9:
                i += 2
                continue
            i += 2 + _st.unpack(">H", raw[i + 2:i + 4])[0]
        return None, None

    portrait = os.path.join(tmp, "portrait.png")
    sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi",
       "-i", "color=c=0x336699:size=1080x1916:duration=0.1:rate=1", "-frames:v", "1", portrait)
    uri, _nb = vqc._data_uri(portrait, 1280)
    w, h = _jpeg_dims(_b64.b64decode(uri.split(",", 1)[1]))
    assert max(w, h) <= 1280, f"portrait still over max_side: {w}x{h}"
    assert abs(w / h - 1080 / 1916) < 0.02, f"portrait aspect broken: {w}x{h}"
    land = os.path.join(tmp, "land.png")
    sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi",
       "-i", "color=c=0x336699:size=1920x1080:duration=0.1:rate=1", "-frames:v", "1", land)
    uri2, _nb2 = vqc._data_uri(land, 1280)
    w2, h2 = _jpeg_dims(_b64.b64decode(uri2.split(",", 1)[1]))
    assert max(w2, h2) <= 1280 and abs(w2 / h2 - 1920 / 1080) < 0.02, f"landscape broken: {w2}x{h2}"
    print(f"PASS video_qc v1.1.7 portrait scaling: 1080x1916 -> {w}x{h}; landscape 1920x1080 -> {w2}x{h2} (both <=1280)")

    # 18. segment_chain 探测失败统一出口（#7）：损坏文件 → 友好消息 + 退出码 2，无裸 AttributeError
    r = subprocess.run([PY, seg_chain, bad, "--dry-run"], capture_output=True, text=True)
    assert r.returncode == 2 and "ffprobe 失败" in (r.stderr + r.stdout) \
        and "AttributeError" not in r.stderr and "Traceback" not in r.stderr, \
        f"segment_chain probe-fail case: rc={r.returncode} {r.stderr[-300:]}"
    print("PASS segment_chain probe failure -> unified exit (friendly message, rc=2, no traceback)")

    # 19. title_overlay 显示窗不跨出定格段（#5）：per_char_sec 超长 → 截到定格段结束并告警
    r = subprocess.run([PY, os.path.join(TOOLS, "title_overlay.py"), tvid,
                        "--chars", "测" * n, "--per-char-sec", "99", "--dry-run"],
                       capture_output=True, text=True)
    assert r.returncode == 0, f"clamp dry-run FAIL: {r.stderr[-400:]}"
    plan_clamped = json.loads(r.stdout)
    assert plan_clamped["plan"][0]["end"] == det["statics"][0]["end"], \
        f"plan end not clamped to static end: {plan_clamped['plan'][0]} vs {det['statics'][0]}"
    assert "告警" in r.stderr, f"clamp warning missing: {r.stderr[-200:]}"
    print("PASS title_overlay display window clamped to static segment (min + warn)")

    # ---------- v1.1.8 ----------
    # 20. 缩放只缩不放大（F1）：min() 封顶——848x480 小图送审不再被双向拉伸
    #     （v1.1.7 修前实测：848x480 PNG -> 1280x724，像素 x2.28、字节 13186->4994）
    small = os.path.join(tmp, "small848.png")
    sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi",
       "-i", "color=c=0x336699:size=848x480:duration=0.1:rate=1", "-frames:v", "1", small)
    uri3, _nb3 = vqc._data_uri(small, 1280)
    w3, h3 = _jpeg_dims(_b64.b64decode(uri3.split(",", 1)[1]))
    assert (w3, h3) == (848, 480), f"small image must not be upscaled: {w3}x{h3}"
    uri4, _nb4 = vqc._data_uri(portrait, 1280)
    w4, h4 = _jpeg_dims(_b64.b64decode(uri4.split(",", 1)[1]))
    uri5, _nb5 = vqc._data_uri(land, 1280)
    w5, h5 = _jpeg_dims(_b64.b64decode(uri5.split(",", 1)[1]))
    assert (w4, h4) == (722, 1280) and (w5, h5) == (1280, 720), \
        f"three-tier scaling broken: 848x480->{w3}x{h3} 1080x1916->{w4}x{h4} 1920x1080->{w5}x{h5}"
    print(f"PASS video_qc v1.1.8 three-tier no-upscale scaling: 848x480 -> {w3}x{h3} (unchanged; "
          f"v1.1.7 sent 1280x724); 1080x1916 -> {w4}x{h4}; 1920x1080 -> {w5}x{h5} (both unchanged)")

    # 21. 帧回包 schema 校验（F3）：defects 为 str → 该回包跳过 triage、vision=INCOMPLETE，
    #     且畸形关键词原文留痕进报告（v1.1.7 形态：{"items":[...],"defects":"多余手指畸形"} → review=0 顶层 PASS）
    rc, vdx, rep, md = _v115_run("qc-frameschema", [0.5],
                                 _mock_tile_badfield([("extra:1", "PASS")],
                                                     {"continuity": [], "drift": [], "defects": [],
                                                      "score": 9, "summary": "mock"},
                                                     frame_payload={"frame": "0.5s",
                                                                    "items": [{"id": "extra:1", "verdict": "PASS", "note": "mock"}],
                                                                    "defects": "多余手指畸形"}),
                                 True)
    assert rc == 2 and vdx["vision"] == "INCOMPLETE" \
        and rep["frame_schema"] == {"frame@0.5": ["defects"]} \
        and rep["n_frame_schema_incomplete"] == 1 \
        and rep["defects"] == [] and rep["review"] == [], \
        f"frame-schema case: rc={rc} frame_schema={rep.get('frame_schema')} review={rep.get('review')!r}"
    assert "帧回包完整性" in md and "多余手指畸形" in md, "md frame-schema quarantine/raw-trace absent"
    print("PASS video_qc v1.1.8 frame schema (str defects -> INCOMPLETE fail-closed; raw keyword traced into report)")

    # 22. declared-but-unjudgeable（F4）：判定项有声明但时刻全在抽样窗外 → SKIPPED 零调用
    #     （v1.1.7 形态：恒 INCOMPLETE rc=2，verifybot 四例实测）
    _calls2 = {"n": 0}

    def _counting_no_call2(*a, **k):
        _calls2["n"] += 1
        raise AssertionError("auto-vision must not call the model when no sampled frame yields judgeable items")

    vqc.call_vision_with_retry = _counting_no_call2
    od_skip2 = os.path.join(tmp, "qc-skip-unjudgeable")
    qcfgs2 = os.path.join(tmp, "qc-skip-unjudgeable.json")
    json.dump({"video": tvid, "outdir": od_skip2,
               "expect": {"duration": [3.0, 4.0]}, "sample_times": [0.5],
               "text_window": {"start": 50, "end": 60, "text": "片尾文字"},
               "extra_checks": [{"text": "画面中有角色", "start": 100, "end": 110}]},
              open(qcfgs2, "w", encoding="utf-8"))
    rc = vqc.main(qcfgs2, _qc_args(qcfgs2, False))
    vds2 = json.load(open(os.path.join(od_skip2, "qc-verdict.json"), encoding="utf-8"))
    assert rc == 2 and vds2["status"] == "INCOMPLETE" and vds2["vision"] == "SKIPPED" \
        and vds2["deterministic"] == "PASS" and vds2["upscale_allowed"] is False \
        and "error" not in vds2, f"unjudgeable PENDING case: rc={rc} {vds2}"
    rc = vqc.main(qcfgs2, _qc_args(qcfgs2, True))
    vd02 = json.load(open(os.path.join(od_skip2, "qc-verdict.json"), encoding="utf-8"))
    assert rc == 0 and vd02["status"] == "PASS" and vd02["vision"] == "SKIPPED" \
        and vd02["human_review"] == "APPROVED" and vd02["upscale_allowed"] is True \
        and "error" not in vd02, f"unjudgeable APPROVED case: rc={rc} {vd02}"
    assert _calls2["n"] == 0, f"model must not be called, got {_calls2['n']} calls"
    vqc.call_vision_with_retry = _real_call
    print("PASS video_qc v1.1.8 declared-but-unjudgeable -> vision=SKIPPED, zero calls "
          "(counting mock; v1.1.7 was a guaranteed INCOMPLETE)")

    # 23. render-text EN 字体懒加载（P2-A）：纯中文路径在「无西文字体」环境（假 WINDIR + 空 K45W_FONT_DIRS
    #     = off-Windows 模拟）下成功；同环境带 --en 才因缺 EN 字体明确报错
    _fake_env = dict(os.environ)
    _fake_env["WINDIR"] = os.path.join(tmp, "no-such-windir")
    _fake_env["K45W_FONT_DIRS"] = os.path.join(tmp, "no-fonts-here")
    os.makedirs(_fake_env["K45W_FONT_DIRS"], exist_ok=True)
    zh_only = os.path.join(tmp, "zh-only.png")
    r = subprocess.run([PY, os.path.join(TOOLS, "assemble_final.py"), "render-text",
                        "--w", "320", "--h", "100", "--out", zh_only, "--cn", "纯中文"],
                       capture_output=True, text=True, env=_fake_env)
    assert r.returncode == 0 and os.path.isfile(zh_only) and os.path.getsize(zh_only) > 500, \
        f"pure-ZH render-text must not touch the EN font chain: rc={r.returncode} {r.stderr[-300:]}"
    r2 = subprocess.run([PY, os.path.join(TOOLS, "assemble_final.py"), "render-text",
                         "--w", "320", "--h", "100", "--out", os.path.join(tmp, "zh-en.png"),
                         "--cn", "纯中文", "--en", "English"],
                        capture_output=True, text=True, env=_fake_env)
    assert r2.returncode != 0 and "字体" in (r2.stderr + r2.stdout), \
        f"with --en the same env must fail on the missing EN font: rc={r2.returncode} {r2.stderr[-200:]}"
    print("PASS assemble_final v1.1.8 render-text EN lazy-load (pure-ZH succeeds in off-Windows env; "
          "--en fails there with the explicit font error)")

    # 24. items 元素为裸字符串（F2）：{"items":["extra:1"]} → 不崩（AttributeError），
    #     id 消费点跳过非 dict 元素 → 预期 id 全缺 → missing_items fail-closed INCOMPLETE
    rc, vdx, rep, md = _v115_run("qc-items-str", [0.5],
                                 _mock_tile_badfield([("extra:1", "PASS")],
                                                     {"continuity": [], "drift": [], "defects": [],
                                                      "score": 9, "summary": "mock"},
                                                     frame_payload={"frame": "0.5s", "items": ["extra:1"],
                                                                    "defects": [], "score": 9, "summary": "mock"}),
                                 True)
    assert rc == 2 and vdx["vision"] == "INCOMPLETE" \
        and rep.get("missing_items") == {"frame@0.5": ["extra:1"]} \
        and not any(("AttributeError" in e) or ("Traceback" in e) for e in rep["errors"]), \
        f"items-str case: rc={rc} missing={rep.get('missing_items')} errors={rep.get('errors')!r}"
    print("PASS video_qc v1.1.8 items=[str] no-crash (non-dict elements skipped at id-consuming sites; "
          "missing-item fail-closed intact)")

    # 25. segment_chain 对无 duration 媒体（F5）：PNG → ProbeError 统一出口（rc=2 友好错误，无裸 KeyError/traceback）
    png_probe = os.path.join(tmp, "plain.png")
    sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi",
       "-i", "color=c=red:size=64x64:duration=0.1:rate=1", "-frames:v", "1", png_probe)
    r = subprocess.run([PY, seg_chain, png_probe, "--dry-run"], capture_output=True, text=True)
    assert r.returncode == 2 and "无 duration" in (r.stderr + r.stdout) \
        and "Traceback" not in r.stderr and "KeyError" not in (r.stderr + r.stdout), \
        f"segment_chain duration-less case: rc={r.returncode} {r.stderr[-300:]}"
    print("PASS segment_chain v1.1.8 duration-less media -> unified ProbeError exit (rc=2, no traceback)")

    # 25b. video_qc 对无 duration 媒体（举一反三同类，video_qc.py ffprobe 与 segment_chain F5 同款裸访问）：
    #      rc=2 友好错误，无裸 KeyError/traceback
    qcfgp = os.path.join(tmp, "qc-png.json")
    json.dump({"video": png_probe, "outdir": os.path.join(tmp, "qc-png"),
               "expect": {"duration": [0.0, 5.0]}, "sample_times": []},
              open(qcfgp, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfgp],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "无 duration" in (r.stderr + r.stdout) \
        and "KeyError" not in (r.stderr + r.stdout) and "Traceback" not in r.stderr, \
        f"qc duration-less case: rc={r.returncode} {r.stderr[-300:]}"
    print("PASS video_qc v1.1.8 duration-less media -> friendly rc=2 (no bare KeyError; "
          "same bare-access class as segment_chain F5)")

    # ---------- v1.1.9 ----------
    # 26. P3-A：schema 畸形帧回包（items 合法但 defects 为 str）→ 回包被隔离后，其 items 判定
    #     不得进 items→summary 聚合（v1.1.8 形态：聚合先于 schema 校验循环，被判不可信的回包
    #     仍有证据效力）；frame_schema_raw 留畸形原文、n_frame_schema_incomplete 强制
    #     vision=INCOMPLETE 均不变（fail-closed 不回退）
    rc, vdx, rep, md = _v115_run("qc-frameschema-items", [0.5],
                                 _mock_tile_badfield([("extra:1", "PASS")],
                                                     {"continuity": [], "drift": [], "defects": [],
                                                      "score": 9, "summary": "mock"},
                                                     frame_payload={"frame": "0.5s",
                                                                    "items": [{"id": "extra:1", "verdict": "PASS", "note": "mock"}],
                                                                    "defects": "多余手指畸形"}),
                                 True)
    assert rc == 2 and vdx["vision"] == "INCOMPLETE" \
        and rep["items"] == {} and rep["frame_schema"] == {"frame@0.5": ["defects"]} \
        and rep["n_frame_schema_incomplete"] == 1 \
        and rep["frame_schema_raw"]["frame@0.5"]["defects"] == "多余手指畸形" \
        and rep["n_items_fail"] == 0 and rep["n_items_na"] == 0, \
        f"frame-schema aggregation case: rc={rc} items={rep.get('items')!r} raw={rep.get('frame_schema_raw')!r}"
    print("PASS video_qc v1.1.9 P3-A frame quarantine zero-evidence (schema-broken frame response's "
          "items excluded from items->summary aggregation; raw trace kept; vision still INCOMPLETE)")

    # 27. M2：cfg 声明项缺键（prop_timeline 条目缺 name / text_window 缺 start）→ 早失败明确报错
    #     （指出哪条声明缺哪个键），rc=2 TOOL ERROR、无裸 KeyError/traceback
    #     （v1.1.7/v1.1.8 形态：流程中段裸 KeyError，错误信息只有 'KeyError: name'）
    qcfgn = os.path.join(tmp, "qc-decl-noname.json")
    json.dump({"video": color, "outdir": os.path.join(tmp, "qc-decl-noname"),
               "expect": {"duration": [1.5, 2.5]}, "sample_times": [0.5],
               "prop_timeline": [{"absent_before": 0.3, "present_from": 0.8, "absent_from": 1.5}]},
              open(qcfgn, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfgn],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "prop_timeline[0] 缺少必需键 name" in (r.stdout + r.stderr) \
        and "TOOL ERROR" in r.stderr and "Traceback" not in r.stderr \
        and "KeyError" not in (r.stderr + r.stdout), \
        f"prop_timeline missing-name case: rc={r.returncode} {r.stderr[-300:]}"
    qcfgs3 = os.path.join(tmp, "qc-decl-nostart.json")
    json.dump({"video": color, "outdir": os.path.join(tmp, "qc-decl-nostart"),
               "expect": {"duration": [1.5, 2.5]}, "sample_times": [0.5],
               "text_window": {"end": 1.5, "text": "片尾文字"}},
              open(qcfgs3, "w", encoding="utf-8"))
    r = subprocess.run([PY, os.path.join(TOOLS, "video_qc.py"), qcfgs3],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "text_window 缺少必需键 start" in (r.stdout + r.stderr) \
        and "TOOL ERROR" in r.stderr and "Traceback" not in r.stderr \
        and "KeyError" not in (r.stderr + r.stdout), \
        f"text_window missing-start case: rc={r.returncode} {r.stderr[-300:]}"
    print("PASS video_qc v1.1.9 M2 declaration missing-key -> early explicit rc=2 (no bare KeyError; "
          "prop_timeline[0] missing name & text_window missing start both named in the error)")

    print("ALL SMOKE TESTS PASS")

if __name__ == "__main__":
    main()
