# Bug List

**Task**: 05-19-04-opendesign-mvp-validation
**Date**: 2026-05-19

---

## Severity Legend

| Level | Definition |
|-------|------------|
| P0 | Blocks release -- critical path broken |
| P1 | Functional gap -- feature claims to exist but is missing or broken |
| P2 | Quality issue -- works but deviates from spec or best practice |
| P3 | Cosmetic / minor -- no functional impact |

---

## BUG-001: Context skills missing Trellis Point B detection

- **Severity**: P1
- **Affected files**:
  - `.claude-plugin/skills/opendesign-context/SKILL.md`
  - `.codex/agents/opendesign-context.toml`
  - `.claude/skills/opendesign/context/SKILL.md`
  - `.trellis/spec/guides/opendesign-trellis-bridge.md` (section 1.1 claims it is "already implemented")

**Description**: The bridge document (Section 1.1) states that Point B -- active Trellis task detection during context loading's scope confirmation -- is "already implemented in the opendesign-context skills/agents." However, neither the Claude context skill nor the Codex context agent contains:
- A `test -d .trellis` check
- A `python3 ./.trellis/scripts/task.py current --source` invocation
- Any logic to check for an active Trellis task
- Any suggestion to create a Trellis task using `suggested_tasks` from the context manifest

**Repro steps**:
1. Initialize a project with OpenDesign (creates `opendesign/`)
2. Ensure `.trellis/` exists in the project
3. Run `opendesign-context` context loading
4. Observe that no Trellis detection, active task check, or task creation suggestion appears during or after scope confirmation

**Expected**: Context loading Step 5 or Step 6 should check for `.trellis/`, report active task if one exists, and suggest creating a task from `suggested_tasks` if context manifest has suggestions.

**Actual**: Only the "After Development" section mentions Trellis at all, and even then it is a vague hint rather than the structured output the bridge doc describes.

---

## BUG-002: Context skills have incomplete Point C (post-dev Trellis update)

- **Severity**: P1
- **Affected files**:
  - `.claude-plugin/skills/opendesign-context/SKILL.md` (line 154)
  - `.codex/agents/opendesign-context.toml` (line 156)
  - `.claude/skills/opendesign/context/SKILL.md` (line 154)

**Description**: The bridge document (Section 1.1 Point C) specifies that after development that updates `opendesign/` files, the AI should:
- Suggest the user may need to update their active Trellis task's context
- Remind them that `task.py add-context` can register new spec/research files in `implement.jsonl`

The actual context skills/agents only say:
> "If `.trellis/` exists, suggest that the user may want to update their Trellis task's context as well."

They do NOT provide the `task.py add-context` command syntax, nor do they explain what `implement.jsonl` registration means.

**Repro steps**:
1. Have an active Trellis task in a project with OpenDesign
2. Complete development that adds a new requirement to `opendesign/`
3. Context post-dev update triggers
4. Observe that only a vague suggestion is shown, without actionable command

**Expected**: Full hint as specified in bridge doc Section 3.3:
```
(Optional) Requirements changed -- consider updating your Trellis task:
  python3 ./.trellis/scripts/task.py add-context <task-dir> implement "<file>" "<reason>"
```

**Actual**: Vague one-liner: "suggest that the user may want to update their Trellis task's context as well."

---

## BUG-003: Core Spec prd.md template language mismatch

- **Severity**: P2
- **Affected files**:
  - `.claude-plugin/skills/opendesign-init/SKILL.md`
  - `.codex/agents/opendesign-init.toml`
  - `.claude/skills/opendesign/init/SKILL.md`

**Description**: The Core Spec (`core-spec-prd-template.md`) defines the prd.md template in Chinese (e.g., `## 1. 产品定位`, `**优先级**: P0 | P1 | P2 | P3`). All three implementation variants (Claude plugin, Claude fallback, Codex agent) use English section headers (e.g., `## 1. Product Positioning`, `**Priority**: P0`).

While the three implementations are mutually consistent (same English template), they all deviate from the Core Spec template's language. The structural sections and fields are the same, only the language differs.

**Note**: This could be intentional (localization choice) since the Core Spec is in Chinese but the implementation targets English-speaking developers. However, it is a deviation from the Core Spec reference that should be acknowledged.

---

## BUG-004: Template status/priority fields lack valid value hints

- **Severity**: P2
- **Affected files**: Same as BUG-003

**Description**: The Core Spec prd.md template shows valid value options inline:
- `**优先级**: P0 | P1 | P2 | P3`
- `**状态**: Draft | Confirmed | In-Progress | Done`

The implementation templates only show a single default value:
- `**Priority**: P0`
- `**Status**: Draft`

This means the AI following the skill does not see the valid value range. While unlikely to cause incorrect values in practice (the AI can infer from context), it reduces the template's self-documentation quality compared to the Core Spec.

---

## BUG-005: context/current.json `active_change` field named inconsistently with Core Spec

- **Severity**: P3
- **Affected files**: All 3 init implementations

**Description**: The Core Spec context schema (`core-spec-context-schema.md`) defines the field as `active_change` and the init implementations use `active_change`. This is consistent and correct. No actual bug here.

**Resolution**: This was checked and confirmed consistent. No action needed.

---

## Summary

| ID | Severity | Title | Actionable |
|----|----------|-------|------------|
| BUG-001 | P1 | Context skills missing Point B Trellis detection | Yes |
| BUG-002 | P1 | Context skills have incomplete Point C post-dev update | Yes |
| BUG-003 | P2 | Core Spec prd.md template language mismatch | Decide: localize or accept |
| BUG-004 | P2 | Template fields lack valid value hints | Low-effort fix |
| (BUG-005) | P3 | Retracted -- verified no issue | N/A |
