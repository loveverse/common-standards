#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新增技能骨架并登记到 required_skills.json（扩展工具）。

用法：
    python workspace/scripts/new_skill.py <name> --description "做什么 + 何时触发 + 触发词" \
        [--bucket engineering|productivity] [--purpose "一句话用途"] [--role dev] [--optional]

行为：
  1. 校验技能名（小写字母/数字/连字符），已存在则拒绝覆盖；
  2. 在 skills/<bucket>/<name>/ 生成 SKILL.md 与 agents/openai.yaml 骨架；
  3. 在 workspace/scripts/required_skills.json 追加登记（默认 required=true，--optional 则 false）。

因为 .trae/skills 按 bucket 逐技能挂载，新技能目录创建后重跑 setup.sh / setup.cmd 即挂载生效；
按仓库 AGENTS.md 补齐 README.md、对应 bucket README 与 ask-matt 路由后即可使用。
"""

import argparse
import json
import os
import re
import sys

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
MANIFEST_REL = os.path.join("workspace", "scripts", "required_skills.json")
BUCKETS = ("engineering", "productivity")

TEMPLATE = """---
name: {name}
description: {description}
---

# {name}

## What it does

TODO: one or two plain sentences describing the skill.

## When to reach for it

TODO: trigger phrasing for the model or a user typing /{name}.
"""

OPENAI_TEMPLATE = """interface:
  display_name: "{name}"
  short_description: "{short}"
"""


def find_repo_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(12):
        if os.path.isfile(os.path.join(d, MANIFEST_REL)):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return None


def main():
    parser = argparse.ArgumentParser(description="新增技能骨架并登记到清单")
    parser.add_argument("name", help="技能名（小写字母/数字/连字符）")
    parser.add_argument("--description", required=True, help="技能描述：做什么 + 何时触发 + 触发词")
    parser.add_argument("--bucket", default="engineering", choices=BUCKETS, help="放入哪个 promoted bucket")
    parser.add_argument("--purpose", default="", help="清单里的一句话用途")
    parser.add_argument("--role", action="append", default=None, help="适用角色，可重复；缺省 dev")
    parser.add_argument("--optional", action="store_true", help="登记为非必需技能（required=false）")
    args = parser.parse_args()

    if not NAME_RE.match(args.name):
        print("[fail] 技能名不合法：%s（只允许小写字母/数字/连字符，且字母或数字开头）" % args.name)
        return 2
    repo = find_repo_root()
    if not repo:
        print("[fail] 未定位到配置仓库根（含 %s 的目录）" % MANIFEST_REL)
        return 2

    skill_dir = os.path.join(repo, "skills", args.bucket, args.name)
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if os.path.exists(skill_dir):
        print("[fail] 技能目录已存在，拒绝覆盖：%s" % skill_dir)
        return 2

    description = args.description.strip()
    os.makedirs(os.path.join(skill_dir, "agents"), exist_ok=True)
    with open(skill_md, "w", encoding="utf-8", newline="\n") as f:
        f.write(TEMPLATE.format(name=args.name, description=description))
    short = description.split("；")[0][:80].replace('"', '\\"')
    with open(os.path.join(skill_dir, "agents", "openai.yaml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(OPENAI_TEMPLATE.format(name=args.name, short=short))

    manifest_path = os.path.join(repo, MANIFEST_REL)
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    skills = manifest.setdefault("skills", [])
    roles = args.role or ["dev"]
    purpose = args.purpose.strip() or description.split("；")[0][:60]
    if any(s.get("name") == args.name for s in skills):
        print("[warn] 清单已存在同名条目，保持不变：%s" % args.name)
    else:
        skills.append(
            {
                "name": args.name,
                "required": not args.optional,
                "roles": roles,
                "purpose": purpose,
            }
        )
        with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
            f.write("\n")

    print("[ok] 已创建技能骨架：%s" % os.path.relpath(skill_md, repo))
    print("[ok] 已登记到 %s（required=%s, roles=%s）" % (MANIFEST_REL, not args.optional, roles))
    print("下一步：")
    print("  1) 编辑 SKILL.md 补全正文，并按需补 agents/openai.yaml；")
    print("  2) 按仓库 AGENTS.md 补齐 README.md、skills/%s/README.md，并同步 ask-matt 路由；" % args.bucket)
    print("  3) 重跑 setup.sh / setup.cmd 挂载并复核在岗。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
