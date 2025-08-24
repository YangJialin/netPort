@echo off
REM 端口监控管理器启动脚本 - Windows 版本
chcp 65001 >nul

echo 🚀 启动端口监控管理器...

REM 切换到脚本目录
cd /d "%~dp0"

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到 Python，请先安装 Python 3.7+
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "venv" (
    echo 📦 创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ 创建虚拟环境失败
        pause
        exit /b 1
    )
)

REM 激活虚拟环境
echo 🔧 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查依赖
echo 📋 检查依赖...
python -c "import PyQt6, psutil" >nul 2>&1
if errorlevel 1 (
    echo 📦 安装依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ 安装依赖失败
        pause
        exit /b 1
    )
)

REM 检查权限
echo 🔒 检查权限...
echo 💡 在 Windows 上，某些功能需要管理员权限
echo    如果需要完整功能，请右键"以管理员身份运行"

REM 启动应用程序
echo ✨ 启动应用程序...
echo ================================================

python main.py

REM 检查退出码
if errorlevel 1 (
    echo ⚠️  程序异常退出
    pause
) else (
    echo 👋 程序正常退出
)

pause