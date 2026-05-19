# OpenDesign MVP 端到端验收

**状态**: Draft
**类型**: Validation — 只验证，不新增功能

## Goal

对已完成的 OpenDesign MVP（Claude Plugin + Codex Adapter + Trellis Bridge）做端到端验收，确认各路径可用，发现 bug 和 release blocker，输出验收报告和改进建议。

## 核心约束

- **不新增功能**，不修改已有的 skill/agent/command/hook 逻辑
- 只通过测试发现问题并记录
- 如果发现 bug，记录到 bug-list.md，不在本任务中修复

## 验收范围

### 1. Claude Plugin 路径

在一个干净（无 `opendesign/`、无 `.trellis/`）的项目中：

- [ ] `/opendesign:init` 可执行，创建 `opendesign/prd.md` + `opendesign/index.yaml` + `opendesign/context/current.json`
- [ ] 生成的 3 个文件符合 Core Spec 规范
- [ ] Plugin skill（`opendesign-init`、`opendesign-context`）可正常加载

### 2. Claude 项目内 Fallback

在没有安装 Plugin 的项目中：

- [ ] `.claude/skills/opendesign/init/SKILL.md` 可被 AI 加载执行
- [ ] `.claude/skills/opendesign/context/SKILL.md` 可被 AI 加载执行
- [ ] Fallback 行为和 Plugin 路径一致

### 3. Codex Adapter

在项目中：

- [ ] `.codex/agents/opendesign-init.toml` 格式正确，agent 可被识别
- [ ] `.codex/agents/opendesign-context.toml` 格式正确，agent 可被识别
- [ ] AGENTS.md 包含 OpenDesign 指引
- [ ] hooks.json SessionStart hook 格式正确

### 4. 无 Trellis 时的独立链路

在无 `.trellis/` 的项目中：

- [ ] Claude 路径：init → context loading → 基于需求制定开发计划
- [ ] Codex 路径：init → context loading → 基于需求制定开发计划
- [ ] AI 能读取 `context/current.json` 的 `must_read` 文件
- [ ] AI 不默认读取无关需求文件
- [ ] 不出现 Trellis 相关提示

### 5. 有 Trellis 时的桥接

在有 `.trellis/` 的项目中：

- [ ] init 完成后提示 Trellis 存在
- [ ] 可从 `context/current.json` 的 `must_read` 推导 `implement.jsonl` 条目
- [ ] Trellis task prd.md 可引用 OpenDesign REQ ID

### 6. 重复执行保护

- [ ] 重复执行 init 不覆盖已有 `opendesign/prd.md`
- [ ] 重复执行 init 不覆盖已有 `opendesign/index.yaml`
- [ ] 重复执行 init 不覆盖已有 `opendesign/context/current.json`
- [ ] 部分文件缺失时，只创建缺失的文件

### 7. must_read 上下文隔离

- [ ] AI 只读取 `must_read` 中的文件
- [ ] `may_need` 中的文件不默认加载
- [ ] `do_not_read_by_default` 中的文件不自动加载
- [ ] 跨模块时 AI 先说明原因再请求读取

## 产出文件

| 文件 | 说明 |
|------|------|
| `validation-report.md` | 逐项验收结果，pass/fail/blocked |
| `bug-list.md` | 发现的 bug，含复现步骤和严重程度 |
| `release-blockers.md` | 阻止发布的阻塞问题 |
| `next-iteration-recommendation.md` | 下一迭代改进建议 |

## Out of Scope

- 新增功能或修改已有代码
- `/opendesign:discover`、`:change`、`:impact`、`:review`、`:advise`、`:check` 等非 MVP 命令
- modules/、requirements/、changes/、decisions/ 子目录
- 性能测试
- 第三方平台（Cursor、Copilot、Gemini）验证
