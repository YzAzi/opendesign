# v0.3 发布收口

## Goal

对 v0.3 做发布前收口验证，不新增功能，输出发布说明或 blocker 清单。

## Scope

### 1. 汇总 v0.3 已归档任务的实际产出

回顾以下归档任务的 implement.jsonl 和 check.jsonl，提取每项的实际产出：

- `05-21-v0.3-p1-req-files-and-change-impact` — P1: 原子 REQ 文件 + change→impact 联动
- `05-21-v0.3-p2-check-marketplace-owner` — P2: 漂移检查 + marketplace + owner 识别

### 2. 更新 RELEASE.md

基于 v0.2 RELEASE.md 结构，追加 v0.3.0 发布条目。包含：
- 版本亮点
- 新增/变更命令列表
- 使用方式更新

### 3. 验证 v0.3 核心能力（逐一走通）

| # | 能力 | 验证方式 |
|---|------|----------|
| A | `requirements/REQ-NNN.md` 原子需求文件 | 检查是否有 REQ 文件，格式是否含 YAML frontmatter |
| B | `prd.md` 汇总视图 | 检查 prd.md 是否汇总了独立 REQ 文件 |
| C | `/opendesign:migrate` | 确认 migrate skill/agent 存在且可工作 |
| D | change → impact 自动联动 | 检查 change skill 是否在完成后自动触发 impact |
| E | `/opendesign:check` AC 覆盖度检查 | 确认 check skill/agent 存在，验证其输出格式（covered/partial/missing/needs-confirmation）|
| F | owner 自动识别确认流程 | 检查 discover/prd 是否含 `git log` 检测 + 用户确认环节 |
| G | Claude plugin / fallback | 确认 `.claude-plugin/plugin.json` 和 `.claude/skills/opendesign/` 两路径均存在 |
| H | Codex adapter | 确认 `.codex/agents/opendesign-*.toml` 文件和 `.codex/hooks.json` 存在 |

### 4. 检查 plugin.json placeholder

- 检查 `homepage` 是否仍为 placeholder 值
- 检查其他字段（description, repository 等）是否有待填项
- 列出所有仍为 placeholder 的字段

### 5. 输出清单

- **Release blockers**（P0/P1）：必须修复才能发布的问题
- **Known issues**（P2/P3）：已知但可推迟的问题
- **v0.4 candidate list**：从 v0.3 规划和验证中发现的可推迟到 v0.4 的项

### 6. 如果无 P0/P1 blocker

准备 v0.3.0 发布说明，写入 RELEASE.md。

## Out of Scope

- 不实现新功能
- 不进入 v0.4 规划（仅列出 candidate list）
- 不修改 skill/agent 逻辑（仅验证和记录）

## Acceptance Criteria

- [ ] v0.3 已归档任务产出汇总完成
- [ ] RELEASE.md 已更新 v0.3.0 条目
- [ ] 8 项核心能力逐一验证通过或有记录的 known issue
- [ ] plugin.json placeholder 清单已输出
- [ ] release-blockers / known-issues / v0.4-candidates 清单已输出
- [ ] 若无 P0/P1 blocker，v0.3.0 发布说明已写入 RELEASE.md
