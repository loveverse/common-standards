# Skills（TRAE 工作区配置包）

一套可直接被 TRAE 使用的工作区配置：27 个工程与生产力技能 + 规则 + 项目记忆模板 + 项目知识库脚本。下载后一条命令即可把技能挂载到 `.trae/skills`，按需初始化项目字段并随项目规模沉淀知识库。

## 目录结构

```
skills/
├── skills/                     # 技能正本（bucket 布局）
│   ├── engineering/            # 工程技能 20 个
│   └── productivity/           # 生产力技能 7 个
├── workspace/                  # TRAE 工作区配置包
│   ├── AGENTS.md               # 工作区入口与初始化流程正本
│   ├── config/                 # 项目记忆模板、仓库清单模板
│   ├── rules/                  # 编码规范、文档规范、需求门禁、知识库规则、规则索引
│   ├── rules-stages/           # 按阶段加载的规则模板
│   └── scripts/                # 挂载校验、工作区校验、知识库、新增技能脚本
├── knowledge/                  # 项目知识库（初始化后生成的骨架）
├── setup.cmd                   # Windows 一键挂载
├── setup.sh                    # macOS / Linux 一键挂载
└── .trae/                      # 本机挂载产物（git 忽略）
```

## 快速开始

在仓库根或要接入的项目根执行：

```bash
# 挂载到本仓库根（默认）
setup.cmd                      # Windows
bash setup.sh                  # macOS / Linux

# 挂载到其他项目根
setup.cmd <项目根路径>
bash setup.sh --workspace <项目根路径>

# 只读校验挂载与技能在岗
setup.cmd --check
bash setup.sh --check
```

脚本会完成：

1. 逐个链接 27 个技能到 `.trae/skills/<name>`
2. 链接 `.trae/rules` 与 `.trae/rules-stages`
3. 链接 `.trae/AGENTS.md`（外部项目同时链接根 `AGENTS.md`）
4. 从模板生成 `.trae/project_memory.md`
5. 执行技能在岗校验 + 工作区完整性校验

## 初始化工作区

挂载后对 AI 说「初始化工作区」，按 `workspace/AGENTS.md` 第 3 节选择：

- **只安装技能和规则**：不填项目字段、不初始化知识库，仅保留占位符
- **用默认值完成初始化**：项目名取目录名，未定字段写「暂不确定」
- **填写项目信息**：逐项收集 `.trae/project_memory.md` 的 `【待填写】` 字段并严格复检

## 技能

- 工程技能（20）：见 [skills/engineering/README.md](./skills/engineering/README.md)
- 生产力技能（7）：见 [skills/productivity/README.md](./skills/productivity/README.md)

技能清单正本在 `workspace/scripts/required_skills.json`；新增技能可运行：

```bash
python workspace/scripts/new_skill.py <name> --description "做什么 + 触发词"
```

## 项目知识库

按项目规模自动分层维护 `knowledge/`（small / medium / large），规则见 `workspace/rules/knowledge-base.md`。

```bash
python workspace/scripts/knowledge_base.py detect
python workspace/scripts/knowledge_base.py init
python workspace/scripts/knowledge_base.py index
python workspace/scripts/knowledge_base.py check
```

## 许可

MIT。技能内容来自 [mattpocock/skills](https://github.com/mattpocock/skills)，沿用其 MIT 许可与署名。
