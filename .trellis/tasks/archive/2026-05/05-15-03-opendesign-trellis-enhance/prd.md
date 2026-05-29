# OpenDesign Trellis可选增强: Context Manifest桥接 + Task引用约定

**父任务**: 00-product-discovery
**状态**: Draft

## Goal

定义 OpenDesign 与 Trellis 的集成约定。当项目同时存在 `opendesign/` 和 `.trellis/` 时，AI 能将 OpenDesign 的 context manifest 桥接到 Trellis task 的上下文加载流程中。

## Requirements

1. **检测逻辑**：AI 在执行 `/opendesign:init` 或开发前，检测 `.trellis/` 是否存在
2. **Context 桥接约定**：OpenDesign 的 `context/current.json` 中的 `must_read` 文件如何映射到 Trellis `implement.jsonl`
3. **Task 创建提示**：需求变更后，AI 提示用户可创建/更新 Trellis task
4. **REQ ID 引用**：Trellis task 的 `prd.md` 可引用 OpenDesign REQ ID

## 约束

- OpenDesign 不直接修改 `.trellis/` 内部文件
- Trellis 不存在时，所有核心链路行为不变
- 本任务定义的是**约定**，不是自动化代码

## Acceptance Criteria

- [ ] 文档明确定义 context manifest 到 implement.jsonl 的映射规则
- [ ] AI 在检测到 `.trellis/` 时，提示用户可创建 task
- [ ] Trellis task prd.md 可引用 OpenDesign REQ ID
- [ ] 不破坏无 Trellis 时的独立链路

## Out of Scope

- 自动创建 Trellis task
- 自动同步需求变更到 Trellis task
- 修改 Trellis 内部逻辑
