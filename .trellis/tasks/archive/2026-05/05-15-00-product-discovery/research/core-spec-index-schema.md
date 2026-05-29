# OpenDesign Core Spec: index.yaml Schema

> 轻量索引。AI 每次选择上下文前优先读取此文件。

---

## Schema

```yaml
# opendesign/index.yaml
# OpenDesign 需求索引 — 只放映射和摘要，不放长篇正文

version: "0.1.0"            # schema 版本
updated: "2026-05-15"       # 最后更新时间

modules:                     # 模块列表
  - name: auth               # 模块名（kebab-case）
    description: "用户认证与授权"
    owners:                  # 负责人列表
      - alice
    paths:                   # 代码路径（glob）
      - src/auth/**
      - tests/auth/**
    requirements:            # 关联需求 ID
      - REQ-001
      - REQ-004
    depends_on: []           # 依赖的其他模块（预留）
    # changes: []            # 关联变更记录（v1.2 预留）
    # decisions: []          # 关联决策记录（v1.2 预留）

  - name: billing
    description: "计费与支付"
    owners:
      - bob
    paths:
      - src/billing/**
      - tests/billing/**
    requirements:
      - REQ-002
    depends_on:
      - auth

requirements:                # 需求摘要（方便快速查找，正文在 prd.md）
  - id: REQ-001
    title: "用户登录"
    module: auth
    status: Confirmed
    priority: P0

  - id: REQ-002
    title: "计费方案管理"
    module: billing
    status: Draft
    priority: P1

# 以下字段为 v1.2 预留，MVP 不填充但结构存在
# changes: []
# decisions: []
```

---

## 字段说明

| 字段 | 类型 | 必须 | 说明 |
|------|------|------|------|
| `version` | string | ✅ | schema 版本号 |
| `updated` | string | ✅ | 最后更新日期 |
| `modules[].name` | string | ✅ | kebab-case 模块名 |
| `modules[].owners` | list | ✅ | 负责人标识列表 |
| `modules[].paths` | list | ✅ | 代码路径 glob |
| `modules[].requirements` | list | ✅ | 关联 REQ ID |
| `modules[].depends_on` | list | 推荐 | 依赖的其他模块（可为空） |
| `requirements[].id` | string | ✅ | REQ ID |
| `requirements[].title` | string | ✅ | 需求简短标题 |
| `requirements[].module` | string | ✅ | 所属模块 |
| `requirements[].status` | string | ✅ | Draft / Confirmed / In-Progress / Done |
| `requirements[].priority` | string | ✅ | P0 / P1 / P2 / P3 |

## 规则

1. AI 每次开始开发前，先读取 `index.yaml` 定位相关需求。
2. 新需求加入时，同时更新 prd.md（正文）和 index.yaml（映射）。
3. `depends_on` 用于影响分析，当前 MVP 可填空数组。
4. 不在此文件中存放长篇需求正文 — 正文在 prd.md。
