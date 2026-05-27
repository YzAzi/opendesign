# 实现 v0.4 P1: /opendesign:import

## Goal

实现 `/opendesign:import` 命令——从 .txt/.md/.markdown 文件导入已有需求文档，提取候选 REQ，经用户澄清后写入 canonical requirements/ 目录。

## 引用决策

来源：`.trellis/tasks/archive/2026-05/05-22-05-22-v0-4-priority-planning/prd.md`

完整的 8 步流程、格式边界、冲突处理、frontmatter 溯源字段等规格见 v0.4 planning PRD。本 PRD 聚焦实现范围。

## What I already know

* 现有 10 个 skill/agent/command，import 是第 11 个
* migrate（v0.3）是最近的参考实现——read → process → write 模式，含用户确认环节
* check（v0.3）是最近的只读 skill 参考
* plugin.json 当前列出 10 个 skills 和 9 个 commands
* REQ frontmatter schema 需要新增 4 个字段
* 三平台同步：plugin skill + fallback skill + plugin command + fallback command + Codex agent

## Requirements

### 新增文件

| 文件 | 类型 | 说明 |
|------|------|------|
| `.claude-plugin/skills/opendesign-import/SKILL.md` | plugin skill | import 主流程 |
| `.claude-plugin/commands/opendesign/import.md` | plugin command | import 命令入口 |
| `.claude/skills/opendesign/import/SKILL.md` | fallback skill | import 主流程（fallback） |
| `.claude/commands/opendesign/import.md` | fallback command | import 命令入口（fallback） |
| `.codex/agents/opendesign-import.toml` | Codex agent | import agent |

### 修改文件

| 文件 | 变更 |
|------|------|
| `.claude-plugin/plugin.json` | skills 列表追加 `opendesign-import`，commands 列表追加 `opendesign/import` |

### 核心流程（8 步）

1. 用户运行 `/opendesign:import <file>`
2. 格式检查 — 仅 .txt/.md/.markdown，否则停止 + 转换提示
3. 读取文档内容
4. 提取候选需求（标题、AC、优先级、模块、模糊项）
5. 用户澄清（3-5 题/轮，默认建议 + 2-4 选项）
6. 生成 import draft → `opendesign/imports/<date>/`
7. 用户确认后写 canonical REQ + 更新 prd.md/index.yaml/context.json
8. 冲突检测 → 推荐动作 → 用户逐条确认

### REQ frontmatter 新增字段

```yaml
source_document: opendesign/imports/2026-05-22/source.md
source_locator: "section 2.1"
confidence: high | medium | low
needs_confirmation: true | false
```

## Acceptance Criteria

* [ ] `/opendesign:import <file>` 接受文件路径参数
* [ ] .txt/.md/.markdown → 进入导入流程
* [ ] 不支持的格式 → 停止 + 完整转换提示
* [ ] Step 4 提取：候选 REQ 含标题/AC/优先级/模块/confidence/needs_confirmation
* [ ] Step 5 澄清：每轮 ≤ 5 题，每题默认建议 + 2-4 选项
* [ ] Step 6：draft 写入 `opendesign/imports/<date>/`，不修改 requirements/
* [ ] Step 7：用户确认后写 REQ + 更新 prd.md + index.yaml + context.json
* [ ] Step 8：冲突检测（标题相似 > 80%、source_document 重复、ID 冲突），推荐动作，用户确认后执行
* [ ] 三平台同步：plugin skill + fallback skill + plugin command + fallback command + Codex agent
* [ ] plugin.json 更新（skills + commands 列表追加 import）

## Out of Scope

* PDF/Word/DOCX/OCR 解析
* 自动合并或自动跳过冲突（不静默执行）
* RELEASE.md 更新（v0.4 scope 确认后统一更新）

## Technical Notes

* 参考实现：`.claude/skills/opendesign/migrate/SKILL.md`（write + confirm 模式）
* 参考实现：`.claude/skills/opendesign/check/SKILL.md`（只读 + 结构化 report 输出）
* 参考实现：`.codex/agents/opendesign-check.toml`（Codex agent 模式）
* REQ frontmatter parser 已在现有 skill 中使用，新增字段只需追加 schema
