# OpenDesign v0.2: discover 命令 + modules/ 目录

## Goal

实现 `/opendesign:discover` 命令（REQ-002）和 `opendesign/modules/` 子目录支持，自动识别项目结构、生成模块级需求文件。这是 v0.2.0 三个 PR 批次中的第一个，也是后续 impact/change 命令的基础设施。

## What I already know

- v0.1.0 已有：`/opendesign:init` + `opendesign-context`，双平台适配（Claude skill + Codex agent）
- 父任务 `05-19-01-opendesign-v0.2-planning` 已确认 v0.2 全部范围和设计决策
- 每个命令 = 1 个 Claude skill + 1 个 Claude command + 1 个 Codex agent
- `modules/<module-name>.md` 格式：模块描述 + 所属 REQ 映射 + 依赖关系

## Requirements

- `/opendesign:discover` — 自动发现项目结构，澄清模糊需求（REQ-002）
  - 读取项目文件树，识别模块边界（基于目录结构、package 定义、现有文档）
  - 为每个识别到的模块生成 `opendesign/modules/<module-name>.md`
  - 更新 `opendesign/index.yaml` 的 modules 段
  - 输出末尾给出"下一步建议"：运行 `/opendesign:prd` 生成完整 PRD
- **降级策略**（非标准项目结构）：
  - 无法确定模块边界时，输出最佳猜测 + 标记 `⚠ Uncertain`
  - 由用户确认或纠正后再写入文件
  - 不静默失败
- `opendesign/modules/` 目录：
  - `modules/<module-name>.md` 模板：模块描述、REQ 映射、依赖关系
  - discover 自动生成，后续命令（context/impact/change）读取使用
- 双平台同步交付：
  - `.claude-plugin/skills/opendesign-discover/SKILL.md` + 对应 command
  - `.codex/agents/opendesign-discover.toml`
  - `.claude/skills/opendesign/discover/SKILL.md`（fallback）

## Acceptance Criteria

- [ ] `/opendesign:discover` 在标准项目上能识别模块并生成 modules/*.md
- [ ] 非标准项目上输出降级猜测 + `⚠ Uncertain` 标记，不静默失败
- [ ] 生成的文件符合 `modules/<module-name>.md` 模板格式
- [ ] `index.yaml` 的 modules 段正确更新
- [ ] 输出末尾包含"下一步建议"
- [ ] Claude Plugin + Codex Agent 双平台行为一致
- [ ] 不与已有文件冲突（不覆盖用户手动编辑的模块文件）

## Definition of Done

- 所有 3 个平台实现（Claude plugin skill + fallback skill + Codex agent）创建并通过检查
- modules/ 模板定义清晰
- 与现有 init/context 命令兼容（context 能读取 modules/ 做最小上下文）

## Out of Scope

- `opendesign/requirements/REQ-NNN.md` 原子需求文件
- 其他 5 个命令（prd/review/advise/change/impact）
- 命令链自动集成（只做"下一步建议"）

## Technical Notes

- 父任务 PRD: `.trellis/tasks/archive/2026-05/05-19-01-opendesign-v0.2-planning/prd.md`
- 参考现有 skill 格式: `.claude-plugin/skills/opendesign-init/SKILL.md`
- 参考现有 agent 格式: `.codex/agents/opendesign-init.toml`
- modules/ 模板需与 `index.yaml` schema 兼容
