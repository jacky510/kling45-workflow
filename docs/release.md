# Release Checklist（发布检查单）

> 本文件是 kling45-workflow 推送 GitHub 的**唯一发布流程正本**。任何 agent（或人）推送/发布本仓前照单执行，逐项打钩，不许凭记忆。
> 建立：2026-12-28。起因：v1.1.0 推送时漏发 release——push 被当成了发布终点，tag/release/版本徽章三个发布面无人认领。

## 0. 版本单一真源

**`SKILL.md` frontmatter 的 `version:` 是唯一真源。** README 徽章、git tag、GitHub release 全部由它派生，禁止各自独立演化。

**README 徽章 = major.minor 粒度**（如 `status-v1.1 validated`）：patch 位不进徽章，`SKILL.md` version 为 1.1.x 期间徽章恒写 v1.1——徽章不含 patch 不是漂移（workbuddy Round-5 P3-C 拍板口径，2026-12-28）。

## 1. 触发规则（什么时候必须走发布流程）

| 本次合并内容 | 动作 |
|---|---|
| `tools/` 新增或变更、`SKILL.md` 阶段/交互/工艺变更、`templates/` 变更、新案例入库 | **必须**：bump 版本（功能性变更 +0.1，破坏性 +1.0，纯修复 +0.0.1）→ tag → release |
| 纯文档（ROADMAP / docs/ 说明性修订 / README 文案） | 不强制发版，但若改动了版本徽章或 README 功能描述，仍须核对第 2 步 |
| `AGENTS.md` / `CLAUDE.md` | 发布面无关，不走发版 |

## 2. 推送前检查（本地）

1. [ ] `SKILL.md` frontmatter `version:` 已 bump（与本次变更性质匹配）；
2. [ ] 全仓旧版本串清零：`grep -rn "0\.1\.0\|status-v1\.0"`（历史叙述性文字除外，逐处确认）；README.md / README.zh-CN.md 徽章与真源一致；
3. [ ] 测试全绿：`env -u PYTHONPATH python tests/smoke_test.py`；
4. [ ] `git status` 干净（`_build/` 等已忽略/未跟踪原型除外），main 已合并本次工作；
5. [ ] README 两语言 banner img src 的 `?v=` 参数已更新为本次版本（防 camo CDN 缓存旧动图：文件名恒定 + GitHub camo 代理长缓存，push 后访问者仍拿到旧 GIF；v1.1.9 起入单）。

## 3. 推送与发布（远端）

```bash
# ① push main（须用户在场回合；看板通知触发的无人值守回合会被平台闸拦截，属预期，勿绕路重试）
git push origin main && git rev-parse main origin/main   # 两值一致才算推成

# ② 打 tag 并推
git tag -a vX.Y.Z <commit> -m "vX.Y.Z: <一句话>" && git push origin vX.Y.Z

# ③ 发 release（notes 沿用双语格式：What's new / Validation / Notes / compare 链接）
gh release create vX.Y.Z -R jacky510/kling45-workflow \
  --title "vX.Y.Z — <一句话>" --notes-file <notes.md> --latest
```

## 4. 发布后回读验收（缺一步 = 没发完）

1. [ ] `gh release list -R jacky510/kling45-workflow` → 新条目存在且标 **Latest**；
2. [ ] `git ls-remote --tags origin` → 新 tag 在远端；
3. [ ] `git rev-parse main origin/main` 两值一致；
4. [ ] 交卡/汇报附以上回执原文。

## 5. 已知事实与坑

- **无人值守 push 闸**：kanban 通知触发的回合里 `git push` 被平台硬拦（含同批只读命令一起截断）；唯一解法 = 用户在场回合执行。worker 侧正确动作 = block 等在场放行，不绕路。
- **无 CI**：零依赖（stdlib + ffmpeg）仓库，GitHub Actions 价值低，2026-12-28 拍板刻意不加；push 后的远端验证 = 第 4 步回读。
- **版本历史断层**：首个 release 叫 v0.1.0，但对应内部提交标 v1.0.0（`e405364`），内容即完整验证版。2026-12-28 拍板不改名（删公开 tag 属改上线产物，收益仅观感）。
