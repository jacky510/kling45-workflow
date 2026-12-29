#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""title_overlay.py — 定格点检测 + 片名书法字按定格点叠加（一条命令）。

背景（2026-12-27 zhzhen45 实战验证的落地方式）：生成侧 prompt 禁止出现任何文字，
片名/字幕全部后期叠加——先用帧差检测找出成片中的「定格」时间段，再把书法字按
定格点逐字叠上去（ffmpeg drawtext）。

用法:
  # 只检测定格点（输出 JSON，不写视频）
  python tools/title_overlay.py video.mp4

  # 预演：检测 + 按字数规划时间码（只输出 JSON，不写视频）
  python tools/title_overlay.py video.mp4 --chars 真假美猴王 --dry-run

  # 正式叠加：检测 + drawtext 按定格点逐字叠加书法字
  python tools/title_overlay.py video.mp4 --chars 真假美猴王 \
      --font fonts/MaShanZheng-Regular.ttf --out out.mp4

可选参数:
  --start-sec N    只统计该时刻之后的定格段（跳过片头黑场）
  --end-sec N      只统计该时刻之前的定格段（跳过片尾渐黑；与 --start-sec 配合
                   可把片尾黑场这类「非片名定格」排除在字数核对之外）
  --per-char-sec S 每个字的显示时长（默认 1.0s，与定格节奏对齐）
  --fontsize N     字号（默认 64）
  --fps F          抽帧率（默认 4，沿用 detect_freezes 原型）
  --thresh T       帧差阈值（默认 0.008，沿用原型；调低更严、调高更松）
  --min-dur S      静止段最短时长（默认 0.5s）

规则:
  - 字数与（窗口内的）定格段数不一致时直接报错，并列出两侧清单——宁可不叠，
    也不把字错位地叠上去。
  - 纯 Python 标准库 + ffmpeg，零第三方依赖：帧读取走 ffmpeg rawvideo 管道
    （不读 PNG、不需要 PIL）。
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

# 抽帧统一缩到这个尺寸再算帧差（沿用原型口径，速度与精度已够）
PROBE_W, PROBE_H = 320, 180


def probe_duration(video):
    """ffprobe 读成片总时长（秒）。"""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", video],
        capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def iter_gray_frames(video, fps):
    """用 ffmpeg 解码成统一缩放的灰度原始帧，逐帧产出 bytes（纯标准库）。

    走 stdout 管道流式读取，不落 PNG 临时文件——这也是原型里 PIL 可选路径
    被彻底移除的原因：正本一律 ffmpeg/纯 stdlib 实现帧读取。
    解码进程退出状态检查（2026-12-28 v1.1.3）：损坏/截断视频 → ffmpeg 非零退出
    → RuntimeError（带 stderr 摘要），不再把「没读到帧」当「视频正常」静默处理。
    """
    cmd = ["ffmpeg", "-v", "error", "-i", video,
           "-vf", "fps=%s,scale=%d:%d" % (fps, PROBE_W, PROBE_H),
           "-pix_fmt", "gray", "-f", "rawvideo", "-"]
    err_f = tempfile.TemporaryFile()   # stderr 落临时文件：管道会与 stdout 读互相卡死，DEVNULL 丢摘要
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=err_f)
    frame_size = PROBE_W * PROBE_H
    try:
        while True:
            buf = proc.stdout.read(frame_size)
            if len(buf) < frame_size:
                break
            yield buf
        proc.stdout.close()
        proc.wait()
        err_f.seek(0)
        err = err_f.read().decode("utf-8", "ignore").strip()
        if proc.returncode != 0:
            raise RuntimeError(
                "ffmpeg 解码失败（退出码 %s）——视频可能损坏/截断。stderr 摘要：%s"
                % (proc.returncode, err[-400:] or "（无输出）"))
    finally:
        if proc.poll() is None:  # 异常中断时兜底杀掉解码进程
            proc.kill()
            proc.wait()
        for h in (proc.stdout, err_f):
            try:
                h.close()
            except Exception:
                pass


def frame_diffs(video, fps):
    """相邻帧的平均绝对差（归一到 0-1）。diffs[i] = 帧 i-1 与帧 i 的差异。"""
    diffs = [0.0]
    prev = None
    for cur in iter_gray_frames(video, fps):
        if prev is not None:
            total = sum(abs(a - b) for a, b in zip(prev, cur))
            diffs.append(total / (len(cur) * 255))
        prev = cur
    return diffs


def detect_statics(video, fps=4.0, thresh=0.008, min_dur=0.5,
                   start_sec=None, end_sec=None):
    """帧差检测静止段。返回 [{start, end, dur}]（秒，已按窗口过滤）。

    静止段判定沿用原型：连续帧差 < thresh 且持续 ≥ min_dur。
    """
    duration = probe_duration(video)
    diffs = frame_diffs(video, fps)
    dt = 1.0 / fps
    statics, cur_start = [], None
    for i, d in enumerate(diffs):
        if d < thresh:
            if cur_start is None:
                cur_start = i * dt
        else:
            if cur_start is not None and (i * dt - cur_start) >= min_dur:
                statics.append({"start": round(cur_start, 2), "end": round(i * dt, 2),
                                "dur": round(i * dt - cur_start, 2)})
            cur_start = None
    if cur_start is not None and (duration - cur_start) >= min_dur:
        statics.append({"start": round(cur_start, 2), "end": round(duration, 2),
                        "dur": round(duration - cur_start, 2)})
    # 检测窗口过滤：跳过片头黑场（start_sec 之前）与片尾渐黑（end_sec 之后）
    if start_sec is not None:
        statics = [s for s in statics if s["start"] >= start_sec]
    if end_sec is not None:
        statics = [s for s in statics if s["start"] < end_sec]
    return statics, duration


def _esc_filter_path(path):
    """ffmpeg filter 参数里的路径转义：反斜杠、冒号、单引号。"""
    p = os.path.abspath(path).replace("\\", "/")
    return p.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def _esc_number(x):
    """数字进 between() 前的转义（正常是纯数字，防御小数点以外的意外字符）。"""
    s = ("%s" % x)
    assert all(c.isdigit() or c in ".-" for c in s), "非法数字: %r" % s
    return s


def build_drawtext_chain(chars, plan, font, fontsize, tmpdir):
    """拼 N 个 drawtext 串成的 -vf 滤镜链。

    字符走 textfile=（UTF-8 临时文件），避开命令行编码与 filter 转义两重坑；
    每个字在 [该定格段起点, 起点+per_char_sec) 内显示，全屏居中 + 黑描边。
    """
    parts = []
    for i, (ch, seg) in enumerate(zip(chars, plan)):
        tf = os.path.join(tmpdir, "ch%02d.txt" % i)
        with open(tf, "w", encoding="utf-8") as f:
            f.write(ch)
        parts.append(
            "drawtext=fontfile='%s':textfile='%s':fontsize=%d:"
            "fontcolor=white:borderw=2:bordercolor=black:"
            "x=(w-text_w)/2:y=(h-text_h)/2:"
            "enable='between(t\\,%s\\,%s)'" % (
                _esc_filter_path(font), _esc_filter_path(tf),
                fontsize, _esc_number(seg["at"]), _esc_number(seg["end"])))
    return ",".join(parts)


def main():
    ap = argparse.ArgumentParser(description="定格点检测 + 书法字按定格点叠加")
    ap.add_argument("video")
    ap.add_argument("--chars", default=None, help="片名字符串（缺省=只检测不叠字）")
    ap.add_argument("--font", default=None, help="字体文件路径（叠加时必填）")
    ap.add_argument("--out", default=None, help="输出视频路径（叠加时必填）")
    ap.add_argument("--start-sec", type=float, default=None,
                    help="只统计该时刻之后的定格段（跳过片头黑场）")
    ap.add_argument("--end-sec", type=float, default=None,
                    help="只统计该时刻之前的定格段（跳过片尾渐黑）")
    ap.add_argument("--per-char-sec", type=float, default=1.0, help="每字显示时长")
    ap.add_argument("--fontsize", type=int, default=64, help="字号")
    ap.add_argument("--fps", type=float, default=4.0, help="抽帧率")
    ap.add_argument("--thresh", type=float, default=0.008, help="帧差阈值")
    ap.add_argument("--min-dur", type=float, default=0.5, help="静止段最短时长")
    ap.add_argument("--dry-run", action="store_true", help="只输出时间码 JSON，不写视频")
    args = ap.parse_args()

    try:
        statics, duration = detect_statics(
            args.video, fps=args.fps, thresh=args.thresh, min_dur=args.min_dur,
            start_sec=args.start_sec, end_sec=args.end_sec)
    except Exception as e:  # noqa: BLE001  损坏/截断视频 → 明确报错退出（非零退出码），不误处理
        sys.stderr.write("解码/探测失败：%s\n" % e)
        return 2

    # 模式一：只检测（不给 --chars）——沿用原型输出形状，供人工核对/QC 用
    if args.chars is None:
        print(json.dumps({"video": os.path.basename(args.video),
                          "duration": duration, "fps_probe": args.fps,
                          "thresh": args.thresh,
                          "statics": statics}, ensure_ascii=False, indent=1))
        return 0

    chars = list(args.chars)
    # 硬门：字数与定格段数必须一致，不一致报错并列出两侧清单
    if len(chars) != len(statics):
        sys.stderr.write(
            "字数与定格段数不一致：字符 %d 个 vs 定格段 %d 处\n"
            "  字符清单: %s\n"
            "  定格段清单: %s\n"
            "（可用 --start-sec/--end-sec 排除片头黑场/片尾渐黑等非片名定格段）\n" % (
                len(chars), len(statics),
                " ".join(chars),
                " / ".join("%.2f-%.2fs" % (s["start"], s["end"]) for s in statics)))
        return 2

    # 时间码规划：第 i 个字在第 i 个定格段起点显示，显示 per_char_sec；
    # v1.1.7：显示窗不得跨出定格段——超出时截到定格段结束（min）并告警，避免上一字压到下一画
    plan = []
    for ch, s in zip(chars, statics):
        natural_end = round(s["start"] + args.per_char_sec, 2)
        seg_end = round(s["end"], 2)
        if natural_end > seg_end:
            sys.stderr.write("告警：字「%s」显示窗 %.2f-%.2fs 超出定格段（结束 %.2fs），截到 %.2fs\n"
                             % (ch, s["start"], natural_end, s["end"], seg_end))
        plan.append({"char": ch, "at": s["start"], "end": min(natural_end, seg_end)})

    # 模式二：预演——只输出时间码 JSON，不写视频
    if args.dry_run:
        print(json.dumps({"video": os.path.basename(args.video),
                          "duration": duration,
                          "chars": chars, "per_char_sec": args.per_char_sec,
                          "plan": plan}, ensure_ascii=False, indent=1))
        return 0

    # 模式三：正式叠加
    if not args.font:
        sys.stderr.write("叠加模式需要 --font（如 fonts/MaShanZheng-Regular.ttf）\n")
        return 2
    if not args.out:
        sys.stderr.write("叠加模式需要 --out\n")
        return 2
    if not os.path.isfile(args.font):
        sys.stderr.write("字体文件不存在: %s\n" % args.font)
        return 2

    tmpdir = tempfile.mkdtemp(prefix="title_overlay_")
    try:
        vf = build_drawtext_chain(chars, plan, args.font, args.fontsize, tmpdir)
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", args.video,
               "-vf", vf, "-c:v", "libx264", "-crf", "18", "-preset", "medium",
               "-c:a", "copy", args.out]
        subprocess.run(cmd, check=True)
        print(json.dumps({"out": args.out, "plan": plan}, ensure_ascii=False, indent=1))
        return 0
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
