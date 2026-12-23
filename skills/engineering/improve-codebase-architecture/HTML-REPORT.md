# HTML 报告格式

架构评审渲染为操作系统临时目录中的单个自包含 HTML 文件。Tailwind 和 Mermaid 都来自 CDN。Mermaid 能可靠处理图形化图示；手工构建的 div 和内联 SVG 则处理更有编辑感的视觉（体量图、剖面图）。两者混用：不要什么都依赖 Mermaid，否则会显得千篇一律。

## 骨架

```html
<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8" />
    <title>架构评审：{{repo name}}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script type="module">
      import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
      mermaid.initialize({ startOnLoad: true, theme: "neutral", securityLevel: "loose" });
    </script>
    <style>
      /* 针对 Tailwind 难以干净表达的内容做少量自定义：
         虚线接缝、手绘感箭头等 */
      .seam { stroke-dasharray: 4 4; }
      .leak { stroke: #dc2626; }
      .deep { background: linear-gradient(135deg, #0f172a, #1e293b); }
    </style>
  </head>
  <body class="bg-stone-50 text-slate-900 font-sans">
    <main class="max-w-5xl mx-auto px-6 py-12 space-y-12">
      <header>...</header>
      <section id="candidates" class="space-y-10">...</section>
      <section id="top-recommendation">...</section>
    </main>
  </body>
</html>
```

## 页头

仓库名、日期，以及一份紧凑的图例：实线方框 = 模块，虚线 = 接缝，红色箭头 = 泄漏，深色粗框方框 = 深模块。不要引言段落，直接进入候选方案。

## 候选卡片

图示承担主要表达。文字要稀疏、平实，使用词汇表术语（来自 `codebase-design` 技能），不加修饰。

每个候选方案是一个 `<article>`：

- **标题**：简短，点明深化内容（例如 "收拢 Order 接入流水线"）。
- **徽章行**：推荐强度（`Strong` = emerald，`Worth exploring` = amber，`Speculative` = slate），外加依赖类别标签（`in-process`、`local-substitutable`、`ports & adapters`、`mock`）。
- **文件**：等宽列表，`font-mono text-sm`。
- **改前 / 改后图示**：核心部分。两列并排。见下文模式。
- **问题**：一句话。痛在哪里。
- **方案**：一句话。改什么。
- **收益**：要点列表，每条约 ≤6 个词。例如 "Tests hit one interface"、"Pricing logic stops leaking"、"Delete 4 shallow wrappers"。
- **ADR 提示**（如适用）：琥珀色底框中一行文字。

不要成段的解释。如果图示需要一段文字才能看懂，就重画图示。

## 图示模式

选择适合该候选方案的模式。混合使用。不要所有图示长一个样，多样性本身就是要点之一。

### Mermaid 图（依赖 / 调用流的主力）

当要点是“X 调用 Y，Y 调用 Z，看看这一团乱”时，用 Mermaid `flowchart` 或 `graph`。把它包进 Tailwind 风格的卡片，避免显得突兀。用 classDef 给泄漏边染红、给深模块染深色。时序图很适合表达“改前：6 次往返；改后：1 次”。

```html
<div class="rounded-lg border border-slate-200 bg-white p-4">
  <pre class="mermaid">
    flowchart LR
      A[OrderHandler] --> B[OrderValidator]
      B --> C[OrderRepo]
      C -.leak.-> D[PricingClient]
      classDef leak stroke:#dc2626,stroke-width:2px;
      class C,D leak
  </pre>
</div>
```

### 手工方框与箭头（当 Mermaid 的布局与你作对时）

模块用带边框和标签的 `<div>` 表示。箭头用绝对定位在相对容器上的内联 SVG `<line>` 或 `<path>`。当你希望“改后”图示看起来像一个粗边框深模块、内部灰显时，用这种方式，因为 Mermaid 画不出合适的权重。

### 剖面图（适合层次化的浅薄）

堆叠水平色带（`h-12 border-l-4`）来展示调用穿过的各层。改前：6 层薄片，每层什么也没做。改后：1 条厚色带，标注合并后的职责。

### 体量图（适合“接口和实现一样宽”）

每个模块两个矩形：一个代表接口表面积，一个代表实现。改前：接口矩形几乎和实现矩形一样高（浅）。改后：接口矩形很矮，实现矩形很高（深）。

### 调用图折叠

改前：函数调用树渲染成嵌套方框。改后：同一棵树折叠成一个方框，现在成为内部的调用在框内淡显。

## 样式指引

- 偏编辑风，不要企业仪表盘风。留白要充裕。标题可选衬线体（`font-serif` 与 stone/slate 搭配很好）。
- 色彩要克制：一个强调色（emerald 或 indigo），加上红色表示泄漏、琥珀色表示警告。
- 图示高度保持 ~320px，让改前/改后并排无需滚动就能舒适摆放。
- 图示内的模块标签使用 `text-xs uppercase tracking-wider`，让它们读起来像示意图，而不是 UI。
- 唯一的脚本是 Tailwind CDN 和 Mermaid ESM 导入。报告其余部分都是静态的：没有应用代码，除 Mermaid 自身渲染外没有交互。

## 首选推荐小节

一张更大的卡片。候选方案名、一句原因、指向其卡片的锚点链接。仅此而已。

## 语气

平实的语言，简洁，但架构名词与动词直接来自 `codebase-design` 技能。简洁不是漂移的借口。

**必须精确使用：** module、interface、implementation、depth、deep、shallow、seam、adapter、leverage、locality。

**绝不替换为：** component、service、unit（代替 module）· API、signature（代替 interface）· boundary（代替 seam）· layer、wrapper（当你意指 module 时）。

**符合这种风格的表述：**

- "Order 接入模块很浅：接口几乎和实现一样复杂。"
- "计价逻辑跨过 seam 泄漏了出去。"
- "深化：一个接口，一个测试入口。"
- "两个适配器足以证明需要这个 seam：生产用 HTTP，测试用内存实现。"

**收益要点**用词汇表术语写出收益：*"locality：缺陷集中在一个模块内"*、*"leverage：一个接口，N 个调用点"*、*"接口缩小，实现吸收包装层"*。不要写 *"更易维护"* 或 *"代码更整洁"*，因为这些词不在词汇表中，也不值得占据位置。

不要模棱两可，不要清嗓子，不要“值得一提的是……”。如果一句话可以变成要点，就把它做成要点。如果一个要点可以删，就删掉。如果某个词不在 `codebase-design` 词汇表中，先找一个在词表中的，再去发明新词。
