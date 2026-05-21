# 规划 opendesign v0.3 优先级

## Goal

确定 v0.3.0 的功能优先级和范围边界。v0.3 聚焦「需求粒度和变更链路」——把需求文件粒度、变更影响和开发后检查闭环打稳。

## What I already know

* v0.2.0 今天（2026-05-21）发布，包含 6 个命令：discover, prd, review, advise, change, impact
* RELEASE.md 中已列出 v0.3 初步方向：原子需求文件(REQ-003)、需求漂移检查(REQ-013)、多AI工具适配(REQ-016)、CI/PR检查、owner自动识别
* 当前 REQ 以 `### REQ-NNN` 章节嵌入 `prd.md`，没有独立文件
* change → impact 之间是断开的：change 完成后只在 step 11 提示"下一步建议运行 impact"
* 项目结构：Claude Code plugin (`.claude-plugin/`) + fallback skills (`.claude/skills/opendesign/`) + Codex agents (`.codex/agents/`)
* 双平台适配已在 v0.2 完成

## v0.3 优先级（已确认）

| 优先级 | 功能 | 说明 |
|--------|------|------|
| P1 | requirements/REQ-NNN.md 原子需求文件 | 每条需求独立文件，支持引用和变更追踪 |
| P1 | 更完整的 change → impact 联动 | 变更后自动触发影响分析，而非仅提示 |
| P2 | REQ-013 需求漂移检查（最小版） | 开发后检查代码是否符合需求 |
| P2 | marketplace 正式安装体验 | 不阻塞发布 |
| P2/P3 | owner 自动识别 | 基于 Git 配置或环境变量 |

## Out of Scope（推迟到 v0.4）

* REQ-016: 多 AI 工具适配文档（Cursor rules、Copilot instructions 等）
* CI/PR 检查（依赖 impact 和 drift check 先稳定）
* 理由：v0.3 不应该变成平台扩张版本，先把核心闭环打稳

## Assumptions (temporary)

* 原子需求文件的目标是为后续的漂移检查(REQ-013)和 CI/PR 集成做基础设施
* change→impact 联动指的是在 change 命令内部自动调用 impact 分析，而非仅提示
* 漂移检查"最小版"意味着先做最核心的检查逻辑，暂不覆盖边缘场景

## Decision: 原子需求文件格式

**Context**: 需要为 `requirements/REQ-NNN-<slug>.md` 选定文件格式
**Decision**: YAML frontmatter + Markdown body（方案 A）
**Consequences**:
- frontmatter 提供稳定机器字段，方便 index.yaml 自动生成、impact 分析、drift check、CI 集成
- Markdown body 保持人类可读，适合 Git review
- 需要 parser 提取 frontmatter（Python `yaml` 库 + 简单的 `---` 分隔符解析）
- 文件命名：`requirements/REQ-NNN-<slug>.md`（如 `requirements/REQ-003-atomic-requirement-files.md`）

### Frontmatter Schema（草案）

```yaml
---
id: REQ-003
title: 原子需求文件
status: Draft          # Draft | Confirmed | In-Progress | Deprecated
priority: P0           # P0 | P1 | P2 | P3
module: core           # 所属模块 slug
created: 2026-05-19
updated: 2026-05-21
depends_on: []         # 依赖的其他 REQ ID 列表
related_files: []      # 相关代码路径 glob
---
```

## Decision: change → impact 联动

**Context**: 当前 change 和 impact 是两个独立命令，用户容易忘记跑 impact
**Decision**: 组合方案——默认自动运行 impact，允许显式跳过
**Consequences**:
1. `/opendesign:change` 用户确认写入后，默认自动执行 impact
2. impact 结果追加到 change record 的 `## Impact Analysis` 章节
3. 用户可通过 `--skip-impact` 或明确要求跳过
4. `/opendesign:impact` 保留为独立命令，用于复跑、补跑和专项分析
5. 自动 impact 只输出 affected modules/files + suggested tasks，不直接修改代码或创建 Trellis task

## Decision: REQ-013 漂移检查最小版

**Context**: 需要划定最小版边界，避免范围蔓延
**Decision**: v0.3 最小版只做 AC 覆盖度检查，通过 `/opendesign:check` 命令触发
**Scope**:
- 逐条 REQ 读验收标准，对照 `related_files` 中的代码判断每条 AC 的实现状态
- 输出按 REQ + AC 分组：covered / partial / missing / needs-confirmation
- 每条附 evidence（代码中的具体实现位置或缺失原因）、missing items、suggested follow-up
**Out of Scope (v0.3)**:
- 不自动运行测试
- 不自动修复代码
- 不做 CI/PR gate
- 不检查 REQ 状态一致性（In-Progress vs git diff）
- 不检查 change record affected files ↔ git diff 对应关系
**Consequences**: 最小版为后续 CI 集成和自动修复打基础，v0.4 可扩展自动化和门禁能力

## Decision: marketplace 安装体验

**Context**: 当前插件仅本地可用，未发布到 marketplace
**Decision**: marketplace 为主 + 本地 fallback 为辅；marketplace 审核不阻塞 v0.3 发布
**Scope**:
- 完善 `plugin.json`（修复 homepage、补充 metadata）
- 准备 marketplace 发布所需文档和描述
- 保留 `.claude/skills/opendesign/` fallback 路径，确保无插件环境可用
- 提交 marketplace 审核，但不以审核通过为 v0.3 发布前置条件
**Out of Scope**: 无

## Decision: owner 自动识别

**Context**: 当前 owner 依赖 `ownership.yaml` 手动维护，需要基础自动识别能力
**Decision**: 模块级粒度 + 自动检测提示确认（不静默写入）
**Scope**:
- discover/prd 时基于 `git log` 检测模块路径的最近提交者
- 提示用户确认后再写入 `ownership.yaml`
- REQ 级 owner 不作为 v0.3 默认能力，仅在 REQ frontmatter schema 中预留 `owner_override` 字段
- 所有 owner 写入都需用户确认
**Consequences**: 降低手动维护负担，但不失去用户对 owner 分配的控制权

---

## Final Summary

### v0.3 完整优先级

| 优先级 | 功能 | 核心决策 |
|--------|------|----------|
| P1 | requirements/REQ-NNN.md 原子需求文件 | YAML frontmatter + Markdown body |
| P1 | change → impact 联动 | 默认自动运行 impact，可 `--skip-impact` 跳过 |
| P2 | REQ-013 需求漂移检查最小版 | 仅 AC 覆盖度检查（covered/partial/missing/needs-confirmation）|
| P2 | marketplace 正式安装体验 | marketplace 为主 + fallback 为辅，审核不阻塞发布 |
| P2/P3 | owner 自动识别 | 模块级 + `git log` 检测 + 用户确认 |

### Out of Scope（推迟到 v0.4）

* REQ-016: 多 AI 工具适配文档
* CI/PR 检查
* REQ 级 owner（仅 schema 预留）
* 漂移检查的自动化修复/CI gate/状态一致性检查

## Requirements (evolving)

* [待讨论后填充]

## Acceptance Criteria (evolving)

* [ ] v0.3 优先级列表达成共识
* [ ] 每个 P1 项有明确的验收标准
* [ ] 范围边界（包含/不包含）清晰

## Decision (ADR-lite)

**Context**: v0.3 候选池包含 8 项（用户提议 3 项 + RELEASE.md 5 项），需要聚焦
**Decision**: v0.3 聚焦「需求粒度和变更链路」—— P1 原子 REQ 文件 + change→impact 联动；P2 漂移检查最小版 + marketplace + owner 识别。CI/PR 和多 AI 适配推迟到 v0.4
**Consequences**: v0.4 会是平台扩展版本（多 AI + CI 集成），v0.3 打稳需求数据层基础

## Technical Notes

* 相关文件：`.claude-plugin/plugin.json`, `.claude/skills/opendesign/*/SKILL.md`, `.codex/agents/opendesign-*.toml`
* RELEASE.md 中的已知限制是 v0.3 规划的起点
* v0.2 的 Trellis 桥接有 4 个检测点（init后、context加载时、change后、impact后）
