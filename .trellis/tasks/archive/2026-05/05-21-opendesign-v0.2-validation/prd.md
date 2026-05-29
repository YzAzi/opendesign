# OpenDesign v0.2: 端到端验收

## Goal

对 v0.2 的 6 个命令和 modules/ 支持做端到端验收，确认 v0.2 是否可发布。不新增功能，只做验证。

## Scope

### 命令验收（6 个）

1. `/opendesign:discover` — 模块发现与 modules/*.md 生成
2. `/opendesign:prd` — PRD 生成/更新，集成 modules 数据
3. `/opendesign:change` — 需求变更记录，更新 REQ/modules/index.yaml
4. `/opendesign:impact` — 影响分析（L1-L5 级联），只读
5. `/opendesign:review` — 需求文档审查（Error/Warning/Info），只读
6. `/opendesign:advise` — 需求想法评估（可行性/影响/方案），只读

### 基础设施验收（3 项）

7. modules/ 生成与 index.yaml 映射一致性
8. context/current.json 的 must_read 隔离正确性
9. 降级策略覆盖率（无 opendesign/、无 index.yaml、无 prd.md、无 modules/ 等场景）

### 平台验收（2 条链路）

10. Claude plugin 路径（`.claude-plugin/skills/` + `.claude-plugin/commands/`）
11. Codex adapter 路径（`.codex/agents/`）

### 集成验收（2 条链路）

12. 无 Trellis 独立链路（纯 OpenDesign，不依赖 .trellis/）
13. Trellis bridge 链路（OpenDesign + Trellis 共存时的检测和提示）

## Out of Scope

- 不新增功能
- 不修改已有命令行为（除非发现 bug）
- 不写 release notes（留给 05-21-opendesign-v0.2-release-polish）

## Acceptance Criteria

- [ ] 6 个命令在 Claude plugin 路径下行为符合各自 PRD
- [ ] 6 个命令在 Codex agent 路径下行为符合各自 PRD
- [ ] modules/ 模板格式与 index.yaml schema 一致
- [ ] context/current.json 的 must_read / may_need / do_not_read_by_default 机制正确
- [ ] 所有降级场景有明确行为（不静默失败）
- [ ] Trellis 检测在 init/discover/prd/review/change/impact/context 中正确触发
- [ ] 无 Trellis 环境下所有命令正常工作（不报错、不输出 Trellis 提示）
- [ ] 跨平台行为一致性（同一命令在 Claude/Codex 上的输出结构一致）
- [ ] 所有命令输出"下一步建议"

## Definition of Done

- 4 个输出文件全部生成
- 所有 AC 通过或 blocker 已记录

## Output Files

1. `validation-report.md` — 逐项验收结果（Pass/Fail/Blocked + 证据）
2. `bug-list.md` — 发现的 bug（严重程度 + 复现步骤 + 影响范围）
3. `release-blockers.md` — 阻塞发布的项（必须修才能发 v0.2）
4. `next-iteration-recommendation.md` — 下个迭代建议（非阻塞改进 + 优先级）

## Technical Notes

- 参考各命令 PRD：`archive/2026-05/05-20-opendesign-v0.2-*/prd.md`
- 参考 bridge spec：`.trellis/spec/guides/opendesign-trellis-bridge.md`
- 参考全局 PRD：`docs/opendesign-prd.md`
- 验证方式：逐条检查文件内容、结构、降级表、Trellis 检测点，不做运行时测试
