---
name: impact
description: "Project-local fallback for OpenDesign impact analysis. Reads index.yaml, modules/*.md, and change records to build a dependency graph, then identifies affected REQs, modules, and files. Produces a structured impact report with direct impacts, cascading impacts (L1-L5), and risk levels. Read-only -- never modifies files. Use when the plugin skill is unavailable."
---

# OpenDesign Impact Fallback

Analyze the impact scope of a requirement change or code change. Build a dependency graph from `index.yaml` and `modules/*.md`, then trace which REQs, modules, and files are affected -- both directly and through cascading dependencies. This is a read-only analysis command -- it never modifies files. This project-local fallback mirrors the plugin's `opendesign-impact` workflow.

Input:

```text
User's change context (natural language, REQ ID, or code path)
Plus existing documents:
  opendesign/index.yaml
  opendesign/modules/*.md
  opendesign/prd.md (if exists)
  opendesign/changes/<record>.md (if user references a specific change)
```

Output:

```text
Structured impact report:
  - Scope: what is being analyzed
  - Direct impacts: REQs, modules, files immediately affected
  - Cascading impacts (L1-L5): affected through module dependency chains
  - Risk assessment: Low/Medium/High for each impact path
  - Suggested actions: next commands or Trellis tasks
```

Rules:
- **Read-only**: never modify any file. Only produce a report.
- Build the dependency graph from `index.yaml` module `depends_on` entries.
- Distinguish between direct impacts (L1, immediately affected) and cascading impacts (L2-L5, affected through dependency chains).
- Assign a risk level (Low/Medium/High) to each impact path.
- If the user does not specify a change context, analyze the most recent change record in `opendesign/changes/`.
- If no change records exist, ask the user to provide a change context.
- Do not silently fail -- always produce a report with reasoning.

---

## Step 1: Verify Prerequisites

Check that `opendesign/` has been initialized:

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

**If MISSING**: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first, or load the fallback init workflow at `.claude/skills/opendesign/init/SKILL.md`. Stop here.

**If READY**: Proceed to Step 2.

---

## Step 2: Determine Change Context

### 2.1 User-Provided Context

If the user specifies a change context (REQ ID, change record file, code path, or natural language description), use that as the analysis target.

### 2.2 Auto-Detect from Changes Directory

If the user does not specify a context:

```bash
ls -t opendesign/changes/ 2>/dev/null | head -1
```

If a recent change record exists, use it as the analysis target. Read it:

```bash
cat opendesign/changes/<most-recent-record>.md
```

Extract:
- Affected requirements (REQ IDs)
- Affected modules
- Change description

### 2.3 No Context Available

If no change context can be determined (no user input, no change records):

```
No change context found.

请提供需要分析影响范围的变更上下文，例如：
  - REQ ID：REQ-003
  - 变更记录：opendesign/changes/CHG-2026-05-15-example.md
  - 代码路径：src/auth/
  - 模块名：auth
  - 自然语言描述：登录方式从邮箱改为手机号
```

Stop here and wait for user input.

---

## Step 3: Read Dependency Data

### 3.1 Read index.yaml

```bash
cat opendesign/index.yaml
```

Extract:
- `modules` list with `depends_on` entries (this is the primary dependency data)
- `requirements` list (id, title, module, status, priority)
- Module `paths` entries (code path glob patterns)

### 3.2 Build Dependency Graph

From the `modules` list and `depends_on` entries, construct a directed dependency graph:

- Nodes = modules
- Edges = `depends_on` relationships (module A depends_on module B means A -> B)

Also build the reverse dependency map:
- `dependents_of[module]` = list of modules that depend on this module (used for cascading impact analysis)

### 3.3 Read Affected Module Files

For modules identified as potentially affected, read their module files:

```bash
cat opendesign/modules/<module-name>.md
```

Extract:
- Requirements list
- Dependencies (cross-reference with index.yaml)
- Files list (key code paths)

### 3.4 Read PRD (if exists)

```bash
cat opendesign/prd.md 2>/dev/null && echo "PRD_EXISTS" || echo "PRD_MISSING"
```

If `PRD_EXISTS`, read the REQ sections for the affected REQ IDs. Note:
- Acceptance criteria
- Status and priority
- Module assignments

---

## Step 4: Analyze Direct Impacts

### 4.1 Directly Affected REQs

```
直接影响的 REQ：
  - REQ-XXX: <title> -- 模块：<module>
    影响原因：<why this REQ is directly affected>
    当前状态：<status>，优先级：<priority>
  - REQ-YYY: <title> -- 模块：<module>
    ...
```

### 4.2 Directly Affected Modules

```
直接影响的模块：
  - <module-name>
    影响的 REQ：REQ-XXX, REQ-YYY
    代码路径：<paths from index.yaml>
    关键文件：<files from module file>
  - <module-name>
    ...
```

### 4.3 Directly Affected Code Paths

```
直接影响的代码路径：
  - <path-pattern> -- 模块：<module>，REQ：REQ-XXX
  - <path-pattern> -- 模块：<module>，REQ：REQ-YYY
```

---

## Step 5: Analyze Cascading Impacts

### 5.1 Cascade Through Dependencies

For each directly affected module, trace the dependency graph to find cascading impacts:

1. **Upstream cascade** (modules that depend on affected modules):
   - For each directly affected module M, find all modules that have M in their `depends_on` list.
   - These modules may need to adapt to changes in M's interface or behavior.

2. **Downstream cascade** (dependencies of affected modules):
   - For each directly affected module M, examine M's `depends_on` list.
   - If M's dependency behavior changes, dependent modules of M may also be affected.

### 5.2 Impact Radius Levels (L1-L5)

Classify impacts by distance from the change source through the dependency graph:

| Level | Definition | Example |
|-------|-----------|---------|
| L1 | Direct impact on the changed target itself | The REQ or module explicitly being changed |
| L2 | Modules at distance 1 -- immediate neighbors | A module that directly imports the changed module |
| L3 | Modules at distance 2 -- one hop removed | A module that depends on an L2 module |
| L4 | Modules at distance 3 -- two hops removed | A module that depends on an L3 module |
| L5 | Modules at distance 4+ -- deep cascading | A module at the far end of a long dependency chain |

Report each level:

```
级联影响：

  L1（变更目标本身）：
    - <target-module> -- 本次变更的直接目标
      影响：<what changed>

  L2（距离 1 -- 直接邻居）：
    - <module-A> 依赖 <target-module>（通过 depends_on）
      影响：<what might need to change>
    - <module-B> 被 <target-module> 依赖
      影响：<what might need to change>

  L3（距离 2 -- 一次间接）：
    - <module-C> 依赖 <module-A>（通过 depends_on）
      影响：<what might need to change>

  L4（距离 3 -- 二次间接）：
    - <module-D> 依赖 <module-C>（通过 depends_on）
      影响：<what might need to change>

  L5（距离 4+ -- 深层级联）：
    - <module-E> 依赖 <module-D>（通过 depends_on）
      影响：<what might need to change>
```

If no cascading impacts are found:

```
级联影响：无。
该变更的影响范围仅限于 L1（直接目标），不会级联传播。
```

If a level has no impacts, note it:

```
  L4（距离 3 -- 二次间接）：无影响。
```

---

## Step 6: Assess Risk Levels

For each impact path, assign a risk level based on:

| Risk Factor | Low | Medium | High |
|-------------|-----|--------|------|
| REQ status being changed | Draft | Confirmed | In-Progress |
| Module has dependents | 0 dependents | 1-2 dependents | 3+ dependents |
| REQ priority | P3 | P2 | P0 or P1 |
| Cross-module scope | Single module | 2-3 modules | 4+ modules |
| New acceptance criteria | No AC changes | AC modified | New AC added |

Output risk summary:

```
风险评估：

High Risk:
  - REQ-XXX（优先级 P0，状态 In-Progress，影响 3 个模块）
    缓解建议：先在 feature branch 验证，增加集成测试

Medium Risk:
  - REQ-YYY（优先级 P1，影响 2 个模块，有 1 个级联依赖）
    缓解建议：增加模块间集成测试

Low Risk:
  - REQ-ZZZ（优先级 P3，仅影响 1 个模块，无级联依赖）
    缓解建议：常规开发流程即可
```

---

## Step 7: Analyze Test Impact

Based on the affected code paths and REQs:

```
测试影响：
  可能需要新增测试：
    - REQ-XXX 的新验收标准需要测试覆盖
    - <module> 模块的 <path> 路径需要回归测试

  可能需要更新测试：
    - REQ-YYY 验收标准变更，现有测试可能需要调整
    - <module> 级联影响，依赖模块测试需要验证
```

---

## Step 8: Output Structured Impact Report

Format the full impact report:

```
OpenDesign Impact Analysis Report
==================================
分析目标：<REQ ID / change record / code path description>
分析日期：<today>

---

## 变更概览

<2-3 sentence summary of the change and its overall scope>

---

## 直接影响

### 受影响的 REQ
| REQ ID | 标题 | 模块 | 状态 | 优先级 | 影响说明 |
|--------|------|------|------|--------|----------|
| REQ-XXX | <title> | <module> | <status> | <P0-P3> | <description> |

### 受影响的模块
| 模块 | 依赖数 | 被依赖数 | 代码路径 | 影响说明 |
|------|--------|----------|----------|----------|
| <module-name> | <N> | <N> | <paths> | <description> |

### 受影响的代码路径
- `<path-pattern>` -- 模块：<module>，REQ：REQ-XXX
- `<path-pattern>` -- 模块：<module>，REQ：REQ-YYY

---

## 级联影响（L1-L5）

### L1（变更目标本身）
| 模块 | 关系 | 影响说明 |
|------|------|----------|
| <target-module> | 本次变更的直接目标 | <description> |

### L2（距离 1 -- 直接邻居）
| 模块 | 与变更模块的关系 | 影响说明 |
|------|------------------|----------|
| <module-A> | 依赖 <target-module> | <description> |

### L3（距离 2 -- 一次间接）
| 模块 | 与变更模块的关系 | 影响说明 |
|------|------------------|----------|
| <module-C> | 依赖 <module-A>（L2）| <description> |

### L4（距离 3 -- 二次间接）
| 模块 | 与变更模块的关系 | 影响说明 |
|------|------------------|----------|
| <module-D> | 依赖 <module-C>（L3）| <description> |

### L5（距离 4+ -- 深层级联）
| 模块 | 与变更模块的关系 | 影响说明 |
|------|------------------|----------|
| <module-E> | 依赖 <module-D>（L4）| <description> |

（如果某层无影响，输出 "<level>：无影响。"）
（如果整体无级联影响，输出 "无级联影响 -- 变更范围仅限于 L1。"）

---

## 风险评估

| 风险等级 | 影响路径 | 风险因素 | 缓解建议 |
|----------|----------|----------|----------|
| High | <path description> | <factors> | <suggestion> |
| Medium | <path description> | <factors> | <suggestion> |
| Low | <path description> | <factors> | <suggestion> |

---

## 测试影响

- 新增测试建议（<N> 项）
- 更新测试建议（<N> 项）

---

## 建议任务

| 任务标题 | 类型 | 关联 REQ | 优先级 |
|----------|------|----------|--------|
| <task-title> | 开发/测试/文档 | REQ-XXX | <priority> |
```

---

## Step 9: Output Next Steps

English:

```
Next steps:
  1. Review high-risk impacts first -- these need immediate attention
  2. If a change record does not yet exist, run /opendesign:change to create one
  3. Run /opendesign:review to verify requirement document consistency
  4. Create Trellis tasks for each suggested task (if .trellis/ exists)
  5. Communicate impact to module owners listed in index.yaml
```

Chinese:

```
下一步建议：
  1. 优先处理高风险影响项
  2. 如果尚未创建变更记录，运行 /opendesign:change 创建
  3. 运行 /opendesign:review 验证需求文档一致性
  4. 根据建议任务创建 Trellis task（如果 .trellis/ 存在）
  5. 将影响通知给 index.yaml 中列出的模块负责人
```

### Trellis Detection

Detect Trellis:

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If `TRELLIS_EXISTS`, append:

```
  6. (Optional) Trellis detected. Suggested Trellis tasks:
     python3 ./.trellis/scripts/task.py create "<suggested-task-title>"
```

If `suggested_tasks` in `opendesign/context/current.json` is non-empty, list those instead of the impact report's suggested tasks. If both are available, list the context manifest tasks first, then additional ones from this report.

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| `index.yaml` missing or corrupted | Stop, tell user to run `/opendesign:init` to repair; cannot analyze without dependency data |
| `prd.md` missing | Continue analysis with modules and index only; note that REQ-level detail is limited |
| No `modules/` directory | Continue with index.yaml dependency graph only; note that module-level file analysis is unavailable |
| No `changes/` directory | Note that no change records exist; ask user to provide change context |
| No `depends_on` data in index.yaml (all modules have empty dependency lists) | Warn that dependency graph is empty; only direct impacts (L1) can be analyzed; suggest running `/opendesign:discover` to populate dependencies |
| Circular dependency detected in `depends_on` | Report the cycle explicitly; still trace impacts but flag the cycle as a data quality issue |
| All modules have no dependents | Report "No cascading impacts (L2-L5) -- all modules are independent." |

The key principle: **read-only, always explain the analysis chain, assign risk levels with reasoning, provide actionable suggestions**.

---

## Later Context Rules

After impact analysis:

1. High-risk impacts should be reviewed and mitigated before development begins.
2. Create change records (`/opendesign:change`) for any REQ changes discovered during impact analysis.
3. Communicate impact to module owners if `ownership.yaml` exists and lists owners.
4. The impact report can inform Trellis task creation -- each suggested task maps to an impact path.
5. Re-run `/opendesign:impact` after resolving impacts to verify the dependency graph is clean.
