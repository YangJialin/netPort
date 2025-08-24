# 跨平台端口监控管理桌面程序

一个现代化、美观的跨平台桌面端口监控管理程序，使用 Qt6 + Python 实现。

## 功能特性

### 核心功能
- **实时端口监控**：监控 TCP/UDP 端口占用状态
- **进程管理**：识别并管理占用端口的进程
- **防火墙控制**：开放/关闭端口外部访问
- **智能搜索**：多维度搜索和过滤功能
- **现代UI**：支持深色/浅色主题的原生Qt界面
- **跨平台**：支持 Windows、macOS、Linux

### 搜索功能
- 端口号搜索：直接输入端口号（如 `8080`）
- 进程名搜索：输入进程名称（如 `nginx`）
- 协议类型：输入 `TCP` 或 `UDP`
- 连接状态：输入 `listening`、`established` 等
- PID 搜索：输入 `pid:1234`
- IP 地址：输入 IP 地址片段

### 操作功能
- **终止进程**：右键菜单或点击“终止”按钮
- **防火墙管理**：点击“防火墙”按钮开放/关闭端口
- **实时监控**：点击“开始监控”启动自动刷新
- **主题切换**：点击“切换主题”在深色/浅色主题间切换

## 技术架构

- **GUI框架**：PyQt6
- **系统信息**：psutil
- **架构模式**：MVC + 事件总线
- **主题系统**：Qt样式表

## 快速开始

### 自动启动（推荐）

**macOS/Linux:**
```bash
./start.sh
```

**Windows:**
```cmd
start.bat
```

或双击对应的启动脚本文件。

### 手动安装

1. **克隆或下载项目**
```bash
git clone <repository-url>
cd netPort
```

2. **创建虚拟环境**
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **运行程序**
```bash
python main.py
```

### 测试功能

运行基础功能测试：
```bash
python test_basic.py
```

## 项目结构

```
netPort/
├── src/                    # 源代码目录
│   ├── models/            # 数据模型
│   │   ├── enums.py         # 枚举类型定义
│   │   ├── port_model.py    # 端口信息模型
│   │   └── process_model.py # 进程信息模型
│   ├── services/          # 业务服务
│   │   ├── firewall_manager.py  # 防火墙管理
│   │   ├── port_monitor.py      # 端口监控服务
│   │   ├── process_manager.py   # 进程管理服务
│   │   └── search_service.py    # 搜索服务
│   ├── ui/                # 用户界面
│   │   ├── themes.py        # 主题管理
│   │   └── main_window.py   # 主窗口
│   ├── utils/             # 工具类
│   │   └── event_bus.py     # 事件总线和状态管理
│   └── __init__.py
├── resources/             # 资源文件
├── tests/                 # 测试文件
├── venv/                  # Python虚拟环境
├── main.py               # 主程序入口
├── test_basic.py         # 基础功能测试
├── requirements.txt      # 依赖配置
├── start.sh              # Linux/macOS 启动脚本
├── start.bat             # Windows 启动脚本
└── README.md             # 项目说明
```

### 核心模块介绍

- **models**: 定义数据结构，包括端口信息、进程信息等
- **services**: 实现核心业务逻辑，包括监控、搜索、管理功能
- **ui**: 用户界面实现，基于 PyQt6
- **utils**: 工具类和帮助函数

## 权限说明

不同功能需要不同的系统权限：

| 功能 | 所需权限 | 说明 |
|------|----------|------|
| 查看端口信息 | 普通用户 | 基本查看功能，可能显示信息有限 |
| 完整端口监控 | 管理员 | 需要管理员权限获取完整网络连接信息 |
| 终止进程 | 管理员/sudo | 终止其他用户或系统进程 |
| 修改防火墙规则 | 管理员/sudo | 系统级防火墙配置 |

### 以管理员身份运行

**Windows:**
- 右键点击 `start.bat`
- 选择“以管理员身份运行”

**macOS:**
```bash
sudo python3 main.py
```

**Linux:**
```bash
sudo python3 main.py
```

## 注意事项

- 本程序仅供学习和合法的系统管理使用
- 请勿在生产环境中随意终止系统进程
- 修改防火墙规则前请确保了解其影响
- 建议在测试环境中先进行功能验证

## 故障排除

### 常见问题

1. **程序启动失败**
   - 检查 Python 版本（需要 3.7+）
   - 运行 `python test_basic.py` 测试基础功能
   - 检查依赖安装：`pip list | grep PyQt6`

2. **无法获取端口信息**
   - 在 macOS/Linux 上使用 `sudo` 运行
   - 在 Windows 上以管理员身份运行

3. **界面显示异常**
   - 尝试切换主题（深色/浅色）
   - 检查系统的高DPI设置

4. **防火墙操作失败**
   - 确认具有管理员权限
   - 检查防火墙服务是否启用
   - macOS 用户注意：系统主要使用应用程序防火墙

### 日志文件

程序运行时会生成 `netport.log` 日志文件，包含详细的运行信息和错误日志。

### 性能优化

- 默认刷新间隔为 1 秒，可在设置中调整
- 大量端口时建议停用实时监控，使用手动刷新
- 搜索功能使用索引优化，支持大量数据快速查找

## 许可证

MIT License