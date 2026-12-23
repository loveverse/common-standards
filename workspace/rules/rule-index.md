# 规则索引 · <项目名>

> 用途：新会话/新成员按「角色 × 场景」快速定位规则与档案，避免全量读取。
> 规则正本唯一：`rules/`（常驻）与 `rules-stages/`（按阶段加载）；本文件只做映射，不复制内容。

## 一、常驻规则（rules/，所有会话生效）

| 文件 | 内容一句话 | 谁读 |
|:---|:---|:---|
| `rules/coding-standards.md` | 通用编码规范：质量门禁 / 状态机 / 接口校验 / 持久化与 DDL / 性能 / 日志脱敏 / 前后端一致 / 验证交付 / 代码卫生 | 全部（写代码必读） |
| `rules/doc-standards.md` | 文档与规则体系规范：规则分层 / AGENTS.md / SKILL.md / memory / 证据与脱敏 / 交付物 / 知识沉淀 / 治理 | 全部（写文档必读） |
| `rules/requirement-workflow.md` | 需求与开发门禁：头脑风暴提问 → Spec → Plan → 用户明确开发指令 → 实施；修改需求同样走门禁 | 全部（需求/修改需求/开发必读） |
| `rules/knowledge-base.md` | 项目知识库：按规模分层初始化/升级、填充、任务收口沉淀、索引重建与校验 | 全部（理解项目/沉淀知识必读） |

## 二、阶段规则（rules-stages/，按阶段加载）

| 文件 | 阶段 | 内容一句话 |
|:---|:---|:---|
| `<阶段名>.md` | 阶段 N | 挂靠时机 + 强制动作 + 失败处置 + 红线（按 `rules-stages/README.md` 模板新增） |

## 三、按角色最短路径

| 角色 | 常读 | 按需 | 常用技能 |
|:---|:---|:---|:---|
| **dev**（缺省） | `AGENTS.md` + `rules/rule-index.md` | 写代码→`coding-standards.md`；写文档→`doc-standards.md`；理解项目→`knowledge/README.md` + `rules/knowledge-base.md` | 上游技能：`ask-matt`、`setup-matt-pocock-skills`、`grill-with-docs`、`grill-me`、`grilling`、`to-spec`、`to-tickets`、`implement`、`implement-spec`、`tdd`、`code-review`、`diagnosing-bugs`、`domain-modeling`、`codebase-design`、`improve-codebase-architecture`、`prototype`、`research`、`pr`、`retro`、`writing-for-agents`、`triage`、`wayfinder`、`wizard`、`handoff`、`teach`、`to-questionnaire`、`wait-what` |
| **readonly** | 只读档规则（如有） | 只读能力白名单内的技能 | 只读技能白名单（按项目配置） |

## 四、场景速查

| 场景 | 去哪 |
|:---|:---|
| 新人入职/环境搭建/配置记忆文件 | `AGENTS.md` §3 → `setup.sh` / `setup.cmd`（可选「只安装技能和规则」/ 默认值 / 逐项填写） |
| 快速理解项目/初始化与沉淀知识库 | `knowledge/README.md` + `rules/knowledge-base.md` + `workspace/scripts/knowledge_base.py` |
| 写代码/改 SQL/出上线清单 | `rules/coding-standards.md` |
| 写 AGENTS/rules/SKILL/知识/交付物 | `writing-for-agents` + `rules/doc-standards.md` |
| 首次使用工程技能/配置 issue tracker、triage 标签、domain docs | 上游 `setup-matt-pocock-skills`（若根 `AGENTS.md` 是软链，先建项目级 `CLAUDE.md`） |
| 选技能/不知道下一步用哪个 | 上游 `ask-matt` |
| 提出需求/修改需求/头脑风暴/梳理需求 | 先读 `rules/requirement-workflow.md`：仓库内 `grill-with-docs`（无仓库 `grill-me`/`grilling`）提问澄清 → `to-spec` → `to-tickets`；未明确开发不得编码 |
| 术语冲突/领域模型/统一语言/ADR | `domain-modeling`（落点与知识库衔接 `rules/knowledge-base.md`） |
| 设计接口/深模块/架构审查/重构候选 | `codebase-design` + `improve-codebase-architecture` |
| 排查疑难缺陷/性能回归/偶现 bug | `diagnosing-bugs` |
| 做个原型验证状态模型或 UI 方案 | `prototype` |
| 调研/核实一手资料/技术选型 | `research` |
| 会话复盘/改进 AGENTS 与规则/优化代理环境 | `retro` |
| 写 PR/MR 描述 | `pr` |
| 生成/更新规格（spec） | 上游 `to-spec`（须先头脑风暴；先运行 `setup-matt-pocock-skills` 配置 tracker；宿主 IDE 命令仅用户明确偏好时可选） |
| 把需求拆成可验证任务与依赖 | 上游 `to-tickets`（tracer-bullet tickets + 阻塞边） |
| 明确说开发后：端到端实现（Spec → Plan 已确认 → 编码→测试→CR→交付） | 上游 `implement`（单 ticket）/ `implement-spec`（整 spec）；门禁见 `rules/requirement-workflow.md` |
| 写测试/TDD/红绿循环 | 上游 `tdd` |
| 审查分支/PR（双轴 Standards+Spec） | 上游 `code-review` |
| issue 分流/整理外部 issue 为可执行任务 | 上游 `triage` |
| 超大模糊需求/跨多会话规划 | 上游 `wayfinder` |
| 需要人操作的步骤生成交互式 bash 向导 | 上游 `wizard` |
| 会话交接/换模型或目录继续 | 上游 `handoff` |
| 多会话学习概念/生成待填问卷/没听懂重述 | 上游 `teach` / `to-questionnaire` / `wait-what` |
| 提交代码/生成 commit message | 按项目既有提交规范（见 `rules/coding-standards.md` §九） |
| 新增技能/扩展规则 | `AGENTS.md` §4 + `workspace/scripts/new_skill.py` |
| 环境/仓库/分支策略事实 | `.trae/project_memory.md`、`workspace/config/repos.yaml` |
