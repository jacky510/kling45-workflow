# -*- coding: utf-8 -*-
"""成片后期流水线：贴音/裁角去水印/片尾字 overlay/淡出/尾帧拼接，一条命令。

用法：
  渲染片尾文字 PNG（PIL，中文安全，绕开 drawtext segfault）：
    python tools/assemble_final.py render-text --w 1916 --h 1080 --out endtext.png \
        --cn "示例标题" --en "Sample Title"

  按 config 拼装成片：
    python tools/assemble_final.py build config.json

config.json 结构（全部字段可选，除 main/output）：
{
  "target": {"w": 1916, "h": 1080, "fps": 24},
  "main": {"path": "final/main.mp4", "crop_percent": 6.5},   # crop_percent=四边各裁百分比去水印角标
  "audio": {"overlays": [
      {"path": "narr1.mp3", "start": 0.3},
      {"path": "mom.mp3",  "start": 14.5, "duck": true}      # duck=true: 环境轨 sidechain 闪避
  ]},
  "text_pngs": [{"path": "endtext.png", "start": 42.0, "end": 45.04}],
  "fade_out": {"video_start": 44.1, "dur": 0.9},             # 接黑底尾帧前必加，硬切生硬
  "ending": {"path": "official-ending.mp4"},                  # 自动 scale 到 target 尺寸后拼接
  "output": "final/submit.mp4"
}

路径基准（2026-12-28 v1.1.3）：config 里的相对路径（main/audio/text_pngs/ending/output/workdir）一律相对 config 所在目录解析。

坑位说明（2026-12-27 实战，详见 fleet-terminal-pitfalls §10）：
- drawtext 裸用必崩（fontconfig init segfault）→ 文字一律 PIL 出 PNG 再 overlay；
- 静帧 PNG 上挂 fade 无效（静帧时间轴恒 t=0）→ 浮现用 overlay enable= 主画面时间；
- concat 两段分辨率必须逐像素一致 → ending 先 scale 到与主段完全相同；
- 480p 样片角标水印：四边各裁 6–7% 即净；
- 边界修复（2026-12-28 v1.1.3）：无滤镜链时不传 -filter_complex（空 fc + 标签 map 会直接报错）；
  主片音轨用 ffprobe 探测——无音轨时纯视频输出（不引用 [0:a]），有旁白叠加需求则报错提示先配音。
"""
import argparse, json, os, subprocess, sys

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:], file=sys.stderr)
        raise SystemExit(f"FFMPEG FAIL ({r.returncode}): {' '.join(cmd[:6])}…")

def even(n):
    return int(n) - int(n) % 2

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries",
                        "format=duration,size:stream=width,height,codec_type",
                        "-print_format", "json", path], capture_output=True, text=True)
    d = json.loads(r.stdout)
    fmt = d.get("format", {})
    vids = [s for s in d.get("streams", []) if s.get("codec_type") == "video"]
    auds = [s for s in d.get("streams", []) if s.get("codec_type") == "audio"]
    return {"duration": float(fmt.get("duration", 0)),
            "size_mb": round(int(fmt.get("size", 0)) / 1048576, 2),
            "video": vids[0] if vids else None, "has_audio": bool(auds)}

# v1.1.7：字体参数化 + 回退链（CLI 显式 → 仓库 fonts/ → K45W_FONT_DIRS → Windows 系统字体 → 明确报错），
# 非 Windows 不再直接崩（原为硬编码 C:\Windows\Fonts\msyh*.ttc，缺文件时 PIL 抛裸 OSError）
REPO_FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
FONT_CANDIDATES_CN = ("LXGWWenKai-Medium.ttf", "msyhbd.ttc", "msyh.ttc")
FONT_CANDIDATES_EN = ("msyh.ttc", "msyhbd.ttc", "consola.ttf")   # EN 沿用原 msyh 口径；仓库无西文字体


def _resolve_font(cli_path, candidates, opt_name):
    """字体解析链：CLI 显式路径 → 仓库 fonts/ → K45W_FONT_DIRS（os.pathsep 分隔）→ Windows 系统字体。"""
    if cli_path:
        if not os.path.isfile(cli_path):
            raise SystemExit("字体文件不存在: %s" % cli_path)
        return cli_path
    roots = ([REPO_FONTS]
             + [p for p in os.environ.get("K45W_FONT_DIRS", "").split(os.pathsep) if p]
             + [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")])
    tried = []
    for root in roots:
        for name in candidates:
            p = os.path.join(root, name)
            tried.append(p)
            if os.path.isfile(p):
                return p
    raise SystemExit("未找到字体（尝试过：%s）；请用 %s 显式指定字体文件路径"
                     % ("; ".join(tried), opt_name))


def render_text(args):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGBA", (args.w, args.h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cn = ImageFont.truetype(_resolve_font(args.font_cn, FONT_CANDIDATES_CN, "--font-cn"), args.cn_size)
    # v1.1.8 EN 懒加载：字体解析移进 if args.en 分支——仓库 fonts/ 无西文字体，非 Windows 纯中文
    # 渲染此前仍会碰 EN 字体链并 SystemExit（workbuddy P2-A）；纯中文路径不再触碰 EN 字体链。
    en = None
    if args.en:
        en = ImageFont.truetype(_resolve_font(args.font_en, FONT_CANDIDATES_EN, "--font-en"), args.en_size)
    def center(draw, text, f, y):
        w = draw.textlength(text, font=f)
        x = (args.w - w) / 2
        for dx, dy in [(-3,0),(3,0),(0,-3),(0,3),(2,2),(-2,-2),(2,-2),(-2,2)]:
            draw.text((x+dx, y+dy), text, font=f, fill=(0,0,0,180))
        draw.text((x, y), text, font=f, fill=(255,255,255,255))
    center(d, args.cn, cn, args.h//2 - args.cn_size - 20)
    if args.en:
        center(d, args.en, en, args.h//2 + 40)
    img.save(args.out)
    print("text png:", args.out, img.size)

def build(cfg, base):
    t = cfg.get("target", {})
    TW, TH = even(t.get("w", 1920)), even(t.get("h", 1080))
    TFPS = t.get("fps", 24)
    def rp(p):
        return p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))   # v1.1.3 路径基准统一：相对 config 所在目录
    work = rp(cfg.get("workdir", "final/build"))
    os.makedirs(work, exist_ok=True)

    # 1) 主片规格化：裁角去水印 + scale 到 target
    m = cfg["main"]
    m_path = rp(m["path"])
    main_has_audio = probe(m_path)["has_audio"]   # 音轨探测：无音轨时不引用 [0:a]
    main_n = os.path.join(work, "main-norm.mp4")
    vf = f"scale={TW}:{TH},fps={TFPS}"
    if m.get("crop_percent"):
        p = m["crop_percent"] / 100.0
        vf = f"crop=iw*{1-2*p:.4f}:ih*{1-2*p:.4f}," + vf
    run(["ffmpeg", "-y", "-v", "error", "-i", m_path, "-vf", vf,
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-c:a", "aac", "-ar", "44100", "-ac", "2", main_n])

    # 2) 音频 overlay（可选 duck 闪避）：adelay 对齐 → sidechaincompress → amix
    inputs = ["-i", main_n]
    fc = []
    overlays = cfg.get("audio", {}).get("overlays", [])
    if overlays and not main_has_audio:
        raise SystemExit("主片无音轨，无法叠加旁白/闪避——先给视频配音（产出带音轨的主片）再运行 build。")
    if overlays:
        for ov in overlays:
            inputs += ["-i", rp(ov["path"])]
        # 先把每条旁白延迟对齐
        for i, ov in enumerate(overlays):
            ms = int(ov["start"] * 1000)
            fc.append(f"[{i+1}:a]adelay={ms}|{ms}:all=1[a{i+1}]")
        cur = "0:a"
        for i, ov in enumerate(overlays):
            tag_in, tag_out = f"a{i+1}", f"d{i+1}"
            nxt = f"m{i+1}"
            if ov.get("duck"):
                fc.append(f"[{cur}][{tag_in}]sidechaincompress=threshold=0.02:ratio=10[{tag_out}]")
                fc.append(f"[{tag_out}][{tag_in}]amix=inputs=2:duration=first:weights='1 1'[{nxt}]")
            else:
                fc.append(f"[{cur}][{tag_in}]amix=inputs=2:duration=first:weights='1 0.9'[{nxt}]")
            cur = nxt
        amap = f"[{cur}]"
    else:
        amap = "0:a"   # 有默认音轨、无叠加：-map 用流形式；fc 链内引用须用标签形式（见 audio_label）

    # 3) 文字 PNG overlay（enable 用主画面时间轴；静帧上禁 fade）
    pngs = cfg.get("text_pngs", [])
    for i, tp in enumerate(pngs):
        inputs += ["-i", rp(tp["path"])]
    vcur = "0:v"
    for i, tp in enumerate(pngs):
        pin = len(overlays) + 1 + i
        fc.append(f"[{vcur}][{pin}:v]overlay=0:0:enable='between(t,{tp['start']},{tp['end']})'[v{i+1}]")
        vcur = f"v{i+1}"

    # 4) 淡出（接黑底尾帧前）；无音轨时只做视频淡出
    #    fc 链内音轨引用必须标签形式（[mN]/[0:a]，流形式 0:a 会报 Filter not found）；-map 用流形式或 fc 输出标签
    fo = cfg.get("fade_out")
    audio_label = amap if overlays else "[0:a]"
    audio_label = audio_label if main_has_audio else None   # 无音轨 → None（纯视频淡出）
    audio_stream = "0:a" if main_has_audio else None        # fc 为空时的 -map 形式
    if fo:
        fc.append(f"[{vcur}]fade=t=out:st={fo['video_start']}:d={fo['dur']}[vf]")
        vmap = "[vf]"
        if audio_label:
            fc.append(f"{audio_label}afade=t=out:st={fo.get('audio_start', fo['video_start'])}:d={fo['dur']}[af]")
            amap2 = "[af]"
        else:
            amap2 = None
    else:
        vmap = f"[{vcur}]" if fc else "0:v"   # fc 为空时不发 -filter_complex，用普通流映射
        amap2 = amap if fc else audio_stream

    # 5) 输出主片（含音画）；fc 为空时不传 -filter_complex；无音轨时纯视频输出
    main_out = os.path.join(work, "main-final.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs
    if fc:
        cmd += ["-filter_complex", ";".join(fc)]
    cmd += ["-map", vmap]
    if amap2:
        cmd += ["-map", amap2, "-c:a", "aac", "-ar", "44100", "-ac", "2"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", main_out]
    run(cmd)

    # 6) 尾帧拼接（ending scale 到与主片完全一致；分辨率差 1px 都会 concat 失败）
    out = rp(cfg["output"])
    if cfg.get("ending"):
        end_n = os.path.join(work, "ending-norm.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-i", rp(cfg["ending"]["path"]),
             "-vf", f"scale={TW}:{TH},fps={TFPS}",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18",
             "-c:a", "aac", "-ar", "44100", "-ac", "2", end_n])
        lst = os.path.join(work, "concat.txt")
        with open(lst, "w") as f:
            f.write(f"file '{os.path.abspath(main_out)}'\nfile '{os.path.abspath(end_n)}'\n")
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
             "-c:v", "libx264", "-preset", "medium", "-crf", "18",
             "-c:a", "aac", "-ar", "44100", "-ac", "2", out])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-i", main_out, "-c", "copy", out])

    pr = probe(out)
    print("DONE:", out, "| duration", pr["duration"], "s |", pr["size_mb"], "MB")

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    rt = sub.add_parser("render-text")
    rt.add_argument("--w", type=int, default=1920)
    rt.add_argument("--h", type=int, default=1080)
    rt.add_argument("--out", required=True)
    rt.add_argument("--cn", required=True)
    rt.add_argument("--en", default="")
    rt.add_argument("--cn-size", type=int, default=88)
    rt.add_argument("--en-size", type=int, default=40)
    rt.add_argument("--font-cn", default=None,
                    help="中文字体文件（缺省按回退链：仓库 fonts/ → K45W_FONT_DIRS → Windows 系统字体；v1.1.7）")
    rt.add_argument("--font-en", default=None, help="西文字体文件（缺省同上回退链）")
    bd = sub.add_parser("build")
    bd.add_argument("config")
    a = ap.parse_args()
    if a.cmd == "render-text":
        render_text(a)
    else:
        build(json.load(open(a.config, encoding="utf-8")),
              os.path.dirname(os.path.abspath(a.config)))   # 路径基准：相对 config 所在目录

if __name__ == "__main__":
    main()
