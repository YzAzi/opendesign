# Changelog

## [0.2.0] - 2026-05-21

### 新增命令

- **/opendesign:discover**：从项目文件树自动识别模块，生成 `opendesign/modules/<module-name>.md` 并更新 `opendesign/index.yaml`。支持空项目引导结构和已有项目扫描两种模式。
- **/opendesign:prd**：基于现有模块文档和需求索引，生成或更新结构化 PRD。输出包含产品目标、功能需求（REQ-NNN）、模块概览和验收标准，可直接提交到 Git。
- **/opendesign:review**：主动审查现有需求文档的质量、一致性和完整性。检查维度包括清晰度、冲突、可验收性、范围控制和可追踪性。输出带严重程度标记（Error/Warning/Info）的问题清单。只读，不修改文件。
- **/opendesign:advise**：评估用户提出的需求修改想法是否合理。分析修改与现有 PRD、REQ ID、模块、owner 的冲突，输出推荐方案、替代方案、潜在影响和需要确认的问题。只读，不修改文件。
- **/opendesign:change**：处理需求变更的完整流程。创建 `opendesign/changes/<date>-<slug>.md` 变更记录，更新受影响 REQ 的状态，同步模块文档和索引。支持草稿和已确认两种状态。
- **/opendesign:impact**：分析需求或代码变更的影响范围。基于 `index.yaml` 和模块文档构建依赖图，识别直接受影响项（L1）和级联影响项（L2-L5），按风险等级输出影响报告。只读，不修改文件。

### 新增基础设施

- **modules/ 支持**：`opendesign/modules/` 目录用于存放模块级需求文档，每个模块独立文件。`/opendesign:discover` 自动生成，其他命令读取并维护。
- **changes/ 支持**：`opendesign/changes/` 目录用于存放需求变更记录。每条变更独立文件，包含变更原因、前后对比、影响需求清单。
- **双平台适配**：新增 6 个命令的 Codex agent 文件（`.codex/agents/opendesign-*.toml`），与 Claude Code 插件共享同一套需求数据源 `opendesign/`。
- **skill 降级策略**：所有命令均提供 Claude Code 插件 skill 和项目本地 fallback skill（`.claude/skills/opendesign/`）两种路径，确保无插件环境也能正常使用。

### Trellis 桥接增强

- **检测点 A（init 后）**：`/opendesign:init` 完成后检测 `.trellis/` 是否存在，存在则提示 `task.py create`。
- **检测点 B（context 加载时）**：`opendesign-context` 加载上下文时检测 Trellis，有活跃任务则显示在上下文摘要中，无活跃任务则建议创建。
- **检测点 C（change 后）**：`/opendesign:change` 写入变更记录后，如果检测到 `.trellis/`，提示用户可更新活跃任务的上下文。
- **检测点 D（impact 后）**：`/opendesign:impact` 输出影响报告后，如果检测到 `.trellis/`，为每个高风险受影响模块建议 Trellis 任务标题。

所有检测点均不修改 `.trellis/` 内部文件，仅提供建议。无 `.trellis/` 时所有行为保持不变。

### 上下文隔离

- **context/current.json** 严格区分 `must_read`、`may_need` 和 `do_not_read_by_default` 三级上下文。
- AI 默认只加载 `must_read` 文件，跨模块发现影响时再按需加载 `may_need`，不读取无关模块。
- `opendesign/index.yaml` 作为轻量级拓扑索引，供 AI 在不加载完整需求正文的情况下定位上下文。

---

以下为 v0.2.0 的三批实现提交：

- `e77718c` feat: add /opendesign:discover command with modules/ support
- `5a2d1dc` feat: add /opendesign:prd, /opendesign:review, /opendesign:advise commands
- `15e742f` feat: add /opendesign:change and /opendesign:impact commands

## [0.1.0] - 2026-05-19

- **/opendesign:init**：初始化 `opendesign/` 需求目录
- **opendesign-context**：按需加载需求上下文（must_read / may_need / do_not_read_by_default）
- **Claude Code Plugin**：可安装插件，包含 skill 和 slash command
- **Fallback Skills**：项目本地 skill，无需插件也可使用
- **Codex Adapter**：TOML agent、hooks 和 AGENTS.md 集成
- **40/40 验证 PASS**：跨 Claude Plugin、Claude Fallback、Codex 三路径端到端测试通过
