# OpenDesign v0.2: Release Polish

## Goal

为 v0.2.0 发布做文档收尾：版本号升级、release notes、发布说明。不新增功能，只做发布文档。

## What I already know

- v0.2 包含 6 个命令（discover/prd/review/advise/change/impact）+ init/context 基础设施
- 三批 PR 已全部合并：discover (e77718c) → prd/review/advise (5a2d1dc) → change/impact (15e742f)
- 端到端验收已通过：11/12 PASS，0 release-blocker
- 当前版本号 `0.1.0` 在 `.claude-plugin/plugin.json`

## Requirements

- 版本号从 `0.1.0` → `0.2.0`
- 创建 `CHANGELOG.md` — 按命令分类记录 v0.2 新增内容
- 创建 `RELEASE.md` — v0.2.0 发布说明（面向用户的公告）
- 输出文件格式规范、可读

## Acceptance Criteria

- [ ] `plugin.json` version → `0.2.0`
- [ ] `CHANGELOG.md` 覆盖全部 6 个命令 + infrastructure
- [ ] `RELEASE.md` 包含：版本亮点、新增命令列表、使用方式、已知限制、下一步计划
- [ ] 中文优先（目标用户主要是中文开发者）

## Definition of Done

- 3 个文件修改/创建完成

## Out of Scope

- 不修改命令文件
- 不新增功能
- 不做 git tag（留给用户手动操作）

## Technical Notes

- 版本号位置：`.claude-plugin/plugin.json` `"version"` 字段
- 参考 v0.2 三批提交信息作为 CHANGELOG 素材
- 参考 `docs/opendesign-prd.md` 了解全貌
- RELEASE 格式参考标准开源项目 release notes
