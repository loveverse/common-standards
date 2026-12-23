---
name: triage
description: "让 issue 与外部 PR 流经 triage 角色状态机：分类、验证、按需追问，并撰写可供代理直接执行的说明。"
disable-model-invocation: true
---

# Triage

让项目 issue tracker 上的 issues 流经一个由 triage 角色组成的小型状态机。

如果本仓库把外部 pull requests 视为一种请求入口（参见 issue-tracker 配置），triage 也涵盖它们：**一个 PR 就是附带代码的 issue**，使用相同的角色、相同的状态、相同的状态机，只有下面标注为 "针对 PR" 的少许差异。对于裸写的 `#42`，按 tracker 配置解析为 issue 或 PR。

在 triage 期间发布到 issue tracker 的每条评论或 issue，都**必须**以这条免责声明开头：

```
> *本内容由 AI 在 triage 过程中生成。*
```

## 参考文档

- [AGENT-BRIEF.md](AGENT-BRIEF.md)：如何撰写经得起时间考验的 agent brief
- [OUT-OF-SCOPE.md](OUT-OF-SCOPE.md)：`.out-of-scope/` 知识库如何运作

## 角色

两个**类别**角色：

- `bug`：某处坏了
- `enhancement`：新功能或改进

五个**状态**角色：

- `needs-triage`：需要维护者评估
- `needs-info`：等待报告者提供更多信息
- `ready-for-agent`：已完整定义，可供 AFK 代理接手
- `ready-for-human`：需要由人来实现
- `wontfix`：不会处理

对于 PR，同样的状态是相对于所附代码而言：`ready-for-agent` 表示已附上 brief，应由代理在 diff 上推进下一步；`ready-for-human` 表示已可供人合并。

每个已 triage 的 issue 都应恰好带有一个类别角色和一个状态角色。如果状态角色冲突，标记出来，并在做任何其他事情之前询问维护者。

这些是规范的（canonical）角色名。issue tracker 中实际使用的标签字符串可能不同。映射关系应当已经提供给你了。如果没有，提示用户运行 `/setup-matt-pocock-skills`。

状态转换：未打标签的 issue 通常先进入 `needs-triage`；从那里可以转到 `needs-info`、`ready-for-agent`、`ready-for-human` 或 `wontfix`。报告者回复后，`needs-info` 回到 `needs-triage`。维护者可随时覆盖状态；对看起来不寻常的转换，先标记出来并在继续前询问。

## 调用方式

维护者调用 `/triage`，并用自然语言描述他们想要什么。理解请求并执行。示例：

- "给我看需要我关注的东西"
- "我们来看看 #42"（issue 或 PR）
- "把 #42 移到 ready-for-agent"
- "有哪些可以交给代理处理了？"

## 展示需要关注的内容

查询 issue tracker，并分三组展示（最旧的在前）：

1. **未打标签**：从未 triage 过。
2. **`needs-triage`**：评估进行中。
3. **`needs-info` 且自上次 triage 记录以来报告者有活动**：需要重新评估。

当 PR 也在范围内时，把这些桶里也纳入外部 PR，并在每行标注 `[PR]` 或 `[issue]`。发现逻辑只浮现*外部* PR（tracker 配置定义了谁算外部），因此协作者正在处理中的 PR 不算 triage 工作。该过滤仅用于发现；被明确点名的 PR 无论作者是谁都会进行 triage。

展示计数和每项的一行摘要。让维护者挑选。

## Triage 特定的 issue 或 PR

1. **收集上下文。** 阅读完整的 issue 或 PR（正文、评论、标签、作者、日期；对于 PR，还要看 diff）。解析任何既往的 triage 记录，以免重复询问已解决的问题。使用项目的领域术语表探索代码库，并遵守相关区域内的 ADR。对代码库运行两项检查：(a) **冗余**：按领域概念（而不只是按请求的字面措辞）搜索是否已有该行为的实现，并报告你查过的地方。如果找到了，就是已实现的 `wontfix`（见第 5 步）。(b) **既往拒绝**：阅读 `.out-of-scope/*.md`，浮现任何与此请求相似的条目。

2. **给出建议。** 告诉维护者你的类别与状态建议及理由，并附上与请求相关的简短代码库摘要（包括是否已经实现）。等待指示。

3. **验证该说法。** 在任何追问之前，先检查该说法是否站得住脚。对于 bug，按报告者的步骤复现。对于 PR，确认 diff 做到了它声称的事：检出代码，运行相关测试或命令。报告结果：已确认（附代码路径）、失败，或细节不足（强烈的 `needs-info` 信号）。经过确认的验证会让 agent brief 有力得多。

4. **追问（如需要）。** 如果请求需要进一步细化，调用 Skill 工具两次，分别用于 "grilling" 和 "domain-modeling"，一轮一个问题地追问成形，在决策落定时就地打磨领域术语并更新 `GLOSSARY.md`/ADR。

5. **应用结果：**
   - `ready-for-agent`：发布一条 agent brief 评论（[AGENT-BRIEF.md](AGENT-BRIEF.md)）。
   - `ready-for-human`：结构同 agent brief，但要说明为什么不能委托给代理（需要做判断的抉择、外部访问、设计决策、手动测试）。
   - `needs-info`：发布 triage 记录（模板见下）。
   - 对于 `wontfix`，关闭该 issue，评论内容取决于*原因*：
     - **已实现**：该改动已存在于代码库中。指出它所在的位置；**不要**写入 `.out-of-scope/`（该知识库用于*被拒绝*的请求，而不是已实现的）。
     - **拒绝（bug）**：礼貌说明原因，然后关闭。
     - **拒绝（enhancement）**：写入 `.out-of-scope/`，在评论中链接它，然后关闭（[OUT-OF-SCOPE.md](OUT-OF-SCOPE.md)）。
   - `needs-triage`：应用该角色。如果有部分进展，可选择性评论。

## 快速覆盖状态

如果维护者说 "把 #42 移到 ready-for-agent"，信任并直接应用该角色。确认你即将做的事（角色变更、评论、关闭），然后执行。跳过追问。如果在没有追问会话的情况下移到 `ready-for-agent`，询问他们是否要写一份 agent brief。

## Needs-info 模板

```markdown
## Triage 记录

**目前已确认的事项：**

- 要点 1
- 要点 2

**我们还需要你（@reporter）提供：**

- 问题 1
- 问题 2
```

把追问过程中解决的所有内容记录在 "目前已确认的事项" 下，以免工作丢失。问题必须具体且可操作，不能是 "请提供更多信息"。

## 接续之前的会话

如果该 issue 或 PR 上已有既往的 triage 记录，阅读它们，检查报告者是否已回答了任何未解决的问题，并在继续之前呈现更新后的全貌。不要重复询问已解决的问题。
