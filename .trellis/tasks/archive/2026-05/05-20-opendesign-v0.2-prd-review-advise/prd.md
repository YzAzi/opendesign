# OpenDesign v0.2: prd + review + advise 命令

## Goal

实现 `/opendesign:prd`、`/opendesign:review`、`/opendesign:advise` 三个需求文档相关命令。这是 v0.2.0 三个 PR 批次中的第二个。

## What I already know

- PR1 已交付：`/opendesign:discover` + `modules/` 目录
- 父任务已确认 v0.2 全部范围和设计决策
- 每个命令 = 1 个 Claude skill + 1 个 Claude command + 1 个 Codex agent
- review vs advise 职责边界已明确：review 审查已有文档，advise 评估新想法

## Requirements

- `/opendesign:prd` — 生成/更新完整 PRD
  - 基于 modules/ 和现有 REQ 生成或更新 `opendesign/prd.md`
  - 集成 discover 的模块识别结果
  - 输出末尾给出"下一步建议"
- `/opendesign:review` — 审查已有需求文档的合理性/一致性/完整性（REQ-014）
  - 输入：prd.md、modules/*.md 等需求文档
  - 输出：问题列表 + 严重程度（Error/Warning/Info）+ 修复建议
  - 检查项：REQ ID 一致性、模块引用有效性、状态/优先级合法性、跨文件引用完整性
- `/opendesign:advise` — 评估新的需求修改想法的可行性和影响（REQ-015）
  - 输入：用户提出的修改想法（自然语言）
  - 输出：可行性评估 + 影响范围 + 推荐方案
  - 不修改任何文件，只输出评估报告
- 双平台同步交付
- 命令末尾"下一步建议"（不自动触发命令链）

## Acceptance Criteria

- [ ] `/opendesign:prd` 能基于 modules/ 生成完整 prd.md
- [ ] `/opendesign:review` 输出结构化问题报告（Error/Warning/Info）
- [ ] `/opendesign:advise` 输出可行性和影响评估
- [ ] review/advise 职责边界清晰，不重叠
- [ ] Claude Plugin + Codex Agent 双平台行为一致
- [ ] 与 discover 命令兼容（prd 能读取 modules/ 输出）

## Definition of Done

- 9 个文件创建（3 命令 x 3 平台）
- 所有实现的 review/advise 职责区分明确

## Out of Scope

- `opendesign/requirements/REQ-NNN.md` 原子需求文件
- change/impact 命令（PR3）
- 命令链自动集成

## Technical Notes

- 父任务 PRD: `.trellis/tasks/archive/2026-05/05-19-01-opendesign-v0.2-planning/prd.md`
- 参考现有 skill: `.claude-plugin/skills/opendesign-discover/SKILL.md`
- 参考现有 agent: `.codex/agents/opendesign-discover.toml`
- review/advise 职责边界：review 审查文档，advise 评估想法
