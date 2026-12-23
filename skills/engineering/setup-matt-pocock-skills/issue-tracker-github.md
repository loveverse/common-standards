# Issue tracker：GitHub

本仓库的 issue 与 spec 以 GitHub issue 形式存在。所有操作都使用 `gh` CLI。

## 约定

- **创建 issue**：`gh issue create --title "..." --body "..."`。多行正文使用 heredoc。
- **读取 issue**：`gh issue view <number> --json number,title,body,labels,comments`。
- **列出 issue**：`gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'`，配合适当的 `--label` 与 `--state` 过滤条件。
- **把 issue 设为父 issue 的子 issue**：`gh issue create --parent <parent> ...`，或事后 `gh issue edit <parent> --add-sub-issue <child>`（`gh` 2.94+）。较旧的 `gh`：`gh api --method POST repos/<owner>/<repo>/issues/<parent>/sub_issues -F sub_issue_id=<child-db-id>`（数据库 id，参见下方**阻塞**）。不支持子 issue 时，在子 issue 正文顶部写上 `Part of #<parent>`。
- **阻塞**：GitHub 的**原生 issue 依赖**，这是规范的、在 UI 中可见的表示。用 `gh issue create --blocked-by <n>,<n> ...` 或 `gh issue edit <child> --add-blocked-by <blocker>` 添加依赖边（`gh` 2.94+）。较旧的 `gh`：`gh api --method POST repos/<owner>/<repo>/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`，其中 `<blocker-db-id>` 是阻塞者的数字**数据库 id**（`gh api repos/<owner>/<repo>/issues/<n> --jq .id`，_不是_ `#number` 或 `node_id`）。依赖功能不可用时，回退到在子 issue 正文顶部写一行 `Blocked by: #<n>, #<n>`。当每个阻塞者都关闭时，ticket 即解除阻塞。
- **统计未关闭的阻塞者**：`gh api repos/<owner>/<repo>/issues/<n> --jq .issue_dependencies_summary.blocked_by`（仅未关闭的阻塞者；0 表示可以开始）。`gh issue view <n> --json blockedBy` 也会列出已关闭的阻塞者，所以要过滤：`--jq '[.blockedBy.nodes[] | select(.state == "OPEN")] | length'`。
- **评论 issue**：`gh issue comment <number> --body "..."`
- **添加 / 移除标签**：`gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- **关闭**：先用 `gh issue comment <number> --body "..."` 发布说明，再 `gh issue close <number>`。对已关闭的 issue 使用 `gh issue close --comment` 会丢弃评论但仍以 0 退出。

从 `git remote -v` 推断仓库；在克隆内运行时 `gh` 会自动完成这一步。

只向用户自己的仓库提交 issue。除非用户拥有 `mattpocock/skills`（这些技能来源的仓库），否则绝不向它提交。在 fork 中，`gh` 可能默认指向上游父仓库，所以在会话中首次 `gh issue create` 之前，用 `gh repo view --json nameWithOwner` 检查目标，如果不是用户的仓库就与用户确认。

## 作为 triage 界面的 Pull Request

**PRs as a request surface: no。** _（如果本仓库把外部 PR 视为功能请求，设为 `yes`；`/triage` 会读取此开关。）_

设为 `yes` 时，PR 会走与 issue 相同的标签与状态，使用等价的 `gh pr` 命令：

- **读取 PR**：`gh pr view <number>`，然后 `gh pr view <number> --comments`（非 TTY 环境下，`--comments` 只打印评论，不打印正文），以及 `gh pr diff <number>` 查看 diff。
- **列出待 triage 的外部 PR**：`gh api --paginate 'repos/{owner}/{repo}/pulls?state=open' --jq '.[] | select(.author_association | IN("OWNER","MEMBER","COLLABORATOR") | not) | {number, title, author: .user.login, author_association, labels: [.labels[].name]}'`。
- **评论 / 打标签 / 关闭**：`gh pr comment`、`gh pr edit --add-label`/`--remove-label`、`gh pr close`。

GitHub 在 issue 与 PR 之间共用一个编号空间，所以单独的 `#42` 可能是其中之一：用 `gh pr view 42` 解析，失败再回退到 `gh issue view 42`。

## 当技能说"publish to the issue tracker"

创建一个 GitHub issue。

## 当技能说"fetch the relevant ticket"

按上文**读取 issue** 的方式读取。

## Wayfinding 操作

供 `/wayfinder` 使用。**map** 是一个单独的 issue，**child** issue 则是 ticket。

- **Map**：一个带 `wayfinder:map` 标签的单独 issue，承载 Notes / Decisions-so-far / Fog 正文。`gh issue create --label wayfinder:map`。
- **Child ticket**：作为 GitHub 子 issue 链接到 map 的 issue（参见**把 issue 设为父 issue 的子 issue**）。子 issue 未启用时，把子 issue 加入 map 正文的任务列表，并在子 issue 正文顶部写上 `Part of #<map>`。标签：`wayfinder:<type>`（`research`/`prototype`/`grilling`/`task`）。一旦被认领，该 ticket 会指派给负责推进的开发者。
- **阻塞**：参见约定中的**阻塞**。
- **Frontier 查询**：按 map 顺序列出 map 下未指派且没有未关闭阻塞者的未关闭子 issue；第一个胜出。`gh api --paginate repos/{owner}/{repo}/issues/<map>/sub_issues --jq '.[] | select(.state == "open" and (.assignees | length) == 0 and .issue_dependencies_summary.blocked_by == 0) | "#\(.number) \(.title)"'`。不支持子 issue 时，改从 map 的任务列表读取子 issue，并剔除已指派或在 `Blocked by` 行中有未关闭 issue 的项。
- **认领**：`gh issue edit <n> --add-assignee @me`，这是会话的第一次写入。
- **解决**：`gh issue comment <n> --body "<answer>"`，然后 `gh issue close <n>`，再在 map 的 `## Decisions so far` 标题下添加一个上下文指针（要点 + 链接）。
