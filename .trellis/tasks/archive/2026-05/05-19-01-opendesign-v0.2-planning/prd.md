# OpenDesign v0.2.0 功能规划

## Goal

在 v0.1.0 MVP（init + context loading + 双平台适配）基础上，扩展 v0.2.0 功能范围，实现需求发现、变更管理和影响分析等核心能力。

## What I already know

- v0.1.0 已交付：`/opendesign:init` + `opendesign-context` + Claude Plugin + Codex Adapter + Trellis Bridge
- 40/40 PASS 验证，0 release blocker
- `docs/opendesign-prd.md` 定义了完整产品愿景（REQ-001 ~ REQ-016）
- v0.1.0 只覆盖了 REQ-001（init 目录）和 REQ-010/011/012（skill/context/集成）
- validation next-iteration-recommendation 建议 v0.2.0 优先：discover、change、impact、modules/ 目录
- 原始 PRD 的 v0.2 命令：discover、prd、review、advise、change、impact、context、check

## Assumptions (temporary)

- 继续 Claude Code 优先，Codex 紧随
- 保持双平台适配（Claude skill + Codex agent）同步交付
- 每个新命令 = 1 个 skill + 1 个 command（Claude）+ 1 个 agent（Codex）

## Decision (ADR-lite)

**v0.2 命令范围**: 全部 6 个新命令 — discover, prd, review, advise, change, impact

**modules/ 目录**: 随 v0.2 启用，支撑模块识别、影响分析和最小上下文读取

**requirements/ 目录**: 推迟到 v0.2.1 或 v0.3，等 6 个命令稳定后再引入原子需求文件。v0.2 中 REQ 正文仍以 prd.md 为准。

**Claude Plugin marketplace**: 两者并行。v0.2 期间整理并提交 marketplace 材料，但不阻塞 v0.2 发布。Fallback 始终保留，确保无 marketplace 安装能力的用户也能使用。

**discover 健壮性**: 对非标准项目结构实现降级策略 — 无法识别模块时输出最佳猜测 + 标记不确定项，让用户纠正而非静默失败。

**review vs advise 职责边界**: review 审查已有需求文档的合理性/一致性/完整性；advise 评估新的需求修改想法的可行性和影响。两者互补但输入不同：review 输入文档，advise 输入想法。

**命令链集成**: 不做自动触发，但在每个命令输出末尾给出"下一步建议"（如 change 完成后提示 "建议运行 /opendesign:impact 分析影响范围"）。

## Open Questions

（已全部解决）

## Requirements (evolving)

- `/opendesign:discover` — 从模糊想法澄清需求（REQ-002）
  - 自动识别项目结构，生成 `modules/<module-name>.md`
  - **降级策略**：非标准结构时输出最佳猜测 + 标记 `⚠ Uncertain`，由用户确认或纠正
- `/opendesign:prd` — 生成/更新完整 PRD
- `/opendesign:review` — 审查已有需求文档的合理性/一致性/完整性（REQ-014）
  - 输入：prd.md、modules/*.md 等需求文档
  - 输出：问题列表 + 严重程度 + 修复建议
- `/opendesign:advise` — 评估新的需求修改想法的可行性和影响（REQ-015）
  - 输入：用户提出的修改想法（自然语言）
  - 输出：可行性评估 + 影响范围 + 推荐方案
- `/opendesign:change` — 处理需求变更（REQ-004）
  - 记录变更到 `opendesign/changes/` 目录
  - 更新受影响的 REQ 和模块文件
  - 输出末尾给出"下一步建议"：运行 `/opendesign:impact` 分析影响
- `/opendesign:impact` — 分析影响范围（REQ-006）
  - 基于 index.yaml 和 modules/ 依赖图
  - 识别受影响的 REQ、模块、文件
  - 输出末尾给出"下一步建议"：运行 `/opendesign:review` 审查变更后的需求
- 新 skill/agent：与 6 个命令一一对应
- `opendesign/modules/<module-name>.md` — 模块级需求文件，v0.2 启用
  - 记录模块描述、所属 REQ 映射、依赖关系
  - discover 命令自动识别项目结构并生成模块文件
  - impact 命令使用模块依赖图做影响分析
  - context 命令利用模块列表实现最小上下文读取
- `opendesign/requirements/REQ-NNN.md` — 原子需求文件，推迟到 v0.2.1+
  - v0.2 中 REQ 正文仍以 prd.md 为准
  - modules/ 只做模块级上下文和映射，不涉及 REQ 拆分

## Out of Scope (explicit)

- Cursor/Gemini/Copilot 适配（v0.3.0）
- Trellis --from-opendesign 自动创建 task（v0.3.0）
- Web UI / 后端服务（永远不做）
- `opendesign/requirements/` 原子需求文件（v0.2.1+）
- 命令链自动集成（v0.2 只做"下一步建议"提示）
- requirements/ 目录、index.yaml REQ 过期检测（v0.2.1+）
