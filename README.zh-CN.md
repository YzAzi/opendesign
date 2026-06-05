# OpenDesign

[English README](README.md)

面向 AI 编程助手的需求漂移检测与最小上下文控制层。

OpenDesign 让产品需求、代码、测试和 AI coding agents 在需求变化后仍然保持同步。它会在仓库中创建结构化的 `opendesign/` 目录，把需求拆成稳定的 REQ 文件，记录需求变更，分析影响范围，并让 AI 只读取当前任务真正需要的上下文。

OpenDesign 不是视觉设计工具，不是 Jira 替代品，也不是一次性 PRD 生成器。它是一个需求控制层，适合使用 Claude Code、Codex、Trellis 或其他 AI 辅助开发流程的个人和团队。

## 为什么需要 OpenDesign

AI 编程助手在产品意图明确、需求可追踪、上下文范围受控时效果更稳定。真实项目里，第一次生成代码之后更容易出现这些问题：

- 需求留在聊天记录里，没有进入 Git。
- 产品需求变了，但 AI 没有同步修改受影响的代码、测试或模块。
- AI 读取了过多上下文，被旧需求或无关模块带偏。
- 验收标准写了，但没有人持续检查实现是否仍然满足它们。

OpenDesign 把需求变成仓库内的工程资产：

- `REQ-NNN` 文件是单条需求的 canonical source。
- `changes/` 记录需求变更和影响分析。
- `index.yaml` 映射需求、模块、owner、代码路径和测试路径。
- `context/current.json` 告诉 AI 哪些文件必须读、哪些可能需要、哪些默认跳过。
- `/opendesign:check` 根据验收标准报告需求和代码之间的漂移。
- `scripts/opendesign_check.py` 可以在本地或 CI 中运行同一套校验和漂移报告。

## 安装

**Claude Code marketplace 安装：**

```
/plugin install opendesign
```

这个方式只有在插件发布到 marketplace 后才可用。如果 marketplace 里还没有 `opendesign`，先使用本地插件目录。

**Claude Code 本地插件目录：**

```bash
claude --plugin-dir ./.claude-plugin
```

从仓库根目录运行，或者把 `.claude-plugin/` 复制到其他项目后指向对应路径。

**无插件 fallback：**

把 `.claude/skills/opendesign/` 和 `.claude/commands/opendesign/` 复制到你的项目根目录。

**Codex：**

把 `.codex/agents/opendesign-*.toml`、`.codex/hooks.json` 和完整的 `.codex/hooks/` 目录复制到项目根目录。`hooks.json` 会调用 `.codex/hooks/` 里的 Python 脚本，所以只复制 JSON 文件不够。

## 快速开始

新项目：

```
/opendesign:init
/opendesign:discover
/opendesign:prd
@opendesign-context
```

前三个命令会初始化需求工作区。开始写代码前，运行 `@opendesign-context`，只加载当前任务范围内的 REQ。

如果已有需求文档，最快的价值验证路径是：

```
/opendesign:init
/opendesign:import docs/requirements.md
/opendesign:change "修改一条会影响代码和测试的需求"
/opendesign:check
```

这条路径展示 OpenDesign 的核心闭环：导入需求、记录变更、分析影响、检查实现是否仍然满足最新验收标准。

## 在线 Demo

独立 demo 仓库完整展示 GitHub 里的 OpenDesign 闭环：

- 仓库：[YzAzi/opendesign-demo](https://github.com/YzAzi/opendesign-demo)
- 失败漂移 PR：`demo/drift-magic-link` -> `main`
- 修复通过 PR：`demo/fix-magic-link` -> `demo/drift-magic-link`

失败 PR 会故意新增 magic-link login 的 `REQ-002`，但不更新实现代码。OpenDesign Check 应该失败，PR comment 会显示部分 AC 覆盖不足，并 @auth owner。

通过 PR 会实现并测试 magic-link login。OpenDesign Check 应该通过，并显示 `REQ-002` 的验收标准全部 covered。

如果 GitHub PR 页面显示 `This branch has no conflicts with the base branch`，那只表示没有合并冲突，不代表 OpenDesign 检查通过。真正要看的是 `OpenDesign Check / Validate requirements and drift`。漂移 demo 正常时，失败 PR 上这个 check 是红的，修复 PR 上是绿的。

## 产品定位

OpenDesign 更接近 AI coding agents 的需求治理层。

| 类别 | 主要作用 | OpenDesign 的差异 |
|------|----------|-------------------|
| Spec-driven development 工具 | 把规格转成计划、任务和实现步骤 | OpenDesign 更关注需求长期维护、变更影响、最小上下文和需求漂移检查 |
| 产品/项目管理工具 | 管理 roadmap、issue、owner 和交付状态 | OpenDesign 把需求留在 Git 中，并让 AI coding agents 可以直接读取 |
| AI 编程助手 | 生成、修改和审查代码 | OpenDesign 给 AI 编程助手提供更小、更新、更可追踪的需求上下文 |

## 命令

| 命令 | 用途 | 是否只读 |
|------|------|----------|
| `/opendesign:init` | 初始化 `opendesign/` 目录结构 | 否 |
| `/opendesign:discover` | 扫描项目，识别模块和 owner | 否 |
| `/opendesign:prd` | 生成 REQ 文件和 PRD 汇总视图 | 否 |
| `/opendesign:review` | 审查需求质量、一致性和完整性 | 是 |
| `/opendesign:advise` | 在提交变更前评估需求修改想法 | 是 |
| `/opendesign:change` | 记录需求变更并自动运行影响分析 | 否 |
| `/opendesign:impact` | 分析变更影响范围 | 是 |
| `/opendesign:check` | 检查验收标准覆盖度和需求-代码漂移 | 是 |
| `/opendesign:migrate` | 把旧版内嵌 REQ 迁移成独立文件 | 否 |
| `/opendesign:import` | 从 `.txt`、`.md`、`.markdown` 导入需求 | 否 |

`@opendesign-context` 是 skill trigger，不是 slash command。它会读取 `opendesign/index.yaml`、`opendesign/context/current.json`，并只加载 `must_read` 中列出的需求文件。

## 推荐流程

```
init → discover → prd → @opendesign-context → review → advise → change → impact → check
```

`/opendesign:change` 在用户确认后会默认自动触发影响分析。可以用 `--skip-impact` 跳过。

`/opendesign:import` 是独立入口：提供 `.txt`、`.md` 或 `.markdown` 文件后，AI 会提取候选 REQ、澄清模糊项，并在确认后写入 canonical REQ 文件。不支持的格式如 `.pdf`、`.docx`、`.pages` 和图片会被拒绝，并给出转换建议。

## 从 v0.2 升级

如果你的 `opendesign/prd.md` 仍然包含旧版内嵌的 `### REQ-NNN` 章节：

```
/opendesign:migrate
```

这个命令会把每条 REQ 提取成独立的 `requirements/REQ-NNN-<slug>.md` 文件，并加上 YAML frontmatter。

## 目录结构

```
opendesign/
├── index.yaml              # 模块和需求拓扑
├── prd.md                  # 带 REQ overview table 的汇总视图
├── context/
│   └── current.json        # AI 上下文 manifest
├── ownership.yaml          # 模块到 owner 的映射
├── requirements/           # canonical REQ 文件，每条需求一个文件
│   └── REQ-NNN-<slug>.md
├── modules/                # 模块说明
└── changes/                # 需求变更记录
```

## 在 Codex 中使用

推荐其他用户 clone 仓库，而不是下载 ZIP：

```bash
git clone https://github.com/<your-name>/<repo>.git
cd <repo>
```

然后在自己的 `~/.codex/config.toml` 中启用 hooks 并信任该项目：

```toml
[features]
hooks = true

[projects."/absolute/path/to/the/repo"]
trust_level = "trusted"
```

在 Codex 打开仓库后，运行一次 `/hooks` 并批准项目 hooks。之后可以使用：

- `@opendesign-init`
- `@opendesign-context`
- `@opendesign-discover`
- `@opendesign-prd`
- `@opendesign-review`
- `@opendesign-advise`
- `@opendesign-change`
- `@opendesign-impact`
- `@opendesign-check`
- `@opendesign-migrate`
- `@opendesign-import`

## 链接

- [Release Notes](RELEASE.md)
- [Agent Instructions](AGENTS.md)
- [GitHub Actions 集成](docs/integrations/github-actions.zh-CN.md)
- [Standalone Demo](https://github.com/YzAzi/opendesign-demo)

当前仓库尚未指定 License。
