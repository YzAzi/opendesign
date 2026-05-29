# 实现 P1: 原子需求文件 + change→impact 联动

## Goal

实现 v0.3 两个 P1 功能：将 REQ 从 prd.md 内嵌章节拆分为独立 `requirements/REQ-NNN-<slug>.md` 文件，并让 `/opendesign:change` 确认后自动运行 impact 分析。

## 引用决策

来源：`.trellis/tasks/archive/2026-05/05-21-v0.3-priority-planning/prd.md`

### 原子需求文件

- 格式：YAML frontmatter + Markdown body
- 命名：`requirements/REQ-NNN-<slug>.md`
- Frontmatter schema：id, title, status, priority, module, created, updated, depends_on, related_files
- index.yaml 可从 REQ 文件自动生成

### change → impact 联动

- `/opendesign:change` 确认写入后默认自动执行 impact
- impact 结果追加到 change record 的 `## Impact Analysis` 章节
- 支持 `--skip-impact` 跳过
- `/opendesign:impact` 保留为独立命令

## What I already know

* 当前所有 REQ 以 `### REQ-NNN` 章节嵌入 `prd.md`
* 涉及的 skill 文件：`.claude/skills/opendesign/{prd,discover,change,review,advise,impact,context,init}/SKILL.md`
* 涉及的 plugin skill：`.claude-plugin/skills/opendesign-*/SKILL.md`
* 涉及的 Codex agent：`.codex/agents/opendesign-*.toml`
* 涉及的 command：`.claude/commands/opendesign/{init,discover,prd,review,advise,change,impact}.md`
* 涉及的 plugin command：`.claude-plugin/commands/opendesign/*.md`
* index.yaml 当前手动维护

## Decision: REQ 文件与 prd.md 关系

**Context**: 引入独立 REQ 文件后需定义与 prd.md 的关系
**Decision**: 方案 A — REQ 文件为权威源，prd.md 为汇总视图
**Consequences**:
- `requirements/REQ-NNN-<slug>.md` 是每条需求的 canonical source
- prd.md 保留产品背景、范围、模块概览和 REQ overview table，不再保存完整 REQ 正文
- 首次检测到旧版 prd.md 内嵌 REQ 章节时，提示用户迁移，不自动破坏性改写
- 用户确认后提取 REQ 到独立文件，prd.md 转为汇总视图
- 禁止双写完整 REQ 内容（防止漂移）

## Decision: discover 不生成 REQ 文件

**Context**: discover 扫描项目结构识别模块，REQ 是产品需求层概念
**Decision**: discover 继续只管模块发现，不生成 REQ 文件。REQ 文件由 prd/change 管理
**Consequences**: discover 需适配读取 REQ 文件中的 `related_files` 来辅助模块-代码路径关联

## Decision: 迁移策略

**Context**: 旧项目 prd.md 有内嵌 `### REQ-NNN` 章节，需迁移到 `requirements/` 独立文件
**Decision**: 方案 C — prd 自动检测提示 + 独立 migrate 命令双入口
**Consequences**:
- `/opendesign:prd` 运行时检测 prd.md 中的内嵌 REQ 章节，如有则提示迁移
- `/opendesign:migrate` 作为显式手动入口，可单独调用
- 迁移必须用户确认，不默认覆盖已有 REQ 文件
- 迁移流程：逐条提取 REQ → 写 `requirements/REQ-NNN-<slug>.md` → prd.md 转为汇总视图

## Requirements

### 原子需求文件

* `opendesign/requirements/REQ-NNN-<slug>.md` 为每条需求的 canonical source
* YAML frontmatter 包含：id, title, status, priority, module, created, updated, depends_on, related_files, owner_override(预留)
* Markdown body 包含需求描述和验收标准
* slug 从 REQ title 自动派生（kebab-case）
* index.yaml 的 requirements 列表可从 REQ 文件 frontmatter 自动生成
* prd.md 保留产品目标、范围、模块概览、REQ overview table，不嵌入完整 REQ 正文
* discover 不生成 REQ 文件，但能读取 REQ 文件的 related_files 辅助模块关联
* 迁移：prd 自动检测 + migrate 命令，需用户确认

### change → impact 联动

* `/opendesign:change` 用户确认写入后默认自动执行 impact 分析
* impact 结果追加到 change record 的 `## Impact Analysis` 章节
* 支持 `--skip-impact` 显式跳过
* `/opendesign:impact` 保留为独立命令

## Acceptance Criteria

* [ ] `requirements/REQ-NNN-<slug>.md` 按 YAML frontmatter + Markdown 生成
* [ ] prd 命令生成 REQ 文件而非内嵌章节
* [ ] prd.md 转为汇总视图（overview table，不嵌入完整 REQ）
* [ ] prd 命令检测旧版内嵌 REQ 并提示迁移
* [ ] migrate 命令可独立运行，迁移旧版 REQ 到文件
* [ ] discover 适配新 REQ 文件结构
* [ ] change 命令更新 REQ 文件而非 prd.md 内嵌章节
* [ ] review/advise/impact/context 适配读取 REQ 文件
* [ ] index.yaml 从 REQ 文件 frontmatter 同步
* [ ] change 确认后自动运行 impact，结果写入 change record
* [ ] --skip-impact 可跳过
* [ ] impact 独立命令保持可用
* [ ] 三平台同步：Claude Code plugin skill + fallback skill + Codex agent
* [ ] Trellis 桥接检测点适配新结构

## Out of Scope

* REQ-013 漂移检查
* marketplace 发布
* owner 自动识别（仅 REQ frontmatter 预留 owner_override 字段）

## Open Questions

*（无——关键决策已全部确认）*

## Requirements (evolving)

* [待讨论后填充]

## Acceptance Criteria (evolving)

* [ ] `requirements/REQ-NNN-<slug>.md` 文件按 frontmatter schema 生成
* [ ] prd/discover/change/review/advise/impact/context 命令适配新文件结构
* [ ] index.yaml 可从 REQ 文件自动生成/同步
* [ ] `/opendesign:change` 确认后自动运行 impact，结果写入 change record
* [ ] `--skip-impact` 可跳过自动 impact
* [ ] `/opendesign:impact` 独立命令保持可用

## Out of Scope

* REQ-013 漂移检查
* marketplace 发布
* owner 自动识别

## Technical Notes

* 需要实现 YAML frontmatter parser（Python `yaml` + `---` 分隔符）
* 三平台同步更新：Claude Code plugin skill + fallback skill + Codex agent
* v0.2 Trellis 桥接检测点需同步适配
