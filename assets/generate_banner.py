# -*- coding: utf-8 -*-
"""Generate cyberpunk pipeline banner GIFs (EN + ZH) for the repo READMEs.

Pure Pillow. Outputs assets/banner-en.gif and assets/banner-zh.gif.
"""
import math, os, re
from PIL import Image, ImageDraw, ImageFont

W, H = 900, 430
BG = (10, 14, 26)
GRID = (18, 26, 46)
CYAN, MAG, GREEN, AMBER = (0, 240, 255), (255, 43, 214), (57, 255, 136), (255, 191, 0)
DIM_BORDER = (40, 62, 96)
DIM_TEXT = (96, 118, 150)
FRAMES, FPS_MS = 72, 50

HERE = os.path.dirname(os.path.abspath(__file__))

def skill_version():
    """读 SKILL.md frontmatter 的 version（单一真源）作为 banner 版本，杜绝再次漂移。"""
    p = os.path.join(os.path.dirname(HERE), "SKILL.md")
    m = re.search(r"^version:\s*(\S+)", open(p, encoding="utf-8").read(), re.M)
    if not m:
        raise SystemExit("SKILL.md frontmatter 缺 version:，无法确定 banner 版本")
    return "v" + m.group(1)

def font(name, size):
    return ImageFont.truetype(rf"C:\Windows\Fonts\{name}", size)

MONO = lambda s: font("consola.ttf", s)
MONO_B = lambda s: font("consolab.ttf", s)
ZH_F = lambda s: font("msyh.ttc", s)
ZH_B = lambda s: font("msyhbd.ttc", s)

def blend(base, color, a):
    return tuple(int(b + (c - b) * a) for b, c in zip(base, color))

def nodes(lang):
    if lang == "en":
        labels = [("01", "SETUP"), ("02", "SCRIPT"), ("03", "ART BIBLE"), ("04", "STORYBOARD"),
                  ("05", "FRAMES"), ("06", "GENERATE"), ("07", "QC"), ("08", "UPSCALE"),
                  ("09", "SOUND"), ("10", "POST"), ("11", "DELIVER")]
    else:
        labels = [("01", "立项"), ("02", "剧本"), ("03", "美术正典"), ("04", "分镜"),
                  ("05", "首尾帧"), ("06", "生成"), ("07", "QC"), ("08", "升档"),
                  ("09", "语音"), ("10", "后期"), ("11", "交付")]
    row1 = [((89 + i * 138, 196), labels[i]) for i in range(6)]
    row2 = [((158 + i * 138, 336), labels[6 + i]) for i in range(5)]
    return row1 + row2

def path(nodes_pts):
    pts = [c for c, _ in nodes_pts]
    poly = [pts[0]]
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]; x1, y1 = pts[i]
        if i == 6:  # serpentine: row1 -> row2
            poly += [(x0, 266), (x1, 266)]
        poly.append((x1, y1))
    return poly

def path_pos(poly, dist):
    total = 0
    segs = []
    for i in range(1, len(poly)):
        x0, y0 = poly[i - 1]; x1, y1 = poly[i]
        L = math.hypot(x1 - x0, y1 - y0)
        segs.append((x0, y0, x1, y1, L, total)); total += L
    dist %= total
    for x0, y0, x1, y1, L, start in segs:
        if dist <= start + L:
            t = (dist - start) / max(L, 1e-6)
            return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), total
    return (poly[-1][0], poly[-1][1]), total

def base_frame(nodes_pts, lang):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([(x, 60), (x, H)], fill=GRID)
    for y in range(60, H, 50): d.line([(0, y), (W, y)], fill=GRID)
    for y in range(0, H, 4): d.line([(0, y), (W, y)], fill=(6, 9, 18))  # scanlines: bg texture only, never over text
    # title
    if lang == "en":
        d.text((30, 22), "KLING45-WORKFLOW", font=MONO_B(34), fill=CYAN)
        d.text((445, 34), "// AI SHORT-FILM PIPELINE", font=MONO(19), fill=MAG)
        d.text((30, 78), "11 STAGES · 4 GATES · ZERO-DEPENDENCY TOOLS", font=MONO(16), fill=DIM_TEXT)
    else:
        d.text((30, 20), "KLING45-WORKFLOW", font=MONO_B(34), fill=CYAN)
        d.text((445, 32), "// AI 短片制作工作流", font=ZH_F(20), fill=MAG)
        d.text((30, 78), "11 阶段 · 4 道验收闸 · 零依赖工具", font=ZH_F(16), fill=DIM_TEXT)
    _ver = skill_version()   # v1.1.5：跟随 SKILL.md frontmatter 版本，不再硬编码
    d.text((W - 30 - d.textlength(_ver, font=MONO(20)), 22), _ver, font=MONO(20), fill=GREEN)
    # nodes (dim state) + edges
    poly = path(nodes_pts)
    for (cx, cy), _ in nodes_pts:
        d.rectangle([cx - 59, cy - 26, cx + 59, cy + 26], fill=BG, outline=DIM_BORDER, width=2)
    # corner HUD
    d.text((30, H - 26), "[SYS:ONLINE]", font=MONO(16), fill=GREEN)
    d.text((W - 310, H - 26), "credits:LOGGED // gates:LOCKED", font=MONO(14), fill=DIM_TEXT)
    return im, d, poly

def render(nodes_pts, lang, out):
    n = len(nodes_pts)
    gates = {1, 4, 6, 10}  # zero-based: script/frames/qc/deliver
    poly = path(nodes_pts)
    _, total = path_pos(poly, 0)
    frames = []
    for f in range(FRAMES):
        im, d, _ = base_frame(nodes_pts, lang)
        dist = total * f / FRAMES
        done_until = dist - 30
        # node boxes (fill + border) — text drawn last so the packet never covers letters
        for i, ((cx, cy), (num, name)) in enumerate(nodes_pts):
            seg_start = total * i / n
            seg_end = total * (i + 1) / n
            passed = done_until >= seg_end
            current = seg_start <= dist < seg_end or (f == FRAMES - 1 and i == n - 1)
            border = GREEN if passed else (blend(DIM_BORDER, CYAN, 0.6 + 0.4 * math.sin(f / 2.5)) if current else DIM_BORDER)
            d.rectangle([cx - 59, cy - 26, cx + 59, cy + 26], fill=BG, outline=border, width=2)
            if passed:
                d.rectangle([cx - 59, cy - 26, cx + 59, cy + 26], outline=blend(BG, GREEN, 0.15), width=6)
            if current:
                pulse = 0.25 + 0.2 * math.sin(f / 2.0)
                d.rectangle([cx - 59, cy - 26, cx + 59, cy + 26], outline=blend(BG, CYAN, 0.10 + pulse), width=6)
        # packet + trail (under text)
        trail = [path_pos(poly, dist - k * 14)[0] for k in range(10)]
        for k, (px, py) in enumerate(reversed(trail)):
            a = 0.15 + 0.75 * (1 - k / 10)
            r = 2 + k * 0.4
            d.ellipse([px - r, py - r, px + r, py + r], fill=blend(BG, MAG, a))
        hx, hy = path_pos(poly, dist)[0]
        for r, a in ((11, 0.25), (7, 0.55), (4, 1.0)):
            d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=blend(BG, CYAN, a))
        # node text + GATE tags (always on top)
        for i, ((cx, cy), (num, name)) in enumerate(nodes_pts):
            seg_start = total * i / n
            seg_end = total * (i + 1) / n
            passed = done_until >= seg_end
            current = seg_start <= dist < seg_end or (f == FRAMES - 1 and i == n - 1)
            txt_col = GREEN if passed else (CYAN if current else DIM_TEXT)
            num_f = (ZH_B(15) if lang == "zh" else MONO_B(15))
            name_f = (ZH_F(21) if lang == "zh" else MONO(18))
            d.text((cx - 50, cy - 18), num, font=num_f, fill=blend(BG, txt_col, 0.7))
            d.text((cx - 48, cy + 1), name, font=name_f, fill=txt_col)
            if i in gates:
                gw = 48
                gx1, gy1 = cx + 59 - gw, cy - 26 - 20
                d.rectangle([gx1, gy1, cx + 59, cy - 26], fill=blend(BG, MAG, 0.15), outline=MAG, width=2)
                tw = d.textlength("GATE", font=MONO(14))
                d.text((gx1 + (gw - tw) / 2, gy1 + 2), "GATE", font=MONO(14), fill=MAG)
        # status bar
        idx = min(int(dist / total * n), n - 1)
        num, name = nodes_pts[idx][1]
        bar = "█" * (1 + (f * 2 // FRAMES) % 6)
        cursor = "█" if f % 2 == 0 else " "
        if lang == "en":
            stat = f"> stage {num}/{n} {name} {bar}  qc: expect_cuts=0 {cursor}"
            d.text((30, H - 52), stat, font=MONO(17), fill=blend(BG, AMBER, 0.85))
        else:
            stat = f"> 阶段 {num}/{n} {name} {bar}  质检: expect_cuts=0 {cursor}"
            d.text((30, H - 52), stat, font=ZH_F(17), fill=blend(BG, AMBER, 0.85))
        # scanlines already drawn in base_frame (bg texture only — never over text)
        # glitch (two frames per loop)
        if f in (17, 18):
            strip = im.crop((0, 90, W, 120)).transform((W, 30), Image.AFFINE, (1, 0, 6, 0, 1, 0))
            im.paste(strip, (0, 90))
            d = ImageDraw.Draw(im)
            d.text((448, 32), "// AI SHORT-FILM PIPELINE" if lang == "en" else "// AI 短片制作工作流",
                   font=(MONO(19) if lang == "en" else ZH_F(20)), fill=CYAN)
        frames.append(im)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=FPS_MS, loop=0, optimize=False)
    print(out, os.path.getsize(out) // 1024, "KB")

if __name__ == "__main__":
    os.chdir(HERE)
    render(nodes("en"), "en", "banner-en.gif")
    render(nodes("zh"), "zh", "banner-zh.gif")
