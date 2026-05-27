# /opendesign:import

Import existing requirement documents (`.txt` / `.md` / `.markdown`) into OpenDesign. Extracts candidate REQs from source documents, clarifies ambiguities with the user through structured interviews, then writes canonical REQ files to `opendesign/requirements/` with full frontmatter including source traceability fields. Requires user confirmation before writing any canonical files.

---

## Step 1: Load the Import Workflow

Prefer the installed plugin skill:

- Load `opendesign-import` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/import/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Parsing the user command (file path argument)
2. Format validation (.txt, .md, .markdown only; unsupported formats get full conversion hints)
3. Reading the source document content
4. Extracting candidate requirements (titles, ACs, priorities, modules, confidence scoring)
5. Clarifying ambiguities with the user (max 5 questions per round, default recommendations, 2-4 options)
6. Generating import draft in `opendesign/imports/<date>/` (source copy, import report, candidate drafts)
7. Writing canonical REQ files after user confirmation (REQ-NNN-<slug>.md, prd.md, index.yaml, context/current.json)
8. Detecting and resolving conflicts (title similarity > 80%, source_document duplicates, ID collisions -- user must confirm each)

## Key Behaviors

- **Format check first**: only `.txt` / `.md` / `.markdown` are supported. PDF, Word, and other formats stop immediately with full conversion hint message.
- **Two checkpoints for user confirmation**: after import draft generation (Step 6) and before canonical REQ write (Step 7).
- **Conflict resolution requires explicit user choice per conflict**. Actions: merge, skip, create new REQ, or manual adjustment. Never auto-merge or auto-skip.
- **Import draft goes to `opendesign/imports/<date>/` first.** Never writes directly to `requirements/`.
- **Canonical REQ files get four new frontmatter fields**: `source_document`, `source_locator`, `confidence` (high/medium/low), `needs_confirmation`.
- **Confidence drives needs_confirmation**: low/medium confidence defaults `needs_confirmation: true`; high confidence defaults `false`.
- **Interview rules**: max 5 questions per round, default recommendation with rationale per question, 2-4 options per question.
- **Never overwrite existing REQ files** without explicit user approval.
- **Source traceability preserved**: `source_document` and `source_locator` link canonical REQs back to the original import file and location.
- **Idempotent**: re-importing the same source detects existing REQs via `source_document` field and warns before proceeding.
- **Updates all four canonical files** after confirmation: REQ files, prd.md, index.yaml, context/current.json.
