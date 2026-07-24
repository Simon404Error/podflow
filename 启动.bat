@echo off
chcp 65001 >nul
title PodFlow - AI 播客生成平台

:: ============================================
:: PodFlow 一键启动脚本
:: ============================================

cd /d "%~dp0"

echo.
echo   ╔══════════════════════════════════╗
echo   ║      PodFlow AI 播客生成平台      ║
echo   ║      正在启动...                  ║
echo   ╚══════════════════════════════════╝
echo.

:: 1. 检查 Python
echo   [1/4] 检查 Python 环境...
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo   [错误] 未找到 Python，请先安装 Python 3.11+
    echo   下载地址：https://www.python.org/downloads/
    pause
    exit /b 1
)
for /f "tokens=2" %%v in ('python --version 2^>^&1') do echo         已找到 Python %%v

:: 2. 检查并安装后端依赖
echo.
echo   [2/4] 检查后端依赖...
cd /d "%~dp0backend"
python -c "import uvicorn, notebooklm" 2>nul
if %errorlevel% neq 0 (
    echo         正在安装 Python 依赖包（首次运行可能需要几分钟）...
    pip install -r requirements.txt -q
    if %errorlevel% neq 0 (
        echo   [错误] 依赖安装失败，请检查网络连接后重试
        pause
        exit /b 1
    )
    echo         依赖安装完成
) else (
    echo         依赖已就绪
)

:: 3. 检查前端构建
echo.
echo   [3/4] 检查前端页面...
cd /d "%~dp0frontend"
if not exist "out\index.html" (
    echo         正在构建前端页面（首次运行可能需要几分钟）...
    where node >nul 2>&1
    if %errorlevel% neq 0 (
        echo   [错误] 未找到 Node.js，请先安装 Node.js 18+
        echo   下载地址：https://nodejs.org/
        pause
        exit /b 1
    )
    if not exist "node_modules\" (
        echo         安装前端依赖...
        call npm install --silent
    )
    call npm run build --silent
    if %errorlevel% neq 0 (
        echo   [错误] 前端构建失败
        pause
        exit /b 1
    )
    echo         前端构建完成
) else (
    echo         前端页面已就绪
)

:: 4. 启动服务
echo.
echo   [4/4] 启动服务...
echo.
echo   ╔══════════════════════════════════╗
echo   ║  服务已启动！                     ║
echo   ║  浏览器将自动打开                 ║
echo   ║  访问地址：http://localhost:8000  ║
echo   ║                                   ║
echo   ║  首次使用请先登录 NotebookLM：     ║
echo   ║  在本窗口按 Ctrl+C 停止服务后      ║
echo   ║  执行：                           ║
echo   ║    notebooklm login               ║
echo   ╚══════════════════════════════════╝
echo.

:: 打开浏览器
start http://localhost:8000

:: 启动后端服务
cd /d "%~dp0backend"
uvicorn app.main:app --host 0.0.0.0 --port 8000

pause
