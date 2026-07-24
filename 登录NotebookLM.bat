@echo off
chcp 65001 >nul
title PodFlow - NotebookLM 登录

echo.
echo   ╔══════════════════════════════════╗
echo   ║    NotebookLM 账号登录            ║
echo   ╚══════════════════════════════════╝
echo.
echo   将打开浏览器，请在浏览器中登录你的 Google 账号。
echo   登录完成后浏览器会自动关闭。
echo.

cd /d "%~dp0backend"

:: 确保依赖已安装
python -c "import notebooklm" 2>nul
if %errorlevel% neq 0 (
    echo   正在安装依赖...
    pip install -r requirements.txt -q
)

echo   正在启动登录流程...
python -c "import asyncio; from notebooklm import NotebookLMClient; asyncio.run(NotebookLMClient.login_and_store(storage_dir='./.nlm_sessions'))"

if %errorlevel% equ 0 (
    echo.
    echo   [成功] NotebookLM 登录完成！
) else (
    echo.
    echo   [失败] 登录未成功，请重试。
)

pause
