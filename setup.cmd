@echo off
chcp 65001 >nul
rem TRAE 工作区一键挂载（Windows：目录 Junction，文件硬链接）
rem 用法：setup.cmd                      挂载到本配置仓库根（工作区根 = 配置仓库）
rem       setup.cmd <工作区根路径>        挂载到指定项目根（配置仓库可放在任意位置）
rem       setup.cmd --check [<工作区根>]   只读校验：技能在岗 + 工作区完整性
setlocal enabledelayedexpansion

for %%i in ("%~dp0.") do set "CFG=%%~fi"

if "%~1"=="--check" (
  set "CHECK_ONLY=1"
  shift
) else (
  set "CHECK_ONLY=0"
)

if "%~1"=="" (
  set "ROOT=!CFG!"
) else (
  if not exist "%~1\" (
    echo [ERROR] 工作区目录不存在：%~1 1>&2
    exit /b 2
  )
  for %%i in ("%~1") do set "ROOT=%%~fi"
)
set "TRAE=!ROOT!\.trae"

if not exist "!CFG!\workspace\scripts\required_skills.json" goto bad_layout
if not exist "!CFG!\skills\" goto bad_layout
if not exist "!CFG!\workspace\rules\" goto bad_layout
goto layout_ok

:bad_layout
echo [ERROR] 配置仓库不完整：缺少 workspace\scripts\required_skills.json 或 skills\ 或 workspace\rules\（!CFG!） 1>&2
exit /b 2

:layout_ok
set "PY="
where python >nul 2>&1
if not errorlevel 1 set "PY=python"

if "!CHECK_ONLY!"=="1" (
  if not defined PY (
    echo [ERROR] 未找到 python，无法执行校验；请安装 Python 3 1>&2
    exit /b 1
  )
  python "!CFG!\workspace\scripts\bootstrap_skills.py" --verify --workspace "!ROOT!"
  if errorlevel 1 exit /b !ERRORLEVEL!
  python "!CFG!\workspace\scripts\verify_workspace.py" --workspace "!ROOT!"
  exit /b !ERRORLEVEL!
)

echo 工作区根目录: !ROOT!
echo 配置仓库: !CFG!
if not exist "!TRAE!" mkdir "!TRAE!"
if errorlevel 1 (
  echo [ERROR] 无法创建 !TRAE! 1>&2
  exit /b 1
)

echo [1/5] 挂载 .trae\rules / .trae\rules-stages 与 .trae\skills
call :link_dir "!TRAE!\rules" "!CFG!\workspace\rules"
if errorlevel 1 exit /b 1
call :link_dir "!TRAE!\rules-stages" "!CFG!\workspace\rules-stages"
if errorlevel 1 exit /b 1

if exist "!TRAE!\skills" (
  if not exist "!TRAE!\skills\" (
    echo [ERROR] !TRAE!\skills 已存在且不是目录，请先备份后人工处理。 1>&2
    exit /b 1
  )
  fsutil reparsepoint query "!TRAE!\skills" >nul 2>&1
  if not errorlevel 1 (
    echo [ERROR] !TRAE!\skills 是 Junction，请先移除后重跑，避免把技能链接写回配置仓库。 1>&2
    exit /b 1
  )
) else (
  mkdir "!TRAE!\skills"
  if errorlevel 1 (
    echo [ERROR] 无法创建 !TRAE!\skills 1>&2
    exit /b 1
  )
)

for %%b in ("!CFG!\skills\engineering" "!CFG!\skills\productivity") do (
  for /d %%d in ("%%~fb\*") do (
    if exist "%%~fd\SKILL.md" (
      call :link_dir "!TRAE!\skills\%%~nxd" "%%~fd"
      if errorlevel 1 exit /b 1
    )
  )
)

echo [2/5] 挂载 AGENTS.md（工作区入口）
call :link_file "!TRAE!\AGENTS.md" "!CFG!\workspace\AGENTS.md"
if errorlevel 1 exit /b 1
if /I "!ROOT!"=="!CFG!" (
  if exist "!ROOT!\AGENTS.md" (
    echo   [skip] 根 AGENTS.md 保留本仓库贡献指南；工作区入口见 .trae\AGENTS.md
  ) else (
    call :link_file "!ROOT!\AGENTS.md" "!CFG!\workspace\AGENTS.md"
    if errorlevel 1 exit /b 1
  )
) else (
  call :link_file "!ROOT!\AGENTS.md" "!CFG!\workspace\AGENTS.md"
  if errorlevel 1 exit /b 1
)

echo [3/5] 生成本地记忆文件（不覆盖已有文件）
set "MEMTPL=!CFG!\workspace\config\project_memory.template.md"
if exist "!TRAE!\project_memory.md" (
  echo   [skip] .trae\project_memory.md 已存在（不覆盖）
  goto :mem_done
)
if not exist "!MEMTPL!" (
  echo   [warn] 缺少记忆模板 workspace\config\project_memory.template.md，跳过生成
  goto :mem_done
)
copy "!MEMTPL!" "!TRAE!\project_memory.md" >nul
if errorlevel 1 (
  echo [ERROR] 无法生成 .trae\project_memory.md 1>&2
  exit /b 1
)
echo   [ok] 已从 workspace\config\project_memory.template.md 生成 .trae\project_memory.md
:mem_done

if not defined PY (
  echo [ERROR] 未找到 python，无法执行双重验收；请安装 Python 3 后重跑 1>&2
  exit /b 1
)

set "INIT_STATUS=0"
echo [4/5] 双重验收：技能在岗校验
python "!CFG!\workspace\scripts\bootstrap_skills.py" --verify --workspace "!ROOT!"
set "STEP_STATUS=!ERRORLEVEL!"
if not "!STEP_STATUS!"=="0" (
  echo [ERROR] 技能在岗验收失败（退出码 !STEP_STATUS!） 1>&2
  set "INIT_STATUS=!STEP_STATUS!"
)

echo [5/5] 双重验收：工作区完整性校验
python "!CFG!\workspace\scripts\verify_workspace.py" --workspace "!ROOT!"
set "STEP_STATUS=!ERRORLEVEL!"
if not "!STEP_STATUS!"=="0" (
  echo [ERROR] 工作区验收失败（退出码 !STEP_STATUS!） 1>&2
  if "!INIT_STATUS!"=="0" set "INIT_STATUS=!STEP_STATUS!"
)

if not "!INIT_STATUS!"=="0" (
  echo [未完成] 挂载已完成，但验收未通过（退出码 !INIT_STATUS!）；修复后重跑 setup.cmd。 1>&2
  exit /b !INIT_STATUS!
)

echo 完成：挂载与双重验收均已通过。
echo 下一步：对 AI 说一句「初始化工作区」，按 workspace\AGENTS.md 第 3 节选择初始化方式并复检。
exit /b 0

:link_dir
rem %~1 Junction 位置  %~2 目录目标（绝对路径）
if not exist "%~2\" (
  echo   [ERROR] 目标不存在：%~2 1>&2
  exit /b 1
)
if exist "%~1\" goto dir_exists
if exist "%~1" goto dir_exists
mklink /J "%~1" "%~2" >nul
if errorlevel 1 (
  echo   [ERROR] mklink /J 失败：%~1 1>&2
  exit /b 1
)
echo   [ok] %~1 -=J=- %~2
exit /b 0

:dir_exists
fsutil reparsepoint query "%~1" >nul 2>&1
if not errorlevel 1 (
  echo   [skip] %~1 已是 Junction（目标由工作区验收复核）
  exit /b 0
)
echo   [ERROR] %~1 已存在且不是 Junction。请先备份，人工处理后再重跑。 1>&2
exit /b 1

:link_file
rem %~1 文件链接位置  %~2 文件目标（绝对路径）
if not exist "%~2" (
  echo   [ERROR] 文件目标不存在：%~2 1>&2
  exit /b 1
)
if exist "%~1" goto file_exists
mklink /H "%~1" "%~2" >nul
if errorlevel 1 (
  echo   [ERROR] mklink /H 失败：%~1 1>&2
  exit /b 1
)
echo   [ok] %~1 =硬链接= %~2
exit /b 0

:file_exists
fc /b "%~1" "%~2" >nul 2>&1
if not errorlevel 1 (
  echo   [skip] %~1 与正本内容一致
  exit /b 0
)
echo   [ERROR] %~1 已存在且与正本不同，请备份后人工处理。 1>&2
exit /b 1
