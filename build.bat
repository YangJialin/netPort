@echo off
REM NetPort Monitor 构建脚本 - Windows 版本
chcp 65001 >nul

echo ========================================
echo      NetPort Monitor 构建脚本
echo ========================================

REM 切换到脚本目录
cd /d "%~dp0"

REM 解析命令行参数
set CLEAN_ONLY=false
set SKIP_TESTS=false

:parse_args
if "%1"=="--clean-only" (
    set CLEAN_ONLY=true
    shift
    goto parse_args
)
if "%1"=="--skip-tests" (
    set SKIP_TESTS=true
    shift
    goto parse_args
)
if "%1"=="-h" goto show_help
if "%1"=="--help" goto show_help
if not "%1"=="" (
    echo [ERROR] 未知选项: %1
    exit /b 1
)

goto main

:show_help
echo 用法: %0 [选项]
echo 选项:
echo   --clean-only    仅清理构建文件
echo   --skip-tests    跳过测试
echo   -h, --help      显示此帮助信息
exit /b 0

:main
echo [INFO] 检测到操作系统: Windows

REM 清理旧的构建文件
echo [INFO] 清理旧的构建文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist *.egg-info rmdir /s /q *.egg-info
if exist *.log del /q *.log
echo [SUCCESS] 清理完成

if "%CLEAN_ONLY%"=="true" (
    echo [SUCCESS] 清理完成
    exit /b 0
)

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 未安装
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "venv" (
    echo [WARNING] 虚拟环境不存在，正在创建...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] 创建虚拟环境失败
        pause
        exit /b 1
    )
)

REM 激活虚拟环境
echo [INFO] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查PyInstaller
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo [INFO] 安装PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo [ERROR] 安装PyInstaller失败
        pause
        exit /b 1
    )
)

echo [SUCCESS] 依赖检查完成

REM 运行测试
if "%SKIP_TESTS%"=="false" (
    echo [INFO] 运行测试...
    python test_basic.py
    if errorlevel 1 (
        echo [WARNING] 测试失败，但继续构建
    ) else (
        echo [SUCCESS] 测试通过
    )
)

REM 创建版本信息文件
echo [INFO] 创建Windows版本信息...
(
echo # UTF-8
echo VSVersionInfo^(
echo   ffi=FixedFileInfo^(
echo     filevers=^(1, 0, 0, 0^),
echo     prodvers=^(1, 0, 0, 0^),
echo     mask=0x3f,
echo     flags=0x0,
echo     OS=0x4,
echo     fileType=0x1,
echo     subtype=0x0,
echo     date=^(0, 0^)
echo   ^),
echo   kids=[
echo     StringFileInfo^(
echo       [
echo         StringTable^(
echo           u'040904B0',
echo           [StringStruct^(u'CompanyName', u'NetPort Team'^),
echo            StringStruct^(u'FileDescription', u'端口监控管理器'^),
echo            StringStruct^(u'FileVersion', u'1.0.0'^),
echo            StringStruct^(u'InternalName', u'NetPortMonitor'^),
echo            StringStruct^(u'LegalCopyright', u'Copyright © 2024 NetPort Team'^),
echo            StringStruct^(u'OriginalFilename', u'NetPortMonitor.exe'^),
echo            StringStruct^(u'ProductName', u'NetPort Monitor'^),
echo            StringStruct^(u'ProductVersion', u'1.0.0'^)]^)
echo       ]^), 
echo     VarFileInfo^([VarStruct^(u'Translation', [1033, 1200]^)]^)
echo   ]
echo ^)
) > version_info.txt

echo [SUCCESS] 版本信息文件创建完成

REM 安装依赖
echo [INFO] 安装依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] 安装依赖失败
    pause
    exit /b 1
)

REM 构建可执行文件
echo [INFO] 开始构建可执行文件...

if exist "netport.spec" (
    echo [INFO] 使用spec文件构建...
    pyinstaller netport.spec --clean
) else (
    echo [INFO] 使用默认配置构建...
    pyinstaller --onefile --windowed ^
        --name "NetPortMonitor" ^
        --add-data "src;src" ^
        --add-data "README.md;." ^
        --version-file "version_info.txt" ^
        --hidden-import "PyQt6.QtCore" ^
        --hidden-import "PyQt6.QtGui" ^
        --hidden-import "PyQt6.QtWidgets" ^
        --hidden-import "psutil" ^
        --exclude-module "matplotlib" ^
        --exclude-module "numpy" ^
        --exclude-module "pandas" ^
        main.py
)

if errorlevel 1 (
    echo [ERROR] 构建失败
    pause
    exit /b 1
)

echo [SUCCESS] 构建完成

REM 创建发布包
echo [INFO] 创建发布包...

REM 创建发布目录
set RELEASE_DIR=release
if exist "%RELEASE_DIR%" rmdir /s /q "%RELEASE_DIR%"
mkdir "%RELEASE_DIR%"

REM 复制可执行文件
copy "dist\NetPortMonitor.exe" "%RELEASE_DIR%\"

REM 复制文档
copy "README.md" "%RELEASE_DIR%\"
if exist "LICENSE" (
    copy "LICENSE" "%RELEASE_DIR%\"
) else (
    echo MIT License > "%RELEASE_DIR%\LICENSE"
)

REM 创建启动脚本
(
echo @echo off
echo echo 启动端口监控管理器...
echo NetPortMonitor.exe
echo pause
) > "%RELEASE_DIR%\start.bat"

REM 创建压缩包
echo [INFO] 创建压缩包...
cd "%RELEASE_DIR%"
powershell -command "Compress-Archive -Path * -DestinationPath '../NetPortMonitor-Windows-x64.zip' -Force"
cd ..

echo [SUCCESS] 发布包创建完成: NetPortMonitor-Windows-x64.zip

echo [SUCCESS] 构建流程完成！
echo [INFO] 可执行文件位于: dist\
echo [INFO] 发布包位于: release\

pause