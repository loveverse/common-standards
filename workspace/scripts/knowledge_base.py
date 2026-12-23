#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""项目知识库工具：按项目规模检测分层、初始化骨架、生成索引、校验完整性。

用法：
    python workspace/scripts/knowledge_base.py detect [--workspace <工作区根>] [--json]
    python workspace/scripts/knowledge_base.py init   [--workspace <工作区根>] [--tier auto|small|medium|large]
    python workspace/scripts/knowledge_base.py index  [--workspace <工作区根>]
    python workspace/scripts/knowledge_base.py check  [--workspace <工作区根>] [--strict]

层级判定（按业务仓库统计，排除配置仓库、.git、node_modules 等）：
  small  : 仓库 ≤1 且 源码文件 ≤300 且 代码行 ≤30000
  medium : 仓库 ≤5 且 源码文件 ≤3000 且 代码行 ≤300000
  large  : 其余

退出码：0 = 成功/通过；2 = 参数错误、布局缺失、索引不同步或 strict 下仍有待补充。
"""

import argparse
import json
import os
import re
import sys
from datetime import date

MANIFEST_NAME = "knowledge.json"
INDEX_START = "<!-- knowledge-index:start -->"
INDEX_END = "<!-- knowledge-index:end -->"
GUIDE_START = "<!-- knowledge-guide:start -->"
GUIDE_END = "<!-- knowledge-guide:end -->"
PENDING_MARK = "【待补充"

TIER_LABELS = {
    "small": "小型项目",
    "medium": "中型项目",
    "large": "大型/多仓项目",
}
TIER_ORDER = {"small": 0, "medium": 1, "large": 2}

EXT_LANG = {
    ".java": "java",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".groovy": "groovy",
    ".scala": "scala",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".vue": "vue",
    ".svelte": "svelte",
    ".py": "python",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".php": "php",
    ".cs": "csharp",
    ".c": "c",
    ".h": "c",
    ".cc": "cpp",
    ".cpp": "cpp",
    ".hpp": "cpp",
    ".swift": "swift",
    ".m": "objc",
    ".mm": "objc",
    ".sql": "sql",
    ".sh": "shell",
    ".bash": "shell",
    ".ps1": "powershell",
    ".lua": "lua",
    ".dart": "dart",
}

SKIP_DIRS = {
    "node_modules",
    "vendor",
    "dist",
    "build",
    "target",
    "out",
    "bin",
    "obj",
    "coverage",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    "generated",
    "knowledge",
}

TYPE_LABELS = {
    "overview": "概览",
    "project": "概览",
    "architecture": "架构",
    "conventions": "约定",
    "domain": "业务域",
    "repo": "仓库",
    "troubleshooting": "排障",
    "decision": "决策",
    "note": "笔记",
    "notes": "笔记",
}


def setup_stdout():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            pass


def find_config_root():
    """从脚本位置向上定位配置仓库根（含 workspace/scripts/knowledge_base.py 与 skills/）。"""
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(12):
        if os.path.isfile(os.path.join(d, "workspace", "scripts", "knowledge_base.py")) and os.path.isdir(
            os.path.join(d, "skills")
        ):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def resolve_workspace(arg, config_root):
    if arg:
        return os.path.abspath(arg)
    if os.path.isdir(os.path.join(config_root, ".trae", "skills")):
        return os.path.abspath(config_root)
    return os.path.dirname(os.path.abspath(config_root))


def count_lines(path):
    newlines = 0
    last = b""
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            newlines += chunk.count(b"\n")
            last = chunk[-1:]
    return newlines + (1 if last and last != b"\n" else 0)


def scan_repo(name, path, rel_path, exclude_real):
    languages = {}
    source_files = 0
    total_lines = 0
    for root, dirs, filenames in os.walk(path, topdown=True, followlinks=False):
        pruned = []
        for d in dirs:
            if d.startswith(".") or d in SKIP_DIRS:
                continue
            full = os.path.realpath(os.path.join(root, d))
            if full in exclude_real:
                continue
            pruned.append(d)
        dirs[:] = pruned
        for fn in filenames:
            low = fn.lower()
            if low.endswith(".min.js") or low.endswith(".min.css"):
                continue
            ext = os.path.splitext(low)[1]
            lang = EXT_LANG.get(ext)
            if not lang:
                continue
            fp = os.path.join(root, fn)
            try:
                if os.path.islink(fp) or os.path.getsize(fp) > 2 * 1024 * 1024:
                    continue
                lc = count_lines(fp)
            except OSError:
                continue
            source_files += 1
            total_lines += lc
            entry = languages.setdefault(lang, {"files": 0, "lines": 0})
            entry["files"] += 1
            entry["lines"] += lc
    sorted_langs = dict(sorted(languages.items(), key=lambda kv: kv[1]["lines"], reverse=True))
    return {
        "name": name,
        "path": rel_path,
        "source_files": source_files,
        "lines": total_lines,
        "languages": sorted_langs,
    }


def detect_stats(workspace, config_root):
    exclude_real = {
        os.path.realpath(config_root),
        os.path.realpath(os.path.join(workspace, "knowledge")),
    }
    for name in ("skills", "workspace", "knowledge"):
        candidate = os.path.join(config_root, name)
        if os.path.exists(candidate):
            exclude_real.add(os.path.realpath(candidate))
    repos_dir = os.path.join(workspace, "repos")
    repo_list = []
    if os.path.isdir(repos_dir):
        for name in sorted(os.listdir(repos_dir)):
            p = os.path.join(repos_dir, name)
            if name.startswith(".") or name in SKIP_DIRS or not os.path.isdir(p):
                continue
            repo_list.append(scan_repo(name, p, "repos/" + name, exclude_real))
    if not repo_list:
        root_name = os.path.basename(workspace.rstrip("\\/")) or "workspace"
        root_scan = scan_repo(root_name, workspace, ".", exclude_real)
        if root_scan["source_files"] > 0:
            repo_list.append(root_scan)

    total_langs = {}
    for repo in repo_list:
        for lang, info in repo["languages"].items():
            acc = total_langs.setdefault(lang, {"files": 0, "lines": 0})
            acc["files"] += info["files"]
            acc["lines"] += info["lines"]
    total_langs = dict(sorted(total_langs.items(), key=lambda kv: kv[1]["lines"], reverse=True))
    return {
        "repo_count": len(repo_list),
        "source_files": sum(r["source_files"] for r in repo_list),
        "total_lines": sum(r["lines"] for r in repo_list),
        "languages": total_langs,
        "repos": repo_list,
    }


def recommend_tier(stats):
    repos = stats["repo_count"]
    files = stats["source_files"]
    lines = stats["total_lines"]
    if repos <= 1 and files <= 300 and lines <= 30000:
        return "small"
    if repos <= 5 and files <= 3000 and lines <= 300000:
        return "medium"
    return "large"


def tier_reason(tier, stats):
    base = "仓库 %d 个、源码文件 %d 个、代码行 %d 行" % (
        stats["repo_count"],
        stats["source_files"],
        stats["total_lines"],
    )
    if tier == "small":
        rule = "≤1 仓且 ≤300 文件且 ≤3 万行"
    elif tier == "medium":
        rule = "≤5 仓且 ≤3000 文件且 ≤30 万行"
    else:
        rule = "超出中型阈值"
    return "%s → 命中 %s（%s）" % (base, tier, rule)


def stats_summary(stats, tier):
    return "仓库 %d 个 / 源码文件 %d 个 / 代码行 %d 行，层级 %s" % (
        stats["repo_count"],
        stats["source_files"],
        stats["total_lines"],
        tier,
    )


def detect_project_name(workspace):
    mem = os.path.join(workspace, ".trae", "project_memory.md")
    if os.path.isfile(mem):
        try:
            with open(mem, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    m = re.match(r"^\s*-\s*项目名\s*[：:]\s*(.+?)\s*$", line)
                    if not m:
                        continue
                    val = m.group(1).strip()
                    if val and "【待填写" not in val and "【待确认" not in val and "【待补充" not in val:
                        return val
        except OSError:
            pass
    return os.path.basename(workspace.rstrip("\\/")) or "项目"


def safe_repo_dir(name):
    cleaned = re.sub(r"[^A-Za-z0-9_.\-\u4e00-\u9fff]+", "-", name).strip("-")
    return cleaned or "repo"


def render_guide(tier, reason, today):
    if tier == "small":
        guide = (
            "1. `project.md`：项目概览、架构与模块、工程约定、业务域与术语\n"
            "2. `notes/`：按主题沉淀的踩坑、决策与业务口径（按需检索）"
        )
    elif tier == "medium":
        guide = (
            "1. `project/overview.md`：项目概览与仓库地图\n"
            "2. `project/architecture.md`：架构与模块边界\n"
            "3. `project/conventions.md`：工程约定\n"
            "4. `project/domain.md`：业务域与术语\n"
            "5. `troubleshooting/`、`decisions/`：按需检索"
        )
    else:
        guide = (
            "1. `global/overview.md`：项目群概览与仓库地图\n"
            "2. `global/architecture.md`：跨仓架构与依赖关系\n"
            "3. `global/conventions.md`：跨仓工程约定\n"
            "4. `global/domain.md`：业务域与术语\n"
            "5. `repos/<仓库>/README.md`、`repos/<仓库>/troubleshooting.md`：按仓库查阅\n"
            "6. `troubleshooting/`、`decisions/`：按需检索"
        )
    return "{guide}\n\n## 规模与更新\n\n- 层级判定：{reason}\n- 最近更新：{today}".format(
        guide=guide, reason=reason, today=today
    )


def render_readme(project_name, tier, reason, today):
    label = TIER_LABELS[tier]
    guide_block = render_guide(tier, reason, today)
    return f"""# {project_name} 项目知识库

> AI 与新人快速理解项目的唯一知识入口。先读本索引，再按需读取对应文档，避免全量扫描代码。
> 规模层级：`{tier}`（{label}）｜由 `workspace/scripts/knowledge_base.py init` 生成，可重复运行升级且不覆盖已有内容。
> 维护规则：`rules/knowledge-base.md`｜校验：`python <配置仓库>/workspace/scripts/knowledge_base.py check --workspace <工作区根>`。

## 快速阅读顺序（AI 必读）

{GUIDE_START}
{guide_block}
{GUIDE_END}

## 文档索引

{INDEX_START}
{INDEX_END}
"""


def refresh_readme_guide(readme, tier, reason, today):
    """升级层级时刷新 README 中自动维护的阅读顺序/规模区间，保留其他内容。"""
    if not os.path.isfile(readme):
        return False
    try:
        with open(readme, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return False
    if GUIDE_START not in text or GUIDE_END not in text:
        return False
    text = re.sub(
        r"> 规模层级：`[^`]+`（[^）]+）",
        "> 规模层级：`%s`（%s）" % (tier, TIER_LABELS[tier]),
        text,
        count=1,
    )
    before, rest = text.split(GUIDE_START, 1)
    _, after = rest.split(GUIDE_END, 1)
    new_text = before + GUIDE_START + "\n" + render_guide(tier, reason, today) + "\n" + GUIDE_END + after
    try:
        with open(readme, "w", encoding="utf-8", newline="\n") as f:
            f.write(new_text)
    except OSError:
        return False
    return True


def render_small_project(project_name, stats, tier, today):
    return f"""---
title: 项目全貌
type: overview
updated: {today}
---

# {project_name} 项目全貌

> 检测规模：{stats_summary(stats, tier)}。事实必须来自代码/配置/实测，未核实项保留 `【待补充：...】`。

## 1. 项目概览
- 项目名：{project_name}
- 业务职责：【待补充：一句话说明解决什么问题】
- 技术栈：【待补充：后端 / 前端 / 数据库 / 配置中心】

## 2. 仓库与目录地图
【待补充：列出仓库/关键目录与一句话职责，路径用仓库相对路径】

## 3. 架构与模块边界
【待补充：核心模块、调用链路、外部依赖、关键代码入口】

## 4. 工程约定
- 构建命令：【待补充：...】
- 测试命令：【待补充：...】
- 本地启动/排查入口：【待补充：...】
- 项目特有约束：【待补充：通用规范引用 `.trae/rules/coding-standards.md`，这里只写项目特有项】

## 5. 业务域与术语
【待补充：核心领域概念、状态机、枚举口径、常见缩写】

## 6. 已知踩坑与决策
【待补充：简述并链接到 `notes/` 下条目】
"""


def render_overview(project_name, stats, tier, today, scope="project"):
    scope_label = "项目" if scope == "project" else "项目群"
    repo_lines = []
    for repo in stats["repos"]:
        langs = " / ".join(list(repo["languages"].keys())[:4]) or "【待补充】"
        repo_lines.append(
            "| %s | `%s` | %s | 【待补充：一句话职责】 | 【待补充：构建/测试命令】 |"
            % (repo["name"], repo["path"], langs)
        )
    if not repo_lines:
        repo_lines.append("| 【待补充】 | `repos/` | 【待补充】 | 【待补充】 | 【待补充】 |")
    return f"""---
title: {scope_label}概览
type: overview
updated: {today}
---

# {scope_label}概览

> 检测规模：{stats_summary(stats, tier)}。事实必须来自代码/配置/实测，未核实项保留 `【待补充：...】`。

## 业务职责
【待补充：{project_name} 解决什么问题、服务对象与业务边界】

## 仓库地图

| 仓库 | 路径 | 技术栈 | 职责 | 常用命令 |
|:---|:---|:---|:---|:---|
{chr(10).join(repo_lines)}

## 快速开始
- 构建命令：【待补充：逐仓库给出可复制命令】
- 测试命令：【待补充：逐仓库给出可复制命令】
- 本地运行/依赖服务：【待补充：配置、端口、外部依赖】

## 关键入口
【待补充：启动类/路由入口/页面入口/配置文件位置】
"""


def render_architecture(today, scope="project"):
    scope_label = "项目" if scope == "project" else "跨仓"
    return f"""---
title: {scope_label}架构与模块边界
type: architecture
updated: {today}
---

# {scope_label}架构与模块边界

## 系统架构
【待补充：架构图（文字/树状）、核心组件与部署形态】

## 核心模块

| 模块 | 路径 | 职责 | 关键入口 |
|:---|:---|:---|:---|
| 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 |

## 调用链路与依赖
【待补充：核心请求链路、服务间依赖、异步/定时任务、外部系统集成】

## 数据模型与关键表
【待补充：核心表/实体、数据流向、只读查询入口；禁止写入生产连接信息】

## 外部依赖与集成
【待补充：中间件、第三方平台、认证方式（脱敏）】
"""


def render_conventions(today):
    return f"""---
title: 工程约定
type: conventions
updated: {today}
---

# 工程约定

> 通用编码规范正本：`.trae/rules/coding-standards.md`。本文只记录项目特有约定，不复制正本正文。

## 项目特有编码约定
【待补充：命名、分层、公共组件、错误码/文案口径、i18n 策略等】

## 分支与提交
【待补充：基线分支、功能分支命名、提交规范、评审流程】

## 构建与测试
- 构建命令：【待补充：...】
- 测试命令与分层：【待补充：单测/集成/接口/E2E】
- 静态检查/格式化：【待补充：...】

## 配置与环境
【待补充：配置中心、环境差异、本地启动依赖；不写凭据】

## 日志与排障
【待补充：日志位置、traceId 口径、常见排查入口】
"""


def render_domain(today):
    return f"""---
title: 业务域与术语
type: domain
updated: {today}
---

# 业务域与术语

## 领域概念

| 术语 | 含义 | 代码/数据落点 |
|:---|:---|:---|
| 【待补充】 | 【待补充】 | 【待补充】 |

## 核心状态机
【待补充：状态、允许迁移、触发者、终态与异常分支】

## 枚举与口径
【待补充：状态/类型/权限/错误码口径；说明数据库值、后端枚举、前端展示是否一致】

## 常见业务规则
【待补充：易错规则、边界条件、审批/幂等/隔离要求】
"""


def render_repo_readme(repo_name, repo_path, today):
    return f"""---
title: {repo_name} 仓库说明
type: repo
updated: {today}
---

# {repo_name}

> 仓库路径：`{repo_path}`。事实必须来自代码/配置/实测，未核实项保留 `【待补充：...】`。

## 职责与边界
【待补充：该仓在系统中的职责、负责/不负责的边界】

## 技术栈与目录地图
【待补充：语言/框架/构建工具；关键目录与一句话职责】

## 核心模块与入口
【待补充：核心模块、调用链路、启动类/路由/页面入口】

## 关键接口与数据表
【待补充：对外接口指针、核心表/实体；不写凭据与生产连接信息】

## 常用命令
- 构建：【待补充】
- 测试：【待补充】
- 本地启动：【待补充】

## 关联知识
【待补充：链接到本仓 troubleshooting.md、全局架构、业务域条目】
"""


def render_repo_troubleshooting(repo_name, today):
    return f"""---
title: {repo_name} 踩坑与排障
type: troubleshooting
updated: {today}
---

# {repo_name} 踩坑与排障

> 收录标准：有证据链、可复用、有结论、已复核。单条内容较多时在 `repos/{safe_repo_dir(repo_name)}/` 下按主题新建 md，并在本页或索引链接。

【待补充：按「现象 → 根因（证据）→ 处理 → 复现验证」记录】
"""


def build_layout(tier, stats, project_name, today):
    """返回 (docs: {rel_path: content}, dirs: [rel_dir])。"""
    dirs = []
    docs = {"README.md": render_readme(project_name, tier, tier_reason(tier, stats), today)}
    if tier == "small":
        dirs.append("notes")
        docs["project.md"] = render_small_project(project_name, stats, tier, today)
    elif tier == "medium":
        dirs.extend(["troubleshooting", "decisions"])
        docs["project/overview.md"] = render_overview(project_name, stats, tier, today, "project")
        docs["project/architecture.md"] = render_architecture(today, "project")
        docs["project/conventions.md"] = render_conventions(today)
        docs["project/domain.md"] = render_domain(today)
    else:
        dirs.extend(["troubleshooting", "decisions"])
        docs["global/overview.md"] = render_overview(project_name, stats, tier, today, "global")
        docs["global/architecture.md"] = render_architecture(today, "global")
        docs["global/conventions.md"] = render_conventions(today)
        docs["global/domain.md"] = render_domain(today)
        for repo in stats["repos"]:
            repo_dir = "repos/" + safe_repo_dir(repo["name"])
            docs[repo_dir + "/README.md"] = render_repo_readme(repo["name"], repo["path"], today)
            docs[repo_dir + "/troubleshooting.md"] = render_repo_troubleshooting(repo["name"], today)
    return docs, dirs


def parse_frontmatter(text):
    meta = {}
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return meta, lines
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return meta, lines
    for ln in lines[1:end]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, lines[end + 1 :]


def infer_type(rel_path):
    first = rel_path.split("/")[0]
    mapping = {
        "project": "project",
        "global": "project",
        "repos": "repo",
        "troubleshooting": "troubleshooting",
        "decisions": "decision",
        "notes": "note",
    }
    return mapping.get(first, "note")


def translate_type(value):
    return TYPE_LABELS.get(value, value or "文档")


def extract_summary(body_lines):
    for ln in body_lines:
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("---") or s.startswith("<!--"):
            continue
        s = s.lstrip(">").strip()
        if not s:
            continue
        if PENDING_MARK in s:
            return "（待补充）"
        if len(s) > 60:
            s = s[:60] + "…"
        return s
    return "（待补充）"


def collect_docs(knowledge_dir):
    docs = []
    for root, dirs, files in os.walk(knowledge_dir):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for fn in sorted(files):
            if not fn.lower().endswith(".md"):
                continue
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, knowledge_dir).replace(os.sep, "/")
            if rel == "README.md":
                continue
            try:
                with open(full, encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            except OSError:
                continue
            meta, body_lines = parse_frontmatter(text)
            title = meta.get("title") or meta.get("topic") or ""
            if not title:
                for ln in body_lines:
                    if ln.startswith("# "):
                        title = ln[2:].strip()
                        break
            if not title:
                title = rel
            dtype = meta.get("type") or infer_type(rel)
            summary = meta.get("summary") or extract_summary(body_lines)
            docs.append({"path": rel, "title": title, "type": dtype, "summary": summary})
    docs.sort(key=lambda d: d["path"])
    return docs


def rebuild_index(knowledge_dir):
    readme = os.path.join(knowledge_dir, "README.md")
    if not os.path.isfile(readme):
        return False, "knowledge/README.md 缺失，请先运行 init"
    try:
        with open(readme, encoding="utf-8") as f:
            text = f.read()
    except OSError as exc:
        return False, "读取 knowledge/README.md 失败：%s" % exc
    docs = collect_docs(knowledge_dir)
    rows = ["| 文档 | 类型 | 摘要 |", "|:---|:---|:---|"]
    for d in docs:
        title = d["title"].replace("|", "\\|").replace("\n", " ")
        summary = d["summary"].replace("|", "\\|").replace("\n", " ")
        rows.append("| [%s](%s) | %s | %s |" % (title, d["path"], translate_type(d["type"]), summary))
    if not docs:
        rows.append("| （暂无） | - | 运行 init 后按需沉淀知识条目 |")
    block = "\n".join(rows)
    if INDEX_START in text and INDEX_END in text:
        before, rest = text.split(INDEX_START, 1)
        _, after = rest.split(INDEX_END, 1)
        new_text = before + INDEX_START + "\n" + block + "\n" + INDEX_END + after
    else:
        new_text = text.rstrip() + "\n\n## 文档索引\n\n" + INDEX_START + "\n" + block + "\n" + INDEX_END + "\n"
    try:
        with open(readme, "w", encoding="utf-8", newline="\n") as f:
            f.write(new_text)
    except OSError as exc:
        return False, "写入 knowledge/README.md 失败：%s" % exc
    return True, len(docs)


def init_knowledge(workspace, config_root, tier_arg):
    stats = detect_stats(workspace, config_root)
    detected = recommend_tier(stats)
    tier = detected if tier_arg in ("", "auto") else tier_arg
    if tier not in TIER_LABELS:
        return 2, "[fail] 未知层级：%s（可用：auto / small / medium / large）" % tier_arg
    today = date.today().isoformat()
    project_name = detect_project_name(workspace)
    knowledge_dir = os.path.join(workspace, "knowledge")
    docs, dirs = build_layout(tier, stats, project_name, today)
    created, kept = [], []
    try:
        os.makedirs(knowledge_dir, exist_ok=True)
        readme_path = os.path.join(knowledge_dir, "README.md")
        had_readme = os.path.isfile(readme_path)
        for d in dirs:
            full_dir = os.path.join(knowledge_dir, d.replace("/", os.sep))
            os.makedirs(full_dir, exist_ok=True)
        for rel, content in docs.items():
            full = os.path.join(knowledge_dir, rel.replace("/", os.sep))
            if os.path.exists(full):
                kept.append("knowledge/" + rel)
                continue
            parent = os.path.dirname(full)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(full, "w", encoding="utf-8", newline="\n") as f:
                f.write(content)
            created.append("knowledge/" + rel)
        if had_readme:
            refresh_readme_guide(readme_path, tier, tier_reason(tier, stats), today)
        manifest = {
            "version": 1,
            "tier": tier,
            "tier_label": TIER_LABELS[tier],
            "detected_tier": detected,
            "reason": tier_reason(tier, stats),
            "updated_at": today,
            "stats": stats,
            "repos": [
                {"name": r["name"], "path": r["path"], "doc_dir": "repos/" + safe_repo_dir(r["name"])}
                for r in stats["repos"]
            ]
            if tier == "large"
            else [],
        }
        with open(os.path.join(knowledge_dir, MANIFEST_NAME), "w", encoding="utf-8", newline="\n") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
            f.write("\n")
        ok, info = rebuild_index(knowledge_dir)
        if not ok:
            return 2, "[fail] %s" % info
    except OSError as exc:
        return 2, "[fail] 初始化知识库失败：%s" % exc

    print("== 项目知识库初始化 ==")
    print("工作区：%s" % workspace)
    print("层级：%s（%s）" % (tier, TIER_LABELS[tier]))
    print("判定依据：%s" % tier_reason(tier, stats))
    if tier_arg in ("", "auto") and tier != detected:
        print("说明：本次使用指定层级 %s，自动检测结果为 %s" % (tier, detected))
    print("知识库目录：%s" % knowledge_dir)
    if created:
        print("新建文件（%d）：" % len(created))
        for p in created:
            print("  [new]  %s" % p)
    if kept:
        print("保留已有文件（%d，不覆盖）：" % len(kept))
        for p in kept:
            print("  [keep] %s" % p)
    print("索引已更新：%d 篇文档 → knowledge/README.md" % info)
    print("下一步：按 rules/knowledge-base.md 补全【待补充】内容；新增条目后运行 index；用 check 校验。")
    return 0, ""


def cmd_detect(workspace, config_root, as_json):
    stats = detect_stats(workspace, config_root)
    tier = recommend_tier(stats)
    reason = tier_reason(tier, stats)
    if as_json:
        payload = dict(stats)
        payload.update({"tier": tier, "tier_label": TIER_LABELS[tier], "reason": reason})
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    print("== 项目知识库规模检测 ==")
    print("工作区：%s" % workspace)
    print("仓库数：%d" % stats["repo_count"])
    print("源码文件：%d" % stats["source_files"])
    print("代码行：%d" % stats["total_lines"])
    if stats["languages"]:
        lang_text = "、".join(
            "%s %d 文件/%d 行" % (k, v["files"], v["lines"]) for k, v in stats["languages"].items()
        )
        print("语言分布：%s" % lang_text)
    else:
        print("语言分布：（未识别到源码文件）")
    print("推荐层级：%s（%s）" % (tier, TIER_LABELS[tier]))
    print("判定依据：%s" % reason)
    if stats["repos"]:
        print("仓库明细：")
        for r in stats["repos"]:
            print("  - %s（%s）：%d 文件 / %d 行" % (r["name"], r["path"], r["source_files"], r["lines"]))
    return 0


def required_docs(tier, manifest):
    if tier == "small":
        return ["README.md", "project.md"]
    if tier == "medium":
        return [
            "README.md",
            "project/overview.md",
            "project/architecture.md",
            "project/conventions.md",
            "project/domain.md",
        ]
    docs = [
        "README.md",
        "global/overview.md",
        "global/architecture.md",
        "global/conventions.md",
        "global/domain.md",
    ]
    for repo in manifest.get("repos", []) if manifest else []:
        doc_dir = repo.get("doc_dir")
        if doc_dir:
            docs.append(doc_dir + "/README.md")
            docs.append(doc_dir + "/troubleshooting.md")
    return docs


def cmd_check(workspace, config_root, strict):
    knowledge_dir = os.path.join(workspace, "knowledge")
    blockers = []
    warnings = []
    print("== 项目知识库校验：%s ==" % workspace)
    if not os.path.isdir(knowledge_dir):
        blockers.append("knowledge/ 缺失（运行 init 初始化）")
    manifest = None
    manifest_path = os.path.join(knowledge_dir, MANIFEST_NAME)
    if os.path.isdir(knowledge_dir):
        if not os.path.isfile(manifest_path):
            blockers.append("knowledge/%s 缺失（运行 init 初始化）" % MANIFEST_NAME)
        else:
            try:
                with open(manifest_path, encoding="utf-8") as f:
                    manifest = json.load(f)
            except Exception as exc:  # noqa: BLE001
                blockers.append("读取 knowledge/%s 失败：%s" % (MANIFEST_NAME, exc))
    tier = manifest.get("tier") if isinstance(manifest, dict) else None
    if manifest is not None and tier not in TIER_LABELS:
        blockers.append("knowledge/%s 中 tier 不合法：%s" % (MANIFEST_NAME, tier))
        tier = None

    if tier:
        print("  [ok] 层级：%s（%s）" % (tier, TIER_LABELS[tier]))
        missing_docs = []
        for rel in required_docs(tier, manifest):
            full = os.path.join(knowledge_dir, rel.replace("/", os.sep))
            if not os.path.isfile(full):
                missing_docs.append("knowledge/" + rel)
        if missing_docs:
            blockers.append("知识库布局缺失（运行 init 补建）：" + "、".join(missing_docs))
        else:
            print("  [ok] 知识库布局齐全")

        readme = os.path.join(knowledge_dir, "README.md")
        if not os.path.isfile(readme):
            blockers.append("knowledge/README.md 缺失（运行 init）")
        else:
            try:
                with open(readme, encoding="utf-8") as f:
                    text = f.read()
            except OSError as exc:
                blockers.append("读取 knowledge/README.md 失败：%s" % exc)
                text = ""
            if text:
                if INDEX_START not in text or INDEX_END not in text:
                    blockers.append("knowledge/README.md 缺少索引标记（运行 index）")
                else:
                    region = text.split(INDEX_START, 1)[1].split(INDEX_END, 1)[0]
                    docs = collect_docs(knowledge_dir)
                    stale = [d["path"] for d in docs if "](%s)" % d["path"] not in region]
                    if stale:
                        shown = "、".join(stale[:5]) + (" 等" if len(stale) > 5 else "")
                        blockers.append("知识库索引未同步（运行 index）：%s" % shown)
                    else:
                        print("  [ok] knowledge/README.md 索引同步（%d 篇）" % len(docs))

        pending = 0
        pending_files = []
        for root, dirs, files in os.walk(knowledge_dir):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for fn in files:
                if not fn.lower().endswith(".md"):
                    continue
                fp = os.path.join(root, fn)
                try:
                    with open(fp, encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                except OSError:
                    continue
                count = content.count(PENDING_MARK)
                if count:
                    pending += count
                    pending_files.append(os.path.relpath(fp, workspace).replace(os.sep, "/"))
        if pending:
            msg = "knowledge/ 仍有 %d 处【待补充】（分布在 %d 个文件；按 rules/knowledge-base.md 补全）" % (
                pending,
                len(pending_files),
            )
            if strict:
                blockers.append(msg)
            else:
                print("  [pending] %s" % msg)

        stats = detect_stats(workspace, config_root)
        recommended = recommend_tier(stats)
        if TIER_ORDER[recommended] > TIER_ORDER[tier]:
            warnings.append(
                "项目规模已变化，建议重新运行 init 升级知识库层级：%s → %s" % (tier, recommended)
            )
        if warnings:
            for w in warnings:
                print("  [warn] %s" % w)

    print("")
    if blockers:
        print("== 结果：存在 %d 个阻断项 ==" % len(blockers))
        for b in blockers:
            print("  [fail] %s" % b)
        return 2
    print("== 结果：知识库校验通过 ==")
    return 0


def cmd_index(workspace):
    knowledge_dir = os.path.join(workspace, "knowledge")
    if not os.path.isdir(knowledge_dir):
        print("[fail] knowledge/ 缺失，请先运行 init：%s" % knowledge_dir)
        return 2
    ok, info = rebuild_index(knowledge_dir)
    if not ok:
        print("[fail] %s" % info)
        return 2
    print("索引已更新：%d 篇文档 → knowledge/README.md" % info)
    return 0


def main():
    setup_stdout()
    parser = argparse.ArgumentParser(description="项目知识库：检测分层 / 初始化 / 索引 / 校验")
    sub = parser.add_subparsers(dest="command")

    p_detect = sub.add_parser("detect", help="检测项目规模并推荐知识库层级")
    p_detect.add_argument("--workspace", default="", help="工作区根（缺省为配置仓库父目录）")
    p_detect.add_argument("--json", action="store_true", help="输出 JSON")

    p_init = sub.add_parser("init", help="按规模初始化或升级 knowledge/ 布局（不覆盖已有文件）")
    p_init.add_argument("--workspace", default="", help="工作区根（缺省为配置仓库父目录）")
    p_init.add_argument("--tier", default="auto", help="auto（默认）/ small / medium / large")

    p_index = sub.add_parser("index", help="重建 knowledge/README.md 文档索引")
    p_index.add_argument("--workspace", default="", help="工作区根（缺省为配置仓库父目录）")

    p_check = sub.add_parser("check", help="校验知识库布局、索引同步与待补充项")
    p_check.add_argument("--workspace", default="", help="工作区根（缺省为配置仓库父目录）")
    p_check.add_argument("--strict", action="store_true", help="严格模式：仍有【待补充】即失败")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return 2

    config_root = find_config_root()
    workspace = resolve_workspace(args.workspace, config_root)
    if not os.path.isdir(workspace):
        print("[fail] 工作区不存在：%s" % workspace)
        return 2

    if args.command == "detect":
        return cmd_detect(workspace, config_root, args.json)
    if args.command == "init":
        rc, msg = init_knowledge(workspace, config_root, args.tier)
        if msg:
            print(msg)
        return rc
    if args.command == "index":
        return cmd_index(workspace)
    if args.command == "check":
        return cmd_check(workspace, config_root, args.strict)
    return 2


if __name__ == "__main__":
    sys.exit(main())
