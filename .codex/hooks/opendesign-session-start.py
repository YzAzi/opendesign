#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OpenDesign session-start hook for Codex.

Detects whether the opendesign/ directory exists and injects a brief hint
into the session context. Runs on SessionStart (once per session).

Output format follows Codex hook protocol:
  stdout JSON -> { hookSpecificOutput: { hookEventName: "SessionStart", additionalContext: "..." } }
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _find_project_root(hook_input: dict) -> Path:
    """Resolve the project root from the hook input payload."""
    try:
        cwd_str = hook_input.get("cwd") or os.getcwd()
        current = Path(cwd_str).resolve()
    except Exception:
        current = Path.cwd().resolve()

    while current != current.parent:
        if (current / "opendesign").is_dir() or (current / ".git").exists():
            return current
        current = current.parent

    return Path(cwd_str).resolve() if "cwd_str" in locals() else Path.cwd().resolve()


def _check_opendesign_exists(project_root: Path) -> bool:
    """Check if opendesign/ directory exists."""
    return (project_root / "opendesign").is_dir()


def main() -> int:
    # Read stdin (Codex hook payload)
    try:
        hook_input = json.loads(sys.stdin.read())
        if not isinstance(hook_input, dict):
            hook_input = {}
    except (json.JSONDecodeError, ValueError):
        hook_input = {}

    project_root = _find_project_root(hook_input)
    opendesign_exists = _check_opendesign_exists(project_root)

    if opendesign_exists:
        context = (
            "<opendesign-status>"
            "OpenDesign is initialized in this project (opendesign/ exists). "
            "Before starting development, load the requirements context: "
            "@opendesign-context "
            "(or read opendesign/index.yaml and opendesign/context/current.json manually). "
            "This ensures you only load the relevant requirements for the current task."
            "</opendesign-status>"
        )
    else:
        context = (
            "<opendesign-status>"
            "OpenDesign is NOT initialized in this project. "
            "To set up a requirements directory with prd.md, index.yaml, and context/current.json, run: "
            "@opendesign-init "
            "(or manually: mkdir -p opendesign/context and create the three files). "
            "OpenDesign helps AI read the right requirements context before coding — no more, no less."
            "</opendesign-status>"
        )

    result: dict = {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context,
        }
    }

    print(json.dumps(result, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
