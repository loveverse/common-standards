# AGENTS.md · <项目名> AI 工作区入口

> 本文件是工作区入口正本，位于配置仓库 `workspace/AGENTS.md`。
> 外部工作区根 `AGENTS.md` 链接到本文件；工作区根就是本配置仓库时，保留仓库自身 `AGENTS.md`，本文件同时链接为 `.trae/AGENTS.md`。
> 修改请改本文件，不要直接编辑链接副本。

## 0. 会话必做（最高优先级，先于一切业务动作）

- 先读 `.trae/project_memory.md` 确认「角色档位」与项目事实；若 `knowledge/README.md` 存在，先读索引快速理解项目（按需读架构/模块/术语/踩坑）。缺失字段不脑补，按 §3 初始化流程补齐。
- 需求与开发门禁：提出需求、修改需求或要求开发时，按 `rules/requirement-workflow.md` 执行：仓库内先用上游 `grill-with-docs`（无仓库 `grill-me` / `grilling`）多维度头脑风暴并提问澄清，联动 `domain-modeling` → **使用上游 `to-spec`** 生成/更新 Spec → **使用上游 `to-tickets`** 生成 Plan 并确认 → 仅当用户明确说“开始开发/实现/执行计划”后才用上游 `implement` / `implement-spec` 实施（`tdd` 测试、`code-review` 审查，按项目规范提交）。工程技能首次使用前先运行上游 `setup-matt-pocock-skills` 配置项目级 tracker / domain docs。禁止跳过头脑风暴直接生成文档、禁止未明确开发就改业务代码、禁止修改需求直接开发。
- 角色档位：`dev`（缺省，加载本文件与 `.trae/rules/` 全量规则）/ `readonly`（只读问答，禁改代码、数据、配置）。
- 初始化未完成（`.trae/project_memory.md` 缺失或仍有 `【待填写】`，且未记录「只安装技能和规则」）时，先向用户说明并按 §3 选择初始化方式执行。

## 1. 工作区地图

```
<工作区根>/
├── AGENTS.md                        # 外部工作区：链接到配置仓库 workspace/AGENTS.md；配置仓库自身：保留仓库贡献指南
├── skills/                          # 技能正本：engineering（20）+ productivity（7），全部挂载到 .trae/skills
├── workspace/                       # 工作区配置包（正本）
│   ├── AGENTS.md                    # 本文件
│   ├── config/                      # project_memory.template.md、repos.yaml
│   ├── rules/                       # 常驻规则：coding-standards / doc-standards / requirement-workflow / knowledge-base / rule-index
│   ├── rules-stages/                # 按阶段加载的规则（可选，进阶段再读）
│   └── scripts/                     # required_skills.json / bootstrap_skills.py / verify_workspace.py / knowledge_base.py / new_skill.py
├── repos/                           # 业务仓库（按项目实际，可平铺）
├── knowledge/                       # 项目知识库（按项目规模分层，入口 knowledge/README.md）
└── .trae/
    ├── rules        -> 链接 <配置仓库>/workspace/rules
    ├── rules-stages -> 链接 <配置仓库>/workspace/rules-stages
    ├── skills/                      # 每个技能一个链接，指向 <配置仓库>/skills/<bucket>/<name>
    ├── AGENTS.md    -> 链接 <配置仓库>/workspace/AGENTS.md
    └── project_memory.md            # 本机私有：项目事实与凭据（不提交）
```

## 2. 知识体系导航

| 需要什么 | 去哪读 |
|:---|:---|
| 项目事实/环境/凭据约定 | `.trae/project_memory.md`（读取优先级：触发文本 > memory > 弹窗收集） |
| 快速理解项目（地图/架构/模块/术语/踩坑/决策） | `knowledge/README.md`（索引）→ `rules/knowledge-base.md` |
| 需求与开发门禁（头脑风暴→Spec→Plan→明确开发→实施） | `rules/requirement-workflow.md` |
| 需求澄清与设计（头脑风暴/术语建模/深模块设计/架构巡检） | `.trae/skills/grill-with-docs/`、`.trae/skills/grill-me/`、`.trae/skills/grilling/`、`.trae/skills/domain-modeling/`、`.trae/skills/codebase-design/`、`.trae/skills/improve-codebase-architecture/` |
| 开发主链路（需求→Spec→Tickets→实现→TDD→CR→PR） | `.trae/skills/grill-with-docs/`、`.trae/skills/to-spec/`、`.trae/skills/to-tickets/`、`.trae/skills/implement/`、`.trae/skills/implement-spec/`、`.trae/skills/tdd/`、`.trae/skills/code-review/`、`.trae/skills/pr/` |
| 仓库级工程技能配置（issue tracker/triage/domain docs） | `.trae/skills/setup-matt-pocock-skills/`（首次使用工程技能前运行） |
| 写作规范（AGENTS/SKILL/rules） | `.trae/skills/writing-for-agents/` + `rules/doc-standards.md` |
| 排障/原型/调研/复盘 | `.trae/skills/diagnosing-bugs/`、`.trae/skills/prototype/`、`.trae/skills/research/`、`.trae/skills/retro/` |
| 编码规范（质量门禁/DDL/性能/日志/交付） | `rules/coding-standards.md` |
| 文档与规则体系规范 | `rules/doc-standards.md` |
| 项目知识库（分层/初始化/沉淀/校验） | `rules/knowledge-base.md` + `<配置仓库>/workspace/scripts/knowledge_base.py` |
| 规则按角色×场景导航 | `rules/rule-index.md` |
| 各技能职责与触发词 | `.trae/skills/<技能名>/SKILL.md` |
| 工作区初始化正本 | 本文件 §3 |

## 3. 初始化（两步）

### 3.1 一键挂载

```bash
bash setup.sh          # macOS / Linux
setup.cmd              # Windows
```

脚本会挂载 `.trae/rules`、`.trae/rules-stages`、`.trae/skills`（每个上游技能单独链接）、`.trae/AGENTS.md`（外部工作区还会挂载根 `AGENTS.md`），并从 `workspace/config/project_memory.template.md` 生成 `.trae/project_memory.md`，最后执行双重验收（技能在岗 + 工作区完整性）。
配置仓库不在工作区根时用参数指定：`bash <配置仓库>/setup.sh --workspace <工作区根>`（Windows：`<配置仓库>\setup.cmd <工作区根>`）；只读自检加 `--check`。

### 3.2 初始化方式选择（先问用户）

用 AskUserQuestion 询问本次如何处理项目字段，固定包含三个选项：

| 选项 | 适用场景 | 行为 |
|:---|:---|:---|
| **只安装技能和规则** | 新建项目 / 暂不需要项目事实 | 不收集字段；不做严格字段复检；不初始化知识库；保留 `.trae/project_memory.md` 占位符；仅运行 `bootstrap_skills.py --verify`；在 `.trae/project_memory.md` 顶部记录 `- 初始化方式：只安装技能和规则（字段暂未填写）`，避免后续重复追问 |
| **用默认值完成初始化** | 想先跑起来、字段大多未定 | 项目名取工作区目录名；未定字段写「暂不确定」（不编造凭据）；写回后执行 3.3 严格复检、3.4 双重验收、3.5 知识库初始化 |
| **填写项目信息** | 存量项目 / 需要补全事实 | 逐项收集 `【待填写】` 字段、写回复检、双重验收并初始化知识库 |

填写项目信息时：先扫后问，已有真实值不重复收集；一题一主题，题干写清用途与获取方式；每题收完立即写回本机 `.trae/project_memory.md`，禁止写入模板或仓库文件；密码、Token 不在回复、日志、文档中复述。

### 3.3 写回与复检（填写项目信息 / 默认值模式）

```bash
python <配置仓库>/workspace/scripts/verify_workspace.py --workspace <工作区根> --strict
```

退出码 2 表示仍有残留占位符或挂载问题，按输出补齐后重跑，直到通过。

### 3.4 双重验收（全过才算初始化完成）

```bash
python <配置仓库>/workspace/scripts/bootstrap_skills.py --verify --workspace <工作区根>
python <配置仓库>/workspace/scripts/verify_workspace.py --workspace <工作区根> --strict
```

选择「只安装技能和规则」时不执行 `--strict` 复检，仅执行技能在岗校验。

### 3.5 初始化项目知识库（随项目规模分层）

```bash
python <配置仓库>/workspace/scripts/knowledge_base.py init --workspace <工作区根>
python <配置仓库>/workspace/scripts/knowledge_base.py check --workspace <工作区根>
```

按 `rules/knowledge-base.md` 补全概览文档的最小内容；无法从代码确认的项保留 `【待补充：...】`。选择「只安装技能和规则」时不执行本步，后续可随时手动初始化。

## 4. 扩展方式

| 想加什么 | 怎么做 | 能否立即生效 |
|:---|:---|:---|
| 新技能 | `python <配置仓库>/workspace/scripts/new_skill.py <name> --description "做什么 + 触发词"` | 是（写入 `skills/engineering/<name>` 并登记清单，重跑 setup 挂载；同时按仓库约定补 README、`ask-matt`） |
| 知识库检测/初始化/校验 | `python <配置仓库>/workspace/scripts/knowledge_base.py detect / init / index / check --workspace <工作区根>` | 是（项目知识库随规模分层升级） |
| 新常驻规则 | 在 `workspace/rules/` 新建 md，并在 `rules/rule-index.md` 登记一行 | 是（`.trae/rules` 整包挂载） |
| 新阶段规则 | 在 `workspace/rules-stages/` 新建 md，按模板写挂靠阶段与红线 | 是（`.trae/rules-stages` 整包挂载） |
| 技能市场安装 | 将技能目录放入对应 bucket，在 `required_skills.json` 登记 | 是，重跑 setup 复核 `bootstrap_skills.py --verify` |

## 5. 红线

1. **凭据分级**：公共信息可写配置仓库模板；个人凭据只写本机 `.trae/project_memory.md`；会话、文档、提交一律脱敏。
2. **软链只读**：`.trae/rules`、`.trae/rules-stages`、`.trae/skills` 下的链接，一切修改回到配置仓库正本。
3. **生产只读**：生产数据/配置/发布由人执行，AI 只准备命令与校验步骤。
4. **正本唯一**：同一规则/流程只在一处定义，其他位置引用不复制。
5. **业务仓库不带 AI 配置**：业务仓库不提交 `.trae`、配置软链与个人记忆文件。
6. **变更走评审**：配置仓库保护分支禁止直推，改动走短命分支 + MR（见下节）。

## 6. 配置仓库自身 Git 规范

- 保护分支（如 `main` / `master`）禁止直推；从最新保护分支拉短命分支：`feature-YYYYMMDD-<主题>`。
- 改动当天提 MR 合入，避免本地链接与团队配置静默漂移。
- 链接下的本地 checkout 即实时生效，提交前自查 `git status` 与敏感信息。
- 评审侧重点：规则/入口/模板审内容正确性；技能审来源与版本；生成产物看 diff 概貌。
