# OpenDesign Core Spec: 上下文选择规则

> 平台无关的 AI 行为规则。写入 Claude Skill 和 Codex Agent 的指令体。

---

## 规则 1: 初始化时的行为

执行 `/opendesign:init` 时，AI 必须：

1. 检查 `opendesign/` 是否已存在。
   - 不存在 → 创建目录和 3 个文件。
   - 已存在 → 提示用户，询问是否增量更新。不覆盖已有文件。
2. 创建 `opendesign/prd.md`（从模板）。
3. 创建 `opendesign/index.yaml`（空骨架，含预留字段）。
4. 创建 `opendesign/context/current.json`（默认值）。
5. 输出已创建的文件清单和下一步建议。
6. [可选] 如果检测到 `.trellis/` 存在，提示用户可以基于 context manifest 创建 Trellis task。

---

## 规则 2: 开发前的上下文加载

每次 AI 开始开发任务前：

1. 读取 `opendesign/index.yaml`，了解模块和需求拓扑。
2. 读取 `opendesign/context/current.json`。
3. 加载 `must_read` 中的所有文件。
4. 向用户确认当前关注的 REQ ID 和验收标准。
5. 输出：
   ```
   已加载需求上下文:
   - 需求: REQ-001, REQ-004
   - 模块: auth
   - 验收标准: [列出关键标准]
   - 未加载但相关: [列出 may_need 中的模块]
   ```

---

## 规则 3: 跨模块影响处理

开发中如果发现影响 `may_need` 或 `do_not_read_by_default` 中的模块：

1. 先说明原因（为什么需要跨模块）。
2. 再请求读取相关文件。
3. 不自动加载 `do_not_read_by_default` 中的文件。

---

## 规则 4: 开发后的上下文更新

开发完成后，AI 应检查：

1. 是否有新需求产生 → 更新 prd.md 和 index.yaml。
2. 是否有需求状态变更 → 更新 index.yaml。
3. 是否需要更新 context/current.json 的 must_read/may_need。
4. [可选] 如果使用 Trellis，建议更新 traceability。

---

## 规则 5: Trellis 检测与桥接

AI 在以下时机检测 `.trellis/` 是否存在：

1. `/opendesign:init` 执行后 — 提示用户可创建 Trellis task。
2. 需求变更后 — 提示用户可能需要更新 Trellis task。
3. 开发任务开始前 — 如果 Trellis 有 active task，检查 task 引用的 REQ ID 是否和 context manifest 一致。

如果 Trellis 存在：
- OpenDesign context manifest 的 `must_read` 文件可作为 Trellis `implement.jsonl` 的参考。
- Trellis task 的 `prd.md` 可引用 OpenDesign REQ ID。
- OpenDesign 不直接修改 `.trellis/` 内部文件。

如果 Trellis 不存在：
- 所有核心链路行为不变。
- 不提示 Trellis 相关内容。
