# OpenDesign v0.1.0 Release Polish

**状态**: Draft
**类型**: Bug fix — v0.1.0 发布前收口，不新增功能

## Goal

修复 MVP validation 中发现的 4 个 bug，更新 release notes，复跑验证。

## 约束

- 不扩展 `/opendesign:change`、`:impact`、`:review`、`:advise`、`:check` 等新命令
- 只修 bug，不新增功能
- Trellis Bridge 标注为 beta/partial support

## Requirements

### 1. Fix BUG-001: Context skills 缺少 Trellis Point B 检测

在 Claude context skill（plugin + fallback）和 Codex context agent 的 Step 5/6 之间添加 Trellis 检测：

- 检查 `.trellis/` 是否存在
- 如果存在：运行 `python3 ./.trellis/scripts/task.py current --source` 检查 active task
- 如果有 active task：在上下文摘要中显示
- 如果无 active task + `suggested_tasks` 非空：提示可创建 task
- 如果无 Trellis：不显示任何 Trellis 相关内容

### 2. Fix BUG-002: Context skills Point C 提示不完整

将 context skill "After Development" 部分的 Trellis 提示从模糊的一句话：
> "If .trellis/ exists, suggest that the user may want to update their Trellis task's context as well."

改为与 bridge 文档 Section 3.3 一致的可操作命令：
```
(Optional) Requirements changed -- consider updating your Trellis task:
  python3 ./.trellis/scripts/task.py add-context <task-dir> implement "<file>" "<reason>"
```

### 3. Fix BUG-003 & BUG-004: Template 改进

在 init skill/agent 的 prd.md 模板中：
- 在 `**Priority**` 旁边添加有效值范围：`P0 | P1 | P2 | P3`
- 在 `**Status**` 旁边添加有效值范围：`Draft | Confirmed | In-Progress | Done`

即：
```
**Priority**: P0 | P1 | P2 | P3
**Status**: Draft | Confirmed | In-Progress | Done
```

BUG-003（中英文模板语言差异）确认接受——Core Spec 用中文，实现用英文，在 release notes 注明即可。

### 4. Release Notes

创建或更新 `docs/RELEASE-NOTES-v0.1.0.md`，内容包含：

- MVP 已完成的功能清单
- 已知限制（Trellis Bridge Point B/C 标注为 beta）
- 下一个迭代计划概要

### 5. 复跑验证

修复后复跑 validation report 中 5.3-5.6 相关的 Trellis Bridge 测试项，确认从 FAIL 变为 PASS。

## Acceptance Criteria

- [ ] BUG-001 修复：context skill/agent 在 scope confirmation 时检测 Trellis
- [ ] BUG-002 修复：Point C 提示包含完整 `task.py add-context` 命令
- [ ] BUG-003/004 修复：prd.md 模板字段旁标注有效值范围
- [ ] Release notes 文档存在，功能清单和已知限制清晰
- [ ] Trellis Bridge 相关 validation 从 3 FAIL → 3 PASS
- [ ] 所有 40 项 validation 全部 PASS

## Out of Scope

- `/opendesign:change`、`:impact`、`:review`、`:advise`、`:check` 等命令
- 新功能
- BUG-003 的中文化（接受英文模板）
