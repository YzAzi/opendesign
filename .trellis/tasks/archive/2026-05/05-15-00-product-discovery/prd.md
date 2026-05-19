# Product Discovery: OpenDesign MVP定义与实现计划

**状态**: Confirmed | **确认时间**: 2026-05-15

## Goal

审阅 `docs/opendesign-prd.md`，收敛 MVP 范围，产出可执行的四步实现计划。

OpenDesign MVP 的定位：**Claude Code/Codex 的需求上下文插件/适配层**，负责初始化和维护 `opendesign/` 需求目录，让 AI 按需读取稳定需求上下文来执行开发。Trellis 是可选增强，不影响核心链路验收。

## 关键澄清

1. **OpenDesign 不是独立后台/CLI 工具**，是 Claude Code/Codex 的插件。
2. **AI 是执行引擎**：Skill 定义流程规则，Command 是用户入口，AI 按 Skill 指引创建文件。
3. **Trellis 可选**：没有 Trellis 时 Claude/Codex 必须独立完成 init → context → 开发的完整链路。
4. **产物**：Skills（SKILL.md）+ Commands（slash commands）+ Agents（TOML/Markdown）。

## 核心链路

```
用户在 Claude/Codex 中执行 /opendesign:init
→ AI 按 opendesign-init skill 的规则，在项目根目录创建:
    opendesign/prd.md
    opendesign/index.yaml
    opendesign/context/current.json
→ AI 按 context.current.must_read 读取需求上下文
→ AI 基于需求制定开发计划或执行开发
→ [可选] 如果存在 .trellis/，提示可创建 Trellis task
```

## Requirements

1. **Core Spec** — 平台无关的目录结构规范、3 个文件的 schema、上下文选择规则
2. **Claude MVP** — Plugin 包 + 项目内 fallback，`/opendesign:init` slash command
3. **Codex 适配** — Agent（TOML）+ hooks，复用 Core Spec
4. **Trellis 可选增强** — context manifest 可被 Trellis task 引用（不阻塞 Step 1-3 验收）

## Acceptance Criteria

- [ ] 用户在 Claude Code 中执行 `/opendesign:init`，AI 在项目根目录生成 `opendesign/prd.md` + `opendesign/index.yaml` + `opendesign/context/current.json`
- [ ] prd.md 包含稳定 REQ ID（REQ-001, REQ-002...）
- [ ] index.yaml 包含模块/需求/owner 映射，schema 预留 depends_on、changes、decisions 字段
- [ ] context/current.json 包含 must_read / may_need / do_not_read_by_default
- [ ] AI 开发前读取 context manifest，只关注 must_read 文件
- [ ] 重复执行 `/opendesign:init` 不覆盖已有文件（冲突提示或增量更新）
- [ ] Claude Plugin 包可安装，项目内 skill 可手动复制
- [ ] Codex agent 能完成与 Claude 相同的初始化流程
- [ ] 无 Trellis 时链路完整可用；有 Trellis 时可进一步创建 task

## Out of Scope

- `/opendesign:discover`、`:change`、`:impact`、`:review`、`:advise`、`:check` 命令
- modules/、requirements/、changes/、decisions/ 子目录
- Cursor/Gemini/其他平台适配
- 数据库、Web UI、后端服务
- 自动从模糊想法生成完整 PRD（用户已有需求或由 AI 辅助填写模板）

## 实现计划

```
Step 1: Core Spec（本任务直接产出）
├── opendesign/ 目录结构规范
├── prd.md 模板（含 REQ ID 格式）
├── index.yaml schema（预留扩展字段）
├── context/current.json schema
└── 上下文选择规则（先读 index → 再读 context → 只读 must_read）

Step 2: Claude MVP（子任务 01-opendesign-claude-mvp）
├── .claude-plugin/plugin.json
├── skills/opendesign-init/SKILL.md   ← AI 按此规则创建文件
├── skills/opendesign-context/SKILL.md
├── commands/opendesign/init.md        ← 用户入口
└── 项目内 .claude/skills/opendesign/ fallback 路径

Step 3: Codex 适配（子任务 02-opendesign-codex-adapter）
├── .codex/agents/opendesign-init.toml
├── .codex/agents/opendesign-context.toml
├── .codex/hooks.json（可选 session-start 注入）
└── AGENTS.md 补充 OpenDesign 指引

Step 4: Trellis 可选增强（子任务 03-opendesign-trellis-enhance）
├── Trellis task 引用 opendesign context 的约定
├── 检测 .trellis/ 存在时的提示逻辑
└── implement.jsonl 与 context manifest 的桥接
```

## Decisions (ADR-lite)

### ADR-1: MVP 文件范围
- **Decision**: 只生成 prd.md + index.yaml + context/current.json
- **Constraints**: prd.md 含 REQ ID；index.yaml 预留扩展字段；owner 信息在 index.yaml 中
- **Deferred**: modules/、requirements/、changes/、decisions/

### ADR-2: 实现顺序
- **Decision**: Core Spec → Claude MVP → Codex 适配 → Trellis 增强
- **Reason**: Claude Skill/Command/Hook 机制更成熟，先验证再移植

### ADR-3: 插件分发
- **Decision**: Claude Plugin 包为主，项目内 skill 为 fallback
- **Codex**: 项目级 .codex/ 配置

### ADR-4: Trellis 定位
- **Decision**: 可选增强，不阻塞 Step 1-3
- **Reason**: 核心用户是 Claude/Codex，Trellis 用户是子集

## Definition of Done

- PRD refinement 完成并获用户确认 ✓
- Core Spec（Step 1）已产出
- Step 2-4 拆分为独立 Trellis 子任务
- 不写业务代码（本任务是 planning only）

## Technical Notes

- 源文档: `docs/opendesign-prd.md`
- Trellis 工作流: `.trellis/workflow.md`
- 已填充 spec: `.trellis/spec/backend/` + `.trellis/spec/frontend/`
- 项目根目录无 git 仓库
