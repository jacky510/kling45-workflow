#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""storyboard_svg.py — 轻量分镜可视化：JSON 镜头表 → 单文件 SVG 分镜稿（纯标准库）。

用法：
  python tools/storyboard_svg.py shots.json -o storyboard.svg            # 默认 3 列 × 2 行（6 格/页）
  python tools/storyboard_svg.py shots.json -o sb.svg --cols 3 --rows 3  # 9 格/页（紧凑版式：左缩略图+右文字）
  python tools/storyboard_svg.py shots.json -o sb.svg --no-images        # 忽略抽帧，只出文字版
  python tools/storyboard_svg.py shots.json -o sb.svg --split            # 另外按页拆成 <stem>-p1.svg …

输入 JSON（UTF-8）：
{
  "title": "示例短片分镜稿",
  "subtitle": "45s 单条 · 848×480@24 · 可灵 4.5 Preview",          # 可选
  "meta": {"版本": "V15.3", "日期": "2026-12-27"},                 # 可选，页眉右侧
  "shots": [
    {
      "id": "S01",                      # 镜号（缺省自动 S01…）
      "chapter": "第一章·序",            # 可选 章节标签
      "start": 0.0, "end": 3.5,         # 秒数：start + end（或 start + duration）
      "shot_size": "大全景",             # 可选 景别
      "world": "幻想",                  # 可选 世界标签（幻想/现实 → 配色区分）
      "visual": "画面文字摘要",          # 画面描述
      "camera_move": "aerial_dive",     # 运镜关键字（见 CAM_MOVES；可写 "push_in→pull_out" 组合）
      "camera_note": "高空俯冲缓缓降落",  # 可选 运镜补充
      "sound": "画外旁白（沉稳男声）",    # 声音
      "dialogue": "旁白：示例旁白台词——",   # 台词（可选）
      "transition": "遮挡转场",          # 可选 转出手法（切/遮挡转场/白光/匹配剪辑/叠化/升拉…）
      "image": "frames/s01.jpg"         # 可选 本镜抽帧，嵌入 base64（SVG 仍是单文件）
    }
  ]
}

版式：A4 横向比例（1600×1131/页），多页在单文件内上下排列（页间虚线分隔），可 --split 拆页。
中文字体只引用系统字体族名（Microsoft YaHei / PingFang SC / Noto Sans CJK …），浏览器渲染无需嵌入。
"""
import argparse
import base64
import json
import os
import re
import sys
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from xml.sax.saxutils import escape as _esc

FONT = ('"Microsoft YaHei","PingFang SC","Hiragino Sans GB","Noto Sans CJK SC",'
        '"Source Han Sans SC","WenQuanYi Micro Hei",Arial,sans-serif')

PAGE_W, PAGE_H, PAGE_GAP = 1600, 1131, 48
MARGIN_X, MARGIN_TOP, MARGIN_BOTTOM = 40, 30, 28
HEADER_H, FOOTER_H = 78, 34
CELL_GAP = 16

INK = "#232323"
MUTED = "#6B6B6B"
LINE = "#D8D6CF"
ACCENT = "#B8232F"
WORLD_COLORS = {"幻想": ("#EEEAF8", "#4B3F86"), "现实": ("#E2F2EE", "#1F6E62")}
TRANS_ICON = {"切": "✂", "遮挡转场": "▮▮", "白光": "✦", "匹配剪辑": "◉",
              "叠化": "≋", "升拉": "⤴", "定格": "■", "回拉": "⤢", "急推": "⤡"}

# ---------- 文本度量（估算，无字体库依赖） ----------
_NARROW = set("iljtfI.,:;'|!()[]{} ")
_WIDE = set("mwMW@%")


def char_w(ch, fs):
    o = ord(ch)
    if o < 0x2E80:
        if 0x2190 <= o <= 0x2BFF:  # 箭头/几何/杂项符号（✂ ✦ ▮ ⤴ …）
            return 0.85 * fs
        if ch in _NARROW:
            return 0.32 * fs
        if ch.isupper() or ch in _WIDE:
            return 0.68 * fs
        return 0.55 * fs
    if 0xFF61 <= o <= 0xFF9F:
        return 0.55 * fs
    return 1.0 * fs


def est_w(s, fs):
    return sum(char_w(c, fs) for c in s)


_NO_START = set("，。、；：？！」』）】〉》”’,.;:?!)]}")


_TOKEN_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.%:/\-]*|[\s\S]")


def wrap(text, max_w, fs):
    """按估算宽度折行；ASCII 词（如 t30s / F45-end-sky）不拆；避免行首标点。"""
    lines, cur, w = [], "", 0.0
    for tok in _TOKEN_RE.findall(text):
        if tok == "\n":
            lines.append(cur)
            cur, w = "", 0.0
            continue
        tw = est_w(tok, fs)
        if tw > max_w:
            # 单个 token 比一行还宽（超长英文词/URL）：退到字符级拆分
            if cur:
                lines.append(cur)
                cur, w = "", 0.0
            for ch in tok:
                cw = char_w(ch, fs)
                if cur and w + cw > max_w:
                    lines.append(cur)
                    cur, w = "", 0.0
                cur += ch
                w += cw
            continue
        if cur and w + tw > max_w and tok[0] not in _NO_START:
            lines.append(cur)
            cur, w = tok, tw
        else:
            cur += tok
            w += tw
    if cur:
        lines.append(cur)
    return lines


def fit(lines, n):
    """最多 n 行，超出时末行裁掉尾部并加省略号。"""
    if len(lines) <= n:
        return lines
    out = lines[:n]
    out[-1] = out[-1].rstrip("，、；：") + "…"
    return out


# ---------- 运镜箭头示意图（48×32 画布） ----------
def _line(x1, y1, x2, y2, arrow=True):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"'
            + (' marker-end="url(#arr)"' if arrow else "") + "/>")


FR = '<rect x="17" y="9" width="14" height="14" rx="1.5"/>'
FRS = '<rect x="21" y="10" width="10" height="12" rx="1.5"/>'

CAM_MOVES = {
    "static": ("固定", FR + '<circle cx="24" cy="16" r="1.8" fill="#232323" stroke="none"/>'),
    "push_in": ("推", FR + _line(6, 3, 14, 8) + _line(42, 3, 34, 8) + _line(6, 29, 14, 24) + _line(42, 29, 34, 24)),
    "pull_out": ("拉", FR + _line(14, 8, 5, 3) + _line(34, 8, 43, 3) + _line(14, 24, 5, 29) + _line(34, 24, 43, 29)),
    "pan_left": ("左摇", FRS + _line(19, 16, 6, 16)),
    "pan_right": ("右摇", FRS + _line(29, 16, 42, 16)),
    "tilt_up": ("上仰", '<rect x="19" y="17" width="10" height="10" rx="1.5"/>' + _line(24, 15, 24, 4)),
    "tilt_down": ("下俯", '<rect x="19" y="5" width="10" height="10" rx="1.5"/>' + _line(24, 17, 24, 28)),
    "crane_up": ("升", FRS + _line(8, 26, 8, 6)),
    "crane_down": ("降", FRS + _line(8, 6, 8, 26)),
    "tracking": ("跟拍", FRS + _line(5, 13, 19, 13) + _line(5, 19, 19, 19)),
    "orbit": ("环绕", FR + '<path d="M40 7 A17 13 0 1 0 8 7" marker-end="url(#arr)"/>'),
    "aerial_dive": ("航拍俯冲", _line(6, 3, 38, 26) + '<rect x="35" y="21" width="9" height="7" rx="1"/>'),
    "handheld": ("手持", FR + '<path d="M14 27 q3 -3 6 0 t6 0 t6 0"/>'),
    "zoom_in": ("变焦推", FR + '<rect x="21" y="13" width="6" height="6" rx="1"/>' + _line(18, 10, 21, 13) + _line(30, 22, 27, 19)),
    "zoom_out": ("变焦拉", FR + '<rect x="21" y="13" width="6" height="6" rx="1"/>' + _line(21, 13, 18, 10) + _line(27, 19, 30, 22)),
    "whip_pan": ("甩镜", FRS + _line(5, 16, 19, 16)
                 + '<line x1="3" y1="11" x2="12" y2="11" stroke-dasharray="3 3"/>'
                 + '<line x1="3" y1="21" x2="12" y2="21" stroke-dasharray="3 3"/>'),
}
_GENERIC = ("运镜", _line(8, 26, 40, 6))


def resolve_cam(key):
    """'push_in→pull_out' / ['push_in','pull_out'] / 'push_in' → [(label, svg), …]（最多 2 个）。"""
    if not key:
        return []
    if isinstance(key, list):
        parts = [str(k) for k in key]
    else:
        parts = [p for p in re.split(r"[+/→|,，、]| -> ", str(key)) if p.strip()]
    out = []
    for p in parts[:2]:
        k = p.strip()
        if k in CAM_MOVES:
            out.append(CAM_MOVES[k])
        else:
            base_label, base_svg = _GENERIC
            out.append((f"{k}({base_label})" if k else base_label, base_svg))
    return out


# ---------- SVG 基元 ----------
def text(x, y, s, fs=13, fill=INK, weight="normal", anchor="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{_esc(s)}</text>')


def mtext(x, y, lines, lh, fs, fill=INK, weight="normal", anchor="start", extra=""):
    if not lines:
        return ""
    spans = "".join(f'<tspan x="{x:.1f}" dy="{0 if i == 0 else lh}">{_esc(l)}</tspan>'
                    for i, l in enumerate(lines))
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{spans}</text>')


def pill(x, y, s, fs=11, bg="#EEECE6", fg="#333", h=18, pad=7, weight="normal"):
    w = est_w(s, fs) + pad * 2
    svg = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{bg}"/>'
           + text(x + w / 2, y + h * 0.72, s, fs, fg, weight, "middle"))
    return w, svg


def img_data_uri(path, max_kb=600):
    ext = os.path.splitext(path)[1].lower()
    mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
            ".webp": "image/webp"}.get(ext)
    if not mime:
        return None
    with open(path, "rb") as f:
        raw = f.read()
    if len(raw) > max_kb * 1024:
        print(f"  ! 图片偏大 {len(raw) // 1024}KB（建议 ≤{max_kb}KB）: {path}", file=sys.stderr)
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")


def fmt_t(t):
    """秒数标签：整数不带小数，否则四舍五入（ROUND_HALF_UP）到 1 位小数——与 JSON 两位小数口径一致（4.25→4.3，非截断 4.2）。"""
    d = Decimal(str(float(t))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return str(int(d)) if d == d.to_integral_value() else f"{d:.1f}"


# ---------- 单元格 ----------
def render_cell(shot, idx, x, y, w, h, compact, ctx):
    pad = 10
    inner_w = w - 2 * pad
    cx0, cy0 = x + pad, y + pad
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FFFFFF" stroke="{LINE}"/>']

    sid = shot.get("id") or f"S{idx + 1:02d}"
    start = float(shot.get("start", 0))
    end = float(shot["end"]) if "end" in shot else start + float(shot.get("duration", 1))
    dur = max(0.0, end - start)

    # --- 顶栏：镜号 徽章 + 时间 | 右侧标签（优先级：世界 > 转出 > 章节 > 景别） ---
    bar_h, badge_h = 22, 22
    bw = max(38, est_w(sid, 12) + 16)
    out.append(f'<rect x="{cx0}" y="{cy0}" width="{bw:.1f}" height="{badge_h}" rx="5" fill="{ACCENT}"/>')
    out.append(text(cx0 + bw / 2, cy0 + 15.5, sid, 12, "#FFFFFF", "bold", "middle"))
    tx = cx0 + bw + 8
    out.append(text(tx, cy0 + 15.5, f"{fmt_t(start)}–{fmt_t(end)}s", 12.5, INK, "bold"))
    out.append(text(tx + est_w(f"{fmt_t(start)}–{fmt_t(end)}s", 12.5) + 6, cy0 + 15.5, f"{dur:.1f}s", 11, MUTED))

    right_x = x + w - pad
    left_limit = tx + est_w(f"{fmt_t(start)}–{fmt_t(end)}s", 12.5) + 6 + est_w(f"{dur:.1f}s", 11) + 10
    tags = []
    world = shot.get("world")
    if world:
        bg, fg = WORLD_COLORS.get(world, ("#EEECE6", "#333"))
        tags.append((world, bg, fg))
    tr = shot.get("transition")
    if tr:
        icon = TRANS_ICON.get(tr, "▶")
        tags.append((f"{icon} {tr}", "#F4E7D6", "#7A4A12"))
    if shot.get("chapter"):
        tags.append((shot["chapter"], "#EEECE6", "#333"))
    if shot.get("shot_size"):
        tags.append((shot["shot_size"], "#FFFFFF", "#555"))
    for s, bg, fg in tags:
        tw = est_w(s, 10.5) + 14
        if right_x - tw < left_limit:
            break
        _, svg = pill(right_x - tw, cy0 + 2, s, 10.5, bg, fg, h=18, pad=7)
        out.append(svg)
        right_x -= tw + 6

    # --- 图片 ---
    uri = None
    if not ctx["no_images"] and shot.get("image"):
        p = shot["image"]
        if not os.path.isabs(p):
            p = os.path.join(ctx["base_dir"], p)
        uri = img_data_uri(p) if os.path.exists(p) else None
        if uri is None:
            print(f"  ! 图片缺失/格式不支持: {shot['image']}", file=sys.stderr)

    def image_block(bx, by, bw_, bh_):
        cid = f"clip{ctx['n']}"
        ctx["n"] += 1
        parts = [f'<clipPath id="{cid}"><rect x="{bx}" y="{by}" width="{bw_}" height="{bh_}" rx="6"/></clipPath>',
                 f'<rect x="{bx}" y="{by}" width="{bw_}" height="{bh_}" rx="6" fill="url(#ph)"/>']
        if uri:
            parts.append(f'<image href="{uri}" x="{bx}" y="{by}" width="{bw_}" height="{bh_}" '
                         f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{cid})"/>')
        else:
            ss = shot.get("shot_size") or "分镜"
            parts.append(text(bx + bw_ / 2, by + bh_ / 2 + 2, ss, 22 if not compact else 16, "#A9A69D", "bold", "middle"))
            parts.append(text(bx + bw_ / 2, by + bh_ / 2 + 20, "（无抽帧）", 10.5, "#B9B6AD", weight="normal", anchor="middle"))
        parts.append(f'<rect x="{bx}" y="{by}" width="{bw_}" height="{bh_}" rx="6" fill="none" stroke="{LINE}"/>')
        return "".join(parts)

    def cam_block(bx, by, bw_):
        glyphs = resolve_cam(shot.get("camera_move"))
        parts = []
        gx = bx
        used = []
        for label, g in glyphs:
            gid = f"cam{ctx['n']}"
            ctx["n"] += 1
            used.append((gid, label))
            parts.append(f'<g id="{gid}" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{g}</g>')
            parts.append(f'<use href="#{gid}" transform="translate({gx},{by})"/>')
            gx += 36 + 4
        label_txt = shot.get("camera_note") or "/".join(l for _, l in glyphs) or "—"
        return gx, "".join(parts), label_txt, used

    lh_body, lh_bottom = 16, 15
    fs_body, fs_small = 12.5, 12

    if not compact:
        # 版式 A（≤2 行/页）：上抽帧 16:9 → 画面描述 → 运镜条 → 声音/台词
        frame_h = round(inner_w * 9 / 16)
        yb = cy0 + bar_h + 6
        out.append(image_block(cx0, yb, inner_w, frame_h))
        yb += frame_h + 6
        cam_y = yb + 22 + 6
        # 底部块预留：声音 1 行 + 台词 ≤2 行
        snd_lines = fit(wrap(shot.get("sound") or "", inner_w - 16, fs_small), 1)
        dlg_lines = fit(wrap(shot.get("dialogue") or "", inner_w - 16, fs_small), 2)
        bottom_h = (len(snd_lines) + len(dlg_lines)) * lh_bottom + (2 if snd_lines else 0) + (2 if dlg_lines else 0)
        vis_avail = (y + h - pad) - cam_y - 6 - bottom_h
        n_vis = max(1, int(vis_avail // lh_body))
        vis_lines = fit(wrap(shot.get("visual") or "", inner_w, fs_body), n_vis)
        out.append(mtext(cx0, yb + 12.5, vis_lines, lh_body, fs_body, INK))
        # 运镜条
        gx, cam_svg, cam_label, used = cam_block(cx0, yb + len(vis_lines) * lh_body + 4, inner_w)
        out.append(cam_svg)
        out.append(text(gx + 2, yb + len(vis_lines) * lh_body + 4 + 16, cam_label, 11, MUTED))
        ctx["cam_used"].update(l for _, l in used)
        # 声音 / 台词
        by_ = y + h - pad - bottom_h
        if snd_lines:
            out.append(text(cx0, by_ + 12, "♪", 12, MUTED))
            out.append(mtext(cx0 + 14, by_ + 12, snd_lines, lh_bottom, fs_small, MUTED))
            by_ += len(snd_lines) * lh_bottom + 2
        if dlg_lines:
            out.append(f'<rect x="{cx0}" y="{by_}" width="3" height="{len(dlg_lines) * lh_bottom - 2}" rx="1.5" fill="{ACCENT}"/>')
            out.append(mtext(cx0 + 10, by_ + 12, dlg_lines, lh_bottom, fs_small, ACCENT, weight="bold"))
    else:
        # 版式 B（≥3 行/页）：左缩略图 + 运镜条 | 右画面描述；底部声音/台词
        thumb_w = int(inner_w * 0.40)
        thumb_h = round(thumb_w * 9 / 16)
        yb = cy0 + bar_h + 6
        out.append(image_block(cx0, yb, thumb_w, thumb_h))
        gx, cam_svg, cam_label, used = cam_block(cx0, yb + thumb_h + 6, thumb_w)
        out.append(cam_svg)
        ctx["cam_used"].update(l for _, l in used)
        cam_lines = fit(wrap(cam_label, max(60, thumb_w - (gx - cx0) - 4), 10.5), 2)
        out.append(mtext(gx + 2, yb + thumb_h + 6 + 15, cam_lines, 13, 10.5, MUTED))
        # 右列
        rx = cx0 + thumb_w + 12
        rw = inner_w - thumb_w - 12
        snd_lines = fit(wrap(shot.get("sound") or "", inner_w - 16, fs_small), 1)
        dlg_lines = fit(wrap(shot.get("dialogue") or "", inner_w - 16, fs_small), 2)
        bottom_h = (len(snd_lines) + len(dlg_lines)) * lh_bottom + (2 if snd_lines else 0) + (2 if dlg_lines else 0)
        vis_avail = (y + h - pad) - bottom_h - 6 - yb
        n_vis = max(2, int(vis_avail // lh_body))
        vis_lines = fit(wrap(shot.get("visual") or "", rw, fs_body), n_vis)
        out.append(mtext(rx, yb + 12.5, vis_lines, lh_body, fs_body, INK))
        by_ = y + h - pad - bottom_h
        if snd_lines:
            out.append(text(cx0, by_ + 12, "♪", 12, MUTED))
            out.append(mtext(cx0 + 14, by_ + 12, snd_lines, lh_bottom, fs_small, MUTED))
            by_ += len(snd_lines) * lh_bottom + 2
        if dlg_lines:
            out.append(f'<rect x="{cx0}" y="{by_}" width="3" height="{len(dlg_lines) * lh_bottom - 2}" rx="1.5" fill="{ACCENT}"/>')
            out.append(mtext(cx0 + 10, by_ + 12, dlg_lines, lh_bottom, fs_small, ACCENT, weight="bold"))
    return "".join(out)


# ---------- 页面 ----------
def render_page(doc, shots, page_idx, pages, ctx):
    cols, rows = ctx["cols"], ctx["rows"]
    compact = rows >= 3
    grid_w = PAGE_W - 2 * MARGIN_X
    grid_h = PAGE_H - MARGIN_TOP - HEADER_H - FOOTER_H - MARGIN_BOTTOM
    cw = (grid_w - (cols - 1) * CELL_GAP) // cols
    ch = (grid_h - (rows - 1) * CELL_GAP) // rows
    oy = page_idx * (PAGE_H + PAGE_GAP)
    out = [f'<g class="page" transform="translate(0,{oy})">',
           f'<rect x="0" y="0" width="{PAGE_W}" height="{PAGE_H}" fill="#F3F2EE"/>',
           f'<rect x="0" y="0" width="{PAGE_W}" height="6" fill="{ACCENT}"/>']
    title = doc.get("title") or "分镜稿 Storyboard"
    out.append(text(MARGIN_X, 46, title, 26, INK, "bold"))
    if doc.get("subtitle"):
        out.append(text(MARGIN_X, 68, doc["subtitle"], 13, MUTED))
    meta = doc.get("meta") or {}
    meta_s = "  ·  ".join(f"{k} {v}" for k, v in meta.items())
    if meta_s:
        out.append(text(PAGE_W - MARGIN_X, 46, meta_s, 12.5, MUTED, anchor="end"))
    out.append(text(PAGE_W - MARGIN_X, 68, f"第 {page_idx + 1} / {pages} 页", 12.5, INK, "bold", "end"))
    out.append(f'<line x1="{MARGIN_X}" y1="{MARGIN_TOP + HEADER_H - 10}" x2="{PAGE_W - MARGIN_X}" y2="{MARGIN_TOP + HEADER_H - 10}" stroke="{INK}" stroke-width="1.5"/>')

    per = cols * rows
    for k, shot in enumerate(shots):
        r, c = divmod(k, cols)
        x = MARGIN_X + c * (cw + CELL_GAP)
        y = MARGIN_TOP + HEADER_H + r * (ch + CELL_GAP)
        out.append(render_cell(shot, page_idx * per + k, x, y, cw, ch, compact, ctx))

    # 页脚：页码 + 本页运镜图例
    fy = PAGE_H - MARGIN_BOTTOM - 14
    out.append(text(MARGIN_X, fy + 10, f"{doc.get('title') or 'Storyboard'} · 共 {ctx['total']} 镜 · 生成 {ctx['stamp']}", 10.5, MUTED))
    lx = PAGE_W - MARGIN_X
    legend = [(l, CAM_MOVES.get(next((k for k, v in CAM_MOVES.items() if v[0] == l), ""), None)) for l in sorted(ctx["cam_used"])]
    for label, ent in reversed(legend):
        gid = f"lg{ctx['n']}"
        ctx["n"] += 1
        g = ent[1] if ent else _GENERIC
        lw = est_w(label, 10.5) + 40
        out.append(text(lx, fy + 10, label, 10.5, MUTED, anchor="end"))
        out.append(f'<g id="{gid}" fill="none" stroke="{MUTED}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{g}</g>')
        out.append(f'<use href="#{gid}" transform="translate({lx - est_w(label, 10.5) - 32},{fy - 8}) scale(0.7)"/>')
        lx -= lw + 6
    out.append("</g>")
    return "".join(out)


def build_svg(doc, shots_pages, ctx):
    total_h = len(shots_pages) * PAGE_H + (len(shots_pages) - 1) * PAGE_GAP
    defs = (f'<defs>'
            f'<style>text{{font-family:{FONT};}}</style>'
            f'<marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto" markerUnits="userSpaceOnUse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}" stroke="none"/></marker>'
            f'<linearGradient id="ph" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#ECEAF2"/><stop offset="1" stop-color="#F7F5EF"/></linearGradient>'
            f'</defs>')
    body = []
    for i, pg in enumerate(shots_pages):
        body.append(render_page(doc, pg, i, len(shots_pages), ctx))
        if i < len(shots_pages) - 1:
            gy = i * (PAGE_H + PAGE_GAP) + PAGE_H + PAGE_GAP / 2
            body.append(f'<line x1="0" y1="{gy}" x2="{PAGE_W}" y2="{gy}" stroke="#C9C7C0" stroke-dasharray="10 8"/>')
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{PAGE_W}" height="{total_h}" viewBox="0 0 {PAGE_W} {total_h}" font-family=\'{FONT}\'>'
            f'{defs}{"".join(body)}</svg>')


def main():
    ap = argparse.ArgumentParser(description="JSON 镜头表 → 单文件 SVG 分镜稿")
    ap.add_argument("input", help="镜头 JSON")
    ap.add_argument("-o", "--output", default="storyboard.svg")
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--rows", type=int, default=2, help="每页行数；≥3 自动切换紧凑版式（左图右文）")
    ap.add_argument("--no-images", action="store_true", help="忽略 image 字段")
    ap.add_argument("--split", action="store_true", help="另按页输出 <stem>-pN.svg")
    a = ap.parse_args()

    with open(a.input, encoding="utf-8") as f:
        doc = json.load(f)
    shots = doc.get("shots") or []
    if not shots:
        print("shots 为空", file=sys.stderr)
        sys.exit(2)
    per = a.cols * a.rows
    pages = [shots[i:i + per] for i in range(0, len(shots), per)]
    ctx = {"cols": a.cols, "rows": a.rows, "no_images": a.no_images, "n": 0,
           "base_dir": os.path.dirname(os.path.abspath(a.input)), "total": len(shots),
           "stamp": datetime.now().strftime("%Y-%m-%d %H:%M"), "cam_used": set()}
    svg = build_svg(doc, pages, ctx)
    with open(a.output, "w", encoding="utf-8") as f:
        f.write(svg)
    dur_total = sum((float(s["end"]) if "end" in s else float(s.get("start", 0)) + float(s.get("duration", 1))) - float(s.get("start", 0)) for s in shots)
    print(f"OK {len(shots)} 镜 / {len(pages)} 页（{a.cols}×{a.rows}）→ {a.output}  ({len(svg.encode('utf-8')) // 1024} KB, 镜头合计 {dur_total:.1f}s)")
    if a.split:
        stem, ext = os.path.splitext(a.output)
        for i, pg in enumerate(pages):
            sub_ctx = dict(ctx, n=ctx["n"], cam_used=set(ctx["cam_used"]))
            p = f"{stem}-p{i + 1}{ext}"
            with open(p, "w", encoding="utf-8") as f:
                f.write(build_svg(doc, [pg], sub_ctx))
            print(f"  page {i + 1}: {p}")


if __name__ == "__main__":
    main()
