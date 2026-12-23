#!/usr/bin/env bash
# TRAE 工作区一键挂载（macOS / Linux）
# 用法：
#   bash setup.sh                                 挂载到本配置仓库根（工作区根 = 配置仓库）
#   bash setup.sh --workspace <工作区根路径>       挂载到指定项目根（配置仓库可放在任意位置）
#   bash setup.sh --check [--workspace <路径>]     只读校验：技能在岗 + 工作区完整性
# 效果：挂载 .trae/rules、.trae/rules-stages、.trae/skills（逐技能链接）、.trae/AGENTS.md；
#       生成 .trae/project_memory.md；执行双重验收。
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
CFG="$SCRIPT_DIR"

if [ ! -f "$CFG/workspace/scripts/required_skills.json" ] || [ ! -d "$CFG/skills" ] || [ ! -d "$CFG/workspace/rules" ]; then
  echo "[ERROR] 配置仓库不完整：缺少 workspace/scripts/required_skills.json 或 skills/ 或 workspace/rules/（$CFG）" >&2
  exit 2
fi

CHECK_ONLY=0
WORKSPACE_ARG=""
while [ $# -gt 0 ]; do
  case "$1" in
    --check) CHECK_ONLY=1; shift ;;
    --workspace) WORKSPACE_ARG="${2:-}"; shift 2 ;;
    --workspace=*) WORKSPACE_ARG="${1#*=}"; shift ;;
    *) echo "未知参数：$1（可用：--check / --workspace <路径>）" >&2; exit 2 ;;
  esac
done

if [ -n "$WORKSPACE_ARG" ]; then
  if [ ! -d "$WORKSPACE_ARG" ]; then
    echo "[ERROR] 工作区目录不存在：$WORKSPACE_ARG" >&2
    exit 2
  fi
  ROOT="$(cd "$WORKSPACE_ARG" && pwd -P)"
else
  ROOT="$CFG"
fi
TRAE="$ROOT/.trae"
PY="$(command -v python3 || command -v python || true)"

if [ "$CHECK_ONLY" = "1" ]; then
  if [ -z "$PY" ]; then
    echo "[ERROR] 未找到 python，无法执行校验；请安装 Python 3" >&2
    exit 1
  fi
  rc=0
  "$PY" "$CFG/workspace/scripts/bootstrap_skills.py" --verify --workspace "$ROOT" || rc=$?
  if [ "$rc" -eq 0 ]; then
    "$PY" "$CFG/workspace/scripts/verify_workspace.py" --workspace "$ROOT" || rc=$?
  fi
  exit "$rc"
fi

echo "工作区根目录: $ROOT"
echo "配置仓库: $CFG"
mkdir -p "$TRAE"
mkdir -p "$TRAE/skills"

LINK_ERR=0
link() { # link <link_path> <target_abs>
  local link_path="$1" target="$2"
  if [ ! -e "$target" ]; then
    echo "  [ERROR] 链接目标不存在：$target" >&2
    return 1
  fi
  if [ -L "$link_path" ]; then
    if [ "$link_path" -ef "$target" ]; then
      echo "  [skip] $link_path 已指向正确目标"
      return 0
    fi
    echo "  [ERROR] $link_path 已存在且指向错误目标（期望 $target）。请人工确认后处理。" >&2
    return 2
  elif [ -e "$link_path" ]; then
    echo "  [ERROR] $link_path 已存在且不是软链（可能被实体文件/目录占用）。请先备份，人工处理。" >&2
    return 2
  fi
  ln -s "$target" "$link_path"
  echo "  [ok] $link_path -> $target"
}

echo "[1/5] 挂载 .trae/rules / .trae/rules-stages 与 .trae/skills"
link "$TRAE/rules" "$CFG/workspace/rules" || LINK_ERR=$?
link "$TRAE/rules-stages" "$CFG/workspace/rules-stages" || LINK_ERR=$?

if [ -L "$TRAE/skills" ] || [ -f "$TRAE/skills" ]; then
  echo "  [ERROR] $TRAE/skills 已存在且不是普通目录，请先备份后人工处理。" >&2
  LINK_ERR=2
else
  for bucket in engineering productivity; do
    for skill_dir in "$CFG/skills/$bucket"/*/; do
      [ -f "${skill_dir}SKILL.md" ] || continue
      target="${skill_dir%/}"
      name="$(basename "$target")"
      link "$TRAE/skills/$name" "$target" || LINK_ERR=$?
    done
  done
fi

echo "[2/5] 挂载 AGENTS.md（工作区入口）"
link "$TRAE/AGENTS.md" "$CFG/workspace/AGENTS.md" || LINK_ERR=$?
if [ "$ROOT" = "$CFG" ]; then
  if [ -f "$ROOT/AGENTS.md" ]; then
    echo "  [skip] 根 AGENTS.md 保留本仓库贡献指南；工作区入口见 .trae/AGENTS.md"
  else
    link "$ROOT/AGENTS.md" "$CFG/workspace/AGENTS.md" || LINK_ERR=$?
  fi
else
  link "$ROOT/AGENTS.md" "$CFG/workspace/AGENTS.md" || LINK_ERR=$?
fi

echo "[3/5] 生成本地记忆文件（不覆盖已有文件）"
MEM_TPL="$CFG/workspace/config/project_memory.template.md"
if [ -f "$TRAE/project_memory.md" ]; then
  echo "  [skip] .trae/project_memory.md 已存在（不覆盖）"
elif [ ! -f "$MEM_TPL" ]; then
  echo "  [warn] 缺少记忆模板 workspace/config/project_memory.template.md，跳过生成"
else
  cp "$MEM_TPL" "$TRAE/project_memory.md"
  echo "  [ok] 已从 workspace/config/project_memory.template.md 生成 .trae/project_memory.md"
fi

if [ "$LINK_ERR" -ne 0 ]; then
  echo "[未完成] 存在路径冲突，请人工处理后重跑 setup.sh（可用 --check 只读排查）。" >&2
  exit 2
fi

if [ -z "$PY" ]; then
  echo "[ERROR] 未找到 python，无法执行双重验收；请安装 Python 3 后重跑" >&2
  exit 1
fi

echo "[4/5] 双重验收：技能在岗校验"
INIT_STATUS=0
if "$PY" "$CFG/workspace/scripts/bootstrap_skills.py" --verify --workspace "$ROOT"; then
  echo "  [ok] 技能在岗验收通过"
else
  INIT_STATUS=$?
  echo "  [ERROR] 技能在岗验收失败（退出码 ${INIT_STATUS}）" >&2
fi

echo "[5/5] 双重验收：工作区完整性校验"
if "$PY" "$CFG/workspace/scripts/verify_workspace.py" --workspace "$ROOT"; then
  echo "  [ok] 工作区验收通过"
else
  rc=$?
  echo "  [ERROR] 工作区验收失败（退出码 ${rc}）" >&2
  [ "$INIT_STATUS" -eq 0 ] && INIT_STATUS=$rc
fi

if [ "$INIT_STATUS" -ne 0 ]; then
  echo "[未完成] 挂载已完成，但验收未通过（退出码 ${INIT_STATUS}）；修复后重跑 setup.sh。" >&2
  exit "$INIT_STATUS"
fi

echo "完成：挂载与双重验收均已通过。"
echo "下一步：对 AI 说一句「初始化工作区」，按 workspace/AGENTS.md §3 选择初始化方式（只安装技能和规则 / 用默认值完成初始化 / 填写项目信息）并复检。"
