# OpenDesign Codex适配: Agent(TOML) + Hooks + AGENTS.md

**父任务**: 00-product-discovery
**状态**: Draft

## Goal

将 OpenDesign 的 Claude MVP 中验证过的 Core Spec 规则移植到 Codex 平台，使用 Codex agent（TOML）+ hooks + config.toml 实现相同的 init/context 链路。

## Requirements

1. **`opendesign-init` agent**（`.codex/agents/opendesign-init.toml`）：定义 AI 创建 opendesign/ 目录的流程
2. **`opendesign-context` agent**（`.codex/agents/opendesign-context.toml`）：定义上下文加载规则
3. **可选 session-start hook**：在会话启动时检测 opendesign/ 是否存在
4. **AGENTS.md 补充**：在项目 AGENTS.md 中添加 OpenDesign 使用指引

## Core Spec 引用

复用父任务的 Core Spec 规则，适配到 Codex 的 TOML agent 格式：
- 上下文选择规则（先读 index → context → must_read）
- 文件模板（prd.md、index.yaml、context/current.json）
- Trellis 检测规则

## Acceptance Criteria

- [ ] Codex agent 执行 init 后，在项目根目录创建 `opendesign/prd.md` + `opendesign/index.yaml` + `opendesign/context/current.json`
- [ ] Agent 行为与 Claude skill 一致（复用 Core Spec 规则）
- [ ] AGENTS.md 包含 OpenDesign 使用指引
- [ ] 无 Trellis 时链路完整可用

## Out of Scope

- Claude Plugin 包
- Trellis 增强实现
- Codex plugin marketplace（不存在）
