# Frontend Development Guidelines

> Best practices for frontend development in this project.

---

## Overview

This directory contains guidelines for frontend development. Fill in each file with your project's specific conventions.

---

## Guidelines Index

| Guide | Description | Status |
|-------|-------------|--------|
| [Directory Structure](./directory-structure.md) | AI plugin/skill organization across platforms | Done |
| [Component Guidelines](./component-guidelines.md) | Skill, command, and agent structure conventions | Done |
| [Hook Guidelines](./hook-guidelines.md) | Lifecycle hook patterns and safety rules | Done |
| [State Management](./state-management.md) | AI session context flow and manifests | Done |
| [Quality Guidelines](./quality-guidelines.md) | Code standards, forbidden patterns | Done |
| [Type Safety](./type-safety.md) | Schema validation, frontmatter, JSON/YAML | Done |

---

## How to Fill These Guidelines

For each guideline file:

1. Document your project's **actual conventions** (not ideals)
2. Include **code examples** from your codebase
3. List **forbidden patterns** and why
4. Add **common mistakes** your team has made

The goal is to help AI assistants and new team members understand how YOUR project works.

---

**Note**: OpenDesign has no web frontend. This layer documents the AI plugin/skill interface — Claude Code skills/commands/hooks, Codex agents/hooks, and portable agent skills under `.agents/`. These are the "user interface" through which AI coding tools interact with OpenDesign.

**Language**: Documentation is in **English**. Skill and command content may include Chinese where appropriate for the target audience.
