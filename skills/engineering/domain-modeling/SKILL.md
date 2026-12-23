---
name: domain-modeling
description: "构建并打磨项目的领域模型。适用于讨论代码库术语、编写或编辑 GLOSSARY.md，或记录、编辑 ADR 时。"
---

# 领域建模

在设计过程中主动构建并打磨项目的领域模型。这是一项*主动的*纪律：质疑术语、发明边界场景，并在术语和决策一旦成型的瞬间就把它们写进术语表和决策记录。（仅仅为了查词汇而*阅读* `GLOSSARY.md` 不属于本技能：那是任何技能都能做的一行习惯。本技能用于当你正在改变模型时，而不只是消费它。）

## 文件结构

大多数仓库只有一个 [有界上下文（bounded context）](https://martinfowler.com/bliki/BoundedContext.html)，即在 DDD 意义上：

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

如果根目录存在 `GLOSSARY-MAP.md`，说明仓库有多个上下文。该映射指向每个上下文所在的位置：

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

按需惰性创建文件：只有确实有东西要写时才创建。如果没有 `GLOSSARY.md`，就在第一个术语敲定时创建它。如果没有 `docs/adr/`，就在需要第一份 ADR 时创建它。

## 会话过程中

### 对照术语表提出质疑

当用户使用的术语与 `GLOSSARY.md` 中已有的语言冲突时，立即指出来。“你的术语表把 'cancellation' 定义为 X，但你似乎指的是 Y。到底是哪一个？”

### 打磨模糊的语言

当用户使用含糊或含义过载的术语时，提议一个精确的规范术语。“你说的是 'account'：你指的是 Customer 还是 User？这是两个不同的东西。”

### 讨论具体场景

当讨论领域关系时，用具体场景对它们进行压力测试。发明一些能探查边界情形的场景，迫使用户对概念之间的边界保持精确。

### 与代码交叉核对

当用户陈述某件事的工作方式时，检查代码是否一致。如果发现矛盾，就把它摆出来：“你的代码取消的是整个 Orders，但你刚才说可以部分取消。哪个是对的？”

### 即时更新 GLOSSARY.md

当某个术语敲定时，就在原地更新 `GLOSSARY.md`。不要攒着批量处理：发生了什么就捕获什么。使用 [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md) 中的格式。

`GLOSSARY.md` 应完全不含实现细节。不要把 `GLOSSARY.md` 当作规范、草稿本或实现决策的存放处。它只是术语表，仅此而已。

### 谨慎提出 ADR

只有当以下三条全部成立时，才提议创建 ADR：

1. **难以逆转**：以后改变主意的代价是显著的
2. **缺少背景时会令人意外**：未来的读者会问“他们为什么这样做？”
3. **真实权衡的结果**：确实存在真正的备选方案，而你出于具体原因选了其中一个

如果三条中缺少任何一条，就跳过 ADR。使用 [ADR-FORMAT.md](./ADR-FORMAT.md) 中的格式。
