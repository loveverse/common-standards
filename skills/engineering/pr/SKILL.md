---
name: pr
description: "适用于编写 PR 描述时。"
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

编写 PR 正文时使用以下模板：

```markdown
## 摘要

<图示、diff 草图或目录树>

## 证据

- **改动前：** <截图/输出/失败的测试运行>
  **改动后：** <截图/输出/通过的测试运行>

## 合并风险

**门：** <单向或双向>

<可选：描述>

**影响范围：** <一词描述>

<可选：合并可能带来的后果>
```

## 章节

跳过所有开场白，保持叙述简短。使用 `GLOSSARY.md` 中用户的领域语言。

### 摘要

选择能讲清关键点的最小视图。

- 用伪代码展示逻辑或算法：

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

- 用调用树展示运行时控制流：

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

- 用组件树展示 UI 结构，包括重要的状态与模块边界：

```text
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

- 用浅层文件树展示文件职责或大范围重构：

```text
src/
├── commands/       # 解析用户操作
├── sessions/       # 持有会话状态
└── transport/      # 发送 API 请求
```

- 用 Mermaid 展示组件交互、控制流或数据流：

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Daemon
    User->>UI: choose command
    UI->>Daemon: send expanded prompt
    Daemon-->>UI: stream result
```

- 当重点是改动了什么且周边结构已存在时，使用 `diff`。让 diff 的形状与主题匹配。

对于组件改动：

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

对于文件布局改动：

```diff
 src/
 ├── commands/
+│   └── show-me.ts       # 展开 slash 命令
 ├── sessions/
-└── transport.ts
+└── transport/
+    ├── client.ts
+    └── stream.ts
```

对于调用树或调用栈改动：

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
-  navigateToSession
+  navigateToSession
+    subscribeToEvents
```

对于状态或控制流改动：

```diff
 on(save)
-  write content
+  if content is unchanged
+    return cached result
+  write new content
+  invalidate cache
```

- 当大部分内容都是新的、省略上下文会掩盖归属或顺序，或用户需要一个可复制的目标形态时，展示完整代码块：

```ts
function expandSkill(command: string): string {
  const skillName = command.slice(1);
  return `use the ${skillName} skill`;
}
```

#### 指导原则

将每个可视化内容放在它支撑的简短文字旁边。只保留回答用户当前问题或给出解决当前讨论点的选项所需的调用、文件、props、状态与边界。

你可以只用其中一种，也可以用几种，但不太可能全部用上。请自行判断，不要让用户不堪重负。

### 证据

证明改动有效的具体证据。展示改动前与改动后。

截图属于 S 级：当环境已为此做好准备且改动是视觉层面时使用。

基于执行的证据属于 A 级。测试结果、控制台输出。用伪代码展示现在失败与通过的精确测试。

### 合并风险

描述它是单向门还是双向门。你可以退回双向门，但不能退回单向门。回滚成本低的 PR 风险更低。涉及破坏性操作或难以逆转决策的改动就是单向门。

影响范围（blast radius）是此 PR 引入的改动可能造成的影响或波及范围。考虑所有可能性。例如布局偏移、破坏下游使用方、移动端响应式等。
