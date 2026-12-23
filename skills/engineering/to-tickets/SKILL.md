---
name: to-tickets
description: "把计划、spec 或当前对话拆成一组 tracer-bullet tickets，每个 ticket 声明其阻塞边，并发布到已配置的 tracker（本地为每个 ticket 一个文件中的文本边，真实 tracker 为原生阻塞链接）。"
disable-model-invocation: true
---

# To Tickets

把一个计划、spec 或对话拆解成一组 **tickets**：tracer-bullet 垂直切片，每个 ticket 声明哪些 tickets 会**阻塞**它。

issue tracker 与 triage 标签词表应当已经提供给你了。如果没有，提示用户运行 `/setup-matt-pocock-skills`。

## 流程

### 1. 收集上下文

基于对话上下文中已有的内容开展工作。如果用户以参数形式传入了引用（spec 路径、issue 编号或 URL），获取它并阅读其完整正文和评论。

### 2. 探索代码库（可选）

如果你还未探索过代码库，先探索它以了解代码当前的状态。ticket 的标题和描述应使用项目的领域术语表词汇，并遵守你所涉及区域内的 ADR。

寻找可以预先重构（prefactor）代码的机会，让实现更容易。"先让改动变容易，再做容易的改动。"

### 3. 起草垂直切片

把工作拆解为 **tracer bullet** tickets。

<vertical-slice-rules>

- 每个切片都要切出一条穿过所有层（schema、API、UI、测试）的窄但完整的路径：是垂直切片，而不是某一层的水平切片
- 一个完成的切片本身就可以演示或验证
- 每个切片的大小要能放进一个全新的上下文窗口
- 任何预先重构都应最先完成

</vertical-slice-rules>

为每个 ticket 指定其**阻塞边**：必须先完成才能开始它的其他 tickets。没有阻塞项的 ticket 可以立即开始。

**大范围重构是垂直切片的例外。** 所谓**大范围重构**，是指一次机械性改动（重命名一个列、重新定义某个共享符号的类型），其**爆炸半径**遍布整个代码库，单次编辑会同时弄坏成千上万个调用点，任何垂直切片都无法以绿色状态落地。不要强行把它塞进一个 tracer bullet；请按**expand–contract**（先扩展再收缩）来排序。先扩展：在旧形式旁边加上新形式，确保什么都不坏。然后按爆炸半径分批（按包、按目录）迁移调用点，每一批都是自己的 ticket，被扩展 ticket 阻塞；由于旧形式仍然存在，批次之间 CI 始终保持绿色。最后收缩：在所有调用方都消失后删除旧形式，这个 ticket 被每个迁移批次阻塞。当连分批也无法各自保持绿色时，保留该序列，但让它们共享一个集成分支，所有批次都阻塞一个最终的集成与验证 ticket；只有在那里承诺绿色。

### 4. 向用户提问确认

把提议的拆解以编号列表呈现。对每个 ticket 展示：

- **标题**：简短的描述性名称
- **被谁阻塞**：哪些其他 tickets（如有）必须先完成
- **交付内容**：这个 ticket 让哪些端到端行为工作起来

询问用户：

- 粒度是否合适？（太粗 / 太细）
- 阻塞边是否正确：每个 ticket 是否只依赖真正卡住它的 tickets？
- 是否有 tickets 需要合并或进一步拆分？

持续迭代，直到用户批准该拆解。

### 5. 把 tickets 发布到已配置的 tracker

发布已批准的 tickets。**发布方式**取决于 `/setup-matt-pocock-skills` 配置的 tracker；两种方式下 tickets 内容相同，只是阻塞边的形态不同：

- **本地文件** → 在 `.scratch/<feature-slug>/issues/<NN>-<slug>.md` 下为每个 ticket 写一个文件，按依赖顺序（阻塞者在前）从 `01` 开始编号。每个文件的 "被谁阻塞" 列出它所依赖的编号/标题。使用下面的单 ticket 文件模板：每个文件一个 ticket，绝不合并为一个文件。
- **真实的 issue tracker（GitHub、Linear 等）** → 按依赖顺序（阻塞者在前）为每个 ticket 发布一个 issue，这样每个 ticket 的阻塞边都能引用真实标识符。若平台支持原生阻塞关系就用它；否则把每个 ticket 的 "被谁阻塞" 设为阻塞它的 issues。如果来源是一个已有 issue，把每个 ticket 设为它的子 issue（参见 tracker 文档中的对应操作）。除非另有指示，打上 `ready-for-agent` triage 标签；这些 tickets 在构造上就是可供代理领取的。

沿着**前沿**推进：即所有阻塞项都已完成的任何 ticket。对于纯线性链条，也就是从上到下。

不要关闭或修改任何父 issue。

<local-ticket-template>

# <NN>: <Ticket 标题>

**要构建什么：** 这个 ticket 让哪些端到端行为工作起来，从用户的视角描述，而不是逐层的实现清单。

**被谁阻塞：** 阻塞此 ticket 的 tickets 的编号/标题，或 "无（可立即开始）"。

**状态：** ready-for-agent

- [ ] 验收标准 1
- [ ] 验收标准 2

</local-ticket-template>

<issue-template>

## 父 issue（可选）

父 issue 的标题，后跟它在 tracker 上的引用。

## 要构建什么

这个 ticket 让哪些端到端行为工作起来，从用户的视角描述，而不是逐层的实现清单。

## 验收标准

- [ ] 标准 1
- [ ] 标准 2

## 被谁阻塞

- 每个阻塞它的 ticket 的引用，或 "无（可立即开始）"。当阻塞关系设置为原生边时省略本节。

</issue-template>

无论哪种形式，都要避免写具体文件路径或代码片段：它们很快就会过时。例外情况：如果原型产出的某个片段能比文字更精确地表达某项决策（状态机、reducer、schema、类型形状），内联它并简要注明它来自原型。只保留富含决策信息的部分，而不是可运行的 demo，只要关键部分。
