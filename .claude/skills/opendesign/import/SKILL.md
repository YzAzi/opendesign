---
name: import
description: "Project-local fallback for OpenDesign requirement import. Reads existing requirement documents (.txt/.md/.markdown), extracts candidate REQs, clarifies ambiguities through structured interviews, and writes canonical REQ files to opendesign/requirements/ with YAML frontmatter including source traceability fields (source_document, source_locator, confidence, needs_confirmation). Requires user confirmation before writing any canonical files. Use when the plugin skill is unavailable."
---

# OpenDesign Import Fallback

Import existing requirement documents (`.txt` / `.md` / `.markdown`) into OpenDesign. Extract candidate REQs, clarify ambiguities with the user, and write canonical REQ files to `opendesign/requirements/`. This project-local fallback mirrors the plugin's `opendesign-import` workflow. It writes files only after explicit user confirmation.

Input:

```text
User's source file path
Plus existing documents:
  opendesign/index.yaml
  opendesign/prd.md
  opendesign/requirements/REQ-*.md (existing REQs for conflict detection)
```

Output:

```text
opendesign/imports/<YYYY-MM-DD>/
├── source.md                     # Source file copy
├── import-report.md              # Extraction summary
└── drafts/                       # Candidate REQ drafts
    ├── REQ-candidate-001.md
    ├── REQ-candidate-002.md
    └── ...

After confirmation:
opendesign/requirements/
├── REQ-017-<slug>.md
├── REQ-018-<slug>.md
└── ...
opendesign/prd.md          (REQ overview table appended)
opendesign/index.yaml      (requirements list synced)
opendesign/context/current.json  (must_read updated)
```

Rules:
- **Format check first.** Only `.txt` / `.md` / `.markdown` are supported. All other formats stop immediately with conversion hints.
- **Never write canonical REQ files without user confirmation.** Two checkpoints: after draft generation and after conflict resolution.
- **Conflict resolution requires explicit user choice per conflict.** Never auto-merge or auto-skip.
- **Import draft goes to `opendesign/imports/<date>/` first.** Never write directly to `requirements/`.
- **Canonical REQ files get four new frontmatter fields**: `source_document`, `source_locator`, `confidence`, `needs_confirmation`.
- **Never overwrite existing REQ files without user approval.**
- **Interview rules**: max 5 questions per round, each question has a default suggestion with rationale and 2-4 options.

---

## Step 1: Parse User Command

Accept one argument: the source file path (relative or absolute).

```
/opendesign:import path/to/requirements.md
```

If no argument provided:
```
Usage: /opendesign:import <file-path>

Import existing requirement documents into OpenDesign.
Supported formats: .txt, .md, .markdown

Example:
  /opendesign:import docs/external-requirements.md
```

Stop here.

---

## Step 2: Format Check

### 2.1 Extract Extension

Parse the file extension. Supported formats: `.txt`, `.md`, `.markdown`.

### 2.2 If Supported

Proceed to Step 3.

### 2.3 If Unsupported

Output the full rejection message:

```
/opendesign:import only supports .txt, .md, and .markdown files.
Detected file: path/to/document.pdf (format: .pdf)

Please convert PDF, Word, or scanned documents to Markdown or plain text before importing.

Conversion suggestions:
  - Word documents: Save as .txt (UTF-8), or copy all content to a .md file
  - PDF (text-based): Copy all text to a .md file, or use a local PDF-to-text tool
  - PDF (scanned): Use OCR software to extract text, then save as .txt or .md
  - Pages: Export as plain text, then save as .txt or .md

After conversion, re-run:
  /opendesign:import <converted-file-path>
```

Stop here. Do NOT create any files. Do NOT enter the extraction flow.

### 2.4 If File Does Not Exist

```
Error: file not found at "path/to/file.md"
Please check the path and try again.
```

Stop.

### 2.5 If File Exists but Is Empty

```
Error: file at "path/to/file.md" is empty. Nothing to import.
```

Stop.

---

## Step 3: Read Source Document

### 3.1 Check File Size

```bash
wc -c <source-file-path>
```

If file exceeds 500 KB, warn about processing time but continue.

### 3.2 Read Full Content

```bash
cat <source-file-path>
```

Read the entire file into memory. If the file cannot be read (permissions, encoding), report the error and stop.

---

## Step 4: Extract Candidate Requirements

### 4.1 Scan for Requirement Candidates

Analyze the source document to identify requirement candidates:

| Extraction Target | Recognition Method |
|-------------------|-------------------|
| Requirement boundaries | Markdown headings, blank-line-separated paragraph blocks, numbered list groupings |
| Title | Nearest `#` heading or first sentence of paragraph, max 120 characters |
| Priority | P0 / P1 / P2 / P3 markers in text; default P2 if not found |
| Module assignment | Keyword matching against existing module names listed in `opendesign/index.yaml`; `TBD` if no match |
| Acceptance criteria | Checkbox lists (`- [ ]`), numbered lists, `AC:` prefix, paragraphs under "Acceptance Criteria" heading |
| Status | Always `draft` |
| Ambiguity/conflict flags | Title missing, AC empty, priority contradictory, content too short (< 20 chars), title similarity > 80% with existing REQ |

### 4.2 Verify Prerequisites

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

If `MISSING`: Inform user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first. Stop here.

### 4.3 Read Existing Context

```bash
cat opendesign/index.yaml
```

Use for: module keyword matching, existing REQ ID range (for next ID), existing REQ titles (for similarity comparison).

### 4.4 Assign Confidence

For each candidate REQ:

| Confidence | Condition | needs_confirmation Default |
|------------|-----------|---------------------------|
| `high` | Title, AC, priority, and module all explicitly extracted from document | `false` |
| `medium` | 1-2 items missing or ambiguous | `true` |
| `low` | 3+ items missing or ambiguous, or content < 50 characters | `true` |

### 4.5 Compile Candidate List

Build a list of candidate REQs with: temporary ID (REQ-candidate-NNN), title, priority, module, AC items, confidence, needs_confirmation, source_locator.

---

## Step 5: Clarify with User

### 5.1 Clarification Triggers

A candidate REQ requires clarification if: title missing, AC empty, priority unmarked, module unmatched, suspected duplicate (title similarity > 80% with existing REQ), content too short (< 20 chars), internal contradiction, or confidence = `low`.

### 5.2 Prepare Questions

Select the top 3-5 questions. For each:
- State the question clearly
- Provide a default recommendation with rationale
- Give 2-4 options (labeled A, B, C, D)
- Mark the recommended option

Format:

```
The following candidate requirements need clarification (<N> questions):

**Q1: <candidate-id> "<title-or-description>" -- <issue-type>**
<context>
  A. <option-1>
  B. <option-2> (recommended) -- <rationale>
  C. <option-3>
  D. <other>

**Q2: ...**
```

### 5.3 Iterative Clarification

- Present questions and wait for user answers.
- Update candidate REQs after each round.
- Follow-up if new ambiguities emerge (still max 5 per round).
- User can end clarification early: "confirm," "skip remaining," "that's enough."
- On early termination: mark unresolved as `needs_confirmation: true`, record in import report.

### 5.4 Interview Rules

- Max 5 questions per round.
- Every question has a default recommendation with rationale.
- Every question gets 2-4 options.
- Wait for user response before proceeding.

---

## Step 6: Generate Import Draft

### 6.1 Create Draft Directory

```bash
mkdir -p opendesign/imports/<YYYY-MM-DD>/drafts
```

### 6.2 Copy Source File

```bash
cp <source-file-path> opendesign/imports/<YYYY-MM-DD>/source.md
```

### 6.3 Write Import Report

Create `opendesign/imports/<YYYY-MM-DD>/import-report.md`:

```markdown
# Import Report: <YYYY-MM-DD>

## Source
- File: <original-path>
- Format: <extension>
- Size: <size>

## Extraction Summary
- Total candidates: <N>
- High confidence: <N>
- Medium confidence: <N>
- Low confidence: <N>
- Pending clarification: <N>

## Candidate REQ List
| # | Candidate ID | Title | Priority | Module | Confidence | Needs Confirmation |
|---|-------------|-------|----------|--------|------------|---------------------|
| 1 | REQ-candidate-001 | <title> | <priority> | <module> | <confidence> | <yes/no> |
| 2 | ... | | | | | |

## Unresolved Items
1. ...
2. ...
```

### 6.4 Write Candidate REQ Drafts

For each candidate, create `opendesign/imports/<YYYY-MM-DD>/drafts/REQ-candidate-NNN.md`:

```markdown
---
id: REQ-candidate-NNN
title: "<title>"
status: draft
priority: <P0|P1|P2|P3>
module: <module-name>
created: <YYYY-MM-DD>
source_document: opendesign/imports/<YYYY-MM-DD>/source.md
source_locator: "<section/paragraph/lines reference>"
confidence: <high|medium|low>
needs_confirmation: <true|false>
depends_on: []
related_files: []
owner_override: null
---

# REQ-candidate-NNN: <title>

## Source Text

> <quoted original text from source document>

## Structured Description

<AI-organized requirement description>

## Acceptance Criteria

- [ ] AC-1: <criterion>
- [ ] AC-2: <criterion>

## AI Notes

- Module "<module>" was matched against existing `modules/` or set to TBD
- Confidence: <confidence> -- <reasoning>
- <any notes about pending clarifications>
```

**Rules:**
- `id` uses `REQ-candidate-NNN` temporary numbering (session-scoped, start at 001).
- `status` is always `draft`.
- `source_document` is relative to `opendesign/` directory.
- `source_locator` records position in the source document.
- This step does NOT modify `requirements/`, `prd.md`, `index.yaml`, or `context/current.json`.

### 6.5 Present Draft Summary

```
Import draft generated:
  Source copy: opendesign/imports/<YYYY-MM-DD>/source.md
  Import report: opendesign/imports/<YYYY-MM-DD>/import-report.md
  Candidate drafts: <N> files in opendesign/imports/<YYYY-MM-DD>/drafts/

Total candidates: <N>
  High confidence: <N>
  Medium confidence: <N>
  Low confidence: <N>

No files in opendesign/requirements/ have been modified yet.

Ready to write canonical REQ files? (Step 7)
```

Wait for user confirmation before proceeding to Step 7.

---

## Step 7: Write Canonical REQ Files

### 7.1 User Confirmation

Present the final candidate list and request explicit confirmation:

```
Ready to write <N> candidate REQs as canonical REQ files.

This will:
  1. Create <N> REQ files in opendesign/requirements/
  2. Update opendesign/prd.md (REQ overview table)
  3. Update opendesign/index.yaml (requirements list)
  4. Update opendesign/context/current.json (must_read entries)

REQs to create:
  REQ-017: <title> (module: <module>, priority: <priority>)
  REQ-018: <title> (module: <module>, priority: <priority>)
  ...

Proceed? (Type "yes" or "confirm" to continue)
```

### 7.2 Assign Canonical REQ IDs

- Read existing REQ files in `opendesign/requirements/` for max ID.
- New REQ IDs start from `max_id + 1`, formatted `REQ-NNN` (zero-padded).
- If no existing REQs, start from `REQ-001`.
- Map each `REQ-candidate-NNN` to canonical `REQ-NNN`.

### 7.3 Derive Slugs

From each REQ title, generate kebab-case slug: lowercase, spaces/punctuation to hyphens, collapse multiple hyphens. For Chinese titles, use pinyin or retain characters (ask user if uncertain).

### 7.4 Check for Existing Files

```bash
ls opendesign/requirements/REQ-<NNN>-*.md 2>/dev/null
```

If a REQ ID already exists, skip and warn. Do not overwrite.

### 7.5 Check for Source Document Duplicates

Check if any existing canonical REQ files have `source_document` matching the current import source. If found, warn and ask user whether to continue or skip.

### 7.6 Write Canonical REQ Files

For each confirmed candidate, write `opendesign/requirements/REQ-NNN-<slug>.md`:

```markdown
---
id: REQ-NNN
title: "<title>"
status: draft
priority: <P0|P1|P2|P3>
module: <module-name>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
source_document: opendesign/imports/<YYYY-MM-DD>/source.md
source_locator: "<section/paragraph/lines>"
confidence: <high|medium|low>
needs_confirmation: <true|false>
depends_on: []
related_files: []
owner_override: null
---

# REQ-NNN: <title>

<structured description from candidate draft>

## Acceptance Criteria

- [ ] AC-1: <criterion>
- [ ] AC-2: <criterion>
```

**Frontmatter rules:**
- `id`: canonical REQ-NNN (not candidate-NNN).
- `status`: `draft` (imported REQs start as draft).
- `source_document`, `source_locator`, `confidence`, `needs_confirmation`: carried forward from candidate draft.
- `depends_on`: `[]` by default; `related_files`: `[]` by default (user fills in later).
- `owner_override`: `null`.

### 7.7 Update prd.md

Append rows to the REQ Overview table in `opendesign/prd.md`. If `prd.md` does not exist or has no overview table, create one from the index.

### 7.8 Update index.yaml

Append entries to the `requirements` list in `opendesign/index.yaml`. Update the `updated` field to today's date.

### 7.9 Update context/current.json

If `opendesign/context/current.json` exists, append new REQ file paths to `must_read`. Preserve all other keys and existing entries.

### 7.10 Report Write Results

```
Canonical REQ files written:

Created:
  opendesign/requirements/REQ-017-<slug>.md
  opendesign/requirements/REQ-018-<slug>.md

Updated:
  opendesign/prd.md (REQ overview table appended)
  opendesign/index.yaml (requirements list synced)
  opendesign/context/current.json (must_read updated)

Import draft preserved at:
  opendesign/imports/<YYYY-MM-DD>/
```

---

## Step 8: Handle Conflicts

### 8.1 Conflict Detection

Before Step 7, scan for conflicts:

| Conflict Type | Detection | Recommended Action |
|---------------|-----------|--------------------|
| Title similarity > 80% | Candidate title vs. existing REQ title, word-overlap / Jaccard similarity | **Merge** into existing REQ |
| Exact title match | Candidate title == existing title | **Merge** into existing REQ |
| Same module + overlapping scope | Same module, descriptions cover same functional area | **Merge** into existing REQ |
| source_document duplicate | Same source already imported (existing REQs have matching `source_document`) | **Skip** or **Review** |
| REQ ID collision | Candidate ID would conflict (rare; auto-increment avoids this) | **Renumber** |

### 8.2 Present Conflicts

```
Conflicts detected (<N> items, requires confirmation for each):

**Conflict 1: Title Similarity**
  Candidate: REQ-candidate-002 "User Registration and Login"
  Existing: REQ-005 "User Registration" (similarity: 87%)
  Recommendation: Merge into REQ-005
  Options: Merge / Skip / Create new REQ / Manual adjustment

**Conflict 2: source_document Duplicate**
  Candidate: REQ-candidate-007 "Notification System"
  Source: import/2026-05-22/source.md (already imported REQ-012)
  Recommendation: Skip (content may already be covered)
  Options: Merge / Skip / Create new REQ / Manual adjustment
```

### 8.3 Conflict Resolution Actions

- **Merge**: Append candidate content to existing REQ. Add ACs. Append import traceability.
- **Skip**: Do not create canonical REQ. Record skip in import-report.md.
- **Create new REQ**: Assign new ID, write independently. Do not auto-add `depends_on`.
- **Manual adjustment**: Do not write. Mark "deferred" in report.

**Never auto-merge, auto-skip, or auto-resolve.** Every conflict must be confirmed by the user individually.

### 8.4 Unresolved Conflicts at Write Time

- Write only conflict-free REQs.
- Unresolved conflicts remain as "pending" in import draft.
- Record unwritten REQs in import-report.md.

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| `opendesign/index.yaml` missing | Stop, tell user to run `/opendesign:init` to initialize |
| Source file not found | Error: "File not found at `<path>`"; stop |
| Source file empty | Error: "File is empty"; stop |
| Unsupported format (.pdf, .doc, etc.) | Full rejection message with conversion hints; stop |
| Source file very large (> 500 KB) | Warn about processing time; continue |
| Source file unreadable (permissions) | Error with details; stop |
| No candidate REQs extracted | Report: "No requirement candidates found in source document"; stop |
| All candidates low confidence | Proceed with clarification; note in report |
| `requirements/` directory does not exist | Create it before writing canonical REQs |
| `prd.md` missing | Warn; create `prd.md` from scratch with overview table |
| `context/current.json` missing | Skip context update; note in report |
| User declines during clarification | Stop; mark unresolved as `needs_confirmation: true`; go to Step 6 |
| User declines after draft generation | Stop; import draft preserved in `imports/<date>/` |
| User declines canonical write | Stop; import draft preserved; remind user they can re-run later |
| Write error during canonical REQ creation | Report which files failed; do NOT roll back successfully written files; warn |
| Conflict detected | Present options; wait for user choice per conflict; never auto-resolve |
| Unresolved conflicts at write time | Write only conflict-free REQs; mark others as pending in report |

The key principle: **always require user confirmation before writing, never auto-resolve conflicts, preserve import drafts for later review, never overwrite existing REQ files without explicit approval**.

---

## Later Context Rules

After import completes:

1. Imported REQ files in `opendesign/requirements/REQ-NNN-<slug>.md` are canonical. The import draft in `opendesign/imports/<date>/` is a historical record.
2. REQs with `needs_confirmation: true` should be resolved via `/opendesign:prd` or `/opendesign:review`.
3. The `source_document` field provides full traceability back to the original import source.
4. Run `/opendesign:review` to verify consistency of newly imported REQs.
5. Import drafts can be archived or deleted after confirming the canonical REQs are correct.
