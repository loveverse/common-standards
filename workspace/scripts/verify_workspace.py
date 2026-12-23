#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工作区完整性校验（TRAE 工作区版）。

用法：
    python workspace/scripts/verify_workspace.py [--workspace <工作区根>] [--strict]

检查项：
  1. .trae/rules 挂载存在且指向配置仓库 workspace/rules/
  2. .trae/rules-stages 挂载存在且指向配置仓库 workspace/rules-stages/
  3. .trae/skills 目录存在
  4. .trae/AGENTS.md 存在且内容与配置仓库 workspace/AGENTS.md 正本一致；
     外部工作区额外检查根目录 AGENTS.md 与正本一致
  5. .trae/project_memory.md 存在
  6. 记忆文件是否仍有 `【待填写】` 占位符：默认仅提示；--strict（初始化完成后复检）时视为失败

退出码：0 = 通过；2 = 存在阻断项（挂载缺失/内容不一致/strict 下占位符未填）。
"""

import argparse
import os
import sys

PLACEHOLDER = "【待填写"


def find_repo_root():
    """从脚本位置向上定位配置仓库根（含 workspace/scripts/verify_workspace.py 与 workspace/rules/）。"""
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(12):
        if os.path.isfile(os.path.join(d, "workspace", "scripts", "verify_workspace.py")) and os.path.isdir(
            os.path.join(d, "workspace", "rules")
        ):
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


def same_path(a, b):
    try:
        return os.path.realpath(a) == os.path.realpath(b)
    except OSError:
        return os.path.abspath(a) == os.path.abspath(b)


def check_dir_link(link_path, target, label, blockers):
    """目录挂载校验：存在且解析后指向目标目录。"""
    if not os.path.isdir(link_path):
        blockers.append("%s 缺失（期望挂载到 %s）" % (link_path, target))
        return
    if not same_path(link_path, target):
        blockers.append("%s 指向错误（期望 %s）" % (link_path, target))
        return
    print("  [ok] %s -> %s" % (label, os.path.basename(target)))


def check_same_content(path, source, label, blockers):
    """文件链接或内容一致校验。"""
    if not os.path.isfile(path):
        blockers.append("%s 缺失（期望链接到 %s）" % (label, source))
        return
    if not os.path.isfile(source):
        blockers.append("配置仓库缺少正本：%s" % source)
        return
    try:
        with open(path, "rb") as f1, open(source, "rb") as f2:
            if f1.read() != f2.read():
                blockers.append("%s 与配置仓库正本内容不一致" % label)
            else:
                print("  [ok] %s" % label)
    except OSError as exc:
        blockers.append("读取 %s 失败：%s" % (label, exc))


def main():
    parser = argparse.ArgumentParser(description="工作区完整性校验")
    parser.add_argument("--workspace", default="", help="工作区根（缺省为配置仓库根或父目录）")
    parser.add_argument("--strict", action="store_true", help="严格模式：记忆文件仍有【待填写】即失败")
    args = parser.parse_args()

    repo = find_repo_root()
    if not repo:
        print("[fail] 未定位到配置仓库根（含 workspace/scripts/verify_workspace.py 与 workspace/rules/）")
        return 2
    workspace = os.path.abspath(args.workspace) if args.workspace else find_workspace_root(repo)
    trae = os.path.join(workspace, ".trae")
    self_mode = same_path(workspace, repo)
    blockers = []

    print("== 工作区完整性校验：%s ==" % workspace)
    check_dir_link(
        os.path.join(trae, "rules"),
        os.path.join(repo, "workspace", "rules"),
        ".trae/rules",
        blockers,
    )
    check_dir_link(
        os.path.join(trae, "rules-stages"),
        os.path.join(repo, "workspace", "rules-stages"),
        ".trae/rules-stages",
        blockers,
    )
    if os.path.isdir(os.path.join(trae, "skills")):
        print("  [ok] .trae/skills")
    else:
        blockers.append(".trae/skills 缺失（重跑 setup.sh / setup.cmd）")

    entry = os.path.join(repo, "workspace", "AGENTS.md")
    check_same_content(os.path.join(trae, "AGENTS.md"), entry, ".trae/AGENTS.md", blockers)
    if self_mode:
        if os.path.isfile(os.path.join(workspace, "AGENTS.md")):
            print("  [ok] AGENTS.md（本仓库贡献指南）")
        else:
            blockers.append("AGENTS.md 缺失（仓库贡献指南正本）")
    else:
        check_same_content(os.path.join(workspace, "AGENTS.md"), entry, "AGENTS.md", blockers)

    memory = os.path.join(trae, "project_memory.md")
    if not os.path.isfile(memory):
        blockers.append(".trae/project_memory.md 缺失（重跑 setup.sh / setup.cmd 生成）")
    else:
        pending = 0
        try:
            with open(memory, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if PLACEHOLDER in line:
                        pending += 1
        except OSError as exc:
            blockers.append("读取 project_memory.md 失败：%s" % exc)
        else:
            if pending:
                msg = ".trae/project_memory.md 仍有 %d 处【待填写】（按 workspace/AGENTS.md §3 补齐）" % pending
                if args.strict:
                    blockers.append(msg)
                else:
                    print("  [pending] %s" % msg)
            else:
                print("  [ok] .trae/project_memory.md")

    print("")
    if blockers:
        print("== 结果：存在 %d 个阻断项 ==" % len(blockers))
        for b in blockers:
            print("  [fail] %s" % b)
        return 2
    print("== 结果：工作区校验通过 ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
