# OpenDesign Core Spec: 目录结构

> 平台无关。适用于 Claude Code、Codex 及后续平台。

---

## MVP 目录布局

```
opendesign/
├── prd.md                 # 当前版本需求正文（含 REQ ID）
├── index.yaml             # 轻量索引（只放映射，不放长篇正文）
└── context/
    └── current.json       # AI 上下文 manifest
```

后续迭代扩展：

```
opendesign/
├── prd.md
├── index.yaml
├── modules/               # 模块级需求（v1.1）
├── requirements/          # 原子需求 REQ-*.md（v1.1）
├── changes/               # 变更记录 CHG-*.md（v1.2）
├── decisions/             # ADR-*.md（v1.2）
├── traceability.yaml      # 需求→代码→测试→任务映射（v1.2）
└── context/
    ├── current.json
    └── by-owner/          # 按负责人过滤的上下文（v1.2）
```

---

## 设计原则

1. **纯文件，不依赖外部服务**：`opendesign/` 目录可以完整提交到 Git，clone 后 AI 直接可用。
2. **AI 按需读取，不全量加载**：AI 先读 `index.yaml`（轻量），再读 `context/current.json`，只加载 `must_read` 文件。
3. **REQ ID 全局稳定**：一旦发布不重命名。变更通过 change record 引用，不修改 REQ ID。
4. **预留扩展字段**：所有 schema 必须包含后续迭代需要的字段（owner、depends_on、changes 等），MVP 不实现但结构兼容。
