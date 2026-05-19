# OpenDesign v0.1.0 Release

**状态**: Draft
**类型**: Release — 发布准备，不新增功能

## Goal

执行 OpenDesign v0.1.0 发布准备，确认所有产出完整、文档一致、可打 tag。

## 约束

- 不新增功能
- 不修改 MVP 范围
- 只做验证 + 文档 + tag

## Requirements

### 1. README & 文档一致性

- [ ] README（如果存在）描述的能力与 v0.1.0 实际能力一致
- [ ] `docs/RELEASE-NOTES-v0.1.0.md` 内容准确
- [ ] `AGENTS.md` 中的 OpenDesign 指引与当前实现一致

### 2. Claude Plugin 包

- [ ] `.claude-plugin/plugin.json` 格式正确
- [ ] 所有引用的 skills 文件存在
- [ ] 所有引用的 commands 文件存在
- [ ] 包可安装（结构检查，不需要实际安装到 Claude Code）

### 3. Codex Adapter 文件完整性

- [ ] `.codex/agents/opendesign-init.toml` 存在且格式正确
- [ ] `.codex/agents/opendesign-context.toml` 存在且格式正确
- [ ] `.codex/hooks.json` 包含 SessionStart hook
- [ ] `.codex/hooks/opendesign-session-start.py` 存在且语法正确
- [ ] `.codex/config.toml` 无冲突

### 4. 验收结果确认

- [ ] 查阅最新 validation report，确认 40/40 PASS
- [ ] 无 P0 release blocker

### 5. 发布说明

- [ ] 生成或更新 `docs/RELEASE-v0.1.0.md`（简短发布公告）
- [ ] 说明安装方式（Claude Plugin、Fallback、Codex）

### 6. Git Tag

- [ ] 检查是否有 Git remote 配置
- [ ] 如果有 remote，`git tag v0.1.0`（不打 push）

## Acceptance Criteria

- [ ] 所有文件完整性检查通过
- [ ] README/RELEASE-NOTES/AGENTS.md 内容与实现一致
- [ ] Claude Plugin 包结构可发布
- [ ] Codex adapter 文件完整
- [ ] 40/40 PASS 确认
- [ ] v0.1.0 tag 已打（如果仓库有 remote）

## Out of Scope

- 新增功能
- 修改 MVP 已定义的行为
- `git push`（发布到远程）
- 生成 changelog/changelog 自动化
