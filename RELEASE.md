# OpenDesign v0.4.0 Release

**Release date**: 2026-05-29

v0.4 adds `/opendesign:import` -- import requirements from external documents (.txt, .md, .markdown) into the canonical REQ file structure. It also consolidates documentation, hardens the three-platform adapter layer, and improves the developer experience for downstream repos.

---

## Version Highlights

### `/opendesign:import` -- import external requirement documents

New command that imports REQs from `.txt`, `.md`, and `.markdown` files:

- Reads source documents, extracts candidate requirements, and writes canonical REQ files to `opendesign/requirements/` with YAML frontmatter.
- Interactive clarification workflow: AI flags ambiguous or under-specified items and asks the user before writing.
- Import draft stage (`opendesign/imports/<date>/`) lets users review extracted REQs before committing to canonical files.
- Source traceability: each imported REQ records `source_document`, `source_locator`, `confidence`, and `needs_confirmation` in its frontmatter.
- Unsupported formats (.pdf, .docx, .pages, images) are rejected with conversion guidance.
- 17/17 acceptance criteria passed in validation (commit `56dfa78`).
- Three-platform parity: Claude Code plugin, fallback path, and Codex agent.

### Documentation consolidation

- **README.md**: added `@opendesign-context` to Quick Start, complete command list with Read-only column, directory structure diagram with `context/current.json`, "Publish to GitHub" section listing which files to keep in Git versus which to gitignore, and "Use With Codex" walkthrough with clone/trust/hooks setup.
- **AGENTS.md**: now lists all 11 OpenDesign agents (init, context, discover, prd, review, advise, change, impact, migrate, check, import) with one-line descriptions.
- **RELEASE.md**: restructured with v0.4.0 as the current release; v0.3.0 and v0.2.0 preserved as historical notes.

### Adapter hardening

- **Codex sandbox_mode audit**: four read-only agents (advise, check, impact, review) changed from the legacy `workspace-read` to `read-only` for clarity and future-proofing.
- **Codex multi_agent_v2 timeout**: added `default_wait_timeout_ms = 480000` alongside the existing `min_wait_timeout_ms` so the project config stays valid even when the user's global default is still Codex's short built-in timeout.
- **Session-start hook**: `_find_project_root()` now walks up the directory tree looking for `opendesign/` or `.git/`, handling environments where Codex launches the hook from a subdirectory.
- **plugin.json**: bumped to `0.4.0`, added `opendesign-import` skill and `opendesign/import` command.

### .gitignore hardening

New entries for Python caches (`__pycache__/`, `*.py[cod]`), Claude local settings, and Trellis runtime/identity/task files, aligning with the "Publish to GitHub" guidance in README.md.

---

## Command List

| Command | Purpose | Read-only | Change |
|---------|---------|-----------|--------|
| `/opendesign:init` | Initialize the `opendesign/` directory structure | No | -- |
| `/opendesign:discover` | Scan the project, identify modules, detect owners | No | -- |
| `/opendesign:prd` | Generate REQ files and summary PRD | No | -- |
| `/opendesign:review` | Review requirements for quality and consistency | Yes | -- |
| `/opendesign:advise` | Evaluate proposed changes before committing | Yes | -- |
| `/opendesign:change` | Record a change and auto-run impact analysis | No | -- |
| `/opendesign:impact` | Analyze the impact radius of a change | Yes | -- |
| `/opendesign:check` | AC coverage check (requirement-code drift) | Yes | -- |
| `/opendesign:migrate` | Migrate old embedded REQ chapters to individual files | No | -- |
| `/opendesign:import` | Import requirements from .txt/.md/.markdown files | No | **v0.4 new** |
| `opendesign-context` | Load scoped requirements context (skill trigger) | Yes | -- |

Quick reference:

- **New project**: init, discover, prd
- **Import existing requirements**: import path/to/doc.md
- **Check existing requirements**: review
- **Propose a change**: advise
- **Record and analyze a change**: change (auto-triggers impact)
- **Verify after development**: check
- **Before coding**: context (load only must_read REQs)

---

## Recommended Flow

```
init → discover → prd → @opendesign-context → review → advise → change → impact → check
```

`/opendesign:change` auto-triggers impact analysis after confirmation. Use `--skip-impact` to opt out.

`/opendesign:import` is a standalone entry point -- provide a document path and the AI handles extraction through confirmation.

---

## Known Limitations

The following are not in v0.4.0:

- **CI/PR check (REQ-014)**: no automated requirement review or drift check in CI pipelines or PR workflows yet. Depends on impact and check maturing in interactive use first.
- **Multi-AI adapter docs (REQ-016)**: Cursor rules, Copilot instructions, and other AI tool adapters are not yet generated.
- **Drift check automation**: `/opendesign:check` is read-only (coverage report). Automatic code repair, CI gating, and REQ status consistency checks are deferred.
- **REQ-level owner**: owner detection is module-level. The `owner_override` field in REQ frontmatter is reserved but not auto-populated.
- **Marketplace review**: plugin.json is complete, but marketplace approval is not a v0.4 release prerequisite.

---

## Future Plans

| Priority | Feature | Status |
|----------|---------|--------|
| P1 | `/opendesign:import` | Done (v0.4.0) |
| P1/P2 | CI/PR check | v0.4.1 / v0.5 candidate |
| P2 | REQ-016 multi-AI adapter docs | Planned |
| -- | Drift check enhancement | Deferred |

---

## Acknowledgments

OpenDesign v0.4.0 was implemented across several commits:

- `56dfa78` and surrounding commits: `/opendesign:import` command, 17/17 ACs
- `5e2fd26`: journal and archive for v0.4 release preparation
- `431284b`: journal for import validation

---

# OpenDesign v0.3.0 发布

**发布时间**: 2026-05-22

v0.3 聚焦「需求粒度和变更链路」—— 把需求从 prd.md 内嵌章节升级为独立原子文件，打通 change→impact 自动联动，并加入需求漂移检查、marketplace 安装体验和 owner 自动识别。v0.3 不新增需求管理命令（核心 6 命令来自 v0.2），但对需求数据层做了结构性升级。

---

## 版本亮点

### 原子需求文件：每条 REQ 一个独立文件

v0.2 中所有 REQ 以 `### REQ-NNN` 章节嵌在 `prd.md` 里。v0.3 拆分为独立文件：

- `opendesign/requirements/REQ-NNN-<slug>.md` 为每条需求的 **canonical source**
- YAML frontmatter 提供机器可读字段（id, title, status, priority, module, depends_on, related_files 等）
- Markdown body 保持人类可读，适合 Git review
- `index.yaml` 的 requirements 列表可从 REQ 文件 frontmatter 自动同步
- `prd.md` 转为汇总视图——保留产品背景、范围、模块概览和 REQ overview table

迁移路径：

- `/opendesign:prd` 检测到旧版内嵌 REQ 时自动提示迁移
- `/opendesign:migrate` 作为显式手动入口，可单独调用
- 迁移需用户确认，旧 prd.md 自动备份为 `prd.md.bak`

### change → impact 自动联动

v0.2 中 change 和 impact 是两个独立命令，用户容易忘记跑 impact。v0.3 打通了这条链路：

- `/opendesign:change` 用户确认写入后**默认自动执行 impact 分析**
- impact 结果追加到 change record 的 `## Impact Analysis` 章节
- 支持 `--skip-impact` 显式跳过
- `/opendesign:impact` 保留为独立命令

### 需求漂移检查（REQ-013 最小版）

新命令 `/opendesign:check` 做 AC 覆盖度检查：

- 逐条 REQ 读验收标准
- 对照 `related_files` 中的代码判断每条 AC 的实现状态
- 输出按 REQ + AC 分组：covered / partial / missing / needs-confirmation
- 每条附 evidence（代码位置或缺失原因）、missing items、suggested follow-up
- 只读，不修改文件

### marketplace 安装体验

- `plugin.json` 完善：homepage、repository、description、keywords 等元数据完整
- Claude Code 插件可通过 `/plugin install opendesign` 安装
- fallback 路径（`.claude/skills/opendesign/`）保持完整，确保无插件环境可用
- Codex adapter 同步（10 个 TOML agent + hooks.json）

### owner 自动识别

- `/opendesign:discover` 扫描模块时自动跑 `git log` 检测最近提交者
- 提示用户确认后写入 `opendesign/ownership.yaml`
- 不静默写入——owner 分配始终需用户确认

---

## 命令列表

| 命令 | 用途 | 是否只读 | 变更 |
|------|------|----------|------|
| `/opendesign:init` | 初始化 `opendesign/` 需求目录 | 否 | — |
| `/opendesign:discover` | 扫描项目，识别模块 + owner 检测 | 否 | v0.3: owner 自动识别 |
| `/opendesign:prd` | 生成 REQ 文件（canonical）和 prd.md（汇总视图） | 否 | v0.3: 输出 REQ 文件而非内嵌章节 |
| `/opendesign:review` | 审查需求文档的质量、一致性和完整性 | 是 | — |
| `/opendesign:advise` | 评估需求修改想法，给出修改建议 | 是 | — |
| `/opendesign:change` | 记录需求变更 + 自动 impact | 否 | v0.3: 变更后自动联动 impact |
| `/opendesign:impact` | 分析变更影响范围 | 是 | — |
| `/opendesign:check` | AC 覆盖度检查（需求漂移检测） | 是 | **v0.3 新增** |
| `/opendesign:migrate` | 迁移旧版内嵌 REQ 到独立文件 | 否 | **v0.3 新增** |
| `opendesign-context` | 加载当前任务所需上下文（skill 触发） | 是 | v0.3: 适配 REQ 文件结构 |

使用场景速查：

- **新项目刚开始**：init → discover → prd
- **旧项目升级 v0.3**：migrate（迁移内嵌 REQ 到独立文件）
- **想检查现有需求质量**：review
- **想改需求但不确定影响**：advise
- **确认要改需求**：change（自动联动 impact）
- **改完需求想知道影响**：impact（独立运行）
- **开发完成后**：check（验证 AC 覆盖度）
- **开始编码前**：context（自动加载依赖上下文）

---

## 使用方式

### 安装

**Claude Code（推荐）**：

```
/plugin install opendesign
```

安装后自动获得所有 slash commands 和 skills。

**无插件环境（fallback）**：

将 `.claude/skills/opendesign/` 和 `.claude/commands/opendesign/` 复制到你的项目目录即可。

**Codex**：

确保项目根目录存在 `.codex/agents/opendesign-*.toml` 和 `.codex/hooks.json`，详见 `AGENTS.md`。

### 从 v0.2 升级

如果项目已有 v0.2 格式的 `opendesign/prd.md`（内嵌 `### REQ-NNN` 章节）：

```
/opendesign:migrate
```

AI 会检测旧格式，逐条提取 REQ 到独立文件，并将 prd.md 转为汇总视图。迁移前会请求确认，旧 prd.md 自动备份。

### 快速上手（新项目）

```
/opendesign:init
/opendesign:discover
/opendesign:prd
```

三步之后，项目根目录 `opendesign/` 下就有结构化需求文件，可直接提交到 Git。

---

## 推荐链路

```
init → discover → prd → review → advise → change → impact → check
  │        │        │       │        │        │        │        │
  │        │        │       │        │        │        │        └── 开发后验证
  │        │        │       │        │        │        └── change 自动触发
  │        │        │       │        │        └── 确认后记录变更
  │        │        │       │        └── 改前咨询 AI
  │        │        │       └── 主动审查需求质量
  │        │        └── 生成独立 REQ 文件 (v0.3 new)
  │        └── 自动识别模块 + owner (v0.3: owner auto-detect)
  └── 初始化需求目录结构
```

migrate 是独立入口，仅在旧项目升级时使用。

---

## 已知限制

以下能力不在 v0.3.0 范围内，将在后续版本实现：

- **多 AI 工具适配文档（REQ-016）**：尚未生成 Cursor rules、Copilot instructions 等适配说明。
- **CI/PR 检查**：尚不支持在 CI 流程或 PR 检查中自动运行需求审查或漂移检测。依赖 impact 和 check 先在实战中稳定。
- **漂移检查自动化修复**：`/opendesign:check` 仅输出覆盖度报告，不自动修复代码，不做 CI gate，不检查 REQ 状态一致性。
- **REQ 级 owner**：owner 识别为模块级粒度。REQ frontmatter schema 中预留了 `owner_override` 字段，但尚无自动填充逻辑。
- **marketplace 审核**：plugin.json 已完善，但 marketplace 审核通过不作为 v0.3 发布前置条件。

## 致谢

OpenDesign v0.3.0 分两个批次实现：

- `2890169`：P1 -- 原子需求文件（YAML frontmatter + Markdown body）+ change->impact 自动联动
- `ee77143`：P2 -- 需求漂移检查 + marketplace 元数据 + owner 自动识别

---

# OpenDesign v0.2.0 发布

**发布时间**: 2026-05-21

v0.2 新增 6 个需求管理命令，覆盖从模糊想法发现到需求变更管理的完整链路。结合 v0.1 的目录初始化和上下文加载能力，OpenDesign 现在可以陪伴一个产品需求从零开始，经历澄清、结构化、审查、变更、影响分析，直到交给 AI 编程工具执行。

---

## 版本亮点

### 从模糊想法到结构化 PRD

在 v0.1 有了项目骨架之后，v0.2 补上了需求内容的生成能力。你现在可以：

1. 用 `/opendesign:discover` 让 AI 扫描项目并自动识别模块结构
2. 用 `/opendesign:prd` 让 AI 基于模块和已有信息生成完整的 PRD 文档
3. 用 `/opendesign:review` 让 AI 帮你审查 PRD 是否存在冲突、遗漏或范围失控
4. 用 `/opendesign:advise` 在动手改需求前先咨询 AI 是否合理、有什么风险

### 从需求变更到影响分析

需求必然变化，v0.2 让变化变得可控：

5. 用 `/opendesign:change` 记录需求变更，生成独立 change record，更新受影响的 REQ 和模块文档
6. 用 `/opendesign:impact` 分析变更的影响范围 —— 哪些模块、哪些负责人、哪些代码路径需要关注，按风险等级输出报告

### 双平台支持

所有 6 个新命令同时提供 Claude Code 插件 skill 和 Codex TOML agent 两种实现。两种工具读取同一套 `opendesign/` 需求数据源，互不干扰。

### Trellis 桥接增强

v0.1 的 Trellis 检测仅在 init 阶段。v0.2 将检测扩展到 context 加载、需求变更和影响分析三个新节点。当 `.trellis/` 存在时，AI 会主动建议创建或更新 Trellis 任务；不存在时无任何副作用。

---

## 命令列表

| 命令 | 用途 | 是否只读 |
|------|------|----------|
| `/opendesign:init` | 初始化 `opendesign/` 需求目录 | 否 |
| `/opendesign:discover` | 扫描项目文件树，识别模块并生成模块文档 | 否 |
| `/opendesign:prd` | 生成或更新结构化 PRD | 否 |
| `/opendesign:review` | 审查需求文档的质量、一致性和完整性 | 是 |
| `/opendesign:advise` | 评估需求修改想法是否合理，给出修改建议 | 是 |
| `/opendesign:change` | 处理需求变更，创建变更记录并更新需求文档 | 否 |
| `/opendesign:impact` | 分析变更影响范围，输出影响报告 | 是 |
| `opendesign-context` | 加载当前任务所需的上下文（skill 触发） | 是 |

使用场景速查：

- **新项目刚开始**：init → discover → prd
- **想检查现有需求质量**：review
- **想改需求但不确定影响**：advise
- **确认要改需求**：change
- **改完需求想知道影响**：impact
- **开始编码前**：context（自动加载依赖上下文）

---

## 使用方式

### 安装

**Claude Code（推荐）**：

```
/plugin install opendesign
```

安装后自动获得所有 slash commands 和 skills。

**无插件环境（fallback）**：

将 `.claude/skills/opendesign/` 和 `.claude/commands/opendesign/` 复制到你的项目目录即可。

**Codex**：

确保项目根目录存在 `.codex/agents/opendesign-*.toml` 和 `.codex/hooks.json`，详见 `AGENTS.md`。

### 快速上手

```
/opendesign:init
/opendesign:discover
/opendesign:prd
```

三步之后，你的项目根目录 `opendesign/` 下就有一套可提交到 Git 的结构化需求文档。

---

## 推荐链路

```
init → discover → prd → review → advise → change → impact
  │        │        │       │        │        │        │
  │        │        │       │        │        │        └── 变更后分析影响范围
  │        │        │       │        │        └── 确认后记录变更
  │        │        │       │        └── 改前咨询 AI 是否合理
  │        │        │       └── 主动审查需求文档质量
  │        │        └── 生成完整 PRD
  │        └── 自动识别项目模块
  └── 初始化需求目录结构
```

这不是必须严格遵守的顺序。你可以根据实际情况跳过或循环任意环节。

---

## 已知限制

以下能力不在 v0.2.0 范围内，将在后续版本实现：

- **原子需求文件**：当前需求以 `prd.md` 中的 `### REQ-NNN` 章节形式存在，尚未生成独立的 `opendesign/requirements/REQ-NNN-*.md` 文件。
- **命令链自动触发**：命令之间不会自动串联。例如 `/opendesign:change` 完成后不自动触发 `/opendesign:impact`，需要用户手动执行。
- **CI/PR 集成**：尚不支持在 CI 流程或 PR 检查中自动运行需求审查或漂移检测。
- **需求漂移检查**：`/opendesign:check`（REQ-013）尚未实现，开发后检查代码是否符合需求的自动化能力将在后续版本加入。
- **变更后的自动提醒**：员工不会在打开 AI 工具时自动收到相关模块变更提醒，需要手动运行 `/opendesign:impact` 查看。
- **owner 身份自动识别**：owner 信息依赖 `opendesign/ownership.yaml` 手动维护，尚未对接 Git 用户或环境变量自动识别。

---

## 下一步计划

v0.3.0 计划方向：

- **原子需求文件（REQ-003）**：每条需求独立文件，支持引用和变更追踪。
- **需求漂移检查（REQ-013）**：开发完成后检查实现是否符合最新需求和验收标准。
- **多 AI 工具适配文档（REQ-016）**：生成 Cursor rules、Copilot instructions 等适配说明。
- **CI/PR 检查**：在 PR 中自动提示需求变更影响。
- **owner 自动识别**：基于 Git 配置或环境变量自动识别当前员工。

---

## 致谢

OpenDesign v0.2.0 是三个批次的 PR 逐步叠加而成：

- `e77718c`：`/opendesign:discover` 与 `modules/` 基础设施
- `5a2d1dc`：`/opendesign:prd`、`/opendesign:review`、`/opendesign:advise`
- `15e742f`：`/opendesign:change` 与 `/opendesign:impact`

感谢所有参与测试、反馈和建议的贡献者。
