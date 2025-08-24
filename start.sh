#!/bin/bash
# -*- coding: utf-8 -*-
"""
端口监控管理器启动脚本

macOS/Linux 启动脚本
"""

# 脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

echo "🚀 启动端口监控管理器..."

# 检查 Python3
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3，请先安装 Python 3.7+"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ 创建虚拟环境失败"
        exit 1
    fi
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 检查依赖
echo "📋 检查依赖..."
if ! python3 -c "import PyQt6, psutil" 2>/dev/null; then
    echo "📦 安装依赖..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ 安装依赖失败"
        exit 1
    fi
fi

# 检查权限
echo "🔒 检查权限..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    echo "💡 在 macOS 上，某些功能需要管理员权限"
    echo "   如果需要完整的端口监控功能，请使用: sudo python3 main.py"
elif [[ "$OSTYPE" == "linux"* ]]; then
    # Linux
    echo "💡 在 Linux 上，某些功能需要管理员权限"
    echo "   如果需要完整的端口监控功能，请使用: sudo python3 main.py"
fi

# 启动应用程序
echo "✨ 启动应用程序..."
echo "================================================"

# 检查是否有显示服务器
if [[ -z "$DISPLAY" ]] && [[ "$OSTYPE" == "linux"* ]]; then
    echo "❌ 错误: 未检测到图形界面环境 (DISPLAY 变量未设置)"
    echo "   请在图形界面环境中运行此程序"
    exit 1
fi

# 启动主程序
python3 main.py

# 获取退出码
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo "👋 程序正常退出"
else
    echo "⚠️  程序异常退出，退出码: $EXIT_CODE"
fi

exit $EXIT_CODE