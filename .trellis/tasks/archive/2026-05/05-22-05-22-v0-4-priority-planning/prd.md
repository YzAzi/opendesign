# 规划 opendesign v0.4 优先级

## Goal

确定 v0.4.0 的功能优先级和范围边界。v0.4 聚焦「导入链路」—— 让用户可以从已有文本需求文档导入候选 REQ，经澄清确认后写入 canonical requirements/ 目录。

v0.4 的核心验证目标：

> 已有文本需求文档 → 候选 REQ → 用户澄清 → canonical requirements/REQ-*.md → prd.md 汇总视图

---

## What I already know

* v0.3.0 于 2026-05-22 发布，包含原子 REQ 文件、change→impact 联动、漂移检查、marketplace 元数据、owner 识别
* v0.3 规划时预留的 v0.4 candidate：REQ-016 多 AI 适配、CI/PR 检查、漂移检查增强
* RELEASE.md 的「下一步计划」已列出这三个方向，需要在 v0.4 规划中重新排优先级
* 当前所有 REQ 由 `/opendesign:prd` 从零生成或由 `/opendesign:migrate` 从旧 prd.md 迁移，缺少从外部文档导入的入口
* REQ frontmatter schema 已稳定（id, title, status, priority, module, depends_on, related_files 等）

## v0.4 优先级

| 优先级 | 功能 | 说明 |
|--------|------|------|
| P1 | `/opendesign:import` | 从 .txt/.md/.markdown 导入已有需求文档，生成候选 REQ，用户确认后写入 canonical 文件 |
| P1/P2 | CI/PR 检查 | 基于 v0.3 的 impact 和 drift check。如果 scope 过大，拆到 v0.4.1 |
| P2 | REQ-016 多 AI 工具适配文档 | Cursor rules、Copilot instructions 等。纯文档任务，不阻塞 import |

---

## /opendesign:import 详细设计

### 1. 支持格式和拒绝格式

#### 支持

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| 纯文本 | `.txt` | UTF-8 编码 |
| Markdown | `.md` | 标准 Markdown / GFM |
| Markdown | `.markdown` | 同 .md |

#### 不支持

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| PDF | `.pdf` | 需要先提取文本 |
| Word | `.doc`, `.docx` | 需要先转换为纯文本或 Markdown |
| Pages | `.pages` | Apple 格式 |
| 图片 | `.png`, `.jpg`, `.gif`, `.webp` 等 | 需要 OCR |
| 扫描件 | (通常为 PDF) | 需要 OCR |

#### 不支持格式时的行为

命令立即停止，不尝试读取文件内容。输出：

```
/opendesign:import 当前版本只支持 .txt、.md、.markdown。
检测到文件：path/to/document.pdf（格式：.pdf）

请先将 PDF、Word 或扫描件转换成 Markdown 或纯文本后再运行。

转换建议：
  - Word 文档：另存为 .txt（UTF-8），或复制全部内容到 .md 文件
  - PDF（文本型）：复制全部文本到 .md 文件，或使用本地 PDF 转文本工具
  - PDF（扫描型）：先用 OCR 工具识别文字，再保存为 .txt 或 .md

完成后重新运行：
  /opendesign:import <转换后的文件路径>
```

停止后不创建任何文件，不进入提取流程，不修改 opendesign/ 目录。

---

### 2. 8 步导入流程

#### Step 1 — 用户运行入口

```
/opendesign:import path/to/requirements.md
```

接受一个参数：源文件路径（相对或绝对路径）。

#### Step 2 — 格式检查

1. 读取文件扩展名
2. 检查是否在支持列表中（`.txt` / `.md` / `.markdown`）
3. 支持 → 继续 Step 3
4. 不支持 → 输出拒绝提示（见 §1），流程终止
5. 文件不存在 → 报错并停止

#### Step 3 — 读取文档内容

1. 检查文件大小（建议阈值：500 KB 或约 10 万行）
2. 超大文件给出提示，但仍然尝试读取
3. 读取全文到内存
4. 如果文件为空或无法解析 → 报错并停止

#### Step 4 — 提取候选需求

从文档中识别：

| 提取目标 | 识别方式 |
|----------|----------|
| 需求边界 | Markdown heading、空行分隔的段落块、编号列表分组 |
| 标题 | 最近的 `#` heading 或段落首句，最长 120 字符 |
| 优先级 | 文本中出现的 P0 / P1 / P2 / P3 标记，否则默认 P2 |
| 模块归属 | 结合已有 `modules/` 目录的关键词匹配，无匹配则标 `module: TBD` |
| 验收标准 | checkbox（`- [ ]`）、编号列表、`AC:` 前缀、`验收标准:` 段落 |
| 状态 | 默认 `draft` |
| 模糊/冲突标记 | 标题缺失、AC 为空、优先级矛盾、内容过短（< 20 字符）、与已有 REQ 标题相似度 > 80% |

提取后形成候选 REQ 列表（格式见 §4）。

#### Step 5 — 用户澄清

对提取结果中的不确定项，向用户追问。沿用 OpenDesign 访谈规则：

- 每轮最多 3-5 个关键问题
- 每个问题必须给默认建议
- 每个建议必须说明理由
- 每个问题尽量给 2-4 个可选方向
- 用户确认后再继续

澄清范围：
- 无法确定优先级的候选 REQ
- 模块归属无法匹配的候选 REQ
- 标题相似度 > 80% 的候选对（可能是重复）
- 内容过短或无 AC 的候选 REQ
- 标记为模糊、不完整或冲突的项

澄清后可多轮迭代，直到用户确认或主动结束。

#### Step 6 — 生成 import draft

用户确认澄清结果后，生成 import draft。文件写入 `opendesign/imports/<YYYY-MM-DD>/` 目录（详见 §3）。

此步骤**不修改** `requirements/`、`prd.md`、`index.yaml` 或 `context/current.json`。所有产出均为 draft，用户需在 Step 7 确认后才正式写入。

#### Step 7 — 用户确认后写入 canonical 文件

AI 展示最终候选 REQ 清单，请求写入确认。用户确认后：

1. 分配 REQ ID（从已有最大 ID 递增，如已有 REQ-016 则从 REQ-017 开始）
2. 派生 slug（kebab-case，从标题自动生成）
3. 写入 `opendesign/requirements/REQ-NNN-<slug>.md`（canonical 格式，含溯源 frontmatter）
4. 更新 `opendesign/prd.md` — REQ overview table 追加
5. 更新 `opendesign/index.yaml` — requirements 列表同步
6. 更新 `opendesign/context/current.json` — 追加新 REQ 文件到 must_read

写入规则详见 §6。

#### Step 8 — 冲突处理

写入前检查候选 REQ 与已有 REQ 之间是否存在冲突。冲突类型及处理方式详见 §7。

冲突必须用户手动选择处理方式，不自动决策。

---

### 3. import draft 目录结构

```
opendesign/imports/<YYYY-MM-DD>/
├── source.md              # 源文件副本
├── import-report.md       # 提取报告（摘要 + 候选列表 + 待确认项）
└── drafts/                # 候选 REQ 草稿
    ├── REQ-candidate-001.md
    ├── REQ-candidate-002.md
    └── ...
```

**source.md**：源文件的原样副本。如果源文件已有路径 `path/to/requirements.md`，文件名记录在原 frontmatter header 中。

**import-report.md** 结构：

```markdown
# Import Report: 2026-05-22

## Source
- 文件：path/to/requirements.md
- 格式：.md
- 大小：12 KB

## 提取摘要
- 候选 REQ 数量：8
- 高置信度：4
- 中置信度：3
- 低置信度：1
- 待确认项：5

## 候选 REQ 列表
| # | 标题 | 优先级 | 模块 | 置信度 | 需确认 |
|---|------|--------|------|--------|--------|
| 1 | 用户登录 | P1 | auth | high | no |
| 2 | 支付集成 | P1 | billing | high | no |
| ... | ... | ... | ... | ... | ... |

## 待确认问题
1. ...
2. ...
```

**drafts/REQ-candidate-NNN.md**：每条候选 REQ 的草稿，格式同 canonical REQ 但 `status: draft` 且含 `source_*` 溯源字段（格式见 §4）。

---

### 4. 候选 REQ 输出格式

每条候选 REQ draft 使用与 canonical REQ 相同的 YAML frontmatter + Markdown body 格式，但额外包含溯源字段，且 `status` 固定为 `draft`：

```yaml
---
id: REQ-candidate-003
title: 支付集成
status: draft
priority: P1
module: billing
created: 2026-05-22
source_document: opendesign/imports/2026-05-22/source.md
source_locator: "section 3.2, lines 45-78"
confidence: medium
needs_confirmation: true
---
```

Markdown body 包含从源文档提取的原文 + AI 结构化的需求描述和验收标准：

```markdown
## 来源原文

> 原文引用块，保留源文档中的原始措辞

## 结构化描述

AI 整理后的需求描述...

## 验收标准

- [ ] AC-1: ...
- [ ] AC-2: ...

## AI 备注

- 模块 "billing" 基于已有的 `modules/billing.md` 匹配
- 置信度 medium：原文中支付方式的描述不完整
- 待确认：是否需要支持支付宝和微信支付？
```

候选 REQ 的 `id` 使用 `REQ-candidate-NNN` 临时编号。确认写入 canonical 时替换为 `REQ-NNN` 正式编号。

---

### 5. 用户澄清规则

#### 触发条件

以下任一条件触发澄清环节：

| 条件 | 判定方式 |
|------|----------|
| 标题缺失 | 候选 REQ 无法提取到有意义的标题（< 5 字符或纯标点） |
| AC 为空 | 无法识别到任何验收标准项 |
| 优先级未标记 | 文档中无 P0-P3 相关标记，且无上下文可推断 |
| 模块不匹配 | 标题和描述中的关键词无法匹配任何已有 `modules/` 目录 |
| 疑似重复 | 与已有 REQ 标题相似度 > 80%（简单 Jaccard / word overlap） |
| 内容过短 | body 有效文本 < 20 字符 |
| 内部矛盾 | 优先级标记和描述内容不一致（如标记 P1 但描述说"低优先级"） |
| 低置信度 | AI 判断 `confidence: low` |

#### 提问规则（沿用 OpenDesign 访谈规则）

1. **每轮上限**：最多 3-5 个关键问题
2. **默认建议**：每个问题必须附带一个推荐答案（默认建议）
3. **理由说明**：每个建议必须解释为什么推荐这个选项
4. **可选方向**：每个问题尽量给 2-4 个选项
5. **迭代确认**：用户回答后更新候选 REQ，必要时再问下一轮

#### 提问格式

```
以下候选需求需要澄清（3 个问题）：

**Q1: REQ-candidate-003 "支付集成" 的优先级**
文档中未明确标记优先级。建议设置为 P1，理由：支付是核心业务流程，其他模块可能依赖。
  A. P1（推荐）— 核心业务
  B. P2 — 可后续迭代
  C. P0 — 阻塞性需求
  D. 其他

**Q2: REQ-candidate-005 缺少验收标准**
文档只提到"需要导出功能"，没有具体标准。建议先标记为 needs_confirmation，后续用 /opendesign:prd 补全。
  A. 先标记，后续补全（推荐）
  B. 现在补充验收标准（需要你提供细节）
  C. 跳过这条 REQ

**Q3: REQ-candidate-002 和已有 REQ-005 疑似重复**
两个标题相似度 85%（均为"用户注册"），建议合并到 REQ-005。
  A. 合并到 REQ-005（推荐）
  B. 作为独立新 REQ
  C. 跳过 REQ-candidate-002
  D. 我需要查看详细内容再决定
```

#### 用户主动结束澄清

用户可随时说"先这样"、"确认"、"跳过剩余问题"等，AI 应：
- 将未澄清的项标记为 `needs_confirmation: true`
- 在 import-report.md 中记录哪些项未经澄清
- 继续 Step 6

---

### 6. canonical REQ 写入规则

#### 写入前提

以下条件**全部满足**才能写入 `requirements/`：

1. 用户已确认 import draft（Step 7 的显式确认）
2. 所有冲突已处理（§7），无一遗留
3. 候选 REQ 至少有一条 `title` 非空
4. 无文件写入权限问题

#### ID 分配

- 读取 `opendesign/requirements/` 中已有 REQ 文件的最大 ID
- 新 REQ 从 `max_id + 1` 开始递增
- 如果无已有 REQ，从 REQ-001 开始
- ID 格式：`REQ-NNN`（三位数字，不足补零）

#### Slug 生成

- 从 `title` 字段自动派生 kebab-case slug
- 规则：英文字母和数字转小写 → 空格换连字符 → 去除非字母数字连字符
- 中文标题：使用拼音 slug 或保留中文（方案待定）
- 示例：`"User Login Flow"` → `user-login-flow`

#### 写入格式

每条 canonical REQ 文件的 frontmatter 从 candidate draft 转换：

```
candidate draft (step 6)        →  canonical REQ (step 7)
───────────────────────────────────────────────────────
id: REQ-candidate-003           →  id: REQ-017
status: draft                   →  status: draft (保留)
source_document: ...            →  source_document: ... (保留)
source_locator: ...             →  source_locator: ... (保留)
confidence: medium              →  confidence: medium (保留)
needs_confirmation: true/false  →  needs_confirmation: true/false (保留)
```

非 import 来源字段（created, updated, depends_on, related_files）按正常规则填充。

#### 写入顺序

1. 先写所有 `requirements/REQ-NNN-<slug>.md` 文件
2. 再更新 `prd.md`（追加 REQ overview table 行）
3. 再更新 `index.yaml`（追加 requirements 条目）
4. 最后更新 `context/current.json`（追加新 REQ 到 must_read）

如果任一步写入失败，已写入的文件不回滚，但输出警告提示用户手动清理。

#### 幂等性

同一个 import session 不重复写入。判断依据：检查 `source_document` 字段是否已存在相同的 REQ。如果用户对同一源文件重复运行 import，AI 应检查已有 REQ 的 `source_document` 字段并提示：

```
检测到 import/2026-05-22/source.md 已有对应的 REQ 文件：
  - REQ-017 (支付集成)
  - REQ-018 (导出功能)
  - ...

是否重新导入？重新导入将覆盖 import draft，但不会自动覆盖 canonical REQ。
```

---

### 7. 冲突处理规则

#### 核心原则：只推荐，不自动执行

**冲突不自动合并、不自动跳过。** AI 只能推荐动作，用户必须显式确认每个冲突的处理方式。未确认的冲突阻塞 Step 7（canonical 写入）。

#### 冲突类型与推荐动作

| 冲突类型 | 判定条件 | 推荐动作 |
|----------|----------|----------|
| 标题相似 > 80% | 候选 REQ 标题与已有 REQ 标题相似度 > 80% | **推荐合并**到已有 REQ |
| 标题完全相同 | 候选 REQ 标题与已有 REQ 标题完全一致 | **推荐合并**到已有 REQ |
| 相同模块 + 相似范围 | 同一 module 下两条 REQ 的描述覆盖相同功能点 | **推荐合并**到已有 REQ |
| source_document 重复 | 同一 source_document 已导入过 | **推荐跳过**（如内容已覆盖）或**推荐复用**（如上次导入未完成） |
| REQ ID 冲突 | 候选编号与已有 ID 冲突（极少见，ID 自动递增避免） | **推荐重新编号** |

以上均为**推荐**。AI 不得在用户确认前执行任何合并、跳过或覆盖操作。

#### 用户可选项

每个冲突必须给出以下选项供用户选择：

| 选项 | 行为 |
|------|------|
| **合并** | 候选 REQ 内容追加到已有 REQ，新增 AC 合并进已有 AC 列表，import 溯源信息追加到已有 REQ 的 `source_document` / `source_locator` 字段 |
| **跳过** | 不创建该候选 REQ 的 canonical 文件，在 import-report.md 中记录跳过 |
| **创建新 REQ** | 分配新 ID，作为独立 REQ 写入。在原 REQ 的 `depends_on` 中不自动添加关联（用户需手动用 `/opendesign:prd` 维护） |
| **手动调整** | 不写入该 REQ，将冲突标记为 "deferred"，用户在后续手动处理 |

#### 冲突展示格式

```
检测到 2 个冲突（需逐条确认）：

**冲突 1：标题相似**
  候选：REQ-candidate-002 "用户注册与登录"
  已有：REQ-005 "用户注册"（相似度 87%）
  推荐：合并到 REQ-005
  选项：合并 / 跳过 / 创建新 REQ / 手动调整

**冲突 2：source_document 重复**
  候选：REQ-candidate-007 "通知系统"
  来源：import/2026-05-22/source.md（已导入 REQ-012 "消息推送"）
  推荐：跳过（内容可能已覆盖）
  选项：合并 / 跳过 / 创建新 REQ / 手动调整
```

每个冲突必须等待用户逐一确认或批量授权。AI 不在用户确认前执行任何合并、跳过或覆盖操作。

#### 冲突未解决时

原则上冲突未解决不应进入 Step 7（canonical 写入）。如果用户明确说"先跳过冲突，写入其他的"，则：
- 仅写入无冲突的候选 REQ
- 未解决的冲突保留在 import draft 中，标记为 "pending"
- import-report.md 记录哪些 REQ 因冲突未写入

---

### 8. frontmatter 溯源字段

#### 新增字段

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `source_document` | `string` | 是 | 导入来源文件路径，相对 `opendesign/` 目录。如 `opendesign/imports/2026-05-22/source.md` |
| `source_locator` | `string` | 否 | 在源文档中的位置。如 `"section 3.2"`, `"lines 45-78"`, `"paragraph 4"` |
| `confidence` | `enum` | 是 | AI 对提取结果的置信度。取值：`high` / `medium` / `low` |
| `needs_confirmation` | `boolean` | 是 | 该 REQ 是否仍有待用户确认的项。用户澄清完成后可改为 `false` |

#### 字段作用域

- 仅在 import 来源的 REQ 中出现
- prd/change 生成的 REQ **不设**这些字段
- `/opendesign:review` 和 `/opendesign:check` 读取 REQ 时，如果存在 `needs_confirmation: true`，应在报告中标出
- `/opendesign:prd` 更新已有 REQ 时，如果该 REQ 含 import 溯源字段，保留所有字段不变（由 import 命令管理生命周期）

#### Confidence 判定规则

| confidence | 条件 | needs_confirmation 默认值 |
|------------|------|---------------------------|
| `high` | 标题、AC、优先级、模块四项全部从文档明确提取 | `false`（可写入，但仍需用户确认） |
| `medium` | 1-2 项缺失或模糊 | `true` |
| `low` | 3+ 项缺失或模糊，或内容 < 50 字符 | `true` |

#### confidence 与 needs_confirmation 的关系

- `confidence: low` 或 `confidence: medium` → `needs_confirmation` 默认 `true`
- `confidence: high` → `needs_confirmation` 默认 `false`
- `needs_confirmation` 只能在用户确认后改为 `false`。用户澄清（Step 5）和确认写入（Step 7）都是有效的确认节点
- `needs_confirmation: true` 的 REQ 在 review 和 check 报告中需标出，提示用户该 REQ 仍有待确认项
- 用户可在 import 流程之外通过 `/opendesign:prd` 或 `/opendesign:review` 修改 `needs_confirmation` 状态

#### needs_confirmation 生命周期

```
Step 4 (提取) → needs_confirmation: confidence 驱动
                  - confidence=high → false
                  - confidence=medium/low → true
Step 5 (澄清) → 用户确认后 confidence 可提升，needs_confirmation 可改为 false
Step 6 (draft) → needs_confirmation: 继承 Step 5 后的状态
Step 7 (canonical) → needs_confirmation: 由用户在确认时最终决定
后续          → 用户可通过 /opendesign:prd 或 /opendesign:review 修改
```

---

### 9. 验收标准

#### /opendesign:import 命令

- [ ] `/opendesign:import <file>` 接受一个文件路径参数
- [ ] `.txt` / `.md` / `.markdown` 文件 → 进入导入流程
- [ ] `.pdf` / `.doc` / `.docx` / `.pages` / 图片 — 停止并输出完整转换提示
- [ ] 文件不存在或为空 — 报错停止
- [ ] Step 4 提取：从文档识别候选 REQ（标题、优先级、模块、AC、模糊项）
- [ ] Step 5 澄清：每轮 3-5 题，每题给出默认建议 + 理由 + 2-4 选项
- [ ] Step 6：draft 写入 `opendesign/imports/<date>/`（source.md + import-report.md + drafts/），不修改 `requirements/`
- [ ] Step 7：用户确认后写入 canonical REQ + 更新 prd.md + index.yaml + context/current.json
- [ ] Step 8：检测冲突（标题相似 > 80%、相同模块范围重叠、source_document 重复），提供合并/跳过/新建/手动选项

#### 三平台同步

- [ ] Claude Code plugin skill：`.claude-plugin/skills/opendesign-import/SKILL.md`
- [ ] Claude Code plugin command：`.claude-plugin/commands/opendesign/import.md`
- [ ] Claude Code fallback skill：`.claude/skills/opendesign/import/SKILL.md`
- [ ] Claude Code fallback command：`.claude/commands/opendesign/import.md`
- [ ] Codex agent：`.codex/agents/opendesign-import.toml`

#### Canonical 写入正确性

- [ ] REQ ID 递增不冲突，slug 从标题派生
- [ ] frontmatter 溯源字段完整（source_document, source_locator, confidence, needs_confirmation）
- [ ] prd.md REQ overview table 正确追加
- [ ] index.yaml requirements 列表正确同步
- [ ] context/current.json must_read 正确追加
- [ ] 不静默覆盖已有 REQ，冲突必须经用户确认
- [ ] 同一 source_document 重复导入时提示而非直接覆盖
- [ ] 仅 import 来源的 REQ 包含溯源字段，prd/change 来源的 REQ 不包含

#### 访谈规则

- [ ] 每轮问题不超过 5 个
- [ ] 每个问题有默认建议 + 理由
- [ ] 每个问题有 2-4 个选项
- [ ] 用户可主动结束澄清（未澄清项标记 needs_confirmation）

---

## Out of Scope（明确不做）

- PDF 解析
- Word / DOCX 解析
- OCR / 图片识别
- 扫描件处理
- Pages 文件解析
- Web UI
- 数据库导入
- 自动覆盖已有 REQ（必须用户确认）
- 未经用户确认直接写入 `requirements/` 正式目录
- 多轮对话中自动推进（每轮需用户显式确认）
- 自动合并冲突（不静默合并）

---

## v0.4 其他候选（P2 及以下）

| 优先级 | 功能 | 说明 |
|--------|------|------|
| P1/P2 | CI/PR 检查 | 基于 v0.3 的 impact 和 drift check。如 scope 过大拆到 v0.4.1 |
| P2 | REQ-016 多 AI 工具适配文档 | Cursor rules、Copilot instructions 等。纯文档，不阻塞 P1 |

---

## 与 RELEASE.md 的关系

当前 RELEASE.md「下一步计划」列出：
- REQ-016 多 AI 适配
- CI/PR 集成
- 漂移检查增强

v0.4 实际优先级调整为：
1. P1：/opendesign:import（新，RELEASE.md 未提及）
2. P1/P2：CI/PR 检查（RELEASE.md 已有，可能拆分）
3. P2：REQ-016 多 AI 适配文档（RELEASE.md 已有）
4. 漂移检查增强（推迟，不进入 v0.4）

**PRD 确认后**更新 RELEASE.md「下一步计划」为上述 v0.4 scope。

---

## Decision (ADR-lite)

**Context**: v0.4 candidate pool 包含 import（新提案）、CI/PR、多 AI 适配。现有 RELEASE.md 未提及 import。
**Decision**: v0.4 聚焦 import 链路验证——P1 为 /opendesign:import，P1/P2 为 CI/PR（scope 过大可拆 v0.4.1），P2 为 REQ-016。PDF/Word/OCR 解析推迟，先验证「文本导入 → 候选 REQ → 澄清 → canonical」全链路。
**Consequences**: import 是 v0.4 交付物核心。CI/PR 可灵活拆分。多 AI 适配为轻量文档不阻塞 P1。漂移检查增强推迟。

## Technical Notes

* 相关决策文件：`.trellis/tasks/archive/2026-05/05-21-v0.3-priority-planning/prd.md`
* REQ frontmatter schema 新增 4 个溯源字段：`source_document`, `source_locator`, `confidence`, `needs_confirmation`
* import 命令需三平台同步（plugin skill + fallback skill + plugin command + fallback command + Codex agent）
* 需要 parser 提取 frontmatter 以支持 ID 分配和冲突检测
* 标题相似度可用简单 word-overlap / Jaccard 相似度，不需要 NLP 模型
