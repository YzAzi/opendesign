# v0.4 P1 /opendesign:import 端到端验收

## Goal

对 v0.4 P1 `/opendesign:import` 做发布前验收，不新增功能。确认 15 项验收点全部通过或记录已知问题。

## Scope

### 1. 格式支持验证

| # | 验收点 | 预期 |
|---|--------|------|
| 1 | `.txt` 导入 | 进入提取流程 |
| 2 | `.md` 导入 | 进入提取流程 |
| 3 | `.markdown` 导入 | 进入提取流程 |
| 4 | `.pdf` / `.docx` / `.png` 拒绝 | 停止 + 输出完整转换提示 |

### 2. Import Draft 验证

| # | 验收点 | 预期 |
|---|--------|------|
| 5 | `opendesign/imports/<date>/` 目录结构 | source.md + import-report.md + drafts/REQ-candidate-NNN.md |
| 6 | 候选 ID 使用 `REQ-candidate-NNN` | 不碰 requirements/ 目录 |
| 7 | Draft 阶段不修改 requirements/ | prd.md/index.yaml/context.json 不变 |

### 3. Canonical 写入验证

| # | 验收点 | 预期 |
|---|--------|------|
| 8 | 用户确认后写入 `requirements/REQ-NNN-<slug>.md` | YAML frontmatter + Markdown body |
| 9 | 更新 prd.md 汇总视图 | REQ overview table 追加 |
| 10 | 更新 index.yaml | requirements 列表同步 |
| 11 | 更新 context/current.json | must_read 追加新 REQ |

### 4. 溯源字段验证

| # | 验收点 | 预期 |
|---|--------|------|
| 12 | `source_document` / `source_locator` / `confidence` / `needs_confirmation` 字段存在 | 仅 import 来源 REQ |
| 13 | confidence=low/medium → needs_confirmation=true | confidence 驱动 |

### 5. 冲突处理验证

| # | 验收点 | 预期 |
|---|--------|------|
| 14 | 冲突只给推荐动作 | 不静默合并或跳过 |
| 15 | 重复导入同一 source_document | 检测并提示已有 REQ |

### 6. 平台覆盖

| # | 验收点 | 预期 |
|---|--------|------|
| 16 | Claude Code skill + command 路径可执行 | plugin + fallback 双路径 |
| 17 | Codex agent 路径可执行 | TOML 文件结构正确 |

## Output

验收完成后输出四个文件到 task 目录：

- `validation-report.md` — 逐项验收结果（pass/fail + 证据）
- `bug-list.md` — 发现的 bug
- `release-blockers.md` — 阻发布问题
- `next-step-recommendation.md` — 后续建议

## Out of Scope

- 不实现新功能
- 不修改 import 逻辑
- 不修改 RELEASE.md

## Acceptance Criteria

* [ ] 17 项验收点逐一验证
* [ ] validation-report.md 输出
* [ ] bug-list.md 输出
* [ ] release-blockers.md 输出
* [ ] next-step-recommendation.md 输出
