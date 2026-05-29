# OpenDesign v0.2: change + impact 命令

## Goal

实现 `/opendesign:change`（REQ-004）和 `/opendesign:impact`（REQ-006）两个变更管理命令。这是 v0.2.0 三个 PR 批次中的最后一个。

## What I already know

- PR1 已交付：`/opendesign:discover` + `modules/` 目录
- PR2 已交付：`/opendesign:prd` + `/opendesign:review` + `/opendesign:advise`
- 父任务已确认 v0.2 全部范围和设计决策
- 每个命令 = 1 个 Claude skill + 1 个 Claude command + 1 个 Codex agent

## Requirements

- `/opendesign:change` — 处理需求变更（REQ-004）
  - 记录变更到 `opendesign/changes/<date>-<slug>.md`
  - 更新受影响的 REQ（prd.md 中对应段落）和模块文件（modules/*.md）
  - 更新 `index.yaml` 中相关 REQ 的状态
  - 变更记录格式：变更描述 + 受影响 REQ + 受影响模块 + 决策理由
  - 输出末尾给出"下一步建议"：运行 `/opendesign:impact` 分析影响
- `/opendesign:impact` — 分析影响范围（REQ-006）
  - 基于 `index.yaml` 和 `modules/` 中记录的依赖关系构建依赖图
  - 给定一个变更（代码变更或 REQ 变更），识别受影响的 REQ、模块、文件
  - 输出影响报告：直接影响 + 间接影响（级联）+ 风险等级
  - 读操作 — 不修改文件
  - 输出末尾给出"下一步建议"：运行其他相关命令
- `opendesign/changes/` 目录：
  - change 命令创建变更记录文件
  - 命名：`changes/<YYYY-MM-DD>-<slug>.md`
- 双平台同步交付

## Acceptance Criteria

- [ ] `/opendesign:change` 能创建变更记录到 `changes/` 目录
- [ ] change 能正确更新受影响的 REQ 文本和模块文件
- [ ] `/opendesign:impact` 能基于依赖图分析影响范围
- [ ] impact 区分直接影响和间接（级联）影响
- [ ] 命令末尾包含"下一步建议"
- [ ] Claude Plugin + Codex Agent 双平台行为一致

## Definition of Done

- 8 个文件创建（2 命令 x 4 平台，change=4 + impact=4）
- change 写入 changes/ 目录，impact 只读分析

## Out of Scope

- `opendesign/requirements/REQ-NNN.md` 原子需求文件
- 命令链自动集成
- 变更历史回滚/撤销

## Technical Notes

- 父任务 PRD: `.trellis/tasks/archive/2026-05/05-19-01-opendesign-v0.2-planning/prd.md`
- 参考现有 skill: `.claude-plugin/skills/opendesign-prd/SKILL.md`（写操作模式）
- 参考现有 agent: `.codex/agents/opendesign-review.toml`（只读分析模式，impact 类似）
- changes/ 目录格式参考 Trellis 的 task 目录结构
