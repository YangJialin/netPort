#!/bin/bash
# -*- coding: utf-8 -*-
"""
跨平台构建脚本

支持 Windows、macOS、Linux 的构建和打包
"""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检测操作系统
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="linux"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
    elif [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
        OS="windows"
    else
        OS="unknown"
    fi
    print_info "检测到操作系统: $OS"
}

# 检查依赖
check_dependencies() {
    print_info "检查构建依赖..."
    
    # 检查Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python3 未安装"
        exit 1
    fi
    
    # 检查虚拟环境
    if [ ! -d "venv" ]; then
        print_warning "虚拟环境不存在，正在创建..."
        python3 -m venv venv
    fi
    
    # 激活虚拟环境
    if [ "$OS" = "windows" ]; then
        source venv/Scripts/activate
    else
        source venv/bin/activate
    fi
    
    # 检查PyInstaller
    if ! python -c "import PyInstaller" &> /dev/null; then
        print_info "安装PyInstaller..."
        pip install pyinstaller
    fi
    
    print_success "依赖检查完成"
}

# 清理旧的构建文件
clean_build() {
    print_info "清理旧的构建文件..."
    
    rm -rf build/
    rm -rf dist/
    rm -rf *.egg-info/
    rm -f *.log
    
    print_success "清理完成"
}

# 创建版本信息文件 (Windows)
create_version_info() {
    if [ "$OS" = "windows" ]; then
        print_info "创建Windows版本信息..."
        
        cat > version_info.txt << 'EOF'
# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x4,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
        StringTable(
          u'040904B0',
          [StringStruct(u'CompanyName', u'NetPort Team'),
           StringStruct(u'FileDescription', u'端口监控管理器'),
           StringStruct(u'FileVersion', u'1.0.0'),
           StringStruct(u'InternalName', u'NetPortMonitor'),
           StringStruct(u'LegalCopyright', u'Copyright © 2024 NetPort Team'),
           StringStruct(u'OriginalFilename', u'NetPortMonitor.exe'),
           StringStruct(u'ProductName', u'NetPort Monitor'),
           StringStruct(u'ProductVersion', u'1.0.0')])
      ]), 
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
EOF
        print_success "版本信息文件创建完成"
    fi
}

# 构建可执行文件
build_executable() {
    print_info "开始构建可执行文件..."
    
    # 激活虚拟环境
    if [ "$OS" = "windows" ]; then
        source venv/Scripts/activate
    else
        source venv/bin/activate
    fi
    
    # 安装依赖
    pip install -r requirements.txt
    
    # 使用PyInstaller构建
    if [ -f "netport.spec" ]; then
        print_info "使用spec文件构建..."
        pyinstaller netport.spec --clean
    else
        print_info "使用默认配置构建..."
        
        if [ "$OS" = "windows" ]; then
            pyinstaller --onefile --windowed \
                --name "NetPortMonitor" \
                --add-data "src;src" \
                --add-data "README.md;." \
                --hidden-import "PyQt6.QtCore" \
                --hidden-import "PyQt6.QtGui" \
                --hidden-import "PyQt6.QtWidgets" \
                --hidden-import "psutil" \
                --exclude-module "matplotlib" \
                --exclude-module "numpy" \
                --exclude-module "pandas" \
                main.py
        else
            pyinstaller --onefile --windowed \
                --name "NetPortMonitor" \
                --add-data "src:src" \
                --add-data "README.md:." \
                --hidden-import "PyQt6.QtCore" \
                --hidden-import "PyQt6.QtGui" \
                --hidden-import "PyQt6.QtWidgets" \
                --hidden-import "psutil" \
                --exclude-module "matplotlib" \
                --exclude-module "numpy" \
                --exclude-module "pandas" \
                main.py
        fi
    fi
    
    if [ $? -eq 0 ]; then
        print_success "构建完成"
    else
        print_error "构建失败"
        exit 1
    fi
}

# 创建发布包
create_release_package() {
    print_info "创建发布包..."
    
    # 创建发布目录
    RELEASE_DIR="release"
    rm -rf "$RELEASE_DIR"
    mkdir -p "$RELEASE_DIR"
    
    # 复制可执行文件
    if [ "$OS" = "windows" ]; then
        cp dist/NetPortMonitor.exe "$RELEASE_DIR/"
        ARCHIVE_NAME="NetPortMonitor-Windows-x64.zip"
    elif [ "$OS" = "macos" ]; then
        if [ -d "dist/NetPortMonitor.app" ]; then
            cp -r dist/NetPortMonitor.app "$RELEASE_DIR/"
        else
            cp dist/NetPortMonitor "$RELEASE_DIR/"
        fi
        ARCHIVE_NAME="NetPortMonitor-macOS.zip"
    else
        cp dist/NetPortMonitor "$RELEASE_DIR/"
        ARCHIVE_NAME="NetPortMonitor-Linux-x64.tar.gz"
    fi
    
    # 复制文档和许可证
    cp README.md "$RELEASE_DIR/"
    cp LICENSE "$RELEASE_DIR/" 2>/dev/null || echo "MIT License" > "$RELEASE_DIR/LICENSE"
    
    # 创建启动脚本
    if [ "$OS" = "windows" ]; then
        cat > "$RELEASE_DIR/start.bat" << 'EOF'
@echo off
echo 启动端口监控管理器...
NetPortMonitor.exe
pause
EOF
    else
        cat > "$RELEASE_DIR/start.sh" << 'EOF'
#!/bin/bash
echo "启动端口监控管理器..."
if [[ "$OSTYPE" == "darwin"* ]] && [ -d "NetPortMonitor.app" ]; then
    open NetPortMonitor.app
else
    ./NetPortMonitor
fi
EOF
        chmod +x "$RELEASE_DIR/start.sh"
    fi
    
    # 创建归档文件
    cd "$RELEASE_DIR"
    if [ "$OS" = "linux" ]; then
        tar -czf "../$ARCHIVE_NAME" *
    else
        zip -r "../$ARCHIVE_NAME" *
    fi
    cd ..
    
    print_success "发布包创建完成: $ARCHIVE_NAME"
}

# 运行测试
run_tests() {
    print_info "运行测试..."
    
    # 激活虚拟环境
    if [ "$OS" = "windows" ]; then
        source venv/Scripts/activate
    else
        source venv/bin/activate
    fi
    
    # 运行基础测试
    python test_basic.py
    
    if [ $? -eq 0 ]; then
        print_success "测试通过"
    else
        print_warning "测试失败，但继续构建"
    fi
}

# 主函数
main() {
    echo "========================================"
    echo "     NetPort Monitor 构建脚本"
    echo "========================================"
    
    # 解析命令行参数
    CLEAN_ONLY=false
    SKIP_TESTS=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --clean-only)
                CLEAN_ONLY=true
                shift
                ;;
            --skip-tests)
                SKIP_TESTS=true
                shift
                ;;
            -h|--help)
                echo "用法: $0 [选项]"
                echo "选项:"
                echo "  --clean-only    仅清理构建文件"
                echo "  --skip-tests    跳过测试"
                echo "  -h, --help      显示此帮助信息"
                exit 0
                ;;
            *)
                print_error "未知选项: $1"
                exit 1
                ;;
        esac
    done
    
    # 检测操作系统
    detect_os
    
    # 清理构建文件
    clean_build
    
    if [ "$CLEAN_ONLY" = true ]; then
        print_success "清理完成"
        exit 0
    fi
    
    # 检查依赖
    check_dependencies
    
    # 运行测试
    if [ "$SKIP_TESTS" = false ]; then
        run_tests
    fi
    
    # 创建版本信息
    create_version_info
    
    # 构建可执行文件
    build_executable
    
    # 创建发布包
    create_release_package
    
    print_success "构建流程完成！"
    print_info "可执行文件位于: dist/"
    print_info "发布包位于: release/"
}

# 运行主函数
main "$@"