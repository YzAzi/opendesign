# OpenDesign Core Spec: context/current.json Schema

> AI 上下文 manifest。每次开发前读取，按需加载需求文件。

---

## Schema

```json
{
  "version": "0.1.0",
  "owner": "alice",
  "active_change": null,
  "affected_requirements": ["REQ-001", "REQ-004"],
  "affected_modules": ["auth"],
  "must_read": [
    "opendesign/prd.md",
    "opendesign/index.yaml"
  ],
  "may_need": [
    "opendesign/modules/user-profile.md"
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

---

## 字段说明

| 字段 | 类型 | 必须 | 说明 |
|------|------|------|------|
| `version` | string | ✅ | schema 版本号 |
| `owner` | string | ✅ | 当前 AI 会话的负责人 |
| `active_change` | string\|null | ✅ | 当前活跃变更记录路径（MVP 为 null） |
| `affected_requirements` | list | ✅ | 当前任务涉及的需求 ID |
| `affected_modules` | list | ✅ | 当前任务涉及的模块 |
| `must_read` | list | ✅ | AI 必须读取的文件路径（repo-root 相对） |
| `may_need` | list | ✅ | 跨模块时可读取的文件 |
| `do_not_read_by_default` | list | ✅ | 明确不读取的文件（防止 AI 全量加载） |
| `suggested_tasks` | list | 推荐 | 建议创建的开发任务名 |

---

## 上下文选择规则（核心）

这些规则写入 Skill/Agent，指导 AI 行为：

1. **先读 index**：AI 开发前先读 `opendesign/index.yaml`，了解模块/需求/owner 拓扑。
2. **再读 context**：读 `opendesign/context/current.json`，获取当前任务的最小上下文清单。
3. **只读 must_read**：AI 默认只能读取 `must_read` 中的文件。
4. **跨模块再读 may_need**：如果开发中发现跨模块影响，AI 应说明原因，再请求读取 `may_need` 中的文件。
5. **禁止读取 do_not_read_by_default**：明确排除的文件，防止上下文膨胀。
6. **编码前输出已加载上下文**：AI 在开始编码前，应输出本次已加载的需求 ID、模块和变更记录。

---

## 初始化时的默认值

执行 `/opendesign:init` 后，`context/current.json` 的初始状态：

```json
{
  "version": "0.1.0",
  "owner": "<由 AI 从 git/环境变量推断>",
  "active_change": null,
  "affected_requirements": [],
  "affected_modules": [],
  "must_read": [
    "opendesign/prd.md",
    "opendesign/index.yaml"
  ],
  "may_need": [],
  "do_not_read_by_default": [],
  "suggested_tasks": []
}
```

后续随着需求变更和模块拆分，由 AI 或 `/opendesign:context` 更新此文件。
