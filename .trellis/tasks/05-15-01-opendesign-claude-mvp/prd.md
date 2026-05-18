# OpenDesign Claude MVP: Plugin包 + Skills + Commands + 项目内Fallback

**父任务**: 00-product-discovery
**状态**: Draft

## Goal

实现 OpenDesign 的 Claude Code 插件，让用户通过 `/opendesign:init` slash command 在项目中初始化需求目录。

## Requirements

1. **Plugin 包结构**：`.claude-plugin/plugin.json` + skills + commands
2. **`/opendesign:init` slash command**：用户入口，触发 AI 初始化流程
3. **`opendesign-init` skill**：定义 AI 创建 opendesign/ 目录和 3 个文件的流程规则
4. **`opendesign-context` skill**：定义 AI 加载和更新上下文 manifest 的规则
5. **项目内 fallback**：`.claude/skills/opendesign/` 路径，Plugin 不可用时的备选

## Core Spec 引用

所有实现必须参考父任务的 Core Spec：
- `research/core-spec-directory-structure.md`
- `research/core-spec-prd-template.md`
- `research/core-spec-index-schema.md`
- `research/core-spec-context-schema.md`
- `research/core-spec-context-rules.md`

## Acceptance Criteria

- [ ] Claude Plugin 包结构正确，可通过 `/plugin install` 安装
- [ ] `/opendesign:init` 执行后，AI 在项目根目录创建 `opendesign/prd.md` + `opendesign/index.yaml` + `opendesign/context/current.json`
- [ ] 重复执行不覆盖已有文件
- [ ] AI 开发前读取 context manifest 并按 must_read 加载
- [ ] 项目内 `.claude/skills/opendesign/` fallback 路径可用

## Out of Scope

- Codex 适配
- Trellis 增强
- `/opendesign:discover`、`:change` 等其他命令
