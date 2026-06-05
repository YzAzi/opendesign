# GitHub Actions 集成

这份文档面向希望在 GitHub Actions 中运行 OpenDesign，并在 PR 中发布需求漂移报告的团队。只在本地使用 Claude Code 或 Codex 时，不需要阅读这份文档。

OpenDesign 提供一个无第三方依赖的 checker，可以本地运行，也可以在 CI 中运行：

```bash
python3 scripts/opendesign_check.py --root .
```

更严格的 CI 模式会在 schema 校验失败、验收标准缺失或部分覆盖时让构建失败：

```bash
python3 scripts/opendesign_check.py --root . --strict --output opendesign-check-report.md
```

如果想先试运行，不需要初始化自己的项目，可以使用 sample project：

```bash
python3 scripts/opendesign_check.py --root examples/sample-project --strict
```

## 检查内容

- `opendesign/index.yaml` 是否存在。
- `opendesign/context/current.json` 是否是有效 JSON，并包含上下文列表字段。
- 每个非 Deprecated 的 `opendesign/requirements/REQ-*.md` 是否包含必要 frontmatter 字段。
- 每条 REQ 是否有验收标准。
- 每条验收标准是否能在 `related_files` 指向的文件中找到保守证据。

漂移检查是保守的，会输出：

- `covered`：在相关文件中找到证据。
- `partial`：找到弱证据，但置信度不足。
- `missing`：没有找到证据。
- `needs-confirmation`：REQ 没有指向可读文件，或 AC 太模糊，无法稳定搜索。

## Workflow 模板

仓库包含 `.github/workflows/opendesign-check.yml`。

workflow 会在 checkout 后检查 `opendesign/index.yaml`。如果目标仓库还没有初始化 OpenDesign，job 会输出 skip 信息，而不是失败。这样 OpenDesign 插件仓库可以携带 workflow 模板，不会因为下游项目尚未初始化而失败。

在 pull request 上，workflow 会把漂移报告发布成 PR comment。它使用隐藏 marker 更新上一条 OpenDesign comment，不会每次运行都刷一条新评论。

PR comment 还会包含 `Owners to Review` 区块。来自 `opendesign/ownership.yaml` 或 `.github/CODEOWNERS` 的 GitHub handle 会被 @ 到评论里，从而触发 GitHub 通知，不需要创建 Linear/Jira 任务。

PR comment 是 best-effort：

- 如果报告过长，评论中会截断，完整报告仍然作为 workflow artifact 保留。
- 如果 fork PR 拿到的是只读 `GITHUB_TOKEN`，评论步骤会输出 warning，artifact 仍然可用。
- checker 结果仍然决定 job 成败；评论发布失败不会掩盖 drift check 失败。

在其他项目中使用时：

1. 复制 `scripts/opendesign_check.py`。
2. 复制 `.github/scripts/comment-opendesign-report.js`。
3. 复制 `.github/workflows/opendesign-check.yml`。
4. 在目标项目中初始化 OpenDesign。
5. 确保每条 REQ frontmatter 的 `related_files` 指向实现代码和测试。
6. 如果希望 PR comment 通知负责人，在 `opendesign/ownership.yaml` 或 `.github/CODEOWNERS` 中添加 GitHub owner。

## Owner 通知

OpenDesign 的轻量 owner 通知不需要额外 token。它会把 owner mention 加到 workflow 生成的 PR comment 中。

推荐的 OpenDesign ownership 格式：

```yaml
auth:
  github:
    - "@alice"
    - "@my-org/backend"

billing:
  github:
    - "@bob"
```

简单的一行映射也支持：

```yaml
auth: "@alice"
billing: ["@bob", "@my-org/payments"]
```

如果 `.github/CODEOWNERS` 存在，OpenDesign 也会检查 REQ 文件或其 `related_files` 是否匹配 CODEOWNERS pattern，并把对应 owner 加入同一个区块。

报告输出示例：

```md
## Owners to Review

- auth: @alice, @my-org/backend (REQ-001, REQ-004)
- billing: @bob (REQ-002)
```

如果某个模块没有配置 GitHub handle，报告会保留模块名，并提示在 `opendesign/ownership.yaml` 或 `.github/CODEOWNERS` 中补充 owner。

## Schemas

机器可读 schema 位于 `schemas/`：

- `schemas/requirement.schema.json`
- `schemas/index.schema.json`
- `schemas/context-current.schema.json`

当前 checker 内置基础校验，不依赖外部包。已经使用 JSON Schema validator 的团队，也可以把这些 schema 接入自己的 CI。

## Sample Project

`examples/sample-project/` 是一个最小 OpenDesign 项目，包含一条需求、一个模块、实现代码和测试。它用于展示可以在本地和 CI 中运行的最小 change-impact-check 闭环。

## 独立 Demo 仓库

公开 demo 仓库是 [YzAzi/opendesign-demo](https://github.com/YzAzi/opendesign-demo)。

它展示两种 PR 状态：

- `demo/drift-magic-link` -> `main`：故意制造需求漂移。OpenDesign Check 应失败，PR comment 应显示 `REQ-002` 部分覆盖不足。
- `demo/fix-magic-link` -> `demo/drift-magic-link`：实现追上需求。OpenDesign Check 应通过。

阅读 GitHub PR 页面时，要区分这些信号：

- `This branch has no conflicts with the base branch`：只表示没有合并冲突。
- `This branch has conflicts that must be resolved`：表示 Git 合并冲突，不是 OpenDesign 结果。
- `OpenDesign Check / Validate requirements and drift`：这才是 OpenDesign 的状态检查。

如果要做接近生产环境的 demo，建议保护 `main` 分支，并要求 OpenDesign status check 通过后才能合并。这样失败的 drift PR 会在需求覆盖修复前无法合并。

## 证据质量

`scripts/opendesign_check.py` 不运行测试，也不尝试证明实现完全正确。它只在 `related_files` 指向的文件里寻找可重复、可复查的证据。

要提高报告置信度：

- 让验收标准具体、可测试。
- 在 `related_files` 中同时加入实现文件和测试文件。
- 优先使用会出现在代码、路由、模型、测试或用户可见文本中的领域词。
- 把 `needs-confirmation` 当作改进 REQ metadata 的信号，而不是通过状态。
