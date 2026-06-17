@echo off
chcp 65001 >nul
REM openclaw-cli.bat — WinClaw 运维工具箱
REM 位置: D:\5AI-Workspace\tools\openclaw-cli.bat

:menu
cls
echo ========================================
echo   WinClaw 运维工具箱
echo   %date% %time%
echo ========================================
echo.
echo   1. 系统状态快照
echo   2. 智能体健康检查
echo   3. 备份 D:\5AI-Workspace
echo   4. 查看最近日志
echo   5. 清理临时文件
echo   6. 导出 Cron 状态
echo   7. 重启 Gateway
echo   8. 退出
echo.
set /p choice="选择操作 [1-8]: "

if "%choice%"=="1" goto status
if "%choice%"=="2" goto health
if "%choice%"=="3" goto backup
if "%choice%"=="4" goto logs
if "%choice%"=="5" goto clean
if "%choice%"=="6" goto cron
if "%choice%"=="7" goto restart
if "%choice%"=="8" goto end
goto menu

:status
echo.
echo [系统状态]
uv run python D:\5AI-Workspace\tools\orchestrator.py health
pause
goto menu

:health
echo.
echo [智能体健康检查]
for %%d in (合同管理库 采购管理库 投标管理库 经营分析库) do (
    if exist "D:\5AI-Workspace\%%d\MEMORY.md" (
        echo   %%d: OK
    ) else (
        echo   %%d: MEMORY.md 缺失
    )
)
echo.
echo [Cron 最近状态]
uv run python -c "import json; exec(open('D:\\4bendiku\\tools\\_cron_status.py').read())" 2>nul || echo   需要 openclaw CLI 查询
pause
goto menu

:backup
echo.
echo [执行备份]
robocopy D:\5AI-Workspace D:\backup\4bendiku_manual /MIR /R:2 /W:5 /XD .venv .git node_modules .openclaw /NFL /NDL
echo 备份完成: D:\backup\4bendiku_manual
pause
goto menu

:logs
echo.
echo [最近 30 行日志]
type "C:\Users\Administrator\AppData\Roaming\winclaw\logs\winclaw-%date:~0,4%-%date:~5,2%-%date:~8,2%.log" 2>nul | findstr /v "chat.history:debug" | powershell -Command "$input | Select-Object -Last 30"
if errorlevel 1 echo   今日日志不可用
pause
goto menu

:clean
echo.
echo [清理临时文件]
if exist "D:\5AI-Workspace\tmp\*" del /q "D:\5AI-Workspace\tmp\*" 2>nul
for /f "delims=" %%f in ('dir /s /b D:\5AI-Workspace\*.pyc 2^>nul') do del /q "%%f" 2>nul
for /f "delims=" %%f in ('dir /s /b D:\5AI-Workspace\__pycache__ 2^>nul') do rd /s /q "%%f" 2>nul
echo 清理完成
pause
goto menu

:cron
echo.
echo [Cron 作业列表]
echo 查询中...（需在 OpenClaw 对话中执行 cron list）
pause
goto menu

:restart
echo.
echo [重启 Gateway]
echo 请在 OpenClaw 对话中执行: gateway restart
pause
goto menu

:end
exit /b 0
