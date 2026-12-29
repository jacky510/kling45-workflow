# v1.2.1 Release Notes（外部实践学说增补）

## What's new（v1.2.0 → v1.2.1）

- **新增 External 4.5 practice doctrine 节 [EXT 2026-12-29]**：8 条来自公开实践者实测的 4.5 Preview 提示词技巧，逐条标注来源域名与「与现行学说的张力处置」：
  1. 分时节拍纪律（节拍加总=Duration；每拍一主动作+拍尾状态；关键事件间留 1–2s 缓冲——模型常早 ~1s 执行）
  2. 一镜到底相机路线写法（起点高度/途经空间开口/相对方位/速度升降/终点落幅；每 2.5–4s 一个空间地标）
  3. 节拍边界硬切风险（实测在提示词分块边界插入硬切；长镜头转场用推进/绕行/转焦措辞）
  4. 台词四要素（第几镜头+谁说+语言+完整原句+「其他人闭着嘴」）
  5. 首尾帧同机位（身份唯一锚，脸清光足）
  6. 换装/状态变化拆条生成（单条长镜头内不可靠）
  7. 保帧与人数禁令短语（"stays fully in frame" / "Never two X"）
  8. 提示词长度随片长增长（双口径：API 22,000 字符纯非英文 / 社区调查 16,000 tokens，[EXT]/[SURVEY] 分列）
- 与五段式/80-20 放权学说的两处张力均 inline 标注并给出 working resolution（timed beats 仅用于 30–45s 单镜头；camera-route 仅属单镜长镜）。
- 与姊妹仓 kling40-workflow §5.1「4.5 不迁移清单」归属一致、无互斥。

## Validation

- tools smoke 39 leg 全 PASS（rc=0）；banner 已随 frontmatter v1.2.1 重生成（sha256 可复现）。
- [EXT] 条目为外部实践蒸馏，未在本仓实测——按证据分级纪律不与 [DOC]/[MEAS]/[FIELD] 混写。

## Notes

- 姊妹仓：[kling40-workflow](https://github.com/jacky510/kling40-workflow)（4.0/4.0 Flash 多人身份锚定管线）。
