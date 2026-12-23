#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""技能在岗校验（TRAE 工作区版）。

技能来自配置仓库 skills/engineering 与 skills/productivity（bucket 布局），由 setup 脚本
逐个链接到 <工作区根>/.trae/skills/<name>。本脚本只做在岗校验，不做下载安装。

用法：
    python workspace/scripts/bootstrap_skills.py --verify [--role dev] [--workspace <工作区根>]

校验口径（任一满足即在岗）：
  ① 配置仓库 skills/<bucket>/<name> 存在，且 .trae/skills/<name> 已挂载（软链/联接/实体目录均可）
  ② 配置仓库对应 bucket 中不存在，但 .trae/skills/<name> 存在（用户侧预装技能）

退出码：0 = 必需技能全在岗；3 = 有缺失（重跑 setup.sh / setup.cmd 后复检）。
"""

import argparse
import json
import os
import sys

MANIFEST_NAME = "required_skills.json"
BUCKETS = ("engineering", "productivity")


def find_repo_root():
    """从脚本位置向上定位配置仓库根（含 workspace/scripts/required_skills.json 的目录）。"""
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(12):
        if os.path.isfile(os.path.join(d, "workspace", "scripts", MANIFEST_NAME)):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return None


def find_workspace_root(repo):
    """缺省工作区根：已在本仓库自挂载时取仓库根，否则取配置仓库父目录。"""
    if os.path.isdir(os.path.join(repo, ".trae", "skills")):
        return repo
    return os.path.dirname(os.path.abspath(repo))


def find_skill_source(repo, name):
    """在 promoted buckets 中查找技能源目录。"""
    for bucket in BUCKETS:
        candidate = os.path.join(repo, "skills", bucket, name)
        if os.path.isdir(candidate):
            return candidate
    return None


def main():
    parser = argparse.ArgumentParser(description="技能在岗校验")
    parser.add_argument("--verify", action="store_true", help="校验必需技能在岗")
    parser.add_argument("--role", default="", help="按角色过滤校验范围（对应清单里的 roles）")
    parser.add_argument("--workspace", default="", help="工作区根（缺省为配置仓库根或父目录）")
    args = parser.parse_args()
    if not args.verify:
        parser.print_help()
        return 1

    repo = find_repo_root()
    if not repo:
        print("[fail] 未定位到配置仓库根（含 workspace/scripts/required_skills.json 的目录）")
        return 3
    workspace = os.path.abspath(args.workspace) if args.workspace else find_workspace_root(repo)
    manifest_path = os.path.join(repo, "workspace", "scripts", MANIFEST_NAME)
    try:
        with open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
    except Exception as exc:  # noqa: BLE001
        print("[fail] 读取 %s 失败：%s" % (manifest_path, exc))
        return 3

    trae_skills = os.path.join(workspace, ".trae", "skills")

    scope = []
    for item in manifest.get("skills", []):
        if not item.get("required"):
            continue
        if args.role and args.role not in item.get("roles", []):
            continue
        scope.append(item)
    if not scope:
        print("[fail] required_skills.json 无匹配的必需技能项（role=%s）" % (args.role or "all"))
        return 3

    missing = []
    print("== 技能在岗校验（%s 视角，共 %d 项）==" % (args.role or "required", len(scope)))
    for item in scope:
        name = item["name"]
        in_repo = find_skill_source(repo, name) is not None
        mounted = os.path.isdir(os.path.join(trae_skills, name))
        if (in_repo and mounted) or (not in_repo and mounted):
            print("  [ok]   %-32s %s" % (name, item.get("purpose", "")))
        else:
            reason = "仓库携带但未挂载（重跑 setup.sh / setup.cmd）" if in_repo else "仓库缺失且未挂载"
            print("  [fail] %-32s %s" % (name, reason))
            missing.append(name)
    if missing:
        print("== 结果：缺 %d 个必需技能，初始化未完成 ==" % len(missing))
        print(">> 修复动作：在工作区根重跑 setup.sh（Windows 用 setup.cmd）后复检；"
              "仍缺失则检查 .trae/skills/ 挂载权限。")
        return 3
    print("== 结果：必需技能全在岗 ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
