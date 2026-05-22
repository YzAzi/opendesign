# 实现 P2: 漂移检查 + marketplace + owner 识别

## Goal

实现 v0.3 三个 P2 功能：REQ-013 需求漂移检查最小版、marketplace 发布准备、owner 自动识别。

## 引用决策

来源：`.trellis/tasks/archive/2026-05/05-21-v0.3-priority-planning/prd.md`

### REQ-013 漂移检查最小版

- 新命令 `/opendesign:check`
- 只读，仅做 AC 覆盖度检查
- 逐条 REQ 读 AC → 对照 `related_files` 代码 → 判断每条 AC 实现状态
- 输出：covered / partial / missing / needs-confirmation
- 每条附 evidence、missing items、suggested follow-up
- 不做：自动测试、自动修复、CI gate、REQ 状态一致性检查

### marketplace 安装体验

- 完善 `plugin.json`（修复 homepage、补充 metadata）
- 准备 marketplace 发布文档
- marketplace 审核不阻塞 v0.3 发布
- 保留 fallback 路径

### owner 自动识别

- 模块级粒度，`git log` 检测模块路径最近提交者
- discover/prd 时检测并提示确认
- 确认后才写入 `ownership.yaml`
- REQ 级 owner 仅 schema 预留（P1 已做 `owner_override` 字段）

## Requirements

### REQ-013 漂移检查

* `/opendesign:check` 命令，只读
* 读取所有非 Deprecated REQ 文件的 AC
* 对照 `related_files` 中的代码路径检查实现状态
* 输出按 REQ + AC 分组，状态：covered / partial / missing / needs-confirmation
* 每条附 evidence、missing items、suggested follow-up

### marketplace

* `plugin.json` homepage 指向真实仓库
* 补充 description、keywords、author 等 marketplace 元数据
* 准备 marketplace 提交说明文档
* 确保 fallback 路径功能完整

### owner 自动识别

* discover 扫描时对每个模块路径跑 `git log --format='%an %ae' -- <path>` 获取最近提交者
* prd 生成/更新时也可触发
* 检测到 owner 信息后提示用户确认，不静默写入
* 确认后写入/更新 `opendesign/ownership.yaml`

## Acceptance Criteria

* [ ] `/opendesign:check` 命令可用，输出 AC 覆盖度报告
* [ ] check 覆盖三平台（plugin skill + fallback skill + Codex agent）
* [ ] `plugin.json` homepage 指向真实 GitHub 仓库
* [ ] marketplace 元数据完整
* [ ] discover/prd 检测 git log 并提示 owner 确认
* [ ] `ownership.yaml` 在用户确认后正确写入

## Out of Scope

* 自动测试/自动修复/CI gate
* REQ 状态一致性检查
* REQ 级 owner（仅 schema 预留，P1 已做）
* marketplace 审核通过（不阻塞 v0.3）
* REQ-016 多 AI 工具适配
* CI/PR 检查

## Open Questions

*（无——所有决策已确认）*
