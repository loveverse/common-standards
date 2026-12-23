---
name: setup-matt-pocock-skills
description: "为本仓库配置工程技能：设置 issue tracker、triage 标签词表与领域文档布局。首次使用其他工程技能前运行一次。"
disable-model-invocation: true
---

# 配置 Matt Pocock 的技能

搭建工程技能所需的按仓库配置：

- **Issue tracker**：issue 存放的位置（默认是 GitHub；本地 markdown 也开箱即用）
- **Triage 标签**：五个标准 triage 角色所使用的字符串
- **领域文档**：`GLOSSARY.md` 与 ADR 存放的位置，以及读取它们的消费规则

这是一个由提示驱动的技能，而不是确定性脚本。先探索，展示你的发现，与用户确认，然后再写入。

## 流程

### 1. 探索

查看当前仓库以了解其初始状态。读到什么算什么，不要凭空假设：

- `git remote -v` 与 `.git/config`：这是 GitHub 仓库吗？是哪一个？
- 仓库根目录下的 `AGENTS.md` 与 `CLAUDE.md`：两者是否存在？其中是否已经有 `## Agent skills` 小节？
- 仓库根目录下的 `GLOSSARY.md` 与 `GLOSSARY-MAP.md`，以及遗留的 `CONTEXT.md` / `CONTEXT-MAP.md`。如果存在遗留文件且它确实是领域术语表（而不是，比如说，`CLAUDE.md` 链接到的 agent 上下文文件），提议用 `git mv` 把它改名为对应的 `GLOSSARY` 名称，并在 `docs/agents/domain.md` 中重写这些名称。
- `docs/adr/` 以及任何 `src/*/docs/adr/` 目录
- `docs/agents/`：本技能之前的输出是否已经存在？
- `.scratch/`：已有本地 markdown issue tracker 约定的迹象
- `triage` 技能是否已安装？（与本技能并列的 `triage` 技能目录，或你可用技能中有 `triage`。）这决定了 B 节是否运行。
- [限界上下文](https://martinfowler.com/bliki/BoundedContext.html)（DDD 意义上的）。几乎每个仓库都只有一个。

### 2. 展示发现并提问

总结哪些已存在、哪些缺失。然后按顺序逐个处理各节。一节、一个回答，然后下一节。

每节先给出推荐答案，让用户一个词就能接受。只有当选择确实存在分支时，才给一行解释；如果探索已经确定结论，就整节跳过（B 节在 `triage` 未安装时跳过，C 节在只有一个限界上下文时跳过）。

**A 节：Issue tracker。**

> 解释：「issue tracker」是本仓库中 issue 存放的地方。`to-tickets`、`triage`、`to-spec` 等技能会从它读取并写入。它们需要知道该调用 `gh issue create`、在 `.scratch/` 下写 markdown 文件，还是遵循你描述的其他工作流。请选择你实际为本仓库跟踪工作的位置。

默认取向：这些技能是为 GitHub 设计的。如果某个 `git remote` 指向 GitHub，推荐 GitHub。如果某个 `git remote` 指向 GitLab（`gitlab.com` 或自建主机），推荐 GitLab。否则（或如果用户偏好），提供以下选项：

- **GitHub**：issue 存放于仓库的 GitHub Issues（使用 `gh` CLI）
- **GitLab**：issue 存放于仓库的 GitLab Issues（使用 [`glab`](https://gitlab.com/gitlab-org/cli) CLI）
- **本地 markdown**：issue 以文件形式存放于本仓库的 `.scratch/<feature>/` 下（适合个人项目或没有 remote 的仓库）
- **其他**（Jira、Linear 等）：请用户用一段话描述工作流；技能会将其记录为自由文本

把选择记录到 `docs/agents/issue-tracker.md`。GitHub 与 GitLab 模板带有一个"PRs as a request surface"开关，默认为 **off**。保持关闭即可：如果用户想把外部 PR 纳入 triage 队列，之后可以在文件里打开这个开关。

GitHub 或 GitLab tracker 需要一个可达的仓库。当用户选择了其中之一而没有任何 `git remote` 指向该主机时，向他们获取仓库 URL 并配置好（必要时 `git init`，然后 `git remote add origin <url>`），再继续。完成标准：在本目录内运行 `gh repo view` / `glab repo view` 能打印出该项目；如果不能，就停下来并告诉用户缺少什么。

**B 节：Triage 标签词表。** 如果 `triage` 技能未安装（探索阶段已得知），整节跳过，因为未安装的技能不需要标签。

如果已安装，只问一个问题：

> 要保留默认的 triage 标签吗？（推荐：**是**）

默认值是五个标准角色，每个标签字符串与其名称相同：`needs-triage`、`needs-info`、`ready-for-agent`、`ready-for-human`、`wontfix`。回答 **是** 时，原样写入。只有当用户说否时（通常是因为他们的 tracker 已经在使用其他名称，例如用 `bug:triage` 表示 `needs-triage`），再收集覆盖映射，以便 `triage` 使用现有标签而不是创建重复标签。

**C 节：领域文档。** 默认使用 **single-context**（仓库根目录一个 `GLOSSARY.md` + `docs/adr/`）。这适合几乎所有仓库；直接写入即可，无需询问。

只有当探索发现多个限界上下文时，才提供 **multi-context**（根目录 `GLOSSARY-MAP.md` 指向各上下文各自的 `GLOSSARY.md`）。然后确认他们想要哪种布局。

### 3. 确认并编辑

向用户展示以下内容的草稿：

- 要添加到 `CLAUDE.md` / `AGENTS.md`（选择规则见第 4 步）中被编辑文件里的 `## Agent skills` 块
- `docs/agents/issue-tracker.md`、`docs/agents/domain.md` 与 `docs/agents/triage-labels.md` 的内容（最后一个仅在 `triage` 已安装时）

让他们在写入前编辑。

### 4. 写入

**选择要编辑的文件：**

- 如果 `CLAUDE.md` 存在，编辑它。
- 否则如果 `AGENTS.md` 存在，编辑它。
- 如果两者都不存在，询问用户要创建哪一个；不要替他们选择。

当 `CLAUDE.md` 已存在时，绝不创建 `AGENTS.md`（反之亦然）；始终编辑已经存在的那个。

如果所选文件中已存在 `## Agent skills` 块，就地更新其内容，而不是追加重复的块。不要覆盖用户对周边小节的编辑。

该块：

```markdown
## Agent skills

### Issue tracker

[一句话概括 issue 跟踪的位置]。参见 `docs/agents/issue-tracker.md`。

### Triage labels

[一句话概括标签词表]。参见 `docs/agents/triage-labels.md`。

### Domain docs

[一句话概括布局："single-context" 或 "multi-context"]。参见 `docs/agents/domain.md`。
```

在 GitLab 上，`### Issue tracker` 的摘要以这句结尾："使用 `pr` 技能撰写合并请求（MR）描述。"

只有当 `triage` 已安装且 B 节已运行时，才包含 `### Triage labels` 子块并写入 `docs/agents/triage-labels.md`。否则两者都省略。

当 B 节在 GitHub 或 GitLab 上运行时，为 tracker 缺失的每个已配置标签创建它（`gh label create` / `glab label create`）。

然后以本技能目录中的种子模板为起点写入文档文件：

- [issue-tracker-github.md](./issue-tracker-github.md)：GitHub issue 跟踪器
- [issue-tracker-gitlab.md](./issue-tracker-gitlab.md)：GitLab issue 跟踪器
- [issue-tracker-local.md](./issue-tracker-local.md)：本地 markdown issue tracker
- [triage-labels.md](./triage-labels.md)：标签映射（仅在 `triage` 已安装时）
- [domain.md](./domain.md)：领域文档消费规则 + 布局

对于"其他"issue tracker，根据用户的描述从零编写 `docs/agents/issue-tracker.md`。

### 5. 完成

告诉用户设置已完成。提醒他们之后可以直接编辑 `docs/agents/*.md`；只有想切换 issue tracker 或从头重启时才需要重新运行本技能。
