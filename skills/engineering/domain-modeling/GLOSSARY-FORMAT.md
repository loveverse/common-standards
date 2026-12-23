# GLOSSARY.md 格式

## 结构

```md
# {Context Name}

{对这个上下文是什么以及为什么存在的一两句话描述。}

## Language

**Order**:
{对该术语的一两句话描述}
_Avoid_: Purchase, transaction

**Invoice**:
向 **Customer** 发送的、针对一笔 **Order** 的付款请求，在交付后发出。
_Avoid_: Bill, payment request

**Customer**:
下达 **Order** 的个人或组织。
_Avoid_: Client, buyer, account
```

## 规则

- **要有明确立场。** 当同一个概念存在多个词时，选出最好的那一个，并把其余列在 `_Avoid_` 下。
- **定义保持紧凑。** 最多一两句话。定义它 IS 什么，而不是它做什么。
- **在定义内部用粗体标出其他术语表中的术语。** 当某个定义提到另一个术语时，把它写成 `**Order**`，并让周围的句子说明两者如何关联。
- **只收录本项目上下文特有的术语。** 通用编程概念（超时、错误类型、工具模式）即使项目大量使用也不属于这里。添加术语之前先问：这是本上下文独有的概念，还是通用编程概念？只有前者才应收录。
- **当自然形成聚类时，把术语分组到小标题下。** 如果所有术语都属于同一个内聚的领域，平铺列表即可。

## 单上下文与多上下文仓库

**单上下文（大多数仓库）：** 仓库根目录下一个 `GLOSSARY.md`。

**多上下文：** 仓库根目录下的 `GLOSSARY-MAP.md` 列出各个上下文、它们的所在位置以及它们之间的关联：

```md
# Glossary Map

## Contexts

- [Ordering](./src/ordering/GLOSSARY.md): 接收并跟踪客户订单
- [Billing](./src/billing/GLOSSARY.md): 生成发票并处理付款
- [Fulfillment](./src/fulfillment/GLOSSARY.md): 管理仓库拣货与发货

## Relationships

- **Ordering → Fulfillment**: Ordering 发出 `OrderPlaced` 事件；Fulfillment 消费它们以开始拣货
- **Fulfillment → Billing**: Fulfillment 发出 `ShipmentDispatched` 事件；Billing 消费它们以生成发票
- **Ordering ↔ Billing**: 共享 `CustomerId` 和 `Money` 类型
```

技能会推断适用哪种结构：

- 如果存在 `GLOSSARY-MAP.md`，读取它以找到各个上下文
- 如果只存在根目录的 `GLOSSARY.md`，则为单上下文
- 如果两者都不存在，则在第一个术语敲定时按需惰性创建根目录的 `GLOSSARY.md`

当存在多个上下文时，推断当前话题与哪一个相关。如果不清楚，就问。
