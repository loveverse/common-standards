# Productivity

通用工作流工具，不限定于代码。

## 用户调用

仅在你手动输入时可达（Claude Code：`disable-model-invocation: true`；Codex：`agents/openai.yaml` 中的 `policy.allow_implicit_invocation: false`）。

- **[grill-me](./grill-me/SKILL.md)**: 就方案或设计接受持续追问式访谈，直到设计树的每个分支都被解决。
- **[handoff](./handoff/SKILL.md)**: 把当前对话压缩成交接文档，供另一个代理继续工作。
- **[teach](./teach/SKILL.md)**: 跨多次会话教用户掌握一项新技能或概念，以当前目录作为有状态的教学工作区。
- **[to-questionnaire](./to-questionnaire/SKILL.md)**: 把无法独自回答的决策转成 Markdown 问卷，交给唯一能回答的人（异步填写，或会议中一起填写）。
- **[wait-what](./wait-what/SKILL.md)**: 消息没听懂时立刻触发。代理会用你缺少的上下文、通俗直白的语言，并结合 `GLOSSARY.md` 中的词汇重新讲一遍。

## 模型调用

模型或用户可达（丰富的触发措辞，方便模型主动选用）。

- **[grilling](./grilling/SKILL.md)**: 就计划、决策或想法持续追问用户，直到设计树的每个分支都被解决。
- **[writing-for-agents](./writing-for-agents/SKILL.md)**: 为代理编写文档：技能、AGENTS.md/CLAUDE.md，以及任何通过指针触达的文档。
