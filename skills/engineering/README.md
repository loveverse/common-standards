# Engineering

我日常用于代码工作的技能。

## 用户调用

仅在你手动输入时可达（Claude Code：`disable-model-invocation: true`；Codex：`agents/openai.yaml` 中的 `policy.allow_implicit_invocation: false`）。

- **[ask-matt](./ask-matt/SKILL.md)**: 询问哪个技能或流程适合你当前的场景。本仓库用户调用型技能的路由入口。
- **[grill-with-docs](./grill-with-docs/SKILL.md)**: 持续追问的访谈会话，同时构建项目的领域模型，打磨术语并即时更新 `GLOSSARY.md` 与 ADR。
- **[triage](./triage/SKILL.md)**: 让 issue 流经 triage 角色状态机。
- **[improve-codebase-architecture](./improve-codebase-architecture/SKILL.md)**: 扫描代码库中的深化机会，以可视化 HTML 报告呈现，再对选中的方案进行追问打磨。
- **[setup-matt-pocock-skills](./setup-matt-pocock-skills/SKILL.md)**: 为仓库配置工程技能（issue tracker、triage 标签、领域文档布局）。每个仓库运行一次。
- **[to-spec](./to-spec/SKILL.md)**: 把当前对话整理成 spec 并发布到 issue tracker。
- **[to-tickets](./to-tickets/SKILL.md)**: 把任意计划、spec 或对话拆成一组 tracer-bullet tickets，每个声明其阻塞边，既可以是本地文件中的文本，也可以是真实 tracker 上的原生阻塞链接。
- **[implement](./implement/SKILL.md)**: 按 spec 或一组 tickets 实施工作，在预先约定的 seam 上驱动 `/tdd`，提交前以 `/code-review` 收尾。
- **[implement-spec](./implement-spec/SKILL.md)**: 在单条集成分支上实现整份 spec。将 tickets 视为任务图，在就绪 frontier 上并行运行实施子代理以最大化并发，最后以 `/code-review` 收尾。
- **[wayfinder](./wayfinder/SKILL.md)**: 把超大块工作（超过单个代理会话的承载量）规划为 issue tracker 上的共享决策票地图，逐项解决，直到通往目的地的路径清晰。
- **[retro](./retro/SKILL.md)**: 会话结束后，就改进编码代理环境（导航、自动检查、编码规范、引导文件、工具链）提出建议，按严重程度排序。

## 模型调用

模型或用户可达（丰富的触发措辞，方便模型主动选用）。

- **[prototype](./prototype/SKILL.md)**: 构建一次性原型回答设计问题：用于状态/逻辑的单个可分享 HTML 文件，或若干可切换的 UI 变体。

- **[diagnosing-bugs](./diagnosing-bugs/SKILL.md)**: 针对疑难缺陷与性能回退的规范化诊断循环：建立在此缺陷上会变红的反馈回路 → 最小化 → 假设 → 插桩 → 修复 → 回归测试。
- **[research](./research/SKILL.md)**: 基于高可信度一手资料调研问题，并将结论保存为仓库中带引用的 Markdown 文件，以后台代理方式运行。
- **[tdd](./tdd/SKILL.md)**: 测试驱动开发，采用红-绿-重构循环。每次构建一个垂直切片来开发功能或修复缺陷。
- **[domain-modeling](./domain-modeling/SKILL.md)**: 通过质疑术语、用场景压力测试并即时更新 `GLOSSARY.md` 与 ADR，主动构建并打磨项目的领域模型。
- **[codebase-design](./codebase-design/SKILL.md)**: 设计深模块的共享纪律与词汇：小接口、干净的 seam、可通过接口测试。
- **[code-review](./code-review/SKILL.md)**: 从固定基点起对 diff 做双轴审查：**Standards**（是否遵循仓库编码规范，外加 Fowler 坏味道基线？）与 **Spec**（是否忠实实现原始 issue/spec？），由并行子代理执行。
- **[pr](./pr/SKILL.md)**: PR 正文应具备的形态：用最小可视化摘要讲清改动，提供改动生效的前后证据，并给出合并风险判断（单向门或双向门，以及影响范围）。
- **[wizard](./wizard/SKILL.md)**: 生成交互式 bash 向导，引导人完成只有人才能执行的步骤：配置基础设施、设置凭据或 CI secrets、操作不熟悉的第三方控制台，或执行一次性迁移或切换。
