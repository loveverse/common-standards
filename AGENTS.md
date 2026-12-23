# AGENTS.md · 仓库约定

> 本文件是仓库自身的开发约定。作为 TRAE 工作区使用时，入口与初始化流程见 [workspace/AGENTS.md](./workspace/AGENTS.md)；挂载后也会链接为 `.trae/AGENTS.md`。

## 仓库结构

- `skills/engineering/` 与 `skills/productivity/`：技能正本，共 27 个；由 `setup.sh` / `setup.cmd` 逐个链接到 `.trae/skills/<name>`。
- `workspace/`：TRAE 工作区配置包（AGENTS.md、rules、rules-stages、config、scripts）。
- `knowledge/`：项目知识库骨架（由 `workspace/scripts/knowledge_base.py` 维护）。
- `setup.sh` / `setup.cmd`：一键挂载与校验入口。
- `.trae/`：本机挂载产物，不入库（已在 `.gitignore`）。

## 技能维护约定

- 每个技能目录必须有 `SKILL.md`，frontmatter 至少包含合法的 `name` 与 `description`。
- 用户调用型技能在 frontmatter 标 `disable-model-invocation: true`，并在 `agents/openai.yaml` 标 `policy.allow_implicit_invocation: false`；模型调用型则省略这两项。
- 每个技能目录保留 `agents/openai.yaml`，与上面的调用方式保持一致。
- 新增或改名技能后：更新 `README.md`、对应 bucket 的 `README.md`、`workspace/scripts/required_skills.json`，并同步 `skills/engineering/ask-matt/SKILL.md` 的路由；随后重跑 `setup.cmd` / `setup.sh` 复核挂载。
- 可直接运行 `python workspace/scripts/new_skill.py <name> --description "做什么 + 触发词"` 生成骨架。
- 仓库内不得出现 em-dash（`—`），改写为冒号、逗号、句号、括号或连词。
- 仓库文案面向 TRAE 使用与维护，不再维护 Claude Code 插件或文档站产物。
