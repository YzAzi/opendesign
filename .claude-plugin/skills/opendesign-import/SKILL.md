---
name: opendesign-import
description: "Import existing requirement documents (.txt/.md/.markdown) into OpenDesign. Extracts candidate REQs from source documents, clarifies ambiguities with the user through structured interviews, then writes canonical REQ files to opendesign/requirements/ with full frontmatter including source traceability fields. Requires user confirmation at multiple checkpoints. Use when the user runs /opendesign:import or asks to import requirements from a document."
---

# OpenDesign Import

Import existing requirement documents (`.txt` / `.md` / `.markdown`) into OpenDesign. Extract candidate REQs, clarify ambiguities with the user, and write canonical REQ files to `opendesign/requirements/`.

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
- **Never write canonical REQ files without user confirmation.** Two checkpoints: after draft generation (Step 6) and after conflict resolution (Step 8).
- **Format check first.** Only `.txt` / `.md` / `.markdown` are supported. All other formats stop immediately with conversion hints.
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

Parse the file extension from the argument. Compare against the supported list.

**Supported**: `.txt`, `.md`, `.markdown`
**Unsupported**: `.pdf`, `.doc`, `.docx`, `.pages`, `.png`, `.jpg`, `.gif`, `.webp`, and all others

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

Output:

```
Error: file not found at "path/to/file.md"
Please check the path and try again.
```

Stop here.

### 2.5 If File Exists but Is Empty

Output:

```
Error: file at "path/to/file.md" is empty. Nothing to import.
```

Stop here.

---

## Step 3: Read Source Document

### 3.1 Check File Size

```bash
wc -c <source-file-path>
```

If file exceeds 500 KB (~100,000 lines), output:

```
Warning: source file is large (<size>). Processing may take longer than usual.
```

Continue regardless.

### 3.2 Read Full Content

```bash
cat <source-file-path>
```

Read the entire file into memory. If the file cannot be read (permissions, encoding), report the error and stop.

---

## Step 4: Extract Candidate Requirements

### 4.1 Scan for Requirement Candidates

Analyze the source document content to identify requirement candidates. Look for:

| Extraction Target | Recognition Method |
|-------------------|-------------------|
| Requirement boundaries | Markdown headings, blank-line-separated paragraph blocks, numbered list groupings |
| Title | Nearest `#` heading or first sentence of paragraph, max 120 characters |
| Priority | P0 / P1 / P2 / P3 markers in text; default P2 if not found |
| Module assignment | Keyword matching against existing module names listed in `opendesign/index.yaml`; `TBD` if no match |
| Acceptance criteria | Checkbox lists (`- [ ]`), numbered lists, `AC:` prefix, paragraphs under "Acceptance Criteria" heading |
| Status | Always `draft` |
| Ambiguity/conflict flags | Title missing, AC empty, priority contradictory, content too short (< 20 chars), title similarity > 80% with existing REQ |

### 4.2 Check Prerequisites

Before extracting, verify OpenDesign is initialized:

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

If `MISSING`: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first. Stop here.

### 4.3 Read Existing Context

```bash
cat opendesign/index.yaml
```

Use this to:
- Get existing module names for keyword matching
- Get existing REQ IDs (to detect potential duplicates and calculate next ID)
- Get existing REQ titles (for similarity comparison)

### 4.4 Assign Confidence

For each candidate REQ, assign a confidence level:

| Confidence | Condition | needs_confirmation Default |
|------------|-----------|---------------------------|
| `high` | Title, AC, priority, and module all explicitly extracted from document | `false` |
| `medium` | 1-2 items missing or ambiguous | `true` |
| `low` | 3+ items missing or ambiguous, or content < 50 characters | `true` |

### 4.5 Compile Candidate List

Build a list of candidate REQs with:
- Temporary ID: `REQ-candidate-NNN` (sequential, starting from 001 within this session)
- Title (best effort extraction)
- Priority (extracted or default P2)
- Module (matched or TBD)
- AC items (extracted or empty)
- Confidence level
- `needs_confirmation` (derived from confidence)
- `source_locator` (section/paragraph/line reference in source document)

---

## Step 5: Clarify with User

### 5.1 Determine Clarification Triggers

A candidate REQ requires clarification if any of the following apply:

| Trigger | Detection |
|---------|-----------|
| Title missing | Title < 5 characters or only punctuation |
| AC empty | No acceptance criteria items recognized |
| Priority unmarked | No P0-P3 context in document, no inference possible |
| Module unmatched | Keyword matching against existing modules yields no match |
| Suspected duplicate | Title similarity > 80% with existing REQ |
| Content too short | Body effective text < 20 characters |
| Internal contradiction | Priority marker conflicts with description text |
| Low confidence | AI confidence = `low` |

### 5.2 Prepare Clarification Questions

Select the top 3-5 questions. For each:
- State the question clearly
- Provide a default recommendation with rationale
- Give 2-4 options (labeled A, B, C, D)
- Mark the recommended option

Format:

```
The following candidate requirements need clarification (<N> questions):

**Q1: <candidate-id> "<title-or-description>" -- <issue-type>**
<context about what was found/not found>
  A. <option-1>
  B. <option-2> (recommended) -- <rationale>
  C. <option-3>
  D. <other>

**Q2: ...**
```

### 5.3 Iterative Clarification

- Present questions and wait for user answers.
- After each round, update the candidate REQs based on answers.
- If new ambiguities emerge, ask follow-up questions (still max 5 per round).
- User can end clarification at any time by saying "confirm," "skip remaining," "that's enough," etc.
- On early termination: mark unresolved items as `needs_confirmation: true`, record in import report.

### 5.4 Interview Rules

- Max 5 questions per round.
- Every question must have a default recommendation.
- Every recommendation must include a rationale.
- Every question gets 2-4 options.
- Wait for user response before proceeding to next round or to Step 6.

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

For each candidate REQ, create `opendesign/imports/<YYYY-MM-DD>/drafts/REQ-candidate-NNN.md`:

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

**Rules for candidate drafts:**
- `id` uses `REQ-candidate-NNN` temporary numbering (session-scoped, starting from 001)
- `status` is always `draft`
- `source_document` is relative to the `opendesign/` directory
- `source_locator` records the location in the source document
- `confidence` and `needs_confirmation` are set per Step 4 and Step 5
- Write all candidates, even low-confidence ones
- This step does NOT modify `opendesign/requirements/`, `opendesign/prd.md`, `opendesign/index.yaml`, or `opendesign/context/current.json`

### 6.5 Present Draft Summary

Show the user a summary of what was produced:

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

Before writing any files, present the final candidate REQ list and request explicit confirmation:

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

Wait for explicit confirmation. If user declines, stop here. The import draft remains in `opendesign/imports/<YYYY-MM-DD>/` for later review.

### 7.2 Assign Canonical REQ IDs

- Read existing REQ files in `opendesign/requirements/` to find the maximum ID number.
- New REQ IDs start from `max_id + 1`, formatted as `REQ-NNN` (zero-padded to three digits).
- If no existing REQ files, start from `REQ-001`.
- Map each `REQ-candidate-NNN` to its canonical `REQ-NNN`.

### 7.3 Derive Slugs

For each REQ title, generate a kebab-case slug:
- Convert to lowercase
- Replace spaces and punctuation with hyphens
- Collapse multiple hyphens into one
- Keep readable, 3-6 words ideally
- For Chinese titles: use pinyin transliteration or retain the Chinese characters as-is (ask user preference if uncertain)

### 7.4 Check for ID Conflicts

```bash
ls opendesign/requirements/REQ-<NNN>-*.md 2>/dev/null
```

If a REQ ID already exists (e.g., from a parallel import), skip and warn. Do not overwrite.

### 7.5 Check for Source Document Duplicates

Check if any existing canonical REQ files have `source_document` matching the current import's source. If found:

```
Warning: opendesign/imports/<YYYY-MM-DD>/source.md has existing REQ files:
  - REQ-017 (<title>)
  - REQ-018 (<title>)

Re-importing may create duplicates. Review existing REQs before proceeding.
```

Ask user whether to continue or skip. Do not auto-skip.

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
- `id`: canonical REQ-NNN (not candidate-NNN)
- `status`: `draft` (imported REQs start as draft)
- `source_document`, `source_locator`, `confidence`, `needs_confirmation`: carried forward from candidate draft
- All non-import fields follow the standard REQ frontmatter schema
- `depends_on`: `[]` by default
- `related_files`: `[]` by default (user fills in later)
- `owner_override`: `null`

### 7.7 Update prd.md

Append rows to the REQ Overview table in `opendesign/prd.md`:

```markdown
| REQ-NNN | <title> | draft | <priority> | <module> |
```

If `prd.md` does not exist or has no overview table, create one from the index.

### 7.8 Update index.yaml

Append entries to the `requirements` list in `opendesign/index.yaml`:

```yaml
  - id: REQ-NNN
    title: "<title>"
    module: <module>
    status: draft
    priority: <priority>
```

Update the `updated` field to today's date.

### 7.9 Update context/current.json

If `opendesign/context/current.json` exists, append new REQ file paths to `must_read`:

```json
"opendesign/requirements/REQ-NNN-<slug>.md"
```

Preserve all other keys and existing entries.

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

Before writing canonical REQ files (Step 7), scan for conflicts between candidate REQs and existing canonical REQs.

| Conflict Type | Detection | Recommended Action |
|---------------|-----------|--------------------|
| Title similarity > 80% | Candidate REQ title vs. existing REQ title, simple word-overlap / Jaccard similarity | **Merge** into existing REQ |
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
  Source: import/2026-05-22/source.md (already imported REQ-012 "Push Notifications")
  Recommendation: Skip (content may already be covered)
  Options: Merge / Skip / Create new REQ / Manual adjustment
```

### 8.3 Conflict Resolution

- **Merge**: Append candidate content to existing REQ. Add new ACs to existing AC list. Append import traceability info to existing REQ's `source_document`/`source_locator` fields.
- **Skip**: Do not create a canonical REQ for this candidate. Record the skip in import-report.md.
- **Create new REQ**: Assign a new REQ ID, write as an independent REQ. Do NOT automatically add `depends_on` linkage (user maintains with `/opendesign:prd` later).
- **Manual adjustment**: Do not write this REQ. Mark as "deferred" in import-report.md. User handles manually later.

**Critical rule:** Never auto-merge, auto-skip, or auto-resolve any conflict. Every conflict must be confirmed by the user individually. User may batch-approve, but must explicitly authorize each action.

### 8.4 Unresolved Conflicts

If user chooses to write only non-conflicting REQs first:

- Write only candidates with no conflicts.
- Unresolved conflicts remain in the import draft as "pending."
- import-report.md records which REQs were not written due to unresolved conflicts.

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
| Write error during canonical REQ creation | Report which files failed; do NOT roll back successfully written files; warn user |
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
