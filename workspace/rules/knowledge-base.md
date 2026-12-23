# 项目知识库规则（随项目规模分层沉淀）

> 适用范围：项目理解、知识库初始化/升级、任务收口沉淀踩坑与决策、知识库校验。
> 定位：定义 `knowledge/` 的布局、索引、沉淀标准与校验口径；布局与阈值正本在 `<配置仓库>/workspace/scripts/knowledge_base.py`。
> 优先级：项目/阶段红线 > 本规则 > 单次任务默认做法。

## 一、定位与边界

- 为每个项目建立并持续维护**随项目规模自适应**的知识库，让 AI 不必每次从零读代码：
  - **理解项目**：新人/新会话快速获取项目地图、架构、模块边界、术语、常用命令与踩坑。
  - **沉淀知识**：开发、排查、评审中产生的可复用结论落档，避免重复踩坑。
  - **随规模演进**：脚本按仓库数/源码文件数/代码行数检测 `small / medium / large`，可重复运行 `init` 自动升级布局，不覆盖已有内容。
  - **正本唯一**：知识库位于工作区根 `knowledge/`，入口 `knowledge/README.md`；过程流水账、凭据、无证据猜测不收录。
- 术语与 ADR 的主动打磨走 `domain-modeling` 技能；模块/接口设计与架构评审走 `codebase-design` 技能；本规则负责知识库的布局、索引、沉淀、校验与规模升级，不重复定义术语/ADR 与设计词汇规则。

## 二、前置依赖（按需读取，勿凭记忆硬编码）

| 资源 | 位置 | 说明 |
|:---|:---|:---|
| 项目事实与凭据 | `.trae/project_memory.md` | 项目名、仓库清单、技术栈、分支策略 |
| 编码规范 | `.trae/rules/coding-standards.md` | 写代码/验证结论的口径 |
| 文档与知识规范 | `.trae/rules/doc-standards.md` §八 | 收录标准、frontmatter、两级落点 |
| 领域建模技能 | `.trae/skills/domain-modeling/SKILL.md` | 术语挑战/收敛、GLOSSARY 与 ADR 规则、即时落档 |
| 代码库设计技能 | `.trae/skills/codebase-design/SKILL.md` | 深模块词汇、架构深化候选与设计评审 |
| 分层脚本 | `<配置仓库>/workspace/scripts/knowledge_base.py` | `detect / init / index / check` |
| 业务仓库 | 工作区 `repos/` 或工作区根 | 知识内容的事实来源 |

## 三、分层布局（由脚本自动检测）

| 层级 | 判定阈值（脚本口径） | 目录结构 |
|:---|:---|:---|
| `small` 小型项目 | ≤1 个仓库 且 源码文件 ≤300 且 代码行 ≤3 万 | `README.md`、`project.md`、`notes/` |
| `medium` 中型项目 | ≤5 个仓库 且 源码文件 ≤3000 且 代码行 ≤30 万 | `README.md`、`project/{overview,architecture,conventions,domain}.md`、`troubleshooting/`、`decisions/` |
| `large` 大型/多仓项目 | 超出以上阈值 | `README.md`、`global/{overview,architecture,conventions,domain}.md`、`repos/<仓库>/{README,troubleshooting}.md`、`troubleshooting/`、`decisions/` |

> 阈值与布局正本在 `workspace/scripts/knowledge_base.py`；本文只做说明，调整阈值改脚本一处生效。

## 四、输出位置

| 输出 | 位置 |
|:---|:---|
| 知识库布局与状态 | `knowledge/` + `knowledge/knowledge.json` |
| 知识索引 | `knowledge/README.md`（索引标记区间自动生成） |
| 知识条目 | `knowledge/` 下按层级/类型落点 |
| 校验结果 | 命令输出与退出码（0 通过 / 2 阻断） |

## 五、流程

### Phase 1：检测与初始化/升级

1. 检测项目规模并输出判定依据：

```bash
python <配置仓库>/workspace/scripts/knowledge_base.py detect --workspace <工作区根>
```

2. 初始化（幂等，不覆盖已有文件；项目变大后重跑会自动补建布局）：

```bash
python <配置仓库>/workspace/scripts/knowledge_base.py init --workspace <工作区根>
# 需要强制层级时追加：--tier small|medium|large
```

3. 查看输出：确认层级、判定依据、新建/保留文件列表；若层级升级，补建新目录后把旧内容按需迁移/引用，不删除历史。

### Phase 2：填充与刷新知识（理解项目）

1. 先读 `knowledge/README.md` 索引，已存在文档不重复创建、不覆盖人工内容，按增量更新。
2. 按层级填写对应文档，事实必须来自代码/配置/接口实测，硬结论标注证据（如 `[已证实-代码:模块/文件]` / `[已证实-接口:路径@环境]`）；未核实写 `【待补充：...】`，禁止脑补。
3. 各文档最小内容要求：
   - **overview / project**：项目职责、仓库地图、技术栈、关键入口、构建/运行/测试命令；
   - **architecture**：系统架构、模块边界与职责、调用链路、外部依赖、关键数据表/接口指针；
   - **conventions**：项目特有的工程约定（通用编码规范只写引用 `.trae/rules/coding-standards.md`，不复制正文）；
   - **domain**：领域概念/术语表、核心状态机、枚举与口径、常见业务规则；
   - **repos/<仓库>**（large）：该仓职责、目录地图、核心模块、关键接口/表、常用命令、排障入口。
4. 扫描大仓库用定向检索（入口文件、模块目录、配置、已有文档），避免全量读完所有源码。
5. 填充后重建索引并校验：

```bash
python <配置仓库>/workspace/scripts/knowledge_base.py index --workspace <工作区根>
python <配置仓库>/workspace/scripts/knowledge_base.py check --workspace <工作区根>
# 要求无待补充时加 --strict
```

### Phase 3：随任务沉淀（开发/排查/评审收口）

任务完成后检查是否产生可复用知识，满足四条才收录：**有证据链、可复用、有结论、已复核**。不满足则只留在回复中，不落档。

| 类型 | 落点（按层级） | 适用内容 |
|:---|:---|:---|
| 踩坑/排查 | small→`notes/`；其余→`troubleshooting/`（大仓可放 `repos/<仓库>/troubleshooting.md`） | 现象、根因、处理、复现验证 |
| 架构/业务决策 | `decisions/`（small 可放 `notes/`） | 背景、选项、决策、影响与到期复盘条件 |
| 业务口径 | small→`notes/`；medium→`project/domain.md` 或独立条目；large→`global/domain.md` 或仓库目录 | 术语、状态机、枚举、规则口径（按 `domain-modeling` 打磨与落档） |
| 模块/架构认知 | 对应 overview/architecture/repos 文档 | 新增模块、依赖变化、关键入口；设计评审走 `codebase-design` |

条目模板（frontmatter 对齐 `rules/doc-standards.md` §八）：

```markdown
---
topic: <主题>
type: troubleshooting | decision | domain | note
times: 1
first_seen: <YYYY-MM-DD>
last_seen: <YYYY-MM-DD>
archived: false
---

# <主题>

## 现象 / 背景
## 根因 / 决策
（附证据：`[已证实-代码:...]` / `[已证实-DB:表@环境]` / `[已证实-接口:...]`）
## 处理方式 / 结论
## 复现与验证
## 关联
```

规则：

1. 同一主题先检索/更新原文件，不新建重复主题；再次命中更新 `times`、`last_seen`，被推翻时改原文并注明修订依据。
2. 写完后运行 `index` 重建索引，再 `check` 校验。
3. 团队归档走配置仓库分支 + MR 评审；本机草稿 `archived: false`，归档后置 `true`。

### Phase 4：AI 快速理解项目的阅读顺序

新任务需要理解项目时，不要全量扫知识库，按此顺序按需读取：

1. `knowledge/README.md`（索引与阅读顺序）；
2. 概览 / 架构文档（`project.md` 或 `project/overview.md` + `architecture.md` 或 `global/*`）；
3. 目标仓库/模块文档（large：`repos/<仓库>/README.md`）；
4. 相关 `troubleshooting/`、`decisions/`、业务域条目（按关键词/模块检索）。

## 六、自检

- [ ] 层级与项目规模匹配，`init` 幂等且未覆盖已有内容
- [ ] 所有定论有证据标注；未核实项保留 `【待补充】` 并标注待确认
- [ ] 新增/修改条目后已运行 `index`，`check` 通过（或说明待补充项）
- [ ] 条目满足四条收录标准，无过程流水账
- [ ] 无凭据、Token、生产数据、本机绝对路径

## 七、红线

- 凭据、Token、连接串、生产数据不写入知识库或回复；知识内容脱敏。
- 不把推测/未复核结论写成事实；无证据不落档。
- 不复制其他规则正本制造多份口径；通用规范只写引用。
- 不借知识库任务修改业务代码；范围外问题只登记。
- 不静默跳过缺失布局或索引不同步；校验失败先修复再声明完成。
