# OpenDesign 产品需求文档

状态：Draft  
更新时间：2026-05-15  
目标读者：产品负责人、工程负责人、AI coding agent、Trellis task 执行者  
后续执行建议：先由 Trellis 基于本文档创建 `00-product-discovery` 或 `01-opendesign-mvp` 任务，再进入实现阶段。

## 1. 产品定位

OpenDesign 是一个面向 AI 编程时代的需求控制层。它帮助用户从模糊想法开始，逐步形成结构化需求文档，并在需求变化后自动分析影响范围，把最新上下文同步给 Claude Code、Codex、Trellis 等 AI 编程工具。

OpenDesign 不应该只是一个 PRD 生成器。它的核心价值是让产品意图、需求文档、代码实现、测试和 AI agent 保持一致。

一句话定位：

> OpenDesign keeps changing product requirements and AI coding agents in sync.

中文表达：

> OpenDesign 让不断变化的产品需求和 AI 编程助手保持同步。

## 2. 背景与问题

使用 AI 编程工具开发真实项目时，常见问题包括：

1. 用户最开始只有模糊想法，不知道如何整理成可执行需求。
2. 需求大量存在聊天记录里，没有进入 Git，团队成员无法稳定追踪。
3. 需求变化后，AI 不一定知道哪些代码、测试、模块需要同步修改。
4. 不同员工负责不同模块，但缺少自动提醒机制来告诉他们自己的模块受到哪些需求变更影响。
5. 多个 AI 工具各自维护上下文，需求文档和实际开发容易分叉。
6. AI 容易实现 PRD 没要求的功能，或者漏掉最新验收标准。

OpenDesign 要解决的是需求源头和上下文同步问题，而不是替代所有 AI 编程工具。

## 3. 和 Trellis 的关系

Trellis 的重点是让 AI 按项目规范、任务流程和工作日志执行开发任务。

OpenDesign 的重点是让需求从 0 到 1 被发现、结构化、维护，并在变更后生成影响分析和上下文包。

推荐关系：

1. OpenDesign 作为上游需求控制层。
2. Trellis 作为下游开发任务执行层。
3. OpenDesign 生成 PRD、需求 ID、变更记录、影响分析和上下文 manifest。
4. Trellis 基于这些内容创建 task、执行实现、检查代码和沉淀项目规范。

不推荐 OpenDesign 直接替代 Trellis。两者应互补。

## 4. 目标用户

### 4.1 主要用户

1. 独立开发者  
   有产品想法，但需求不清晰，希望 AI 先帮助理清产品、MVP 和技术方案。

2. 小型创业团队  
   需要把需求、变更、模块负责人和 AI 开发流程统一起来。

3. 使用 Claude Code、Cursor、Codex、Trellis 的 AI 原生开发团队  
   需要稳定的需求上下文，避免 AI 因需求变更而跑偏。

### 4.2 次要用户

1. 产品经理  
   希望把 PRD 放进 Git，让工程和 AI 工具直接读取。

2. 工程负责人  
   希望需求变更自动生成影响分析，降低协作成本。

## 5. 产品目标

### 5.1 MVP 目标

第一版 OpenDesign 需要完成：

1. 从模糊想法引导用户生成结构化 PRD。
2. 在项目根目录生成可提交到 Git 的需求目录。
3. 为每条需求生成稳定 ID。
4. 支持需求变更记录。
5. 根据需求变更分析受影响模块、负责人、代码路径和测试路径。
6. 为 AI coding agent 生成当前任务所需的最小上下文包。
7. 检查实现是否偏离最新需求和验收标准。

### 5.2 非目标范围

MVP 阶段不做：

1. 不直接替代 Claude Code、Cursor、Codex、Trellis。
2. 不做完整项目管理系统。
3. 不做复杂权限系统。
4. 不自动对生产代码执行大规模破坏性修改。
5. 不强依赖某一个 AI 平台。
6. 不做完整网页协作平台，优先做本地 CLI/Claude 插件能力。

## 6. 项目目录设计

OpenDesign 应在项目根目录生成一个全局需求目录，建议名称为：

```text
opendesign/
```

推荐结构：

```text
opendesign/
├── product.md
├── prd.md
├── modules/
│   ├── auth.md
│   ├── billing.md
│   └── dashboard.md
├── requirements/
│   ├── REQ-001-login.md
│   ├── REQ-002-change-detection.md
│   └── REQ-003-context-manifest.md
├── changes/
│   └── CHG-2026-05-15-example.md
├── decisions/
│   └── ADR-001-requirements-as-code.md
├── ownership.yaml
├── traceability.yaml
├── index.yaml
└── context/
    ├── current.json
    └── by-owner/
        └── alice.json
```

说明：

1. `product.md` 记录产品愿景、目标用户、核心问题。
2. `prd.md` 记录当前版本完整 PRD。
3. `modules/` 记录模块级需求和模块边界。
4. `requirements/` 记录原子需求，每个需求有稳定 ID。
5. `changes/` 记录每次需求变更。
6. `decisions/` 记录重要产品和技术决策。
7. `ownership.yaml` 记录员工、团队、模块、路径的负责关系。
8. `traceability.yaml` 记录需求到模块、代码、测试、任务的映射。
9. `index.yaml` 记录全局需求索引，只放映射和摘要，不放长篇正文。
10. `context/current.json` 给 AI 工具读取，表示当前任务必须加载哪些最小上下文。
11. `context/by-owner/` 记录按员工或负责人生成的上下文清单。

OpenDesign 的需求目录和 AI 工具适配层必须分开。`opendesign/` 只放需求数据、索引、变更和上下文 manifest，不应放 Claude skill 的完整实现。

推荐项目根目录关系：

```text
project-root/
├── opendesign/
│   ├── product.md
│   ├── prd.md
│   ├── index.yaml
│   ├── requirements/
│   ├── modules/
│   ├── changes/
│   └── context/
│       └── current.json
├── .claude/
│   └── skills/
│       └── opendesign/
│           └── SKILL.md
├── .trellis/
│   ├── workflow.md
│   └── spec/
├── .cursor/
├── .codex/
└── AGENTS.md
```

分层原则：

1. `opendesign/` 是需求数据层，应提交到 Git 并由团队 review。
2. Claude skill 是 AI 工具适配层，用于指导 Claude 如何读取 OpenDesign 的需求上下文。
3. Trellis 不直接依赖 Claude skill，但当用户在 Claude Code 中使用 Trellis 时，Claude 可以同时使用 OpenDesign skill 和 Trellis workflow。
4. Cursor、Codex、Copilot 等工具应通过各自适配文件读取同一套 `opendesign/` 需求源。

## 7. 核心概念

### 7.1 需求 ID

每条需求必须有稳定 ID，例如：

```text
REQ-001
REQ-002
REQ-003
```

需求 ID 用于连接 PRD、任务、代码、测试、变更记录和 AI 上下文。

### 7.2 需求变更

需求变更必须形成独立 change record，例如：

```text
CHG-2026-05-15-phone-login.md
```

需求变更不应该只存在聊天记录里。

### 7.3 影响分析

当需求变更发生后，OpenDesign 应分析：

1. 哪些需求新增、修改、删除。
2. 哪些模块受影响。
3. 哪些负责人需要关注。
4. 哪些代码路径可能需要修改。
5. 哪些测试需要新增或更新。
6. 哪些 Trellis task 需要创建或更新。

### 7.4 上下文 Manifest

OpenDesign 不应该每次把所有文档都塞给 AI，而应生成最小上下文清单。

核心原则：

1. 全局需求进入 Git，但 AI 每次只读取当前任务需要的最小需求上下文。
2. AI 应先读取轻量索引 `opendesign/index.yaml`，再读取 `context/current.json` 或 `context/by-owner/{owner}.json`。
3. skill 不存储完整需求正文，只定义如何选择上下文的流程。
4. Trellis task 不应默认读取完整 `opendesign/` 目录，而应读取 OpenDesign 生成的 context manifest，再按 `must_read` 加载文件。
5. 跨模块影响应先进入 `may_need`，只有当任务确实涉及该模块时再读取。

索引示例：

```yaml
modules:
  auth:
    owners:
      - alice
    files:
      - opendesign/modules/auth.md
    requirements:
      - REQ-001
      - REQ-004
    code_paths:
      - src/auth/**
      - tests/auth/**

  billing:
    owners:
      - bob
    files:
      - opendesign/modules/billing.md
    requirements:
      - REQ-002
    code_paths:
      - src/billing/**
      - tests/billing/**
```

示例：

```json
{
  "owner": "alice",
  "task": "update-phone-login",
  "active_change": "opendesign/changes/CHG-2026-05-15-phone-login.md",
  "affected_requirements": ["REQ-001", "REQ-004"],
  "affected_modules": ["auth", "user-profile"],
  "must_read": [
    "opendesign/prd.md",
    "opendesign/requirements/REQ-001-login.md",
    "opendesign/modules/auth.md"
  ],
  "may_need": [
    "opendesign/modules/user-profile.md",
    "opendesign/requirements/REQ-004-session.md"
  ],
  "do_not_read_by_default": [
    "opendesign/modules/billing.md",
    "opendesign/modules/dashboard.md"
  ],
  "suggested_tasks": [
    "update-auth-login-flow",
    "update-auth-tests"
  ]
}
```

### 7.5 Skill 上下文选择规则

OpenDesign 的 Claude skill 应用于指导 AI 如何选择需求上下文，而不是把全部需求正文塞进 skill。

skill 应包含以下流程：

1. 识别当前 owner、module、active change 和 task。
2. 读取 `opendesign/index.yaml`。
3. 读取对应的 `opendesign/context/current.json` 或 `opendesign/context/by-owner/{owner}.json`。
4. 只加载 `must_read` 列出的文件。
5. 在发现跨模块影响时，再请求加载 `may_need` 文件。
6. 默认不读取 `do_not_read_by_default` 中的文件。
7. 在开始编码前输出已加载的需求 ID 和未加载但可能相关的模块。

### 7.6 需求漂移检查

需求漂移指代码实现和最新需求不一致。OpenDesign 应支持检查：

1. 代码是否满足每条验收标准。
2. 是否实现了 PRD 没有要求的功能。
3. 是否遗漏了最新需求。
4. 是否仍保留已经废弃的旧需求行为。
5. 测试是否覆盖关键验收标准。

### 7.7 访谈澄清规则

OpenDesign 不应做一次性问卷，而应做带建议的分轮产品访谈。

规则：

1. 每轮最多提出 3 到 5 个关键问题。
2. 每个问题必须给出默认建议。
3. 每个默认建议必须说明理由。
4. 每个问题应尽量给出 2 到 4 个可选方向，允许用户直接选择或修改。
5. 问题应优先解决当前最大不确定性，而不是一次性覆盖所有细节。
6. 如果已有信息足够形成初步判断，应先给出产品假设和建议，不要继续追问。
7. 每轮结束后必须总结已确认内容、待确认内容和推荐下一步。

标准问题格式：

```text
问题：第一批目标用户是谁？

建议：先服务使用 Claude Code/Trellis 的独立开发者和小团队。

理由：这类用户痛点明确、决策链短，更适合验证 MVP。

选项：
A. 独立开发者
B. 小型 AI 原生开发团队
C. 企业产品研发团队
```

### 7.8 需求合理性检查引擎

OpenDesign 应提供统一的需求合理性检查能力，用于支撑两个不同用户入口：

1. `/opendesign:review`：主动审查现有需求文档是否存在问题。
2. `/opendesign:advise`：评估用户提出的需求修改想法是否合理，并给出修改建议。

两者底层可以共用同一个 Requirement Review Engine，但用户命令应分开，因为用户意图不同。

检查维度：

1. 清晰度：需求是否表达清楚，是否存在含糊描述。
2. 一致性：需求之间是否冲突，是否和非目标范围冲突。
3. 可验收性：是否有明确验收标准，是否可以测试。
4. 范围控制：需求是否过大，是否超出 MVP。
5. 优先级：优先级是否合理，是否和产品目标匹配。
6. 可追踪性：是否能关联 REQ ID、module、owner、代码路径和测试。
7. 影响范围：修改是否会影响其他需求、模块或任务。
8. 风险：是否存在实现复杂度、外部依赖、隐私、安全或成本风险。

约束：

1. 该引擎默认只提出问题和修改建议，不直接修改正式需求文档。
2. 用户确认后，才可以进入 `/opendesign:change` 创建 change record。
3. 输出必须包含问题严重程度、关联 REQ ID、原因、建议和是否需要用户确认。

## 8. 用户流程

### 8.1 从模糊想法到 PRD

用户输入：

```text
我想做一个工具，帮助团队用 AI 开发时管理需求，但现在需求不清楚。
```

OpenDesign 应：

1. 每轮最多提出 3 到 5 个关键问题。
2. 识别目标用户、痛点、MVP、非目标范围。
3. 每个问题同时给出默认建议、理由和可选方向。
4. 每轮结束后总结已确认内容、待确认内容和推荐下一步。
5. 生成 `product.md` 和 `prd.md` 草稿。
6. 提醒用户确认，不直接进入开发。

验收标准：

1. 用户可以从一句模糊想法开始。
2. OpenDesign 输出结构化 PRD。
3. PRD 包含目标用户、问题、功能、非目标范围、验收标准和风险。
4. 用户不需要从空白开始回答，每个关键问题都应附带可采纳或可修改的建议。

### 8.2 初始化需求目录

用户执行初始化后，项目根目录应生成：

```text
opendesign/
```

验收标准：

1. 目录结构稳定，可提交到 Git。
2. 生成初始 `product.md`、`prd.md`、`ownership.yaml`、`traceability.yaml`、`index.yaml` 和 `context/current.json`。
3. 不覆盖用户已有需求文件。
4. 如果目录已存在，应进入增量更新流程。

### 8.3 需求变更

用户输入：

```text
登录方式从邮箱密码登录改为手机号验证码登录。
```

OpenDesign 应：

1. 读取现有 PRD、相关需求和模块文档。
2. 生成 change record。
3. 列出新增、修改、删除的需求。
4. 分析受影响模块、负责人、代码路径和测试路径。
5. 生成需要用户确认的问题。
6. 用户确认后更新需求文档。

验收标准：

1. 变更有独立文件记录。
2. 变更能追踪到具体 REQ ID。
3. 变更不会悄悄覆盖旧需求。
4. AI 能基于变更生成后续开发上下文。

### 8.4 员工只关注自己负责模块

员工打开 Claude Code 或其他 AI 工具时，OpenDesign 应根据 `ownership.yaml` 判断：

1. 当前员工负责哪些模块。
2. 最近哪些需求变更影响了这些模块。
3. 当前员工需要读取哪些上下文。
4. 建议创建哪些 Trellis task。

验收标准：

1. 员工能看到和自己模块有关的变更。
2. 员工不会被无关模块的大量需求变更干扰。
3. AI 能输出本员工负责模块的影响分析。

### 8.5 开发前生成上下文包

用户准备实现某个变更时，OpenDesign 应生成：

1. 相关需求文件列表。
2. 相关模块文档列表。
3. 相关决策记录。
4. 影响路径。
5. 验收标准。
6. 建议的 Trellis task 描述。

验收标准：

1. AI 工具可以读取 `context/current.json`。
2. 上下文包只包含当前任务必要内容。
3. 上下文包可以被 Trellis 用于创建 task。

### 8.6 开发后检查

实现完成后，OpenDesign 应检查：

1. 最新需求是否被满足。
2. 关键验收标准是否被测试覆盖。
3. 是否存在旧需求残留。
4. 是否需要更新 traceability。

验收标准：

1. 输出清晰的 pass/fail/check-needed 结果。
2. 对每个失败项说明关联需求 ID。
3. 给出建议修复任务。

## 9. 功能需求

### REQ-001 初始化 OpenDesign 目录

系统应能在项目根目录生成 `opendesign/` 目录和基础文件。

验收标准：

1. 支持在空项目中初始化。
2. 支持在已有项目中初始化。
3. 不覆盖已有文件，冲突时提示或生成待合并版本。
4. 初始化结果可提交到 Git。

### REQ-002 从模糊想法生成 PRD

系统应能通过访谈式提问，把用户模糊想法整理成 PRD。

验收标准：

1. 每轮最多提出 3 到 5 个关键问题。
2. 每个问题必须同时给出默认建议、理由和 2 到 4 个可选方向。
3. 问题应优先解决当前最大不确定性。
4. 如果已有信息足够，系统应先给出产品假设和建议，而不是继续追问。
5. 每轮结束后输出已确认内容、待确认内容和推荐下一步。
6. 输出产品定位、目标用户、核心问题、MVP、非目标范围。
7. 输出功能需求和验收标准。
8. 输出待确认问题。

### REQ-003 原子需求管理

系统应把 PRD 中的重要需求拆成带 ID 的原子需求文件。

验收标准：

1. 每个需求有唯一 ID。
2. 每个需求包含标题、状态、负责人、模块、优先级、验收标准。
3. 需求 ID 在变更、任务、测试和代码注释中可引用。

### REQ-004 需求变更记录

系统应为每次需求变更生成独立 change record。

验收标准：

1. change record 包含变更原因、变更前、变更后、影响需求、影响模块。
2. 支持草稿和已确认状态。
3. 用户确认前不应直接修改正式需求。

### REQ-005 需求 Diff

系统应能比较变更前后的需求差异。

验收标准：

1. 标记新增需求。
2. 标记修改需求。
3. 标记删除或废弃需求。
4. 每个 diff 关联 REQ ID。

### REQ-006 影响分析

系统应根据需求变更输出影响分析。

验收标准：

1. 输出受影响模块。
2. 输出受影响负责人。
3. 输出可能需要修改的代码路径。
4. 输出可能需要新增或更新的测试。
5. 输出建议创建的 Trellis task。

### REQ-007 模块负责人机制

系统应通过 `ownership.yaml` 管理模块负责人。

验收标准：

1. 支持 owner 到 module 的映射。
2. 支持 owner 到 path 的映射。
3. 影响分析可以根据 owner 过滤。
4. 员工能看到自己负责模块的需求变更。

### REQ-008 上下文 Manifest

系统应生成给 AI coding agent 使用的上下文 manifest。

验收标准：

1. `context/current.json` 包含当前变更、相关需求、相关模块、必须读取文件。
2. 支持按 owner 或 module 生成最小上下文。
3. 文件格式稳定，可被 Claude Code、Trellis、Codex、Cursor 使用。
4. manifest 必须区分 `must_read`、`may_need` 和 `do_not_read_by_default`。
5. AI 默认只能读取 `must_read`，跨模块时再按需读取 `may_need`。

### REQ-009 需求索引

系统应生成轻量级 `opendesign/index.yaml`，用于帮助 AI 在不读取全部需求正文的情况下定位相关上下文。

验收标准：

1. `index.yaml` 包含 module、owner、requirement、code path、test path 的映射。
2. `index.yaml` 不存放长篇需求正文。
3. AI 每次选择上下文前应优先读取 `index.yaml`。
4. `index.yaml` 可以由需求文件、ownership 和 traceability 重新生成。

### REQ-010 Skill 按需读取上下文

系统应提供 OpenDesign skill，用于指导 Claude Code 或其他支持 skill 的 AI 工具按需读取需求上下文。

验收标准：

1. skill 只定义上下文选择流程，不存储完整 PRD 或需求正文。
2. skill 要求 AI 先读取 `index.yaml` 和 context manifest。
3. skill 要求 AI 只读取 `must_read` 文件。
4. skill 要求 AI 在需要跨模块分析时，先说明原因，再读取 `may_need` 文件。
5. skill 要求 AI 不默认读取无关模块需求。
6. skill 在编码前应输出本次已加载的需求 ID、模块和变更记录。
7. skill 应随 OpenDesign Claude 插件安装自动可用，不要求用户手动复制到项目需求目录。
8. skill 文件属于插件或 `.claude/skills/` 适配层，不属于 `opendesign/` 需求数据层。

### REQ-011 Claude 插件集成

系统应优先支持 Claude Code 插件形态。

验收标准：

1. 提供 slash commands。
2. 支持 hooks 或 monitors 注入最新需求上下文。
3. 支持在 Claude Code 会话开始时提示当前 owner 受影响变更。
4. hooks 或 monitors 不应注入完整 `opendesign/` 目录，只注入 context manifest 和必要摘要。
5. 插件包应包含 `skills/` 目录，用户安装插件后自动获得 OpenDesign skills。
6. 插件安装不应默认把 skill 实现写入 `opendesign/` 目录。
7. 插件安装后，项目中生成或维护的是 `opendesign/` 需求目录，而不是把需求写进 skill。
8. 插件应至少提供 discovery、context、impact、review、advise、check 六类 skill 或等价能力。

推荐 Claude 插件包结构：

```text
opendesign-plugin/
├── .claude-plugin/
│   └── plugin.json
├── skills/
│   ├── discover/
│   │   └── SKILL.md
│   ├── context/
│   │   └── SKILL.md
│   ├── impact/
│   │   └── SKILL.md
│   ├── review/
│   │   └── SKILL.md
│   ├── advise/
│   │   └── SKILL.md
│   └── check/
│       └── SKILL.md
├── hooks/
│   └── hooks.json
└── bin/
    └── opendesign
```

### REQ-012 Trellis 集成

系统应能辅助 Trellis 创建和执行任务。

验收标准：

1. 能输出建议的 Trellis task 标题和描述。
2. 能把当前需求上下文传给 Trellis。
3. 能在需求变更后建议创建新的 Trellis task。
4. 不直接修改 `.trellis/` 内部文件，除非用户明确要求。
5. Trellis task 应引用 OpenDesign context manifest，而不是默认读取所有需求文档。
6. Trellis 执行前应确认已读取 `must_read` 文件中的需求 ID 和验收标准。

### REQ-013 需求漂移检查

系统应支持开发后检查实现是否符合最新需求。

验收标准：

1. 检查项关联 REQ ID。
2. 标记满足、未满足、需要人工确认。
3. 输出缺失测试。
4. 输出旧需求残留风险。

### REQ-014 需求文档合理性审查

系统应支持主动审查现有需求文档，发现需求本身的问题，并询问用户是否要修改。

验收标准：

1. 能检查 PRD、原子需求、模块文档、变更记录和验收标准。
2. 能发现需求冲突、描述不清、范围过大、重复需求、优先级异常、缺少验收标准、不可测试需求、缺少 owner/module、和非目标范围冲突等问题。
3. 每个问题必须标记严重程度。
4. 每个问题必须关联相关 REQ ID 或文档位置。
5. 每个问题必须给出原因和修改建议。
6. 系统应询问用户是否生成修改草案。
7. 用户确认前不得直接修改正式需求文档。

### REQ-015 需求修改合理性咨询

系统应支持用户在修改需求前，向 AI 咨询该修改是否合理以及如何修改更好。

验收标准：

1. 用户可以输入一个需求修改想法。
2. 系统应判断该修改是否合理，并说明理由。
3. 系统应分析该修改和现有 PRD、REQ ID、模块、owner、traceability 是否冲突。
4. 系统应输出推荐修改方案、替代方案和不建议方案。
5. 系统应输出潜在影响、风险、成本和需要确认的问题。
6. 系统应询问用户是否创建 change record。
7. 用户确认后才进入 `/opendesign:change`，不得直接覆盖正式需求。

### REQ-016 多 AI 工具适配

系统设计不应绑定单一 AI 工具。

验收标准：

1. 核心需求目录为普通文件，可提交到 Git。
2. Claude 插件只是第一适配层。
3. 未来可生成 Cursor rules、Codex context、Copilot instructions、Trellis spec。

## 10. 非功能需求

### 10.1 安全

1. 不默认上传项目代码或需求到外部服务。
2. 不读取 `.env`、密钥、私有 token，除非用户明确允许。
3. hooks 不应执行危险命令。

### 10.2 可维护性

1. 需求目录必须是普通文本文件，优先 Markdown、YAML、JSON。
2. 所有文档应可由 Git diff review。
3. 需求 ID 一旦发布，不应随意重命名。

### 10.3 可解释性

1. 所有影响分析都必须说明依据。
2. AI 不能只输出结论，需要列出关联需求和文件。
3. 对不确定项必须标记 `needs-confirmation`。

### 10.4 低侵入

1. OpenDesign 不应接管用户项目结构。
2. 不应强制团队使用某个框架。
3. 不应强制替换 Trellis、OpenSpec 或 Spec Kit。

## 11. MVP 命令设计

第一版建议提供以下命令：

插件安装后的目标体验：

```text
/plugin install opendesign
/opendesign:init
/opendesign:discover
```

用户安装 OpenDesign Claude 插件后，应自动获得 OpenDesign skills 和 slash commands。用户执行 `/opendesign:init` 时，项目根目录生成的是 `opendesign/` 需求目录；skills 仍属于插件能力或 `.claude/skills/` 适配层。

### `/opendesign:discover`

从模糊想法开始做需求澄清。

输出：

1. 产品假设。
2. 用户画像。
3. 核心问题。
4. MVP 候选功能。
5. 每轮 3 到 5 个关键问题。
6. 每个问题的默认建议、理由和可选方向。
7. 已确认内容。
8. 待确认问题。
9. 推荐下一步。

### `/opendesign:init`

初始化 `opendesign/` 需求目录。

输出：

1. 基础目录。
2. 初始文档。
3. owner 模板。
4. traceability 模板。

### `/opendesign:prd`

生成或更新 PRD。

输出：

1. `product.md`
2. `prd.md`
3. `requirements/REQ-*.md`

### `/opendesign:review`

主动审查现有需求文档是否合理。

输出：

1. 需求问题清单。
2. 问题严重程度。
3. 关联 REQ ID 或文档位置。
4. 问题原因。
5. 修改建议。
6. 是否需要用户确认。
7. 是否建议创建 change record。

约束：

1. 默认只审查和建议，不直接修改正式需求文档。
2. 用户确认后，才可以生成修改草案或进入 `/opendesign:change`。

### `/opendesign:advise`

评估用户提出的需求修改想法是否合理，并给出修改建议。

输出：

1. 合理性结论。
2. 结论理由。
3. 和现有 PRD、REQ ID、模块、owner 的冲突分析。
4. 推荐修改方案。
5. 替代方案。
6. 潜在影响和风险。
7. 需要确认的问题。
8. 是否建议创建 change record。

约束：

1. 默认只评估和建议，不直接修改正式需求文档。
2. 用户确认后，才进入 `/opendesign:change`。

### `/opendesign:change`

处理需求变更。

输出：

1. change record。
2. requirement diff。
3. impact analysis。
4. 待确认问题。

### `/opendesign:impact`

分析当前用户或模块受到哪些需求变更影响。

输出：

1. 受影响需求。
2. 受影响模块。
3. 建议修改路径。
4. 建议测试。
5. 建议 Trellis task。

### `/opendesign:context`

生成 AI 工具需要读取的上下文包。

输出：

1. `context/current.json`
2. must-read 文件清单。
3. 当前任务验收标准。

### `/opendesign:check`

开发后检查实现是否偏离需求。

输出：

1. 满足的需求。
2. 未满足的需求。
3. 需要人工确认的需求。
4. 缺失测试。
5. 旧需求残留。

## 12. 推荐实现阶段

### 阶段 1：文档与 CLI 骨架

目标：

1. 定义 `opendesign/` 目录规范。
2. 实现初始化命令。
3. 实现 PRD 生成模板。
4. 实现 ownership 和 traceability 模板。

验收标准：

1. 空项目可以生成完整需求目录。
2. 文件可提交到 Git。
3. Trellis 可以读取这些文件创建 task。

### 阶段 2：变更记录与影响分析

目标：

1. 实现 change record。
2. 实现需求 diff。
3. 实现 owner/module 影响分析。
4. 生成建议 Trellis task。

验收标准：

1. 输入需求变更后能生成影响分析。
2. 输出可读、可 review、可提交。

### 阶段 3：Claude Code 插件

目标：

1. 实现 slash commands。
2. 实现会话开始时读取 OpenDesign context。
3. 支持当前 owner 的变更提醒。

验收标准：

1. Claude Code 中可执行 OpenDesign 命令。
2. AI 能读取最新需求上下文。
3. 需求变更后会提示受影响模块。

### 阶段 4：漂移检查与多工具适配

目标：

1. 实现需求漂移检查。
2. 生成 Cursor/Codex/Trellis 适配文件。
3. 支持 CI/PR 检查。

验收标准：

1. PR 中能提示需求变更影响。
2. 开发后能检查代码是否满足需求。
3. 多工具能读取同一套需求源。

## 13. Trellis 后续执行建议

建议让 Trellis 基于本文档创建以下任务：

### Task 00：产品发现与需求定稿

目标：

1. 审阅本文档。
2. 补齐待确认问题。
3. 明确 MVP 边界。
4. 生成第一版 `opendesign/` 目录规范。

### Task 01：OpenDesign 初始化器

目标：

1. 实现初始化命令。
2. 生成需求目录模板。
3. 防止覆盖已有文件。
4. 添加基础测试。

### Task 02：需求变更与影响分析

目标：

1. 实现 change record 模板。
2. 实现需求 diff。
3. 实现 owner/module 影响分析。
4. 输出 context manifest。

### Task 03：Claude 插件适配

目标：

1. 实现 slash commands。
2. 实现 context 注入。
3. 实现当前 owner 的影响提醒。

### Task 04：需求漂移检查

目标：

1. 根据 REQ ID 和验收标准检查实现。
2. 输出缺失测试。
3. 输出旧需求残留。

## 14. 待确认问题

1. OpenDesign 第一版是纯 Claude 插件，还是先做独立 CLI 再适配 Claude？
2. 是否需要兼容 Trellis 的 `.trellis/spec/` 输出？
3. 需求文档目录是否固定为 `opendesign/`，还是允许配置？
4. owner 身份从哪里读取：Git 用户、环境变量、Claude 配置，还是手动指定？
5. 影响代码路径的分析第一版是基于静态配置，还是尝试自动扫描代码？
6. 需求 diff 第一版是否只处理 OpenDesign 生成的结构化 Markdown？
7. 是否需要支持 PR/CI 评论能力，还是先留到后续版本？

## 15. 成功标准

OpenDesign MVP 成功的判断标准：

1. 用户可以从一句模糊想法生成可执行 PRD。
2. 需求目录可以提交到 Git 并被团队 review。
3. 每个需求有稳定 ID 和验收标准。
4. 需求变化后可以生成清晰 diff 和影响分析。
5. 员工可以知道自己负责模块受到哪些需求变更影响。
6. Claude/Trellis 能读取 OpenDesign 生成的上下文并创建开发任务。
7. 开发完成后可以检查实现是否偏离最新需求。

## 16. 给 Trellis 的启动提示词

后续可以在 Claude Code 中对 Trellis 输入：

```text
请基于 docs/opendesign-prd.md 创建一个 Trellis task：00-product-discovery。

目标：
1. 审阅 OpenDesign 产品需求。
2. 补齐待确认问题。
3. 将 MVP 范围收敛到第一版可实现任务。
4. 不要直接写业务代码。
5. 先生成 PRD refinement 和 implementation plan，等待我确认后再继续。

请重点关注：
- OpenDesign 和 Trellis 的边界
- 需求目录结构
- REQ ID 设计
- 需求变更 diff
- owner/module 影响分析
- Claude 插件 MVP 命令
- 后续如何让 Trellis 执行实现
```
