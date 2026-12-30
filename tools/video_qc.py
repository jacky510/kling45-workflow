# -*- coding: utf-8 -*-
"""视频 QC 声明式清单：确定性项自动判，视觉项抽帧 + （可选）GLM 视觉自动判读。

用法：
  python tools/video_qc.py qc-demo45.json
  → 产出 outdir/：全分辨率抽帧、拼图、ffprobe 结论、zai_vision 提示词（qc-prompt.md）
  → 确定性项（时长/分辨率/音轨）自动 PASS/FAIL；视觉项按提示词人工/zai_vision 判读

  python tools/video_qc.py qc-demo45.json --auto-vision
  → 追加：对每张抽帧 + 每张拼图调用 GLM 视觉模型（默认 glm-5.3-flash），逐项 PASS/FAIL/不适用/存疑
  → 前置条件（v1.1.8）：本次抽样须实际产出 ≥1 个可判 item——cfg 声明了 prop_timeline /
    text_window / extra_checks 但本次抽样无任何可判 item（含 sample_times 为空、声明项时刻超界等，声明≠本次可判），与完全无声明一样
    自动判读跳过（vision=SKIPPED，零调用零花费）——与同配置 --human-approved 的放行路径一致
  → 报告：outdir/qc-vision-report.json + qc-vision-report.md
         （逐项 + 帧证分布 + 证据帧路径 + token 用量（单列 reasoning_tokens）+ 模型判读原文）
  → 无 key → vision=SKIPPED（不许升档）；调用部分失败 → vision=INCOMPLETE → status=INCOMPLETE
    （fail-closed，不再静默放行，退出码 2）

  python tools/video_qc.py final/build/submit-qc.json --auto-vision --outdir final/build/qc-out-repair
  → --outdir 覆盖配置里的输出目录（自测/复验不覆盖正式报告）

冻结段检测（确定性项，2026-12-28 并入）：
  → 每次运行输出 outdir/qc-freezes.json（帧差定位静止段，与 examples/zhzhen45/qc-freezes.json
    同口径：{video, duration, fps_probe, thresh, statics:[{start,end,dur}]}）；
  → 默认仅报告不判 FAIL；cfg 设 "expect_freezes": N 时，静止段数 > N 判 FAIL；
  → 实现复用 tools/title_overlay.py 的 detect_statics（tools/ 下唯一实现，不重复造轮子）；
  → 阈值沿用原型（_build/zhzhen/detect_freezes.py）实测值：fps 4 / thresh 0.008 / min_dur 0.5，
    命令行可调 --freeze-fps / --freeze-thresh / --freeze-min-dur，--no-freeze 跳过；
    （0.12 是上面镜头切点检测的 scene 阈值，与冻结阈值无关。）

刻意特效豁免与切点时间窗（v1.3.0）：
  → cfg 可选 "intended_effects": ["多重残影", ...]——声明生成 prompt 刻意要求的风格特效：
    ① 声明原文写进逐帧/拼图/人工判读提示词（模型不再把刻意特效当缺陷上报）；
    ② 关键词匹配豁免：issue 文本中「落在刻意特效短语跨度内」的 HARD_DEFECT_KEYS 命中
    （如「撕裂云海」里的「撕裂」）不计 defect；短语外的同词命中照常计——
    一票豁免不得掩盖真缺陷（hard_defect_hits / get_intended_effects）。
  → cfg 可选 "cut_windows": [{"start": 19, "end": 38, "max": 0}, ...]——按时间窗约束切点数：
    「仅第三章单镜头」类声明此前无法表达（expect_cuts 只能全片计数）；
    窗口内检出切点数 > max → 该窗口 FAIL；与 expect_cuts 可并存（全片计数 + 分窗计数）。
  → scene 阈值可配置：CLI --scene-thresh（默认取 cfg "scene_threshold"，再默认 0.12）。
    [MEAS 2026-12-30 · zhzhen45 demo r2 实测（泼墨大写意水墨动作片，45s）]：scene 指标饱和——
    阈值 0.08→0.30 全片「切点」报告 258→35 处，声明连续单镜头的第三章窗口 [19,38]s 内仍 175→28 处；
    0.5 时全片仅 4 处（第三章内 3 处）；0.6 起第三章误报清零，但全片只剩 1 处（12.5s，特效帧）
    ——真章节转场（溶接/白光过渡）在任何阈值档都未被检出。
    阈值单轴无解：低阈值特效误报饱和，高阈值连特效帧也归零、真转场依旧测不到。
    结论：特效片的单镜头判定以 cut_windows 时间窗表达 + 人工全片连看为准；
    scene 阈值只适用于低特效风格（以同风格校准后使用）。

退出码与 verdict（2026-12-28 v1.1.4，顶层=完整验收状态，fail-closed）：
  → 每次运行产出统一判定 outdir/qc-verdict.json，stdout 末行打印同内容：
    {"status": "PASS|FAIL|INCOMPLETE", "deterministic": "PASS|FAIL|INCOMPLETE",
     "vision": "PASS|FAIL|INCOMPLETE|SKIPPED", "human_review": "PENDING|APPROVED",
     "upscale_allowed": bool}
  → 退出码：PASS=0 / QC FAIL=1 / 工具错误或检查不完整=2（含视觉调用部分失败 / 判定项缺返回
    → vision=INCOMPLETE）；
  → 顶层 PASS ⇔ upscale_allowed：任一 FAIL → FAIL；否则 PASS ⇔ deterministic=PASS 且
    vision ∈ {PASS, SKIPPED} 且 human_review=APPROVED（--human-approved 人工已看 480p demo）
    且无未解决关键存疑（调用部分失败 / 判定项缺返回 / 视觉总判定「存疑」→ INCOMPLETE）；
  → vision=PASS 也必须有人工确认——vision 通过不等于可以升档（AI Vision 不替代用户观看 demo，
    铁律 4：never upscale a failed draft）；
    其余一律 INCOMPLETE（含 vision=SKIPPED 未人工验收、vision=PASS 但人工未看 demo）；
  → vision=SKIPPED + --human-approved = 合法放行路径（无 key 的纯确定性 QC + 人工看过 480p demo）。
  → 返回项完整性（v1.1.4）：每次帧调用的判定项 id 须逐个出现在返回 items 里，缺任一 → 该次 INCOMPLETE
    （缺项清单写进该次结果与 qc-vision-report.json/.md，不静默吞掉）；任一次 INCOMPLETE → vision=INCOMPLETE。
  → 判定收紧（v1.1.5）：必需检查项须逐帧取得纯 PASS 才算过。任一项 FAIL 或存在 defect 级缺陷 →
    整体 FAIL；必需项全部 NA（无可适用帧证）/ 任一项含 UNKNOWN（看不清）帧 /「PASS（含存疑帧）」/「存疑」
    → 整体 INCOMPLETE（不可见、存疑 ≠ 检查过，存疑须人工看 demo 裁决，不许静默 PASS）；
    仅当所有项纯 PASS 且无缺陷 → PASS。时间窗外/不适用的项本就不进聚合，不受影响。
  → 拼图 schema 校验（v1.1.5）：continuity/drift/defects 必须是 list、score 必须是 1~10 的数字，
    缺失/类型错/越界 → 该次 INCOMPLETE（缺哪个键写进 qc-vision-report.json/.md）；summary 缺失不致命
    （报告里注明）。纯 stdlib，不引入第三方依赖。
  → 无视频流 fail-closed（v1.1.6）：纯音频文件不再绕过视频类检查——min_resolution / 镜头切点 /
    冻结段等依赖视频流的检查在无视频流时一律判 FAIL（退出码 1，upscale_allowed=false）；
    仅 duration / audio 两项不依赖视频流、照常判；
  → 无视频流全流程短路（v1.1.6 补丁）：确定性判定打出 FAIL 后，抽帧采样 / 拼图 / 视觉提示词 /
    自动视觉判读等全部依赖视频的阶段直接跳过——FAIL 是决定性的，不得被后续阶段（如
    ffmpeg 对无流文件抽帧报 CalledProcessError）的错误降级为 INCOMPLETE（顶层 FAIL、退出码 1、
    --human-approved 也不放行）；
  → 镜头切点检测补 ffmpeg 退出码检查（v1.1.6）：ffmpeg 非零退出 → RuntimeError → INCOMPLETE
    （退出码 2），杜绝「ffmpeg 挂了 → cuts=[] → expect_cuts=0 误 PASS」；
  → --profiles-dir 可传目录（v1.1.6）：目录自动拼 /.env（此前被当 .env 文件直接 open →
    Linux 抛 IsADirectoryError / Windows 抛 PermissionError → 整个 QC INCOMPLETE）；
  → 视觉提示词题材去硬编码（v1.1.6）：cfg 可选字段 "style_desc"（默认「AI 生成短片」），
    逐帧/拼图 prompt 从配置读取；两处 prompt 显式要求模型以中文回答 verdict 与 issue 描述
    （确凿缺陷关键词 HARD_DEFECT_KEYS 为中文，英文缺陷描述不进关键词匹配）。
  → 路径基准（v1.1.3）：config 里的 video/outdir 相对路径一律相对 config 所在目录解析（不再回退 cwd）。
  → --auto-vision 前置条件（v1.1.7→v1.1.8）：本次抽样须实际产出 ≥1 个可判 item——完全无声明式判定项
    （v1.1.7），或声明了但本次抽样无任何可判 item（declared-but-unjudgeable，v1.1.8），自动判读一律跳过
    （vision=SKIPPED，零调用），不再「空 items 恒 INCOMPLETE」的隐式行为；文档见本节与 README/SKILL Gate D。
  → 异常回包隔离（v1.1.7）：视觉回包非 JSON 对象按调用失败处理（此前 list/str 会带病下流）；回包数组
    字段（items/defects/drift/continuity）非 list 一律按空迭代，不再逐字符/逐键产生垃圾 triage 条目；
    结构不完整的拼图回包直接跳过该回包全部 triage（fail-closed 不变：该次仍 INCOMPLETE）。
  → 帧回包 schema 校验（v1.1.8）：帧调用 items/defects/drift/continuity 字段出现且非 list → 该回包
    跳过 triage、该次 INCOMPLETE，畸形字段原文留痕进报告（此前 defects 为 str 被静默吞掉 = fail-open）。
  → 送审缩放双边约束（v1.1.7）+ 只缩不放大（v1.1.8）：抽帧送审图 scale 两侧均约束到 ≤max_side 且以
    min() 封顶（force_original_aspect_ratio=decrease + 偶数对齐 crop）——竖屏（如 1080×1916）不再原样
    超限送审，小于 max_side 的小图（如 848×480 PNG 帧）不再被放大送审。

qc 配置结构：
{
  "video": "final/demo45-final.mp4",
  "style_desc": "AI 生成短片",          // 可选：视觉提示词里的题材描述（默认「AI 生成短片」，v1.1.6）
  "outdir": "final/build/qc-out",         // 可选，默认 qc-out；CLI --outdir 可覆盖
  "expect": {
    "duration": [44.5, 46.0],          // 秒区间
    "min_resolution": [1900, 1070],    // 宽高下限
    "audio": true
  },
  "content_end": 45.1,                  // 可选：正片结束秒；t ≥ 此值的抽帧视为平台片尾标识卡，缺陷指控降为「待复核」
  "sample_times": [1, 5, 9, 14, 18, 22, 26, 30, 34, 38, 41, 43.5, 44.5],
  "tile_height": 300,                    // 拼图行高（提示：缩略拼图不能下分辨率结论）
  "prop_timeline": [                     // 道具时间线：逐采样帧问「XX 是否在画面」（秒数 = 成片实测，三处同值）
    {"name": "包裹", "absent_before": 16, "present_from": 17.5, "absent_from": 30}
  ],
  "text_window": {"start": 42, "end": 45,
                  "text": "Your end-title slogan / 你的片尾标语"}},
  "extra_checks": [                      // 两种写法（向后兼容）：
    "男孩红书包全程在背",                 //  纯字符串 = 全程适用（每一帧都问）
    {"text": "门口柜台取包裹（非户外）", "start": 17.5, "end": 21.5}   // 时间窗 = 只问窗内帧
  ],
  "intended_effects": ["多重残影", "撕裂云海"],  // 可选：刻意特效声明（v1.3.0：进视觉提示词 + 关键词豁免）
  "cut_windows": [{"start": 19, "end": 38, "max": 0}],  // 可选：按时间窗约束切点数（v1.3.0）
  "scene_threshold": 0.12               // 可选：scene 切点阈值（默认 0.12；CLI --scene-thresh 同义，v1.3.0）
}

判定语义（2026-12-27 返修后）：
- 帧级 verdict 四态：PASS / FAIL / NA（不适用）/ UNKNOWN（看不清）。
  NA = 陈述所指对象不在此帧、或道具应所在位置（手/嘴/背/容器）背对/遮挡/出画无法确认——不可见 ≠ 不存在。
- 项级聚合只看适用帧（PASS/FAIL/UNKNOWN）：有 FAIL → FAIL（无 PASS 时）/ FAIL（部分帧不成立）；
  全 PASS → PASS；含 UNKNOWN → PASS（含存疑帧）/ 存疑；无适用帧 → 不适用（不计入总判定 FAIL，报告单列提醒）。
  项级判定本身不变（v1.1.5）；但整体聚合收紧：非纯 PASS 的项级判定一律 → 整体 INCOMPLETE（见顶部退出码节）。
- 缺陷分诊：模型标 level=defect（确凿：多余肢体/面部崩坏/撕裂/黑屏/大面积水印）计入总判定；level=review 与
  「片尾卡帧」（t ≥ content_end）只列入「待复核」，不计入总判定；纯字符串条目无确凿关键词一律待复核
  （实证：1280px 缩放后 LED 倒计时「3」被判「镜像反写」，2 倍裁切复核为正向）。
- 时窗型陈述只问窗内帧；窗与某拼图时段无交集时，该陈述不进该拼图的提示词。

--auto-vision 的 key 探测顺序（值只进内存，不落日志/报告）：
  env ZAI_API_KEY（+ ZAI_BASE_URL）→ env GLM_API_KEY（+ GLM_BASE_URL）
  → Hermes profile .env 的 GLM_API_KEY/GLM_BASE_URL → ~/secrets/glm-coding-plan.env 的
  GLM_CODING_PLAN_API_KEY/GLM_CODING_PLAN_BASE_URL。探测到的第一组为准。

教训内建（2026-12-27）：
- 全分辨率单帧 + 缩略拼图双出（缩略拼图不能下分辨率结论）；
- 抽帧按配置的采样点，外加衔接点/道具入场离场点自动追加；
- 视觉判读用「中性化措辞」生成提示词（避免内容过滤误拦）；
- 读图模型必须吃图：glm-5.3-flash（glm-5.3 不吃图，400 code 1210）；
- 自动判读只做「逐项帧证」与「崩坏扫描」，不替代人亲读与全片连看。
教训内建（2026-12-27 返修，verifybot t_ed686f66 三项 MAJOR）：
- 视觉模型是思考模型，reasoning_tokens 计入 max_tokens：1500 时拼图推理吃满 1499、content=0 →
  max_tokens 默认 6000（--vision-max-tokens），finish_reason=length 自动 ×2 提额重试一次，报告单列 reasoning_tokens；
- 时窗型陈述不带窗 → 每帧都问 → 不相干帧 FAIL → 整项恒 FAIL（假阳性）→ extra_checks 支持 {text,start,end}，
  聚合区分「不适用 / 不成立」；
- 429 不在重试白名单 → 并发 3 即硬失败 → 429/5xx/超时进白名单（指数退避 ≤3 次），并发默认 2；
- 道具时间线三处口径（模板实例行 / QC 配置 / 正本）必须同值，否则正确帧被判 FAIL（道具 15.5 vs 实测 17.5）。
"""
import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # 支持 python tools/video_qc.py 之外入口
import title_overlay  # noqa: E402  冻结段检测复用其 detect_statics（tools/ 下唯一实现）

DEFAULT_VISION_MODEL = "glm-5.3-flash"
DEFAULT_STYLE_DESC = "AI 生成短片"   # v1.1.6：视觉提示词题材描述走 cfg.style_desc，去题材硬编码
DEFAULT_ZAI_BASE = "https://open.bigmodel.cn/api/paas/v4"
DEFAULT_MAX_TOKENS = 6000     # 思考模型：reasoning 计入 max_tokens（1500 实测被推理吃光）
DEFAULT_WORKERS = 2           # 并发 3 实测触发 HTTP 429
DEFAULT_TIMEOUT = 300         # 提额重试（×2 tokens）需要更长等待
MAX_TRANSPORT_RETRIES = 3     # 429/5xx/超时 的重试次数上限
BACKOFF_BASE_S = 2            # 退避 2, 4, 8 秒（Retry-After 更大则从之，封顶 120s）

VERDICTS = ("PASS", "FAIL", "NA", "UNKNOWN")
_VERDICT_ALIAS = {
    "PASS": "PASS", "YES": "PASS", "TRUE": "PASS", "成立": "PASS",
    "FAIL": "FAIL", "NO": "FAIL", "FALSE": "FAIL", "不成立": "FAIL",
    "NA": "NA", "N/A": "NA", "NOT_APPLICABLE": "NA", "不适用": "NA",
}


def norm_verdict(v):
    """模型 verdict 归一到 PASS/FAIL/NA/UNKNOWN（其余一律 UNKNOWN，不当 PASS）。"""
    s = str(v if v is not None else "").upper().strip().replace("-", "_").replace(" ", "_")
    return _VERDICT_ALIAS.get(s, "UNKNOWN")


def ffprobe(path):
    r = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries",
                        "format=duration,size:stream=width,height,codec_type",
                        "-print_format", "json", path], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        raise SystemExit("ffprobe 探测失败：%s（文件不存在/损坏/ffprobe 不可用）%s"
                         % (path, ("；stderr: " + r.stderr.strip()[:200]) if r.stderr.strip() else ""))
    d = json.loads(r.stdout)
    if "format" not in d:
        raise SystemExit("ffprobe 输出无 format 段（探测失败，文件可能损坏或路径错误）：%s" % path)
    fmt_dur = d["format"].get("duration")
    if fmt_dur is None:   # v1.1.8（与 segment_chain F5 同类对齐）：无 duration 的媒体（PNG 等图片文件）
        raise SystemExit("ffprobe 无 duration（非时间型媒体？PNG 等图片不能作 QC 输入）：%s" % path)   # → rc=2 友好错误
    vids = [s for s in d.get("streams", []) if s.get("codec_type") == "video"]
    auds = [s for s in d.get("streams", []) if s.get("codec_type") == "audio"]
    return {"duration": float(fmt_dur),
            "size_mb": round(int(d["format"]["size"]) / 1048576, 2),
            "video": vids[0] if vids else None, "has_audio": bool(auds)}


# ---------- 视觉 key 探测（值不打印） ----------
def _read_env_file(path):
    """解析 KEY=VALUE 行（忽略注释/export），返回 dict；不存在返回 {}。"""
    out = {}
    if not path or not os.path.exists(path):
        return out
    with open(path, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            m = re.match(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$", ln)
            if m:
                out[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return out


def resolve_vision_cred(profiles_dir=None):
    """返回 (key, base_url, source) ；找不到返回 (None, None, 原因)。key 永不打印。"""
    k = os.environ.get("ZAI_API_KEY")
    if k:
        return k, os.environ.get("ZAI_BASE_URL", DEFAULT_ZAI_BASE), "env ZAI_API_KEY"
    k = os.environ.get("GLM_API_KEY")
    if k:
        return k, os.environ.get("GLM_BASE_URL", DEFAULT_ZAI_BASE), "env GLM_API_KEY"
    home = os.path.expanduser("~")
    roots = []
    if profiles_dir:
        # v1.1.6：入参为目录时自动拼 /.env（此前目录被直接当 .env 打开 → IsADirectoryError → 整个 QC INCOMPLETE）
        p = profiles_dir
        if os.path.isdir(p):
            p = os.path.join(p, ".env")
        roots.append(p)
    hermes_root = os.environ.get("HERMES_HOME") or os.path.join(
        os.environ.get("LOCALAPPDATA", os.path.join(home, "AppData", "Local")), "hermes")
    roots += [os.path.join(hermes_root, "profiles", os.environ.get("HERMES_PROFILE", ""), ".env"),
              os.path.join(hermes_root, ".env")]
    for p in roots:
        env = _read_env_file(p)
        if env.get("GLM_API_KEY"):
            return env["GLM_API_KEY"], env.get("GLM_BASE_URL", DEFAULT_ZAI_BASE), f"{p} GLM_API_KEY"
    env = _read_env_file(os.path.join(home, "secrets", "glm-coding-plan.env"))
    if env.get("GLM_CODING_PLAN_API_KEY"):
        return (env["GLM_CODING_PLAN_API_KEY"], env.get("GLM_CODING_PLAN_BASE_URL", DEFAULT_ZAI_BASE),
                "~/secrets/glm-coding-plan.env GLM_CODING_PLAN_API_KEY")
    return None, None, "未找到 ZAI_API_KEY / GLM_API_KEY / ~/secrets/glm-coding-plan.env"


# ---------- 视觉调用 ----------
def _data_uri(path, max_side):
    """读图 → 缩到 max_side 的 JPEG data URI（ffmpeg 缩放；小图直接 base64）。"""
    ext = os.path.splitext(path)[1].lower()
    probe = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "stream=width,height",
                            "-print_format", "csv=p=0", path], capture_output=True, text=True)
    try:
        w, h = [int(x) for x in probe.stdout.strip().split(",")[:2]]
    except Exception:
        w, h = max_side, max_side
    if max(w, h) > max_side or ext == ".png":
        # v1.1.8：双边约束 + 保比例 + 只缩不放大——min() 封顶使源图 <max_side 时保持原尺寸
        # （v1.1.7 的 1280:1280:force_original_aspect_ratio=decrease 是双向拉伸，PNG 小帧被放大送审：
        #   实测 848x480 → 1280x724，像素 x2.28、字节 x1.73，变糊 + 图像 token 成本 x1.7~2.3）
        r = subprocess.run(["ffmpeg", "-v", "quiet", "-i", path,
                            "-vf", f"scale='min({max_side},iw)':'min({max_side},ih)':force_original_aspect_ratio=decrease,"
                                   f"crop=trunc(iw/2)*2:trunc(ih/2)*2",
                            "-q:v", "3", "-f", "image2pipe", "-vcodec", "mjpeg", "-"],
                           capture_output=True)
        raw = r.stdout
    else:
        raw = open(path, "rb").read()
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii"), len(raw)


def chat_vision(key, base_url, model, prompt, images, timeout=DEFAULT_TIMEOUT, max_tokens=DEFAULT_MAX_TOKENS):
    """GLM 多图对话单次调用；返回 (文本, 错误, 用量信息)。

    info: finish_reason / prompt_tokens / completion_tokens / reasoning_tokens / content_len /
          http_code / retry_after（429 时服务端建议等待秒）。
    """
    content = [{"type": "image_url", "image_url": {"url": u}} for u in images]
    content.append({"type": "text", "text": prompt})
    body = {"model": model, "messages": [{"role": "user", "content": content}],
            "temperature": 0.1, "max_tokens": max_tokens}
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    info = {"max_tokens": max_tokens}
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            d = json.loads(resp.read().decode("utf-8"))
        ch = (d.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        txt = msg.get("content")
        if isinstance(txt, list):  # 个别回包 content 为分段列表
            txt = "".join(str(p.get("text", "")) for p in txt if isinstance(p, dict))
        usage = d.get("usage") or {}
        details = usage.get("completion_tokens_details") or {}
        info.update({
            "finish_reason": ch.get("finish_reason"),
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "reasoning_tokens": details.get("reasoning_tokens"),
            "content_len": len(txt or ""),
            "has_reasoning_content": bool(msg.get("reasoning_content")),
        })
        return txt, None, info
    except urllib.error.HTTPError as e:
        try:
            detail = e.read().decode("utf-8", "ignore")[:400]
        except Exception:
            detail = ""
        ra = None
        try:
            ra = e.headers.get("Retry-After") if e.headers else None
        except Exception:
            ra = None
        info.update({"http_code": e.code, "retry_after": ra})
        return None, f"HTTP {e.code}: {detail}", info
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}: {e}", info


def is_retryable(err, info):
    """429 / 5xx / 超时 / 连接类异常 → 可重试；4xx 其余不重试。"""
    if not err:
        return False
    code = info.get("http_code")
    if code is not None and (code == 429 or 500 <= code < 600):
        return True
    return any(k in err for k in ("HTTP 5", "Timeout", "URLError", "RemoteDisconnected"))


def _backoff_s(n, retry_after):
    """指数退避 2·2^n 秒；服务端 Retry-After 更大则从之；封顶 120s。"""
    wait = BACKOFF_BASE_S * (2 ** n)
    try:
        if retry_after:
            wait = max(wait, float(retry_after))
    except (TypeError, ValueError):
        pass
    return min(wait, 120)


def call_vision_with_retry(key, base_url, model, prompt, images, max_tokens=DEFAULT_MAX_TOKENS,
                           timeout=DEFAULT_TIMEOUT):
    """一次「逻辑调用」：
    ① 传输类错误（429/5xx/超时）指数退避重试，最多 MAX_TRANSPORT_RETRIES 次；
    ② 成功但 finish_reason=length（推理吃满配额）→ max_tokens×2 重试一次。
    返回 (文本, 错误, info)；info 含 attempts 历史、length_retried、transport_retries。
    """
    mt, bumped, transport_tries, attempts = max_tokens, False, 0, []
    while True:
        txt, err, info = chat_vision(key, base_url, model, prompt, images, timeout=timeout, max_tokens=mt)
        attempts.append(dict(info, error=err))
        if err:
            if is_retryable(err, info) and transport_tries < MAX_TRANSPORT_RETRIES:
                time.sleep(_backoff_s(transport_tries, info.get("retry_after")))
                transport_tries += 1
                continue
            break
        if info.get("finish_reason") == "length" and not bumped:
            bumped, mt = True, mt * 2
            continue
        break
    info = dict(attempts[-1])
    info.update({"attempts": attempts, "length_retried": bumped, "transport_retries": transport_tries,
                 "max_tokens_final": mt})
    return txt, err, info


def parse_json_lenient(s):
    if not s:
        return None
    s = s.strip()
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.S)
    i = s.find("{")
    if i < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(s[i:])
        return obj
    except Exception:
        return None


# ---------- 自动判读 ----------
def prop_expectation(pt, t):
    """按时间线返回对该帧的预期：'absent' / 'present' / None（过渡区，不判）。"""
    ab, pf, af = pt.get("absent_before"), pt.get("present_from"), pt.get("absent_from")
    if ab is not None and t < ab:
        return "absent"
    if pf is not None and t < pf:
        return None
    if af is not None and t >= af:
        return "absent"
    if pf is not None and t >= pf:
        return "present"
    return None


def get_extra_specs(cfg):
    """extra_checks 归一化：字符串=全程适用；{text,start,end}=时间窗（只问窗内帧，start/end 可只给一个）。"""
    specs = []
    for i, ex in enumerate(cfg.get("extra_checks", []) or []):
        if isinstance(ex, str) and ex.strip():
            specs.append({"id": f"extra:{i + 1}", "text": ex.strip(), "start": None, "end": None})
        elif isinstance(ex, dict) and str(ex.get("text", "")).strip():
            specs.append({"id": f"extra:{i + 1}", "text": str(ex["text"]).strip(),
                          "start": ex.get("start"), "end": ex.get("end")})
        else:
            raise SystemExit(f"extra_checks[{i}] 格式无效（须为非空字符串或 {{text,start,end}} 对象）：{ex!r}")
    return specs


def validate_declarations(cfg):
    """v1.1.9 M2：cfg 声明项键校验（抽样/提示词构造前统一早失败）。

    此前 prop_timeline 条目缺 name（build_frame_prompt/prompt 行）或 text_window 缺 start/end
    （抽帧采样/提示词构造）会在流程中段裸 KeyError → TOOL ERROR rc=2 但信息只有 'KeyError: name'。
    现在缺键在此处早失败并指出哪条声明缺哪个键，仍走 main() 的 TOOL ERROR 出口（rc=2、无 traceback）。"""
    if not cfg.get("video"):
        raise ValueError("配置缺少必需键 video（视频文件路径）")
    for i, pt in enumerate(cfg.get("prop_timeline", []) or []):
        if not isinstance(pt, dict):
            raise ValueError(f"prop_timeline[{i}] 不是对象: {pt!r}")
        if pt.get("name") is None:
            raise ValueError(f"prop_timeline[{i}] 缺少必需键 name（道具名）: {pt!r}")
    tw = cfg.get("text_window")
    if tw is not None:
        if not isinstance(tw, dict):
            raise ValueError(f"text_window 不是对象: {tw!r}")
        for k in ("start", "end", "text"):
            if tw.get(k) is None:
                raise ValueError(f"text_window 缺少必需键 {k}: {tw!r}")
        for k in ("start", "end"):
            if isinstance(tw[k], bool) or not isinstance(tw[k], (int, float)):
                raise ValueError(f"text_window 的 {k} 必须是数字（秒）: {tw!r}")
    ie = cfg.get("intended_effects")
    if ie is not None:
        if not isinstance(ie, list):
            raise ValueError(f"intended_effects 必须是字符串数组: {ie!r}")
        for i, s in enumerate(ie):
            if not isinstance(s, str) or not s.strip():
                raise ValueError(f"intended_effects[{i}] 必须是非空字符串: {s!r}")
    cw = cfg.get("cut_windows")
    if cw is not None:
        if not isinstance(cw, list):
            raise ValueError(f"cut_windows 必须是对象数组: {cw!r}")
        for i, w in enumerate(cw):
            if not isinstance(w, dict):
                raise ValueError(f"cut_windows[{i}] 不是对象: {w!r}")
            for k in ("start", "end", "max"):
                if w.get(k) is None:
                    raise ValueError(f"cut_windows[{i}] 缺少必需键 {k}: {w!r}")
            for k in ("start", "end"):
                if isinstance(w[k], bool) or not isinstance(w[k], (int, float)):
                    raise ValueError(f"cut_windows[{i}] 的 {k} 必须是数字（秒）: {w!r}")
            if isinstance(w["max"], bool) or not isinstance(w["max"], int) or w["max"] < 0:
                raise ValueError(f"cut_windows[{i}] 的 max 必须是非负整数: {w!r}")
            if w["start"] > w["end"]:
                raise ValueError(f"cut_windows[{i}] start > end: {w!r}")
    st = cfg.get("scene_threshold")
    if st is not None and (isinstance(st, bool) or not isinstance(st, (int, float)) or not 0 < st <= 1):
        raise ValueError(f"scene_threshold 必须是 (0,1] 内的数字: {st!r}")


def in_window(spec, t):
    lo, hi = spec.get("start"), spec.get("end")
    if lo is not None and t < lo - 1e-9:
        return False
    if hi is not None and t > hi + 1e-9:
        return False
    return True


def fmt_window(spec):
    lo, hi = spec.get("start"), spec.get("end")
    if lo is None and hi is None:
        return ""
    return f"（适用时段 {lo if lo is not None else '片头'}–{hi if hi is not None else '片尾'}s）"


# 缺陷分诊：defect = 确凿可见（计入总判定）；review = 待复核（列出不计入）；none = 无
HARD_DEFECT_KEYS = ("多余肢", "多余手", "手指畸形", "面部崩坏", "撕裂", "黑屏", "黑帧", "大面积水印", "六指", "多腿", "重影", "鬼影")
HEDGE_KEYS = ("疑似", "需复核", "建议", "可能", "待确认", "需确认", "需核对", "不确定", "看不清")


def get_intended_effects(cfg):
    """v1.3.0：刻意特效声明（cfg.intended_effects）——进视觉提示词 + 关键词匹配豁免。"""
    out = []
    for s in cfg.get("intended_effects", []) or []:
        s = str(s).strip()
        if s:
            out.append(s)
    return out


def hard_defect_hits(text, intended=()):
    """确凿缺陷关键词命中（v1.3.0 刻意特效豁免版）：
    返回「至少有一处出现落在刻意特效短语跨度之外」的 HARD_DEFECT_KEYS——
    落在跨度内的命中（如「撕裂云海」里的「撕裂」）不计 defect；短语外的同词命中照常计，
    防止一票豁免把真缺陷（刻意残影之外的真画面撕裂）一并放行。"""
    text = str(text)
    spans = []
    for ie in intended:
        i = text.find(ie)
        while i >= 0:
            spans.append((i, i + len(ie)))
            i = text.find(ie, i + len(ie))
    hits = []
    for k in HARD_DEFECT_KEYS:
        i = text.find(k)
        hit_outside = False
        while i >= 0:
            if not any(s <= i and i + len(k) <= e for s, e in spans):
                hit_outside = True
                break
            i = text.find(k, i + 1)
        if hit_outside:
            hits.append(k)
    return hits


def _vision_list(v, dicts_only=False):
    """v1.1.7 异常回包隔离：视觉回包字段必须是 list 才参与迭代；str/dict 等异常形态一律按空处理
    （此前 str 会逐字符、dict 逐键进 triage，产生垃圾条目、存在 INCOMPLETE 误抬 FAIL 路径）。
    v1.1.8 dicts_only：再过滤掉非 dict 元素（如 items 里的裸字符串）——items 的消费方按
    it.get("id") 取键，str 元素会 AttributeError；defects/drift/continuity 的元素合法形态含
    裸字符串（issue_level 按 str 分诊、指控不丢），故该开关只用于 items 消费点，默认不启用。"""
    if not isinstance(v, list):
        return []
    return [x for x in v if isinstance(x, dict)] if dicts_only else v


def is_none_issue(s):
    s = str(s if s is not None else "").strip().lower()
    return (not s) or s.startswith("none") or s in ("无", "[]", "nan")


def issue_level(entry, default, intended=()):
    """缺陷条目分诊：dict 带 level 用之（none/review/defect）；纯字符串按关键词推断，推断不出用 default。
    v1.3.0：确凿关键词匹配走 hard_defect_hits（刻意特效短语跨度内的命中豁免）。"""
    if isinstance(entry, dict):
        lv = str(entry.get("level", "")).strip().lower()
        if lv in ("none", "review", "defect"):
            return lv
        txt = str(entry.get("issue", ""))
    else:
        txt = str(entry)
    if is_none_issue(txt):
        return "none"
    low = txt.lower()
    if any(k in low for k in HEDGE_KEYS):
        return "review"
    if hard_defect_hits(txt, intended):
        return "defect"
    return default


def defect_note(prefix, x, t_default=None):
    t = x.get("t", x.get("pair")) if isinstance(x, dict) else None
    if t is None or str(t).strip() == "":
        t = t_default
    issue = x.get("issue") if isinstance(x, dict) else str(x)
    return {"t": t, "issue": f"{prefix}{str(issue).strip()}"}


def entry_is_tail(x, t_default, content_end):
    """片尾卡帧判定：条目自带 t（秒数或 'a-b' 区间）则其全部数字 ≥ content_end 才算；无 t 用所在调用的 t。"""
    if content_end is None:
        return False
    raw = x.get("t", x.get("pair")) if isinstance(x, dict) else None
    if raw is None or str(raw).strip() == "":
        raw = t_default
    nums = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", str(raw))]
    if not nums:
        return False
    return min(nums) >= content_end


def style_desc(cfg):
    """视觉提示词里的题材描述（cfg 可选字段 style_desc 覆盖，默认「AI 生成短片」；v1.1.6 去硬编码）。"""
    s = str(cfg.get("style_desc") or "").strip()
    return s or DEFAULT_STYLE_DESC


def build_frame_prompt(cfg, t, path):
    items = []
    for pt in cfg.get("prop_timeline", []):
        exp = prop_expectation(pt, t)
        if exp is None:
            continue
        items.append({"id": f"prop:{pt['name']}", "kind": "presence", "target": pt["name"],
                      "expect": exp})
    tw = cfg.get("text_window")
    if tw and tw["start"] <= t <= tw["end"]:
        items.append({"id": "text_window", "kind": "text", "expect": tw["text"]})
    for spec in get_extra_specs(cfg):
        if in_window(spec, t):
            items.append({"id": spec["id"], "kind": "statement", "expect": spec["text"],
                          "start": spec["start"], "end": spec["end"]})
    rules = [
        "你是成片的质检员。下面是一段{}在 t={}s 的一张抽帧（{}）。"
        "只根据画面可见事实作答，不要推测画面外内容。".format(style_desc(cfg), t, os.path.basename(path)),
        "判定项逐条给 verdict：PASS / FAIL / NA / UNKNOWN，并用一句画面依据说明（引用可见物体及其位置）。",
        "NA=不适用：该判定项所指的人/物/场景在此帧根本不在画面中，或道具应所在的位置（手/嘴/背/容器）"
        "背对镜头、被遮挡、出画而无法确认——不可见≠不存在，这种情况答 NA 而不是 FAIL。UNKNOWN=画面看不清。",
        "请用中文回答所有 verdict 与 issue 描述（确凿缺陷关键词按中文匹配，英文缺陷描述不进关键词匹配）。",
    ]
    for it in items:
        if it["kind"] == "presence":
            want = "应当在画面中" if it["expect"] == "present" else "不应当出现"
            if it["expect"] == "present":
                tail = "画面有即 PASS；携带者/容器清晰可见且确实没有该道具才 FAIL；道具应所在位置不可见则 NA；看不清 UNKNOWN。"
            else:
                tail = "画面没有即 PASS；出现即 FAIL；画面主体被遮挡无法判断则 NA；看不清 UNKNOWN。"
            rules.append(f"- [{it['id']}] 道具「{it['target']}」{want}（{it['expect']}）。{tail}")
        elif it["kind"] == "text":
            rules.append(f"- [text_window] 画面上应有文字：「{it['expect']}」。逐字核对：完全一致 PASS；"
                         f"有错字/缺字/乱码 FAIL 并写出实际看到的文字；没有文字 FAIL；看不清 UNKNOWN。")
        else:
            rules.append(f"- [{it['id']}] 陈述「{it['expect']}」{fmt_window(it)}在此帧是否成立："
                         f"成立→PASS；画面明确与陈述矛盾→FAIL；陈述所指对象不在此帧/单帧无法判定→NA；看不清 UNKNOWN。")
    intended = get_intended_effects(cfg)
    if intended:
        rules.append("- 刻意特效声明：以下特效是本片生成 prompt 刻意要求的风格设计，不是缺陷——"
                     "不要把它们本身当作 defect/review 指控（超出刻意形态的伴生崩坏仍照常上报）："
                     + "、".join(intended) + "。")
    rules.append("- [defects] 扫描缺陷并分诊：defect（确凿可见）= 多余肢体/多余手、手指畸形、面部崩坏、画面撕裂、整帧黑屏、覆盖画面的大面积水印；"
                 "review（待复核）= 小字乱码、疑似水印、局部异常等单帧不能确定的。没有写 []。"
                 "defects 单独放 \"defects\" 数组，不要放进 items。")
    rules.append('只输出 JSON，格式：{"frame": "%ss", "items": [{"id": "...", "verdict": "PASS|FAIL|NA|UNKNOWN", '
                 '"note": "..."}], "defects": [{"level": "defect|review", "issue": "..."}]}' % t)
    return "\n".join(rules), items


def build_tile_prompt(cfg, times):
    rules = [
        "你是成片的质检员。下面是一段{}的 {} 张连续抽帧拼成的横向拼图，"
        "从左到右对应秒数：{}。只根据可见事实作答。".format(
            style_desc(cfg), len(times), ", ".join(f"{t}s" for t in times)),
        "相邻帧间隔数秒，帧间的过渡动作不在拼图里——「抽帧中未见过渡证据」本身不是缺陷，最多标 review。",
        "逐对比较相邻帧并分诊（level）：",
        "① continuity 场景衔接：场景突换的帧对标 review（由人复核原片转场方式）；同一场景连续运镜标 none。",
        "② drift 角色/道具漂移：携带者或道具应所在位置（手/嘴/背/容器）清晰可见却缺失、或凭空出现 = defect；"
        "设计性变化（如灯光变色带动体色）或不确定 = review；道具应所在位置背对/遮挡/出画不可见 = none（不可见≠不存在）。",
        "③ defects 画面崩坏：肢体崩坏/多余手/撕裂/覆盖画面的大面积水印 = defect；缩略图上看不清的小字/细节最多 review。",
        "拼图每格很小，口中小食物等小道具在拼图上看不清属正常，不要因此标漂移——标 none 并注明「拼图分辨率不足，以单帧为准」。",
        "issue 只写画面事实，不要复述分诊规则。",
        "请用中文回答所有 verdict 与 issue 描述（确凿缺陷关键词按中文匹配，英文缺陷描述不进关键词匹配）。",
        '只输出 JSON：{"continuity": [{"pair": "t1-t2", "level": "none|review|defect", "issue": "none 或描述"}], '
        '"drift": [{"t": "s", "level": "none|review|defect", "issue": "none 或描述"}], '
        '"defects": [{"t": "s", "level": "defect|review", "issue": "..."}], '
        '"score": 1到10的整数, "summary": "一句话总评"}',
    ]
    intended = get_intended_effects(cfg)
    if intended:
        rules.append("刻意特效声明：以下特效是本片生成 prompt 刻意要求的风格设计，不是缺陷——"
                     "不要把它们本身当作 defect/review 指控（超出刻意形态的伴生崩坏仍照常分诊）："
                     + "、".join(intended) + "。")
    for pt in cfg.get("prop_timeline", []):
        rules.append(f"- 道具「{pt['name']}」时间线：{pt.get('absent_before')}s 前不应出现；"
                     f"{pt.get('present_from')}s 起应在画面；{pt.get('absent_from')}s 后应消失。")
    t_lo, t_hi = min(times), max(times)
    for spec in get_extra_specs(cfg):
        lo = spec["start"] if spec["start"] is not None else t_lo
        hi = spec["end"] if spec["end"] is not None else t_hi
        if lo > t_hi + 1e-9 or hi < t_lo - 1e-9:  # 窗与拼图时段无交集 → 不问
            continue
        rules.append(f"- 陈述「{spec['text']}」{fmt_window(spec)}：只在该时段对应的帧之间判断是否成立，"
                     f"写入 drift（level=none 表示成立或不适用）。")
    return "\n".join(rules)


def aggregate_verdicts(vs):
    """项级聚合：NA（不适用）不参与判定；适用帧有 FAIL → FAIL。返回 (verdict, counts)。"""
    counts = {v: 0 for v in VERDICTS}
    for v in vs:
        counts[v] += 1
    n_app = counts["PASS"] + counts["FAIL"] + counts["UNKNOWN"]
    if n_app == 0:
        return "不适用", counts
    if counts["FAIL"]:
        return ("FAIL" if counts["PASS"] == 0 else "FAIL（部分帧不成立）"), counts
    if counts["PASS"] == 0:
        return "存疑", counts
    return ("PASS" if counts["UNKNOWN"] == 0 else "PASS（含存疑帧）"), counts


def run_auto_vision(cfg, frames, tiles, key, base_url, model, workers, max_side, outdir,
                    max_tokens=DEFAULT_MAX_TOKENS, timeout=DEFAULT_TIMEOUT):
    """逐帧 + 逐拼图调用视觉模型，返回 (report_dict, error_list)。"""
    errors = []
    jobs = []
    for t, fp in frames:
        prompt, items = build_frame_prompt(cfg, t, fp)
        jobs.append(("frame", t, fp, prompt, items))
    for tile_path, times in tiles:
        jobs.append(("tile", times[-1], tile_path, build_tile_prompt(cfg, times), None))

    results = {}

    def work(job):
        kind, t, path, prompt, items = job
        try:
            uri, nbytes = _data_uri(path, max_side)
        except Exception as e:  # noqa: BLE001
            return job, None, f"图片读取失败 {type(e).__name__}: {e}", {}
        txt, err, info = call_vision_with_retry(key, base_url, model, prompt, [uri], max_tokens, timeout)
        return job, txt, err, info

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        futs = [ex.submit(work, j) for j in jobs]
        for n, fut in enumerate(as_completed(futs), 1):
            job, txt, err, info = fut.result()
            kind, t, path, prompt, items = job
            key_name = f"{kind}@{t}"
            usage = {k: info.get(k) for k in ("finish_reason", "prompt_tokens", "completion_tokens", "reasoning_tokens",
                                               "content_len", "length_retried", "transport_retries",
                                               "max_tokens", "max_tokens_final")}
            if err:
                errors.append(f"{key_name}: {err}")
                results[key_name] = {"kind": kind, "t": t, "frame": path, "ok": False, "error": err, "usage": usage}
                print(f"  [vision] {key_name} 失败：{err[:120]}")
                continue
            data = parse_json_lenient(txt)
            if not isinstance(data, dict):   # v1.1.7 异常回包隔离：非 JSON 对象按失败处理（不带病下流）
                msg = (f"输出非 JSON 对象（finish={usage['finish_reason']}, reasoning_tokens={usage['reasoning_tokens']}, "
                       f"content_len={usage['content_len']}, 提额重试={usage['length_retried']}）")
                errors.append(f"{key_name}: {msg}")
                results[key_name] = {"kind": kind, "t": t, "frame": path, "ok": False, "error": msg,
                                     "raw": (txt or "")[:800], "usage": usage}
                print(f"  [vision] {key_name} {msg}")
                continue
            results[key_name] = {"kind": kind, "t": t, "frame": path, "ok": True, "data": data, "usage": usage}
            # v1.1.4 返回项完整性：该次调用预期判定的 id 必须逐个出现在返回里，缺任一 → 该次 INCOMPLETE（不静默吞掉）
            if kind == "frame" and items:
                expected_ids = {str(i["id"]) for i in items}
                returned_ids = {str(it.get("id")) for it in _vision_list(data.get("items"), dicts_only=True)}
                missing = sorted(expected_ids - returned_ids)
                if missing:
                    results[key_name]["missing_items"] = missing
                    print(f"  [vision] {key_name} 返回缺项 {missing} → 该次 INCOMPLETE（fail-closed）")
            extra = ""
            if usage["length_retried"] or usage["transport_retries"]:
                extra = f"（提额重试={usage['length_retried']}, 传输重试={usage['transport_retries']}）"
            print(f"  [vision] {key_name} OK ({n}/{len(jobs)}) reasoning={usage['reasoning_tokens']} "
                  f"content={usage['content_len']}{extra}")

    content_end = cfg.get("content_end")
    intended = get_intended_effects(cfg)   # v1.3.0 刻意特效声明：进分诊豁免

    # 缺陷分诊：defect 计入总判定；review 只列出不计入；片尾卡帧（t ≥ content_end）一律降为 review
    defects, review = [], []

    def triage(x, prefix, r, default):
        if is_none_issue(x.get("issue") if isinstance(x, dict) else x):
            return
        lv = issue_level(x, default, intended)
        if lv == "none":
            return
        tail = entry_is_tail(x, r["t"], content_end)
        note = defect_note(("片尾卡帧·" if tail else "") + prefix, x, r["t"])
        note["frame"] = r["frame"]
        (review if (lv == "review" or tail) else defects).append(note)

    def _tile_schema_issues(d):
        """v1.1.5 拼图调用 schema 校验：continuity/drift/defects 必须是 list、score 必须是 1~10 的
        数字；返回缺失/类型错/越界的键清单（空 = 结构完整）。只返回 {"score":9,"summary":...} 的
        「裸分」回包说明拼图连看检查根本没执行，不得当成功。summary 缺失不致命（另行注明）。"""
        if not isinstance(d, dict):
            return ["<非 JSON 对象>"]
        issues = [k for k in ("continuity", "drift", "defects") if not isinstance(d.get(k), list)]
        sc = d.get("score")
        if not (isinstance(sc, (int, float)) and not isinstance(sc, bool) and 1 <= sc <= 10):
            issues.append("score")
        return issues

    def _frame_schema_issues(d):
        """v1.1.8 帧回包 schema 校验（对齐 tile 的 _tile_schema_issues）：items/defects/drift/
        continuity 字段出现且非 list → 判缺。defects 等键缺失不致命（prompt 允许「没有写 []」）。
        此前 defects 为 str 时被 _vision_list 按空处理静默吞掉：{"items":[...],"defects":"多余手指
        畸形"} → review=0 顶层仍 PASS，畸形指控无痕丢失（比旧版更隐蔽的 fail-open）。"""
        if not isinstance(d, dict):
            return ["<非 JSON 对象>"]
        return [k for k in ("items", "defects", "drift", "continuity")
                if k in d and not isinstance(d[k], list)]

    tile_schema_map = {}       # v1.1.5：拼图调用名 → 缺失/越界键清单
    n_tile_schema_incomplete = 0
    tile_summary_missing = []  # summary 缺失（不致命，报告注明）
    frame_schema_map = {}      # v1.1.8：帧调用名 → 类型畸形键清单
    frame_schema_raw = {}      # v1.1.8：帧调用名 → 畸形字段原文（截 200 字，留痕进报告，不无声丢弃）
    n_frame_schema_incomplete = 0
    for key_name, r in results.items():
        if not r.get("ok"):
            continue
        d = r["data"]
        if r["kind"] == "tile":
            issues = _tile_schema_issues(d)
            if issues:
                r["tile_schema_missing"] = issues
                tile_schema_map[key_name] = issues
                n_tile_schema_incomplete += 1
                print(f"  [vision] {key_name} 拼图返回缺/越界 {issues} → 该次 INCOMPLETE（fail-closed）")
                continue   # v1.1.7 异常回包隔离：结构不完整的拼图回包不再进任何 triage（defects/drift/continuity 若为 str/dict 会逐字符/逐键产生垃圾条目）
            if not str(d.get("summary") or "").strip():
                r["tile_summary_missing"] = True
                tile_summary_missing.append(key_name)
        if r["kind"] == "frame":
            issues = _frame_schema_issues(d)
            if issues:
                r["frame_schema_missing"] = issues
                frame_schema_map[key_name] = issues
                frame_schema_raw[key_name] = {k: str(d.get(k))[:200] for k in issues}
                n_frame_schema_incomplete += 1
                print(f"  [vision] {key_name} 帧回包结构不完整 {issues} → 该次 INCOMPLETE（fail-closed，畸形原文留痕进报告）")
                continue   # v1.1.8：结构不完整的帧回包不进 triage——畸形 defects 若被静默吞掉即 fail-open
            for x in _vision_list(d.get("defects")):
                triage(x, "", r, "review")      # 单帧：无确凿关键词的指控一律待复核（缩放后小字易误判）
        else:
            for x in _vision_list(d.get("defects")):
                triage(x, "", r, "review")
            for x in _vision_list(d.get("drift")):
                triage(x, "漂移：", r, "review")   # 拼图缩略：非确凿的漂移指控待复核
            for x in _vision_list(d.get("continuity")):
                triage(x, "衔接：", r, "review")

    # 汇总逐项判定（模型偶发把 defects 塞进 items，按 id 前缀剔除，走缺陷分诊）
    # v1.1.9 P3-A：聚合挪到 schema 校验循环之后——被判「结构不完整」（frame_schema_missing）的
    # 帧回包其 items 不进 items→summary 聚合（已判不可信的回包零证据效力，与 tile 侧
    # tiles_summary 排除 tile_schema_missing 同口径）；n_frame_schema_incomplete 强制
    # vision=INCOMPLETE、frame_schema_raw 留痕均保持不变（fail-closed 不回退）。
    items = {}
    for key_name, r in results.items():
        if r["kind"] != "frame" or not r.get("ok"):
            continue
        if r.get("frame_schema_missing"):
            continue   # v1.1.9：结构不完整回包的逐项判定不进聚合
        for it in _vision_list(r["data"].get("items"), dicts_only=True):
            iid = str(it.get("id", "?"))
            if iid.lower().startswith("defect"):
                continue
            items.setdefault(iid, []).append(
                {"t": r["t"], "frame": r["frame"], "verdict": norm_verdict(it.get("verdict")),
                 "note": str(it.get("note", ""))[:300]})
    summary = {}
    for iid, ev in items.items():
        verdict, counts = aggregate_verdicts([e["verdict"] for e in ev])
        summary[iid] = {"verdict": verdict, "counts": counts, "evidence": ev}
    tiles_summary = [{"tile": r["frame"], "t": r["t"], "score": r["data"].get("score"),
                      "summary": r["data"].get("summary")} for r in results.values()
                     if r["kind"] == "tile" and r.get("ok")
                     and not r.get("tile_schema_missing")]
    scores = [t["score"] for t in tiles_summary if isinstance(t["score"], (int, float))]
    n_fail = sum(1 for s in summary.values() if s["verdict"].startswith("FAIL"))
    n_na = sum(1 for s in summary.values() if s["verdict"] == "不适用")
    n_pass = sum(1 for s in summary.values() if s["verdict"].startswith("PASS"))
    # v1.1.5 判定收紧：必需项必须纯 PASS——「PASS（含存疑帧）」「存疑」「不适用」（全 NA，未取得
    # 帧证）不再并入 PASS，属证据不完整 → INCOMPLETE；FAIL/defect 仍最优先；无可判项也 INCOMPLETE。
    overall = ("FAIL" if n_fail or defects
               else ("PASS" if summary and all(s["verdict"] == "PASS"
                                               for s in summary.values())
                     else "INCOMPLETE"))
    tokens = {"prompt_tokens": 0, "completion_tokens": 0, "reasoning_tokens": 0, "calls_with_usage": 0}
    for r in results.values():
        u = r.get("usage") or {}
        if u.get("completion_tokens") is not None:
            tokens["calls_with_usage"] += 1
            for k in ("prompt_tokens", "completion_tokens", "reasoning_tokens"):
                tokens[k] += int(u.get(k) or 0)
    missing_map = {k: r["missing_items"] for k, r in results.items() if r.get("missing_items")}
    n_missing = sum(len(v) for v in missing_map.values())
    report = {"video": cfg["video"], "model": model, "max_tokens": max_tokens, "workers": workers,
              "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
              "frames": len(frames), "n_tiles": len(tiles), "content_end": content_end,
              "calls_ok": sum(1 for r in results.values() if r.get("ok")),
              "calls_fail": len(errors), "items": summary, "n_items_fail": n_fail, "n_items_na": n_na,
              "defects": defects, "review": review,
              "tiles": tiles_summary, "tile_schema": tile_schema_map,
              "n_tile_schema_incomplete": n_tile_schema_incomplete,
              "tile_summary_missing": tile_summary_missing,
              "frame_schema": frame_schema_map, "frame_schema_raw": frame_schema_raw,
              "n_frame_schema_incomplete": n_frame_schema_incomplete,
              "score_min": min(scores) if scores else None, "score_avg": round(sum(scores) / len(scores), 1) if scores else None,
              "tokens": tokens, "overall": overall, "errors": errors, "raw": results,
              "missing_items": missing_map, "n_missing_items": n_missing}
    return report, errors


def write_report_md(report, det_lines, outdir, cred_source, cfg):
    spec_by_id = {s["id"]: s for s in get_extra_specs(cfg)}
    tk = report["tokens"]
    L = [f"# QC 自动判读报告 — {report['video']}", "",
         f"- 模型：{report['model']}（key 来源：{cred_source}）· max_tokens {report['max_tokens']} · 并发 {report['workers']}"
         f" · 生成 {report['generated']}",
         f"- 调用：{report['calls_ok']} 成功 / {report['calls_fail']} 失败；帧 {report['frames']}，拼图 {report['n_tiles']}"
         f" · token 合计（{tk['calls_with_usage']} 次有用量回执）：prompt {tk['prompt_tokens']} / completion "
         f"{tk['completion_tokens']} / **reasoning {tk['reasoning_tokens']}**",
         f"- **总判定：{report['overall']}**　逐项 FAIL：{report['n_items_fail']}　不适用：{report['n_items_na']}　"
         f"确凿缺陷：{len(report['defects'])}　待复核：{len(report['review'])}　缺项：{report.get('n_missing_items', 0)}"
         f"　拼图结构不完整：{report.get('n_tile_schema_incomplete', 0)}"
         f"　帧结构不完整：{report.get('n_frame_schema_incomplete', 0)}"
         f"　拼图评分 min/avg：{report['score_min']} / {report['score_avg']}",
         "", "## 确定性项", ""]
    L += [f"- [{'PASS' if ok else 'FAIL'}] {n}" for n, ok in det_lines]
    L += ["", "## 逐项判定（视觉）", "",
          "帧证分布 = 各帧 verdict 计数（PASS / FAIL / NA 不适用 / UNKNOWN 看不清）；项级判定只看适用帧，NA 不计入。", "",
          "| 项 | 判定 | 帧证分布 | 证据帧与判读 |", "|---|---|---|---|"]
    order = {"FAIL": 0, "UNKNOWN": 1, "PASS": 2, "NA": 3}
    for iid, s in report["items"].items():
        c = s["counts"]
        dist = " ".join(f"{k} {c[k]}" for k in VERDICTS if c[k]) or "—"
        ev_sorted = sorted(s["evidence"], key=lambda e: (order[e["verdict"]], e["t"]))
        shown = [e for e in ev_sorted if e["verdict"] != "NA"][:8] + [e for e in ev_sorted if e["verdict"] == "NA"][:2]
        shown = sorted(shown, key=lambda e: e["t"])
        ev = "; ".join(f"t{e['t']}s {e['verdict']}: {e['note'][:60]}" for e in shown)
        frames = ", ".join(sorted({os.path.basename(e["frame"]) for e in s["evidence"]}))
        win = fmt_window(spec_by_id[iid]) if iid in spec_by_id else ""
        L.append(f"| {iid}{win} | **{s['verdict']}** | {dist} | {frames}<br>{ev} |")
    if not report["items"]:
        L.append("| （无可判项：配置缺 prop_timeline/text_window/extra_checks，或帧全在过渡区） | — | — | — |")
    if report["n_items_na"]:
        L += ["", f"> ⚠ {report['n_items_na']} 项判定为「不适用」：所有被问帧均答 NA（陈述所指对象不在帧内 / 道具应所在位置不可见 / "
                   "单帧无法判定），**未取得帧证**，不计入 FAIL，但整体判 INCOMPLETE（v1.1.5：不可见 ≠ 检查过）；"
                   "时窗型/转场型陈述请看下文「拼图连看」或人工复核。"]
    def tl(d):
        return str(d["t"]).strip().lstrip("tT").rstrip("sS") if d.get("t") is not None else "—"   # 模型偶发写成 "t18s"
    L += ["", "## 缺陷扫描（确凿，计入总判定）", ""]
    L += [f"- t{tl(d)}s [{os.path.basename(d['frame'])}] {d['issue']}" for d in report["defects"]] or ["- 无"]
    L += ["", f"## 待复核（不计入总判定，{len(report['review'])} 条）", "",
          "> 模型单帧/缩略拼图不能确证的指控（小字乱码、疑似水印、场景切换方式、设计性变化等）；"
          "「片尾卡帧·」= t ≥ content_end 的平台片尾标识卡帧。需人亲读原片后定性。"]
    L += [f"- t{tl(d)}s [{os.path.basename(d['frame'])}] {d['issue']}" for d in report["review"]] or ["- 无"]
    L += ["", "## 拼图连看（叙事/漂移/衔接）", ""]
    L += [f"- {os.path.basename(t['tile'])}（至 t{t['t']}s）评分 {t['score']}：{t['summary']}" for t in report["tiles"]] or ["- 无"]
    L += ["", "## 调用明细（token 用量）", "",
          "| 调用 | 结果 | finish | prompt | completion | reasoning | 正文字数 | 提额重试 | 传输重试 |", "|---|---|---|---|---|---|---|---|---|"]
    for key_name, r in sorted(report["raw"].items(), key=lambda kv: (kv[1]["kind"], kv[1]["t"])):
        u = r.get("usage") or {}
        L.append(f"| {key_name} | {'OK' if r.get('ok') else '失败'} | {u.get('finish_reason') or '—'} | "
                 f"{u.get('prompt_tokens') if u.get('prompt_tokens') is not None else '—'} | "
                 f"{u.get('completion_tokens') if u.get('completion_tokens') is not None else '—'} | "
                 f"**{u.get('reasoning_tokens') if u.get('reasoning_tokens') is not None else '—'}** | "
                 f"{u.get('content_len') if u.get('content_len') is not None else '—'} | "
                 f"{'是' if u.get('length_retried') else '否'} | {u.get('transport_retries') or 0} |")
    L += ["", "## 调用错误", ""] + ([f"- {e}" for e in report["errors"]] or ["- 无"])
    L += ["", "## 返回项完整性（v1.1.4：缺项 → vision=INCOMPLETE）", ""]
    if report.get("missing_items"):
        L += [f"- {k} 缺 {len(v)} 项：{', '.join(v)}" for k, v in report["missing_items"].items()]
    else:
        L.append("- 无缺项：各次调用的判定项 id 与预期一致。")
    L += ["", "## 拼图返回完整性（v1.1.5：缺数组/score 越界 → vision=INCOMPLETE）", ""]
    if report.get("tile_schema"):
        L += [f"- {k} 缺失/越界：{', '.join(v)}" for k, v in report["tile_schema"].items()]
    else:
        L.append("- 无结构问题：各次拼图调用均含 continuity/drift/defects 数组与 1~10 的 score。")
    if report.get("tile_summary_missing"):
        L.append(f"- 注：{', '.join(report['tile_summary_missing'])} 未返回 summary（不致命，拼图连看照常计入）。")
    L += ["", "## 帧回包完整性（v1.1.8：items/defects/drift/continuity 非 list → vision=INCOMPLETE，畸形原文留痕）", ""]
    if report.get("frame_schema"):
        for k, v in report["frame_schema"].items():
            raws = report.get("frame_schema_raw", {}).get(k, {})
            preview = "；".join(f"{kk}=「{vv}」" for kk, vv in raws.items()) or "—"
            L.append(f"- {k} 字段类型畸形（非数组）：{', '.join(v)}　畸形原文：{preview}")
    else:
        L.append("- 无结构问题：各次帧调用的 items/defects/drift/continuity 均为数组。")
    L += ["", "> 自动判读只做逐项帧证与崩坏扫描；QC 硬门仍含「人亲读全分辨率帧」与「全片连看」."]
    p = os.path.join(outdir, "qc-vision-report.md")
    open(p, "w", encoding="utf-8").write("\n".join(L))
    return p


def _emit_verdict(outdir, verdict):
    """写 outdir/qc-verdict.json 并在 stdout 末行打印同内容；outdir 未知（配置早失败）时只打印。"""
    if outdir:
        try:
            os.makedirs(outdir, exist_ok=True)
            p = os.path.join(outdir, "qc-verdict.json")
            json.dump(verdict, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("verdict:", p)
        except Exception as e:  # noqa: BLE001  写不进报告不能吞掉判定本身
            print("verdict write failed:", e, file=sys.stderr)
    print(json.dumps(verdict, ensure_ascii=False))


def _qc_run(cfg_path, args, ctx):
    """执行完整 QC，返回 (deterministic, vision) 两档状态；ctx["outdir"] 供失败路径回写 verdict。"""
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    get_extra_specs(cfg)  # 配置格式早失败（避免抽帧/调用后才报错）
    validate_declarations(cfg)   # v1.1.9 M2：声明项缺键早失败（明确报错，不裸 KeyError）
    v = cfg["video"]
    base = os.path.dirname(os.path.abspath(cfg_path))
    if not os.path.isabs(v):
        v = os.path.join(base, v)   # v1.1.3 路径基准统一：相对路径一律相对 config 所在目录（不再回退 cwd）
    outdir = args.outdir or cfg.get("outdir", "qc-out")
    if not os.path.isabs(outdir):
        outdir = os.path.normpath(os.path.join(base, outdir))   # v1.1.3 路径基准统一：相对 config 所在目录
    os.makedirs(outdir, exist_ok=True)
    ctx["outdir"] = outdir
    info = ffprobe(v)
    print(f"video: {v} | {info['duration']}s | {info['size_mb']}MB")

    det = []
    vision_status = "SKIPPED"   # 未要求 --auto-vision / 无 key → SKIPPED（fail-closed：不许升档）
    exp = cfg.get("expect", {})
    has_video = bool(info["video"])   # v1.1.6：依赖视频流的检查在无视频流时一律 FAIL，不再静默跳过
    if "duration" in exp:   # 时长取自 format 段，纯音频文件也有 → 不依赖视频流，照常判
        lo, hi = exp["duration"]
        ok = lo <= info["duration"] <= hi
        det.append((f"时长 {info['duration']}s ∈ [{lo},{hi}]", ok))
    if "min_resolution" in exp:
        if not has_video:
            det.append(("无视频流（纯音频文件）→ 分辨率检查 FAIL", False))
        else:
            mw, mh = exp["min_resolution"]
            w, h = info["video"].get("width", 0), info["video"].get("height", 0)
            det.append((f"分辨率 {w}x{h} ≥ {mw}x{mh}", w >= mw and h >= mh))
    if exp.get("audio"):
        det.append((f"音轨在位（has_audio={info['has_audio']}）", info["has_audio"]))
    # 镜头切换检测（确定性，依赖视频流）：scene 阈值可配置（--scene-thresh / cfg scene_threshold，
    # 默认 0.12），报告切点；expect_cuts=0（单镜头连续）时切点即 FAIL；
    # v1.3.0 实测：泼墨类特效片 scene 指标饱和、阈值单轴无解（见文件头 v1.3.0 节）——
    # 特效片单镜头判定以 cut_windows 时间窗约束 + 人工全片连看为准；
    # v1.1.6：ffmpeg 非零退出 → RuntimeError（走 INCOMPLETE 路径），杜绝「ffmpeg 挂了 → cuts=[] → 误 PASS」
    import re as _re
    expect = cfg.get("expect_cuts")
    if not has_video:
        det.append(("无视频流（纯音频文件）→ 镜头切点检测 FAIL", False))
    else:
        scene_th = getattr(args, "scene_thresh", None)   # getattr：兼容进程内调用方手搭的 Namespace（smoke _qc_args）
        if scene_th is None:
            scene_th = cfg.get("scene_threshold", 0.12)
        _r = subprocess.run(["ffmpeg", "-i", v, "-vf",
                             "select='gt(scene,%s)',showinfo" % scene_th, "-f", "null", "-"],
                            capture_output=True, text=True)
        if _r.returncode != 0:
            raise RuntimeError("镜头切点检测失败（ffmpeg 退出码 %s）：%s"
                               % (_r.returncode, _r.stderr.strip()[:200]))
        cuts = sorted(set(round(float(x), 2) for x in _re.findall(r"pts_time:([0-9.]+)", _r.stderr)))
        if expect is None:
            det.append((f"镜头切点 {len(cuts)} 处 {cuts}（未设 expect_cuts，仅报告）", True))
        else:
            det.append((f"镜头切点 {len(cuts)} 处 {cuts}，预期 ≤{expect}", len(cuts) <= expect))
        for wi, w in enumerate(cfg.get("cut_windows", []) or []):   # v1.3.0：按时间窗约束（「仅第三章单镜头」类声明）
            cnt = sum(1 for c in cuts if w["start"] - 1e-9 <= c <= w["end"] + 1e-9)
            det.append(("切点窗口 %d [%s, %s]s 检出 %d 处，预期 ≤%s"
                        % (wi + 1, w["start"], w["end"], cnt, w["max"]), cnt <= w["max"]))
    # 冻结段检测（确定性，依赖视频流）：帧差定位静止段，复用 title_overlay 的同一份实现；默认仅报告
    if not args.no_freeze:
        if not has_video:
            det.append(("无视频流（纯音频文件）→ 冻结段检测 FAIL", False))
        else:
            statics, _ = title_overlay.detect_statics(v, fps=args.freeze_fps,
                                                      thresh=args.freeze_thresh,
                                                      min_dur=args.freeze_min_dur)
            expect_f = cfg.get("expect_freezes")
            suffix = "" if expect_f is not None else "（未设 expect_freezes，仅报告）"   # v1.1.6 条件化
            det.append((f"冻结段 {len(statics)} 处 {[(s['start'], s['end']) for s in statics]}{suffix}",
                        True))
            if expect_f is not None:
                det.append((f"冻结段 {len(statics)} 处，预期 ≤{expect_f}", len(statics) <= expect_f))
            freezes_path = os.path.join(outdir, "qc-freezes.json")
            json.dump({"video": os.path.basename(v), "duration": info["duration"],
                       "fps_probe": args.freeze_fps, "thresh": args.freeze_thresh, "statics": statics},
                      open(freezes_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("freeze report:", freezes_path)
    for name, ok in det:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")

    # v1.1.6 补丁：确定性判定先行收口——无视频流（纯音频文件）时 FAIL 是决定性的，
    # 短路抽帧采样 / 拼图 / 视觉提示词 / 自动视觉判读等全部依赖视频的阶段，
    # 不让抽帧阶段的 ffmpeg 错误（CalledProcessError）把 FAIL 降级为 INCOMPLETE
    fails = [n for n, ok in det if not ok]
    det_status = "FAIL" if fails else "PASS"
    print("DETERMINISTIC:", "ALL PASS" if not fails else f"FAIL -> {fails}")
    if not has_video:
        print("SHORT-CIRCUIT: 无视频流（纯音频文件）→ 跳过抽帧/拼图/视觉阶段，"
              "以已记录的确定性判定收尾（FAIL 保持退出码 1，--human-approved 不放行）")
        return det_status, vision_status

    # 抽帧：全分辨率单帧（分辨率结论用）+ 缩略拼图（叙事连看用）
    times = sorted(set(round(t, 2) for t in cfg.get("sample_times", [])))
    for pt in cfg.get("prop_timeline", []):
        if pt.get("absent_before"): times.append(round(pt["absent_before"] - 1, 2))
        if pt.get("present_from"): times.append(round(pt["present_from"] + 1, 2))
        if pt.get("absent_from"): times.append(round(pt["absent_from"] + 1, 2))
    tw = cfg.get("text_window")
    if tw:
        times += [tw["start"] + 1.5, tw["end"] - 0.3]
    times = sorted(set(round(t, 2) for t in times if 0 <= t <= info["duration"] - 0.2))
    frames = []
    th = cfg.get("tile_height", 300)
    group, gtimes, tiles = [], [], []
    for i, t in enumerate(times):
        fp = os.path.join(outdir, f"f{i:02d}-{t}s.png")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", v,
                        "-frames:v", "1", fp], check=True)
        frames.append((t, fp))
        group.append(fp)
        gtimes.append(t)
        if len(group) == 6 or i == len(times) - 1:
            tile = os.path.join(outdir, f"tile-{int(t)}.jpg")
            if len(group) == 1:  # hstack 至少 2 路：单帧直接缩放输出
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", group[0], "-vf", f"scale=-2:{th}",
                                "-q:v", "3", tile], check=True)
            else:
                ins, lay = [], []
                for j, gp in enumerate(group):
                    ins += ["-i", gp]
                    lay.append(f"[{j}:v]scale=-2:{th}[c{j}]")
                fc = ";".join(lay) + ";" + "".join(f"[c{j}]" for j in range(len(group))) + \
                     f"hstack=inputs={len(group)}"
                subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins +
                               ["-filter_complex", fc, tile], check=True)
            tiles.append((tile, list(gtimes)))
            print("tile:", tile, f"({len(group)} 帧)")
            group, gtimes = [], []

    # 生成 zai_vision 提示词（中性化措辞 + 逐帧问题）
    lines = [f"这是视频的 {len(frames)} 张全分辨率/拼图抽帧（标注秒数）。请逐帧中性化判读："]
    for pt in cfg.get("prop_timeline", []):
        lines.append(f"- 道具「{pt['name']}」：{pt.get('absent_before')}s 前不应出现；"
                     f"{pt.get('present_from')}s 起应在画面；{pt.get('absent_from')}s 后应消失。逐帧核对是否严格执行。")
    if tw:
        lines.append(f"- {tw['start']}–{tw['end']}s 蓝天/收尾画面上是否浮现文字：{tw['text']}（逐字核对无错字）。")
    for spec in get_extra_specs(cfg):
        lines.append(f"- {spec['text']}{fmt_window(spec)}")
    intended = get_intended_effects(cfg)
    if intended:
        lines.append("- 刻意特效（生成 prompt 刻意要求的风格设计，判读缺陷时豁免）：" + "、".join(intended))
    lines.append("- 有无肢体崩坏/多余肢体/文字水印/背景突换。逐帧给结论，最后总评 1–10 分。")
    prompt_path = os.path.join(outdir, "qc-prompt.md")
    open(prompt_path, "w", encoding="utf-8").write("\n".join(lines))
    print("zai_vision prompt:", prompt_path)

    # fails / det_status 已在抽帧前收口（v1.1.6 补丁）；此处直接进入自动判读（可选）：
    # 无 key → SKIPPED；调用失败 / 总判定「存疑」→ INCOMPLETE（fail-closed，不再静默放行）
    declared = bool(cfg.get("prop_timeline") or cfg.get("text_window") or get_extra_specs(cfg))
    # v1.1.8 前置条件 = 「本次抽样实际产出 ≥1 个可判 item」，不再只判「配置有声明」：
    # declared-but-unjudgeable（本次抽样无任何可判 item：sample_times 为空、声明项时刻超界/
    # 无适用帧 → items=[] → 恒 INCOMPLETE，
    # verifybot 四例实测 rc=2）与无声明同走 SKIPPED 零调用，与 --human-approved 放行路径一致。
    judgeable = declared and any(build_frame_prompt(cfg, t, "")[1] for t in times)
    if args.auto_vision and not judgeable:
        why = ("配置无 prop_timeline / text_window / extra_checks" if not declared
               else "判定项有声明但本次抽样无任何可判 item（含 sample_times 为空、声明项时刻超界等，声明≠本次可判）")
        print(f"AUTO-VISION: 跳过（v1.1.8）——{why}，"
              "自动判读没有可判定项 → vision=SKIPPED（零调用）；缺陷扫描请人工按 prompt 判读，"
              "或补判定项/调整 sample_times 使判定项落在抽样窗内后再用 --auto-vision")
    elif args.auto_vision:
        key, base_url, src = resolve_vision_cred(args.profiles_dir)
        if not key:
            print(f"AUTO-VISION: 跳过（{src}）→ vision=SKIPPED，未 --human-approved 则顶层 INCOMPLETE；"
                  f"请用 mcp__zai_vision 或人工按 {prompt_path} 判读")
        else:
            print(f"AUTO-VISION: key 来源 {src} | 模型 {args.vision_model} | max_tokens {args.vision_max_tokens} "
                  f"| 并发 {args.vision_workers} | 超时 {args.vision_timeout}s")
            report, errors = run_auto_vision(cfg, frames, tiles if not args.no_tile_vision else [], key, base_url,
                                             args.vision_model, args.vision_workers, args.vision_max_side, outdir,
                                             args.vision_max_tokens, args.vision_timeout)
            jp = os.path.join(outdir, "qc-vision-report.json")
            json.dump(report, open(jp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            mp = write_report_md(report, det, outdir, src, cfg)
            print(f"VISION: {report['overall']} | 逐项 FAIL {report['n_items_fail']} | 不适用 {report['n_items_na']} "
                  f"| 确凿缺陷 {len(report['defects'])} | 待复核 {len(report['review'])} | 拼图 {len(report['tiles'])}/{report['n_tiles']} 有判读 "
                  f"评分 {report['score_min']}/{report['score_avg']} | 调用失败 {len(errors)} "
                  f"| 拼图结构不完整 {report['n_tile_schema_incomplete']} "
                  f"| 帧结构不完整 {report['n_frame_schema_incomplete']} "
                  f"| reasoning_tokens {report['tokens']['reasoning_tokens']}")
            print("report:", mp, "|", jp)
            if errors:
                print("  注意：部分调用失败 → vision=INCOMPLETE（fail-closed）；可重跑或对该帧人工判读。")
            if report["review"]:
                print(f"  注意：{len(report['review'])} 条「待复核」不计入总判定（见报告「待复核」段），需人亲读原片定性。")
            if report["n_items_na"]:
                print(f"  注意：{report['n_items_na']} 项判定为「不适用」（未取得帧证），不计入 FAIL 但整体 INCOMPLETE"
                      f"（v1.1.5：不可见 ≠ 检查过）；请看拼图段或人工复核。")
            if (errors or report.get("missing_items") or report.get("n_tile_schema_incomplete")
                    or report.get("n_frame_schema_incomplete")
                    or report["overall"] not in ("PASS", "FAIL")):
                vision_status = "INCOMPLETE"   # 调用失败 / 判定项缺返回 / 拼图或帧回包结构不完整 / 非纯 PASS 聚合 → 不许当 PASS
                if report.get("n_tile_schema_incomplete"):
                    ts_txt = "; ".join(f"{k} 缺 {','.join(v)}"
                                       for k, v in report["tile_schema"].items())
                    print(f"  注意：{report['n_tile_schema_incomplete']} 次拼图调用返回缺/越界（{ts_txt}）"
                          f"→ vision=INCOMPLETE（fail-closed）；拼图连看检查未真正执行，请重跑或人工补判。")
                if report.get("n_frame_schema_incomplete"):
                    fs_txt = "; ".join(f"{k} 畸形 {','.join(v)}"
                                       for k, v in report["frame_schema"].items())
                    print(f"  注意：{report['n_frame_schema_incomplete']} 次帧调用回包结构不完整（{fs_txt}）"
                          f"→ vision=INCOMPLETE（fail-closed）；畸形字段原文已留痕进报告，请重跑或人工补判。")
                if report.get("missing_items"):
                    miss_txt = "; ".join(f"{k} 缺 {','.join(v)}"
                                         for k, v in report["missing_items"].items())
                    print(f"  注意：{report['n_missing_items']} 个判定项未在返回中出现（{miss_txt}）"
                          f"→ vision=INCOMPLETE（fail-closed）；请重跑或人工补判。")
            else:
                vision_status = report["overall"]
    return det_status, vision_status


def main(cfg_path, args):
    human_review = "APPROVED" if args.human_approved else "PENDING"
    ctx = {}
    try:
        det_status, vision_status = _qc_run(cfg_path, args, ctx)
    except (Exception, SystemExit) as e:  # noqa: BLE001  工具错误 → 检查不完整，fail-closed 退出码 2
        err = getattr(e, "message", None) or f"{type(e).__name__}: {e}"
        print("TOOL ERROR:", err[:400], file=sys.stderr)
        _emit_verdict(ctx.get("outdir"), {
            "status": "INCOMPLETE", "deterministic": "INCOMPLETE", "vision": "SKIPPED",
            "human_review": human_review, "upscale_allowed": False, "error": err[:400]})
        return 2
    # v1.1.4 顶层 = 完整验收状态（PASS ⇔ upscale_allowed，fail-closed）：
    # 任一 FAIL → FAIL；否则必须 deterministic=PASS 且（vision=PASS，或 vision=SKIPPED 且 --human-approved）
    # 才 PASS（无 key 的纯确定性 QC + 人工看过 480p demo = 铁律 4 的合法放行路径）；
    # 其余一律 INCOMPLETE（vision=SKIPPED 未人工验收 / vision=INCOMPLETE / deterministic 未过 / vision=PASS 但人工未看 demo）
    vision_gate = (vision_status == "PASS"
                   or (vision_status == "SKIPPED" and human_review == "APPROVED"))
    upscale_allowed = (det_status == "PASS" and vision_gate and human_review == "APPROVED")
    if det_status == "FAIL" or vision_status == "FAIL":
        status = "FAIL"
    elif upscale_allowed:
        status = "PASS"
    else:
        status = "INCOMPLETE"
    _emit_verdict(ctx.get("outdir"), {
        "status": status, "deterministic": det_status, "vision": vision_status,
        "human_review": human_review, "upscale_allowed": upscale_allowed})
    return {"PASS": 0, "FAIL": 1, "INCOMPLETE": 2}[status]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="视频 QC 声明式清单（确定性项 + 视觉项）")
    ap.add_argument("config", help="QC 配置 JSON")
    ap.add_argument("--auto-vision", action="store_true", help="用 GLM 视觉模型自动判读抽帧/拼图")
    ap.add_argument("--vision-model", default=DEFAULT_VISION_MODEL, help=f"视觉模型（默认 {DEFAULT_VISION_MODEL}，必须吃图）")
    ap.add_argument("--vision-workers", type=int, default=DEFAULT_WORKERS, help=f"并发数（默认 {DEFAULT_WORKERS}；3 实测触发 429）")
    ap.add_argument("--vision-max-tokens", type=int, default=DEFAULT_MAX_TOKENS,
                    help=f"视觉模型 max_tokens（默认 {DEFAULT_MAX_TOKENS}；思考模型 reasoning 计入，finish=length 自动 ×2 重试一次）")
    ap.add_argument("--vision-timeout", type=int, default=DEFAULT_TIMEOUT, help=f"单次调用超时秒（默认 {DEFAULT_TIMEOUT}）")
    ap.add_argument("--vision-max-side", type=int, default=1280, help="送审图片最长边像素（默认 1280）")
    ap.add_argument("--no-tile-vision", action="store_true", help="不对拼图调用（只逐帧）")
    ap.add_argument("--outdir", default=None, help="覆盖配置里的 outdir（自测/复验不覆盖正式报告）")
    ap.add_argument("--profiles-dir", default=None,
                    help="（可选）Hermes profiles 目录或 .env 文件路径，用于探测 GLM_API_KEY")
    ap.add_argument("--no-freeze", action="store_true", help="跳过冻结段检测（默认开启）")
    ap.add_argument("--scene-thresh", type=float, default=None,
                    help="scene 切点阈值（默认取 cfg scene_threshold，再默认 0.12；v1.3.0 实测："
                         "泼墨类特效片 scene 指标饱和、阈值单轴无解——特效片单镜头判定以 "
                         "cut_windows 时间窗 + 人工连看为准，阈值仅适用低特效风格）")
    ap.add_argument("--human-approved", action="store_true",
                    help="人工已观看 480p demo 并通过（用户验收后由 agent 传入，verdict human_review=APPROVED）；"
                         "AI Vision 通过不替代用户观看 demo")
    ap.add_argument("--freeze-fps", type=float, default=4.0, help="冻结段抽帧率（默认 4.0，沿用原型）")
    ap.add_argument("--freeze-thresh", type=float, default=0.008,
                    help="冻结段帧差阈值（默认 0.008，原型实测值；调低更严、调高更松）")
    ap.add_argument("--freeze-min-dur", type=float, default=0.5, help="静止段最短时长秒（默认 0.5，沿用原型）")
    a = ap.parse_args()
    sys.exit(main(a.config, a))
