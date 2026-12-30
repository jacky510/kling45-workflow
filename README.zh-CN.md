# kling45-workflow

**把任意编码智能体，变成一位 Kling 4.5 Preview 短片导演。** 本项目 **Kling 专属，不适配其他视频模型**——全部参数与工艺规则按 4.5 Preview 真实实测校准。

> 一条经过实战验证的 AI 短片制作工作流：剧本 → 美术正典 → 分镜 → 首尾帧 → 生成 → QC → 升档 → 语音 → 后期 → 交付，带质量闸、零依赖工具、以及用真实积分换来的踩坑手册。

[English](README.md) | 简体中文

![License](https://img.shields.io/badge/license-MIT-blue) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![Platform](https://img.shields.io/badge/platform-Windows%20%E5%AE%9E%E6%B5%8B%20%C2%B7%20macOS%2FLinux%20%E5%BE%85%E9%AA%8C-lightgrey) ![Status](https://img.shields.io/badge/status-v1.3%20validated-green)

<p align="center"><img src="assets/banner-zh.gif?v=v1.3.0" alt="kling45-workflow — 11 阶段 AI 短片管线，赛博朋克信息流动画" width="900"></p>

从一句话创意到可提交的 1080p 成片。你的 agent 负责跑完全程，你只在四道闸上拍板。

[流程定义](SKILL.md) · [流程正本](docs/pipeline.zh-CN.md) · [踩坑合集](docs/pitfalls.zh-CN.md) · [端到端示例](examples/cat10/)

---

## 这不是又一个提示词合集

GitHub 上的 Kling 项目几乎都在回答「这句话怎么写」。本仓回答的是另一个问题：

**「一个 AI agent 如何可靠地把一个点子做成一部片？」**

提示词只占 5% 的工作量。剩下的 95%——剧本结构怎么定才不会前后矛盾、角色怎么才不变形、镜头怎么才不跳、积分怎么花在刀刃上、生成结果怎么验收——这些才是让 agent 独立成片的所有障碍，也是本仓的全部内容。

## 三件事，全部实测背书

### 1. Agent-first 的 11+1 阶段工作流

创意 → 立项 → 剧本 → 美术正典 → 分镜 → 首尾帧 → 生成 → QC → 升档 → 语音 → 后期 → 交付（长片另有续接机制）。

每个阶段 = agent 可执行的指令 + 可验证的完成判据 + 一条给你的拍板清单。四道验收闸（Gate A 大纲审 / Gate B 帧审 / Gate D 480p 样片 QC / Gate C 成片终审）把质量责任层层锁死。[SKILL.md](SKILL.md) 是给 agent 的完整操作定义（英文，agent 理解更稳）。

### 2. 五个零依赖工具

纯 Python 标准库 + ffmpeg，无 npm、无渲染栈、无 API 硬依赖
（唯一例外：`assemble_final.py render-text` 子命令出 PNG 字卡需 [Pillow](https://pypi.org/project/pillow/)；
`build` 子命令与其余四个工具仍是纯标准库 + ffmpeg）：

| 工具 | 干什么 |
|---|---|
| `storyboard_svg.py` | 镜头 JSON → 可视化 SVG 分镜稿（自动分页、运镜箭头、可嵌真帧） |
| `video_qc.py` | 成片验收：确定性项自动判（时长/分辨率/切点数（含 `cut_windows` 分窗约束）/冻结段）+ 可选 AI 视觉判读（刻意特效 `intended_effects` 豁免；无 key 自动降级） |
| `assemble_final.py` | 成片后期一条命令：贴音闪避 / 片尾字 / 淡出 / 尾帧拼接 |
| `title_overlay.py` | 定格点检测 + 片名书法字按定格点逐字叠加（ffmpeg drawtext；`--dry-run` 只出时间码 JSON） |
| `segment_chain.py` | 长片续接（⑫）：升档 1080p 干净版尾帧（低于 1080p 拒绝）→ 下段首帧锚 + 跨段持久状态 + 物理后果确认清单（`--dry-run` 只出计划） |

字体库（`title_overlay.py` 叠字用，均 SIL OFL 1.1 免费商用）：`fonts/MaShanZheng-Regular.ttf`（首选，Google Fonts「Ma Shan Zheng」）与 `fonts/LXGWWenKai-Medium.ttf`（备选，GitHub [lxgw/LxgwWenKai](https://github.com/lxgw/LxgwWenKai)），许可出处详见 [fonts/README.md](fonts/README.md)。

### 3. 十九条踩坑合集

每条都付过真实积分的学费：[docs/pitfalls.zh-CN.md](docs/pitfalls.zh-CN.md)。抽样三条——

- **凡不写死必漂**：不逐项点名，生成会「出门不背包、镜中多一双手、早饭桌跑到户外」；
- **单镜头连续必须显式声明**：章节锚会被模型理解成分镜切换指令，t=3s 和 t=6.5s 各插一刀；
- **静帧 overlay 上挂 fade 永远不触发**：静帧时间轴恒 t=0，文字全程透明，肉眼极难发现。

## 快速开始

### 给 agent 装（推荐）

- **有 skill 机制的宿主**（Claude Code、OpenClaw、Hermes Agent 等）：把 [SKILL.md](SKILL.md) 放进 skills 目录（Claude Code：`.claude/skills/kling45-workflow/`；OpenClaw 用同一套 Agent Skills 格式）；
- **原生读 AGENTS.md 的宿主**（OpenAI Codex、OpenCode、Cursor 等）：让 agent 直接读 [AGENTS.md](AGENTS.md)——它会桥接进 SKILL.md 与全部文档。

然后说：

> 我想做一个 10 秒的短片：窗台上一只橘猫看日出

agent 按流程走完全程，每步向你拍板。端到端实测档案见 [examples/cat10/](examples/cat10/)（示例剧本为中文，实际使用可用任意语言）。

### 只用工具

```bash
# SVG 分镜稿
python tools/storyboard_svg.py examples/cat10/storyboard.json -o storyboard.svg

# 成片 QC（确定性项自动判；--auto-vision 需 GLM API key 且本次抽样实际产出 ≥1 个可判判定项
# （v1.1.8）：本次抽样无任何可判 item（完全未声明、sample_times 为空、声明项时刻超界等）→ 自动判读跳过 → vision=SKIPPED（零调用））
python tools/video_qc.py examples/cat10/qc-r2.json
# ^ 此处退出码 2（INCOMPLETE）属预期 fail-closed：未加 --auto-vision → vision=SKIPPED → 顶层 INCOMPLETE（rc=2）。
#   人工看过实际 480p demo 并认可后加 --human-approved 才是 rc=0（PASS）。

# 成片后期：淡出（路径相对 config 所在目录），一条命令
python tools/assemble_final.py build examples/cat10/assemble-r2.json

# 片名书法字叠加：帧差检测定格点 → 按定格点逐字叠加（硬门：定格段数须与字数一致；示例样片 1 处片头定格，故演示单字）
python tools/title_overlay.py examples/cat10/qc-r2-out/cat10-r2-assembled.mp4 --chars 猫 \
    --font fonts/MaShanZheng-Regular.ttf --out final-titled.mp4
```

依赖：Python 3.10+ 标准库 + [ffmpeg](https://ffmpeg.org)（在 PATH 上）。

ffmpeg 安装：

- **Windows**：从 [ffmpeg.org](https://ffmpeg.org) 下载构建（或 `winget install Gyan.FFmpeg`），把 `bin` 目录**手动加进 PATH**；开新终端 `ffmpeg -version` 验证。
- **macOS**：`brew install ffmpeg`。
- Linux：本项目尚未验证，发行版 ffmpeg 包通常可用。

## 宿主能力矩阵

本项目是 agent-first 的，但宿主能力有差异：

**硬要求——你的 agent 必须能本地执行命令**（ffmpeg + 官方 kling CLI）。不能执行命令的宿主无法用本流程产出成片。

| 宿主 | skill 入口 | 本地执行命令 | 生成图片显示 |
|---|---|---|---|
| Claude Code | SKILL.md（`.claude/skills/`） | ✔ | 文件路径——本地打开看帧 |
| OpenAI Codex | AGENTS.md（原生） | ✔ | 文件路径 |
| OpenCode | AGENTS.md（原生） | ✔ | 文件路径 |
| Cursor | AGENTS.md（原生） | ✔ | 文件路径 |
| OpenClaw | SKILL.md（同一 Agent Skills 格式） | ✔ | 视宿主前端（路径或内嵌） |
| Hermes Agent | SKILL.md | ✔ | 内嵌显示（最佳） |

纯聊天、**不能本地执行命令**的宿主（如 ChatGPT 网页版）无法用本流程产出成片——最多做剧本/规划辅助。

工具入口：生成走官方 kling CLI；宿主支持 MCP 时优先 Kling MCP 工具。

## 适用边界与参数

**适用**：有叙事、有主体的 AI 生成短片——动画、写实、2.5D、微距工艺片皆可。
**不适用**：口播播报、素材拼剪辑（无叙事结构）；歌舞/音乐驱动型（歌声口型需音频先行，v1.0 音频为后期工序，见 [ROADMAP.md](ROADMAP.zh-CN.md)）。

**Kling 专属**：全部参数与工艺按 Kling 4.5 Preview 真实实测校准，不向其他模型迁移（换模型 = 从零重测）：

| 项 | 实测值 |
|---|---|
| 单条生成上限 | 45 秒 |
| 480p 样片 | 4 积分/秒 |
| 升 1080p 正片 | 15 积分/秒（正片无平台角标） |
| 原生旁白语速 | ≈3.7 字/秒（对白 ≈4.4） |
| 45s 全片（生成+升档） | ≈855 积分（不含返工） |

> 上表单价为 CLI 面实测 [MEAS]。API 面（官方文档 2026-12-29）：另有 1080p 直出、`refer_image` 多图参考与显式 aspect_ratio，kling CLI 0.5.10 均不暴露；`settings.duration` 枚举 3–45（默认 30）。

**平台入口**：可灵国际版 = [kling.ai](https://kling.ai) · 可灵中国版 = [klingai.com](https://klingai.com)。两版账号、积分池与定价相互独立——在哪个区发布，就在哪个区实测。

## 端到端实测

[`examples/cat10/`](examples/cat10/)：一句话创意 → 三章剧本 → SVG 分镜 → 首尾帧 → 10s 生成 → 双层 QC → 成片。完整消耗 84 积分，含一轮「发现自插硬切 → 根因定位 → 流程修正 → 重生成归零」的真实缺陷闭环。

## 文档

| 文档 | 内容 |
|---|---|
| [SKILL.md](SKILL.md) | 流程全定义（agent 操作入口，英文） |
| [docs/pipeline.zh-CN.md](docs/pipeline.zh-CN.md) | 流程正本 + QC 硬门速查 |
| [docs/pitfalls.zh-CN.md](docs/pitfalls.zh-CN.md) | 19 条踩坑合集 |
| [templates/zh/](templates/zh/) | 中文模板（道具时间线表 / 台词动作表 / 世界观圣经） |
| [ROADMAP.zh-CN.md](ROADMAP.zh-CN.md) | 未来版本候选 |

## 声明

- 本项目与快手可灵（Kling）官方**无隶属关系**；「Kling」商标归其权利方所有，此处仅作描述性使用。参数为第三方独立实测，平台规则以官方为准。
- AI 生成内容请遵守所在平台与 kling 用户协议；对外发布注意 AI 内容标注要求。
- [`examples/cat10/`](examples/cat10/) 成片为 AI 生成样片，仅作流程演示。

## License

[MIT](LICENSE)
