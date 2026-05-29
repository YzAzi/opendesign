# v0.4 发布文档更新

## Goal

更新 v0.4 发布文档，记录 `/opendesign:import` 完成状态，不新增功能代码。

## Scope

### 1. 更新 RELEASE.md

- 在 v0.3.0 之上追加 v0.4.0 发布条目（或更新"下一步计划"）
- 记录 P1 `/opendesign:import` 已完成，验收 17/17 PASS
- 明确支持格式：.txt、.md、.markdown
- 明确不支持格式：PDF、Word、OCR、图片
- 记录导入流程：draft → 用户确认 → canonical REQ
- 记录已知限制和后续计划

### 2. 更新 README.md

- 命令列表追加 `/opendesign:import`
- 使用场景速查追加 import 场景

### 3. 补充使用示例

- `/opendesign:import docs/requirements.md` 基础示例
- 格式拒绝示例

### 4. 记录后续计划

| 项目 | 状态 |
|------|------|
| `/opendesign:import` | P1 done, 17/17 PASS |
| CI/PR 检查 | v0.4/v0.4.1 候选 |
| REQ-016 多 AI 适配文档 | P2 |
| 漂移检查增强 | 推迟 |

## Out of Scope

- 不修改功能代码
- 不新增 skill/agent/command

## Acceptance Criteria

* [ ] RELEASE.md 已更新，记录 v0.4 P1 完成
* [ ] README.md 命令列表已追加 import
* [ ] 使用示例正确
* [ ] 已知限制和后续计划已记录
* [ ] 文档改动摘要已输出
