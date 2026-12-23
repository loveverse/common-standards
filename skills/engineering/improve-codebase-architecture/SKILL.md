---
name: improve-codebase-architecture
description: "扫描代码库中的架构深化机会，以可视化 HTML 报告呈现，再对选中的方案进行追问打磨。"
disable-model-invocation: true
---

# 改进代码库架构

揭示架构摩擦，并提出**深化机会**：把浅模块变成深模块的重构。目标是提升可测试性与 AI 可导航性。

本命令以项目的领域模型为基础，沿用一套共享的设计词汇：

- 调用 Skill 工具并指定 "codebase-design"，获取架构词汇（**module**、**interface**、**depth**、**seam**、**adapter**、**leverage**、**locality**）及其原则（deletion test、"接口即测试面"、"一个适配器 = 假想接缝，两个 = 真实接缝"）。每条建议都必须严格使用这些术语，不要漂移成“component”“service”“API”或“boundary”。
- `GLOSSARY.md` 中的领域语言为好的接缝命名；`docs/adr/` 中的 ADR 记录了本命令不应重新翻案的决策。

## 流程

### 1. 探索

**扫描之前先定范围：YAGNI。** 深化模块的回报在于让未来的改动更容易，所以多关注最近发生过变更的代码区域。先决定*看哪里*，再开始看：

- 如果用户指出了方向（某个模块、某个子系统、某个痛点），就顺着它走，跳过下面的推断。
- 否则，回溯一段足够长的提交历史（`git log --oneline`），找出代码库的热点，即反复出现的文件和区域，让这些路径优先吸引你的注意力。如果变更分散、没有明显热点，就扩大范围。

先阅读项目的领域词汇表（`GLOSSARY.md`）以及你要触及区域的 ADR。

然后启动一个带全新上下文窗口的子 agent 走查代码库。不要套用僵化的启发式，要自然地探索并记录你感受到摩擦的地方：

- 理解一个概念时，需要在许多小模块之间来回跳转的地方在哪里？
- 哪些模块是**浅的**，接口几乎和实现一样复杂？
- 哪些纯函数只是为了可测试性才被抽出来，而真正的 bug 却藏在调用方式里（缺乏**局部性**）？
- 哪些紧耦合的模块在接缝处发生泄漏？
- 代码库的哪些部分没有测试，或者很难通过当前接口来测试？

对你怀疑是浅的模块应用**删除测试**：删掉它会让复杂度集中，还是只是把复杂度搬了个地方？“是的，会集中”才是你要的信号。

### 2. 以 HTML 报告呈现候选方案

把自包含的 HTML 文件写到操作系统临时目录，避免任何东西落进仓库。临时目录从 `$TMPDIR` 解析，取不到则回退到 `/tmp`（Windows 上用 `%TEMP%`），并写入 `<tmpdir>/architecture-review-<timestamp>.html`，让每次运行都有新文件。为用户打开它（Linux 用 `xdg-open <path>`，macOS 用 `open <path>`，Windows 用 `start <path>`），并告知绝对路径。

报告使用 **Tailwind via CDN** 负责布局与样式，使用 **Mermaid via CDN** 绘制那些用图/流程/时序能可靠传达结构的图示。把 Mermaid 与手写 CSS/SVG 视觉混合使用：关系呈图形结构时（调用图、依赖、时序）用 Mermaid，想要更具编辑感的表达时（体量图、剖面图、折叠动画）用手工 div/SVG。每个候选方案都要有**改前/改后可视化**。要足够视觉化。

为每个候选方案渲染一张卡片，包含：

- **文件**：涉及哪些文件/模块
- **问题**：当前架构为何造成摩擦
- **方案**：用平实的语言描述会改什么
- **收益**：用局部性和杠杆解释，以及测试会如何改善
- **改前 / 改后图示**：并排、自定义绘制，展示浅与深
- **推荐强度**：`Strong`、`Worth exploring`、`Speculative` 之一，渲染为徽章

报告结尾附一个**首选推荐**小节：你会先处理哪个候选方案，以及原因。

**领域词汇用 GLOSSARY.md，架构词汇用 `codebase-design` 技能。** 如果 `GLOSSARY.md` 定义了 "Order"，就说“Order 接入模块”，而不是 "FooBarHandler"，也不是 "Order service"。

**ADR 冲突**：如果候选方案与现有 ADR 相矛盾，只有在摩擦足够真实、值得重审 ADR 时才提出。在卡片中明确标注（例如一条警告提示：_"与 ADR-0007 冲突，但值得重新讨论，因为……"_）。不要列出 ADR 禁止的每一个理论上的重构。

完整的 HTML 骨架、图示模式与样式指引见 [HTML-REPORT.md](HTML-REPORT.md)。

先不要提出接口。文件写完后，问用户："Which of these would you like to explore?"

### 3. 追问打磨循环

用户选定某个候选方案后，调用两次 Skill 工具，分别指定 "grilling" 和 "domain-modeling"。与他们一起走决策树：约束、依赖、深化后模块的形态、接缝后面放什么、哪些测试能存活。

决策成形时，副作用就地发生：

- **用 `GLOSSARY.md` 里没有的概念给深化后的模块命名？** 把该术语加入 `GLOSSARY.md`。文件不存在就按需创建。
- **对话过程中把模糊术语变清晰了？** 当场更新 `GLOSSARY.md`。
- **用户以有分量的理由否决了候选方案？** 提议编写一份 ADR，表述为：_"要不要我把它记录成 ADR，以免未来的架构评审再次建议它？"_ 只有当未来的探索者确实需要这个理由才能避免重复建议时才提议；跳过临时理由（“眼下不值当”）和不言自明的理由。
- **想为深化后的模块探索替代接口？** 调用 Skill 工具并指定 "codebase-design"，使用其中的 design-it-twice 并行子 agent 模式。

与本文件相关的规则：

规则名称: c:\D\study\full-stack\common-standards\AGENTS.md

```
# AGENTS.md · 仓库约定

> 本文件是仓库自身的开发约定。作为 TRAE 工作区使用时，入口与初始化流程见 [workspace/AGENTS.md](./workspace/AGENTS.md)；挂载后也会链接为 `.trae/AGENTS.md`。

## 仓库结构

- `skills/engineering/` 与 `skills/productivity/`：技能正本，共 27 个；由 `setup.sh` / `setup.cmd` 逐个链接到 `.trae/skills/<name>`。
- `workspace/`：TRAE 工作区配置包（AGENTS.md、rules、rules-stages、config、scripts）。
- `knowledge/`：项目知识库骨架（由 `workspace/scripts/knowledge_base.py` 维护）。
- `setup.sh` / `setup.cmd`：一键挂载与校验入口。
- `.trae/`：本机挂载产物，不入库（已在 `.gitignore`）。

## 技能维护约定

- 每个技能目录必须有 `SKILL.md`，frontmatter 至少包含合法的 `name` 与 `description`。
- 用户调用型技能在 frontmatter 标 `disable-model-invocation: true`，并在 `agents/openai.yaml` 标 `policy.allow_implicit_invocation: false`；模型调用型则省略这两项。
- 每个技能目录保留 `agents/openai.yaml`，与上面的调用方式保持一致。
- 新增或改名技能后：更新 `README.md`、对应 bucket 的 `README.md`、`workspace/scripts/required_skills.json`，并同步 `skills/engineering/ask-matt/SKILL.md` 的路由；随后重跑 `setup.cmd` / `setup.sh` 复核挂载。
- 可直接运行 `python workspace/scripts/new_skill.py <name> --description "做什么 + 触发词"` 生成骨架。
- 仓库内不得出现 em-dash（长破折号，U+2014），改写为冒号、逗号、句号、括号或连词。
- 仓库文案面向 TRAE 使用与维护，不再维护 Claude Code 插件或文档站产物。

```
