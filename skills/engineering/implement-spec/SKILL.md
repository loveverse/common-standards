---
name: implement-spec
description: "用代码实现 /to-spec 与 /to-tickets 的产出。"
disable-model-invocation: true
---

你已获得一份 spec。该 spec 应该关联有 tickets，描述如何实现该 spec。

issue tracker 应该已经提供给你。如果没有，请告诉用户运行 `/setup-matt-pocock-skills`。

目标是在单个**集成分支**上实现整个 spec，并按照 issue tracker 关闭工作的方式解决每一个 ticket。

这些 tickets 不是步骤列表。它们是一个带有阻塞关系的**任务图**。这意味着总会存在一个准备好被领取的 ticket **前沿**。

将所有动手工作（包括调试）委派给子 agent，每个子 agent 都使用全新的上下文窗口启动。

与子 agent 的通信应保持稀疏。主要通过**上下文指针**沟通：指向 spec、tickets、调研笔记以及之前的提交。不要重复指针已提供的信息。

**实现者子 agent** 应尽可能在后台运行，以实现最大并发。

## 步骤

1. 阅读 spec 和 tickets 以理解任务图。

2. （可选）使用**探索子 agent** 开展 tickets 所需的探索：相关代码库文件或外部文档。确保探索子 agent 能够保存文件：它应将其 markdown 笔记保存在仓库外的一个目录中，供后续所有子 agent 访问。这让**实现者子 agent** 可以专注于实现而非探索。

3. 创建集成分支。如果 issue tracker 通过 PR 关闭工作，或用户要求，请在步骤 5 中首次合并后打开一个草稿 PR（在 main 之前没有提交的分支无法打开 PR），并标记为关闭该 spec 与 tickets。

4. 为每个 ticket 使用全新的**实现者子 agent**，各自位于自己的 worktree、自己的分支。每个实现者子 agent：
   - 在开始前确认其 worktree 基于集成分支，若不是则重置到该分支；
   - 调用 Skill 工具并传入 `tdd` 来构建该 ticket；
   - 在报告完成前，将集成分支的最新提交合并到自己的分支

5. 一旦某个**实现者子 agent** 完成，使用一个**合并子 agent**将其工作合并到集成分支。

6. 如果这改变了可用 tickets 的**前沿**，启动更多**实现者子 agent** 来处理新 tickets。这样可以实现最大并发。

7. 当所有 tickets 完成，在集成分支上调用 Skill 工具并传入 `code-review`。在一个全新的**实现者子 agent** 中修复代码审查提出的所有问题。

8. 如果存在草稿 PR，重写其正文（保留关闭引用），在其上评论代码审查的报告，并标记为可审查。否则，按照 issue tracker 关闭工作的方式解决每个 ticket，并报告集成分支。

9. 清理所有**实现者子 agent** 的 worktree。
