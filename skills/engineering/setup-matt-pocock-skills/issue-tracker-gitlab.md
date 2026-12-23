# Issue tracker：GitLab

本仓库的 issue 与 spec 以 GitLab issue 形式存在。所有操作都使用 [`glab`](https://gitlab.com/gitlab-org/cli) CLI。

## 约定

- **创建 issue**：`glab issue create --title "..." --description "..."`。多行描述使用 heredoc。传入 `--description -` 可打开编辑器。
- **读取 issue**：`glab issue view <number> --comments`。使用 `-F json` 获得机器可读输出。
- **列出 issue**：`glab issue list -O json`，配合适当的 `--label` 过滤条件。
- **评论 issue**：`glab issue note <number> --message "..."`。GitLab 把评论称作 "notes"。
- **添加 / 移除标签**：`glab issue update <number> --label "..."` / `--unlabel "..."`。多个标签可以用逗号分隔，也可以重复该选项。
- **关闭**：`glab issue close <number>`。`glab issue close` 不接受关闭评论，所以先用 `glab issue note <number> --message "..."` 发布说明，然后再关闭。
- **合并请求**：GitLab 把 PR 称作 "merge requests"。使用 `glab mr create`、`glab mr view`、`glab mr note create` 等：即把 `gh pr ...` 中的 `pr` 换成 `mr`，把 `comment --body` 换成 `note create --message`。

从 `git remote -v` 推断仓库；在克隆内运行时 `glab` 会自动完成这一步。

## 作为 triage 界面的合并请求

**MRs as a request surface: no。** _（如果本仓库把外部合并请求视为功能请求，设为 `yes`；`/triage` 会读取此开关。）_

设为 `yes` 时，MR 会走与 issue 相同的标签与状态，使用等价的 `glab mr` 命令：

- **读取 MR**：`glab mr view <number> --comments`，以及 `glab mr diff <number>` 查看 diff。
- **列出待 triage 的外部 MR**：`glab mr list -O json`，然后只保留作者不是项目成员/所有者的 MR（贡献者的 MR，而不是维护者在进行中的工作）。
- **评论 / 打标签 / 关闭**：`glab mr note create`、`glab mr update --label`/`--unlabel`、`glab mr close`。

与 GitHub 不同，GitLab 对 issue 和 MR 分开编号，所以一旦知道维护者指的是哪个界面，`#42` 就是无歧义的。

## 当技能说"publish to the issue tracker"

创建一个 GitLab issue。

## 当技能说"fetch the relevant ticket"

运行 `glab issue view <number> --comments`。

## Wayfinding 操作

供 `/wayfinder` 使用。**map** 是一个单独的 issue，**child** issue 则是 ticket。

- **Map**：一个带 `wayfinder:map` 标签的单独 issue，承载 Notes / Decisions-so-far / Fog 正文。`glab issue create --label wayfinder:map`。（在支持原生 epic 的 GitLab 套餐上，也可以用一个 epic 承载 map；带标签的 issue 则处处可用。）
- **Child ticket**：描述顶部带有 `Part of #<map>` 的 issue，链接到 map（`glab issue create --linked-issues <map> --link-type relates_to`），并带 `wayfinder:<type>` 标签（`research`/`prototype`/`grilling`/`task`）。一旦被认领，该 ticket 会指派给负责推进的开发者。
- **阻塞**：GitLab 的**原生阻塞链接**，这是规范的、在 UI 中可见的表示。通过 `/blocked_by #<n>` 快捷操作添加，以 note 形式发布（`glab issue note <child> --message "/blocked_by #<blocker>"`）。原生阻塞链接是 Premium/Ultimate 功能；在免费套餐（或不可用）时，回退到在描述顶部写一行 `Blocked by: #<n>, #<n>`。当每个阻塞者都关闭时，ticket 即解除阻塞。
- **Frontier 查询**：用 `glab api projects/:id/issues/<map>/links` 列出 map 的子项，保留带 `wayfinder:<type>` 标签的未关闭 issue；剔除有未关闭阻塞者（指向未关闭 issue 的原生 `blocked_by` 链接，通过 `glab api projects/:id/issues/<child-iid>/links` 检查，或 `Blocked by` 行中的未关闭 issue）或有指派者的项；按 map 顺序第一个胜出。
- **认领**：`glab issue update <n> --assignee @me`，这是会话的第一次写入。
- **解决**：`glab issue note <n> --message "<answer>"`，然后 `glab issue close <n>`，再在 map 的 `## Decisions so far` 标题下添加一个上下文指针（要点 + 链接）。
