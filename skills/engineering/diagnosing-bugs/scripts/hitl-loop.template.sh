#!/usr/bin/env bash
# 人在回路中的复现回路。
# 复制这个文件，编辑下面的步骤，然后运行它。
# agent 运行脚本；用户在各自的终端里按提示操作。
#
# 用法：
#   bash hitl-loop.template.sh
#
# 两个辅助函数：
#   step "<instruction>"          → 显示指令，等待 Enter
#   capture VAR "<question>"      → 显示问题，把回答读入 VAR
#
# 结束时，捕获到的值会以 KEY=VALUE 的形式打印出来，供 agent 解析。
#
# `capture` 会把它的值打印回终端，agent 在那里读取，
# 所以要用 capture 记录观察结果，把登录这类操作留给用户，用 `step`。

set -euo pipefail

step() {
  printf '\n>>> %s\n' "$1"
  read -r -p "    [完成请按 Enter] " _
}

capture() {
  local var="$1" question="$2" answer
  printf '\n>>> %s\n' "$question"
  read -r -p "    > " answer
  printf -v "$var" '%s' "$answer"
}

# --- 在下面编辑 ---------------------------------------------------------

step "打开 http://localhost:3000 的应用并登录。"

capture ERRORED "点击 'Export' 按钮。它抛出错误了吗？(y/n)"

capture ERROR_MSG "粘贴错误消息（没有就填 'none'）："

# --- 在上面编辑 ---------------------------------------------------------

printf '\n--- 已捕获 ---\n'
printf 'ERRORED=%s\n' "$ERRORED"
printf 'ERROR_MSG=%s\n' "$ERROR_MSG"
