# -*- coding: utf-8 -*-
"""
UI组件库

包含各种自定义UI组件
"""

import logging
from typing import Optional, List, Callable
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QLineEdit, QPushButton, QLabel, QComboBox, QCheckBox, QSpinBox,
    QGroupBox, QFrame, QSplitter, QTabWidget, QTextEdit, QProgressBar,
    QSlider, QMenuBar, QMenu, QToolBar, QStatusBar, QSystemTrayIcon,
    QMessageBox, QDialog, QDialogButtonBox, QFormLayout, QListWidget,
    QTreeWidget, QTreeWidgetItem, QSizePolicy, QScrollArea, QGridLayout
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QThread, pyqtSlot
from PyQt6.QtGui import QAction, QIcon, QFont, QPixmap, QPainter, QColor

# Fluent UI 组件导入
from qfluentwidgets import (
    TableWidget, CardWidget, PushButton, ToolButton, FluentIcon,
    ComboBox, SearchLineEdit, ProgressBar, InfoBadge, InfoBadgePosition
)

from ..models.enums import AppEvent, Protocol, PortState, ThemeType
from ..models.port_model import PortInfo
from ..utils.event_bus import get_event_bus


logger = logging.getLogger(__name__)


class CustomMenuBar(QMenuBar):
    """自定义菜单栏"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_menus()
    
    def setup_menus(self):
        """设置菜单"""
        # 文件菜单
        file_menu = self.addMenu("文件(&F)")
        
        # 导出数据
        export_action = QAction("导出端口信息(&E)", self)
        export_action.setShortcut("Ctrl+E")
        export_action.triggered.connect(self.export_data)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        # 退出
        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.parent().close)
        file_menu.addAction(exit_action)
        
        # 监控菜单
        monitor_menu = self.addMenu("监控(&M)")
        
        # 开始/停止监控
        self.start_action = QAction("开始监控(&S)", self)
        self.start_action.setShortcut("F5")
        self.start_action.triggered.connect(self.toggle_monitoring)
        monitor_menu.addAction(self.start_action)
        
        # 刷新
        refresh_action = QAction("刷新(&R)", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self.refresh_data)
        monitor_menu.addAction(refresh_action)
        
        monitor_menu.addSeparator()
        
        # 设置刷新间隔
        interval_menu = monitor_menu.addMenu("刷新间隔(&I)")
        intervals = [("0.5秒", 0.5), ("1秒", 1.0), ("2秒", 2.0), ("5秒", 5.0)]
        for text, interval in intervals:
            action = QAction(text, self)
            action.triggered.connect(lambda checked, i=interval: self.set_refresh_interval(i))
            interval_menu.addAction(action)
        
        # 视图菜单
        view_menu = self.addMenu("视图(&V)")
        
        # 主题切换
        theme_menu = view_menu.addMenu("主题(&T)")
        
        dark_action = QAction("深色主题(&D)", self)
        dark_action.triggered.connect(lambda: self.set_theme("dark"))
        theme_menu.addAction(dark_action)
        
        light_action = QAction("浅色主题(&L)", self)
        light_action.triggered.connect(lambda: self.set_theme("light"))
        theme_menu.addAction(light_action)
        
        view_menu.addSeparator()
        
        # 显示选项
        self.show_system_action = QAction("显示系统进程(&S)", self)
        self.show_system_action.setCheckable(True)
        self.show_system_action.toggled.connect(self.toggle_system_processes)
        view_menu.addAction(self.show_system_action)
        
        # 工具菜单
        tools_menu = self.addMenu("工具(&T)")
        
        # 防火墙管理
        firewall_action = QAction("防火墙管理(&F)", self)
        firewall_action.triggered.connect(self.open_firewall_manager)
        tools_menu.addAction(firewall_action)
        
        # 进程管理器
        process_action = QAction("进程管理器(&P)", self)
        process_action.triggered.connect(self.open_process_manager)
        tools_menu.addAction(process_action)
        
        # 帮助菜单
        help_menu = self.addMenu("帮助(&H)")
        
        # 关于
        about_action = QAction("关于(&A)", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def export_data(self):
        """导出数据"""
        get_event_bus().emit_event(AppEvent.REFRESH_DATA, "export")
    
    def toggle_monitoring(self):
        """切换监控状态"""
        # 这里需要获取当前监控状态
        get_event_bus().emit_event(AppEvent.START_MONITORING)
    
    def refresh_data(self):
        """刷新数据"""
        get_event_bus().emit_event(AppEvent.REFRESH_DATA)
    
    def set_refresh_interval(self, interval: float):
        """设置刷新间隔"""
        get_event_bus().emit_event(AppEvent.FILTER_CHANGED, {"refresh_interval": interval})
    
    def set_theme(self, theme_name: str):
        """设置主题"""
        get_event_bus().emit_event(AppEvent.THEME_CHANGED, theme_name)
    
    def toggle_system_processes(self, show: bool):
        """切换系统进程显示"""
        get_event_bus().emit_event(AppEvent.FILTER_CHANGED, {"show_system": show})
    
    def open_firewall_manager(self):
        """打开防火墙管理器"""
        # TODO: 实现防火墙管理对话框
        QMessageBox.information(self, "提示", "防火墙管理功能正在开发中...")
    
    def open_process_manager(self):
        """打开进程管理器"""
        # TODO: 实现进程管理对话框
        QMessageBox.information(self, "提示", "进程管理功能正在开发中...")
    
    def show_about(self):
        """显示关于对话框"""
        QMessageBox.about(self, "关于", 
                         "端口监控管理器 v1.0\n\n"
                         "一个现代化的跨平台端口监控管理工具\n\n"
                         "技术栈: Python + PyQt6\n"
                         "作者: NetPort Team\n"
                         "许可证: MIT License")


class CustomToolBar(QToolBar):
    """自定义工具栏"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_toolbar()
    
    def setup_toolbar(self):
        """设置工具栏"""
        self.setMovable(False)
        
        # 设置工具栏样式
        self.setStyleSheet("""
            QToolBar {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                border: none;
                border-bottom: 1px solid #e9ecef;
                spacing: 8px;
                padding: 4px 8px;
            }
            QToolBar QAction {
                padding: 6px 12px;
                margin: 2px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 500;
                color: #495057;
                background: transparent;
            }
            QToolBar QAction:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #e9ecef, stop:1 #dee2e6);
                color: #212529;
            }
            QToolBar QAction:pressed {
                background: #adb5bd;
                color: white;
            }
            QToolBar QLineEdit {
                border: 1px solid #ced4da;
                border-radius: 6px;
                padding: 6px 12px;
                background: white;
                font-size: 12px;
            }
            QToolBar QLineEdit:focus {
                border: 2px solid #007bff;
                outline: none;
            }
            QToolBar QComboBox {
                border: 1px solid #ced4da;
                border-radius: 6px;
                padding: 4px 8px;
                background: white;
                font-size: 12px;
                min-width: 80px;
            }
            QToolBar QComboBox:hover {
                border: 1px solid #adb5bd;
            }
            QToolBar QComboBox:focus {
                border: 2px solid #007bff;
            }
            QToolBar QComboBox::drop-down {
                border: none;
                background: transparent;
            }
            QToolBar QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid #6c757d;
                width: 0;
                height: 0;
            }
        """)
        
        # 监控控制
        self.start_action = QAction("开始", self)
        self.start_action.setToolTip("开始监控端口")
        self.start_action.triggered.connect(self.toggle_monitoring)
        self.addAction(self.start_action)
        
        # 刷新
        refresh_action = QAction("刷新", self)
        refresh_action.setToolTip("立即刷新端口信息")
        refresh_action.triggered.connect(self.refresh_data)
        self.addAction(refresh_action)
        
        self.addSeparator()
        
        # 搜索框
        self.addWidget(QLabel("搜索:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入端口号、进程名或协议...")
        self.search_input.setMaximumWidth(200)
        self.search_input.textChanged.connect(self.on_search_changed)
        self.addWidget(self.search_input)
        
        # 清空搜索
        clear_action = QAction("清空", self)
        clear_action.setToolTip("清空搜索")
        clear_action.triggered.connect(self.clear_search)
        self.addAction(clear_action)
        
        self.addSeparator()
        
        # 过滤选项
        self.protocol_combo = QComboBox()
        self.protocol_combo.addItems(["全部协议", "TCP", "UDP"])
        self.protocol_combo.currentTextChanged.connect(self.on_filter_changed)
        self.addWidget(self.protocol_combo)
        
        self.state_combo = QComboBox()
        self.state_combo.addItems(["全部状态", "监听中", "已建立", "等待中"])
        self.state_combo.currentTextChanged.connect(self.on_filter_changed)
        self.addWidget(self.state_combo)
        
        self.addSeparator()
        
        # 主题切换
        theme_action = QAction("主题", self)
        theme_action.setToolTip("切换深色/浅色主题")
        theme_action.triggered.connect(self.toggle_theme)
        self.addAction(theme_action)
        
        # 面板切换
        panel_action = QAction("面板", self)
        panel_action.setToolTip("切换右侧面板显示")
        panel_action.setCheckable(True)
        panel_action.setChecked(True)  # 默认显示
        panel_action.triggered.connect(self.toggle_side_panel)
        self.addAction(panel_action)
        self.panel_action = panel_action
        
        # 弹性空间
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.addWidget(spacer)
        
        # 状态指示
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("""
            QLabel { 
                color: #6c757d;
                font-size: 12px;
                padding: 4px 8px;
                background: #f8f9fa;
                border-radius: 4px;
            }
        """)
        self.addWidget(self.status_label)
    
    def toggle_monitoring(self):
        """切换监控状态"""
        if self.start_action.text() == "开始":
            get_event_bus().emit_event(AppEvent.START_MONITORING)
            self.start_action.setText("停止")
            self.status_label.setText("监控中...")
            self.status_label.setStyleSheet("""
                QLabel { 
                    color: #155724;
                    font-size: 12px;
                    padding: 4px 8px;
                    background: #d4edda;
                    border-radius: 4px;
                }
            """)
        else:
            get_event_bus().emit_event(AppEvent.STOP_MONITORING)
            self.start_action.setText("开始")
            self.status_label.setText("已停止")
            self.status_label.setStyleSheet("""
                QLabel { 
                    color: #721c24;
                    font-size: 12px;
                    padding: 4px 8px;
                    background: #f8d7da;
                    border-radius: 4px;
                }
            """)
    
    def refresh_data(self):
        """刷新数据"""
        get_event_bus().emit_event(AppEvent.REFRESH_DATA)
        self.status_label.setText("刷新中...")
    
    def on_search_changed(self, text: str):
        """搜索变化"""
        get_event_bus().emit_event(AppEvent.SEARCH_PORTS, text)
    
    def clear_search(self):
        """清空搜索"""
        self.search_input.clear()
    
    def on_filter_changed(self):
        """过滤条件变化"""
        filters = {
            "protocol": self.protocol_combo.currentText(),
            "state": self.state_combo.currentText()
        }
        get_event_bus().emit_event(AppEvent.FILTER_CHANGED, filters)
    
    def toggle_theme(self):
        """切换主题"""
        from ..ui.themes import get_theme_manager
        get_theme_manager().toggle_theme()
    
    def toggle_side_panel(self):
        """切换右侧面板显示"""
        get_event_bus().emit_event(AppEvent.TOGGLE_SIDE_PANEL)


class FluentPortTable(TableWidget):
    """基于Fluent Design的端口表格组件"""
    
    port_selected = pyqtSignal(object)  # PortInfo
    process_kill_requested = pyqtSignal(int)  # pid
    firewall_toggle_requested = pyqtSignal(int, str)  # port, protocol
    process_details_requested = pyqtSignal(int)  # pid
    
    def __init__(self):
        super().__init__()
        self.current_ports = []
        self.setup_table()
        self.setup_context_menu()
    
    def setup_table(self):
        """设置表格"""
        # 设置列
        headers = ["端口", "协议", "状态", "进程名", "PID", "本地地址", "远程地址", "CPU%", "内存%", "操作"]
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        
        # 设置表格属性
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSortingEnabled(True)
        self.setShowGrid(True)
        
        # 设置列宽和列的调整模式
        header = self.horizontalHeader()
        
        # 设置各列的调整模式
        widths = [80, 60, 100, 150, 80, 140, 140, 80, 80, 200]  # 增加操作列宽度到200px
        for i, width in enumerate(widths):
            self.setColumnWidth(i, width)
            if i == 9:  # 操作列（第10列）
                header.setSectionResizeMode(i, header.ResizeMode.Fixed)  # 操作列固定不可调整
            else:
                header.setSectionResizeMode(i, header.ResizeMode.Interactive)  # 其他列可调整
        
        # 连接信号
        self.itemSelectionChanged.connect(self.on_selection_changed)
        self.itemDoubleClicked.connect(self.on_item_double_clicked)
    
    def setup_context_menu(self):
        """设置右键菜单"""
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
    
    def show_context_menu(self, position):
        """显示右键菜单"""
        item = self.itemAt(position)
        if not item:
            return
        
        row = item.row()
        if row >= len(self.current_ports):
            return
        
        port_info = self.current_ports[row]
        
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        
        # 复制信息
        copy_action = menu.addAction("复制端口信息")
        copy_action.triggered.connect(lambda: self.copy_port_info(port_info))
        
        menu.addSeparator()
        
        # 进程操作
        if port_info.process_id:
            kill_action = menu.addAction(f"终止进程 (PID: {port_info.process_id})")
            kill_action.triggered.connect(lambda: self.process_kill_requested.emit(port_info.process_id))
            
            details_action = menu.addAction("查看进程详情")
            details_action.triggered.connect(lambda: self.show_process_details(port_info.process_id))
        
        menu.addSeparator()
        
        # 防火墙操作
        fw_action = menu.addAction("管理防火墙规则")
        fw_action.triggered.connect(lambda: self.firewall_toggle_requested.emit(
            port_info.port, port_info.protocol.value))
        
        menu.exec(self.mapToGlobal(position))
    
    def copy_port_info(self, port_info: PortInfo):
        """复制端口信息到剪贴板"""
        from PyQt6.QtGui import QGuiApplication
        
        text = f"""端口信息:
端口: {port_info.port}
协议: {port_info.protocol.value.upper()}
状态: {port_info.state.value}
进程: {port_info.process_display_name}
本地地址: {port_info.local_address}
远程地址: {port_info.remote_address or '无'}"""
        
        QGuiApplication.clipboard().setText(text)
        logger.info("端口信息已复制到剪贴板")
    
    def show_process_details(self, pid: int):
        """显示进程详情"""
        self.process_details_requested.emit(pid)
    
    def update_ports(self, ports: List[PortInfo]):
        """更新端口数据"""
        self.current_ports = ports
        self.setRowCount(len(ports))
        
        for row, port in enumerate(ports):
            # 端口
            self.setItem(row, 0, QTableWidgetItem(str(port.port)))
            
            # 协议
            protocol_item = QTableWidgetItem(port.protocol.value.upper())
            if port.protocol == Protocol.TCP:
                protocol_item.setBackground(QColor(220, 248, 198))  # 淡绿色
            else:
                protocol_item.setBackground(QColor(179, 229, 252))  # 淡蓝色
            self.setItem(row, 1, protocol_item)
            
            # 状态
            state_item = QTableWidgetItem(port.state.value)
            if port.state == PortState.LISTENING:
                state_item.setBackground(QColor(220, 248, 198))  # 淡绿色
            elif port.state == PortState.ESTABLISHED:
                state_item.setBackground(QColor(255, 243, 205))  # 淡黄色
            else:
                state_item.setBackground(QColor(248, 215, 218))  # 淡红色
            self.setItem(row, 2, state_item)
            
            # 进程名
            process_name = port.process_name or "未知"
            self.setItem(row, 3, QTableWidgetItem(process_name))
            
            # PID
            pid_text = str(port.process_id) if port.process_id else ""
            self.setItem(row, 4, QTableWidgetItem(pid_text))
            
            # 本地地址
            self.setItem(row, 5, QTableWidgetItem(port.local_address))
            
            # 远程地址
            remote_addr = port.remote_address or ""
            self.setItem(row, 6, QTableWidgetItem(remote_addr))
            
            # CPU和内存使用率（模拟数据）
            self.setItem(row, 7, QTableWidgetItem("N/A"))
            self.setItem(row, 8, QTableWidgetItem("N/A"))
            
            # 操作按钮
            self.setup_action_buttons(row, port)
    
    def setup_action_buttons(self, row: int, port: PortInfo):
        """设置操作按钮"""
        button_widget = QWidget()
        layout = QHBoxLayout(button_widget)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(4)
        
        # 终止进程按钮
        if port.process_id:
            kill_btn = PushButton("终止")
            kill_btn.setFixedSize(50, 24)
            kill_btn.setStyleSheet("""
                PushButton {
                    background-color: #dc3545;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    font-size: 10px;
                }
                PushButton:hover {
                    background-color: #c82333;
                }
            """)
            kill_btn.clicked.connect(lambda: self.process_kill_requested.emit(port.process_id))
            layout.addWidget(kill_btn)
        
        # 防火墙按钮
        fw_btn = PushButton("防火墙")
        fw_btn.setFixedSize(60, 24)
        fw_btn.setStyleSheet("""
            PushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 10px;
            }
            PushButton:hover {
                background-color: #218838;
            }
        """)
        fw_btn.clicked.connect(lambda: self.firewall_toggle_requested.emit(
            port.port, port.protocol.value))
        layout.addWidget(fw_btn)
        
        # 详情按钮
        if port.process_id:
            details_btn = PushButton("详情")
            details_btn.setFixedSize(50, 24)
            details_btn.setStyleSheet("""
                PushButton {
                    background-color: #6c757d;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    font-size: 10px;
                }
                PushButton:hover {
                    background-color: #5a6268;
                }
            """)
            details_btn.clicked.connect(lambda: self.process_details_requested.emit(port.process_id))
            layout.addWidget(details_btn)
        
        layout.addStretch()
        self.setCellWidget(row, 9, button_widget)
    
    def on_selection_changed(self):
        """选择变化处理"""
        current_row = self.currentRow()
        if 0 <= current_row < len(self.current_ports):
            selected_port = self.current_ports[current_row]
            self.port_selected.emit(selected_port)
    
    def on_item_double_clicked(self, item):
        """项目双击处理"""
        row = item.row()
        if 0 <= row < len(self.current_ports):
            port_info = self.current_ports[row]
            if port_info.process_id:
                self.process_details_requested.emit(port_info.process_id)
    
    def get_selected_port(self) -> Optional[PortInfo]:
        """获取选中的端口"""
        current_row = self.currentRow()
        if 0 <= current_row < len(self.current_ports):
            return self.current_ports[current_row]
        return None
    
    def clear_table(self):
        """清空表格"""
        self.setRowCount(0)
        self.current_ports = []


# 为了向后兼容，创建别名
AdvancedPortTable = FluentPortTable
    
    def setup_table(self):
        """设置表格"""
        # 设置列
        headers = ["端口", "协议", "状态", "进程名", "PID", "本地地址", "远程地址", "CPU%", "内存%", "操作"]
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        
        # 设置表格属性
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSortingEnabled(True)
        self.setShowGrid(True)
        
        # 设置列宽和列的调整模式
        header = self.horizontalHeader()
        
        # 设置各列的调整模式
        widths = [80, 60, 100, 150, 80, 140, 140, 80, 80, 200]  # 增加操作列宽度到200px
        for i, width in enumerate(widths):
            self.setColumnWidth(i, width)
            if i == 9:  # 操作列（第10列）
                header.setSectionResizeMode(i, header.ResizeMode.Fixed)  # 操作列固定不可调整
            else:
                header.setSectionResizeMode(i, header.ResizeMode.Interactive)  # 其他列可调整
        
        # 连接信号
        self.itemSelectionChanged.connect(self.on_selection_changed)
        self.itemDoubleClicked.connect(self.on_item_double_clicked)
    
    def setup_context_menu(self):
        """设置右键菜单"""
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
    
    def show_context_menu(self, position):
        """显示右键菜单"""
        item = self.itemAt(position)
        if not item:
            return
        
        row = item.row()
        if row >= len(self.current_ports):
            return
        
        port_info = self.current_ports[row]
        
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        
        # 复制信息
        copy_action = menu.addAction("复制端口信息")
        copy_action.triggered.connect(lambda: self.copy_port_info(port_info))
        
        menu.addSeparator()
        
        # 进程操作
        if port_info.process_id:
            kill_action = menu.addAction(f"终止进程 (PID: {port_info.process_id})")
            kill_action.triggered.connect(lambda: self.process_kill_requested.emit(port_info.process_id))
            
            details_action = menu.addAction("查看进程详情")
            details_action.triggered.connect(lambda: self.show_process_details(port_info.process_id))
        
        menu.addSeparator()
        
        # 防火墙操作
        fw_action = menu.addAction("管理防火墙规则")
        fw_action.triggered.connect(lambda: self.firewall_toggle_requested.emit(
            port_info.port, port_info.protocol.value))
        
        menu.exec(self.mapToGlobal(position))
    
    def copy_port_info(self, port_info: PortInfo):
        """复制端口信息到剪贴板"""
        from PyQt6.QtGui import QGuiApplication
        
        text = f"""端口信息:
端口: {port_info.port}
协议: {port_info.protocol.value.upper()}
状态: {port_info.state.value}
进程: {port_info.process_display_name}
本地地址: {port_info.local_address}
远程地址: {port_info.remote_address or '无'}"""
        
        QGuiApplication.clipboard().setText(text)
        logger.info("端口信息已复制到剪贴板")
    
    def show_process_details(self, pid: int):
        """显示进程详情"""
        # TODO: 实现进程详情对话框
        QMessageBox.information(self, "进程详情", f"进程 PID: {pid} 的详细信息")
    
    def update_ports(self, ports: List[PortInfo]):
        """更新端口数据"""
        self.current_ports = ports
        self.setRowCount(len(ports))
        
        for row, port in enumerate(ports):
            # 端口
            self.setItem(row, 0, self.create_sortable_item(str(port.port), port.port))
            
            # 协议
            protocol_item = QTableWidgetItem(port.protocol.value.upper())
            if port.protocol == Protocol.TCP:
                protocol_item.setBackground(QColor("#e3f2fd"))  # 淡蓝色
            else:
                protocol_item.setBackground(QColor("#f3e5f5"))  # 淡紫色
            self.setItem(row, 1, protocol_item)
            
            # 状态
            state_item = QTableWidgetItem(port.state.value)
            if port.state == PortState.LISTENING:
                state_item.setBackground(QColor("#e8f5e8"))  # 淡绿色
            elif port.state == PortState.ESTABLISHED:
                state_item.setBackground(QColor("#fff3e0"))  # 淡橙色
            self.setItem(row, 2, state_item)
            
            # 进程名
            process_name = port.process_name or "未知"
            self.setItem(row, 3, QTableWidgetItem(process_name))
            
            # PID
            pid_text = str(port.process_id) if port.process_id else ""
            self.setItem(row, 4, self.create_sortable_item(pid_text, port.process_id or 0))
            
            # 本地地址
            self.setItem(row, 5, QTableWidgetItem(port.local_address))
            
            # 远程地址
            remote_addr = port.remote_address or ""
            self.setItem(row, 6, QTableWidgetItem(remote_addr))
            
            # CPU% (占位符)
            self.setItem(row, 7, QTableWidgetItem("N/A"))
            
            # 内存% (占位符)
            self.setItem(row, 8, QTableWidgetItem("N/A"))
            
            # 操作按钮
            self.setup_action_buttons(row, port)
    
    def create_sortable_item(self, text: str, sort_value) -> QTableWidgetItem:
        """创建可排序的表格项"""
        item = QTableWidgetItem(text)
        item.setData(Qt.ItemDataRole.UserRole, sort_value)
        return item
    
    def setup_action_buttons(self, row: int, port: PortInfo):
        """设置操作按钮"""
        button_widget = QWidget()
        button_widget.setFixedHeight(30)  # 设置固定高度
        layout = QHBoxLayout(button_widget)
        layout.setContentsMargins(3, 3, 3, 3)
        layout.setSpacing(2)
        
        # 终止进程按钮
        if port.process_id:
            kill_btn = QPushButton("终止")
            kill_btn.setProperty("class", "danger")
            kill_btn.setFixedSize(40, 24)  # 增加按钮宽度
            kill_btn.setStyleSheet("QPushButton { background-color: #dc3545; color: white; font-size: 11px; }")
            kill_btn.clicked.connect(lambda: self.process_kill_requested.emit(port.process_id))
            layout.addWidget(kill_btn)
        
        # 防火墙按钮
        fw_btn = QPushButton("防火墙")
        fw_btn.setFixedSize(50, 24)  # 增加按钮宽度
        fw_btn.setStyleSheet("QPushButton { background-color: #28a745; color: white; font-size: 11px; }")
        fw_btn.clicked.connect(lambda: self.firewall_toggle_requested.emit(
            port.port, port.protocol.value))
        layout.addWidget(fw_btn)
        
        # 详情按钮
        detail_btn = QPushButton("详情")
        detail_btn.setFixedSize(40, 24)  # 增加按钮宽度
        detail_btn.setStyleSheet("QPushButton { background-color: #6c757d; color: white; font-size: 11px; }")
        detail_btn.clicked.connect(lambda: self.port_selected.emit(port))
        layout.addWidget(detail_btn)
        
        # 进程信息按钮（如果有进程）
        if port.process_id:
            process_btn = QPushButton("进程")
            process_btn.setFixedSize(40, 24)  # 增加按钮宽度
            process_btn.setStyleSheet("QPushButton { background-color: #17a2b8; color: white; font-size: 11px; }")
            process_btn.clicked.connect(lambda: self.process_details_requested.emit(port.process_id))
            layout.addWidget(process_btn)
        
        # 添加弹性空间以填充剩余空间
        layout.addStretch()
        
        self.setCellWidget(row, 9, button_widget)
    
    def on_selection_changed(self):
        """选择变化处理"""
        current_row = self.currentRow()
        if 0 <= current_row < len(self.current_ports):
            port_info = self.current_ports[current_row]
            self.port_selected.emit(port_info)
    
    def on_item_double_clicked(self, item):
        """双击处理"""
        row = item.row()
        if 0 <= row < len(self.current_ports):
            port_info = self.current_ports[row]
            # 双击显示详情
            self.show_port_details(port_info)
    
    def show_port_details(self, port_info: PortInfo):
        """显示端口详情对话框"""
        dialog = PortDetailsDialog(port_info, self)
        dialog.exec()


class PortDetailsDialog(QDialog):
    """端口详情对话框"""
    
    def __init__(self, port_info: PortInfo, parent=None):
        super().__init__(parent)
        self.port_info = port_info
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        self.setWindowTitle(f"端口详情 - {self.port_info.port}")
        self.setModal(True)
        self.resize(400, 300)
        
        layout = QVBoxLayout(self)
        
        # 详情表单
        form_layout = QFormLayout()
        
        form_layout.addRow("端口:", QLabel(str(self.port_info.port)))
        form_layout.addRow("协议:", QLabel(self.port_info.protocol.value.upper()))
        form_layout.addRow("状态:", QLabel(self.port_info.state.value))
        form_layout.addRow("进程名:", QLabel(self.port_info.process_name or "未知"))
        form_layout.addRow("进程ID:", QLabel(str(self.port_info.process_id) if self.port_info.process_id else "N/A"))
        form_layout.addRow("本地地址:", QLabel(self.port_info.local_address))
        form_layout.addRow("远程地址:", QLabel(self.port_info.remote_address or "无"))
        form_layout.addRow("发现时间:", QLabel(self.port_info.timestamp.strftime("%Y-%m-%d %H:%M:%S")))
        
        layout.addLayout(form_layout)
        
        # 按钮
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        button_box.accepted.connect(self.accept)
        layout.addWidget(button_box)


class StatusPanel(QWidget):
    """状态面板"""
    
    def __init__(self):
        super().__init__()
        self.stats_group_visible = True
        self.system_group_visible = True
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(12, 12, 12, 12)
        
        # 标题栏
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel("监控面板")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: 600;
                color: #2c3e50;
                padding: 8px 0;
            }
        """)
        header_layout.addWidget(title_label)
        
        # 切换按钮
        self.toggle_stats_btn = QPushButton("统计")
        self.toggle_stats_btn.setFixedSize(48, 28)
        self.toggle_stats_btn.setToolTip("切换统计信息")
        self.toggle_stats_btn.setStyleSheet("""
            QPushButton {
                border: 1px solid #3498db;
                border-radius: 14px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                color: #3498db;
                font-size: 11px;
                font-weight: 500;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #e3f2fd, stop:1 #bbdefb);
            }
            QPushButton:pressed {
                background: #3498db;
                color: white;
            }
        """)
        self.toggle_stats_btn.clicked.connect(self.toggle_stats_group)
        header_layout.addWidget(self.toggle_stats_btn)
        
        self.toggle_system_btn = QPushButton("系统")
        self.toggle_system_btn.setFixedSize(48, 28)
        self.toggle_system_btn.setToolTip("切换系统信息")
        self.toggle_system_btn.setStyleSheet("""
            QPushButton {
                border: 1px solid #27ae60;
                border-radius: 14px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                color: #27ae60;
                font-size: 11px;
                font-weight: 500;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #e8f5e8, stop:1 #c8e6c9);
            }
            QPushButton:pressed {
                background: #27ae60;
                color: white;
            }
        """)
        self.toggle_system_btn.clicked.connect(self.toggle_system_group)
        header_layout.addWidget(self.toggle_system_btn)
        
        layout.addWidget(header_widget)
        
        # 统计信息组
        self.stats_group = QGroupBox("统计信息")
        self.stats_group.setStyleSheet("""
            QGroupBox {
                font-weight: 600;
                border: 1px solid #e1e8ed;
                border-radius: 12px;
                margin-top: 16px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
                color: #34495e;
                background-color: transparent;
                font-size: 13px;
            }
        """)
        
        stats_layout = QVBoxLayout(self.stats_group)
        stats_layout.setSpacing(8)
        stats_layout.setContentsMargins(12, 20, 12, 12)
        
        # 统计数据显示
        stats_container = QWidget()
        stats_grid = QGridLayout(stats_container)
        stats_grid.setSpacing(8)
        
        # 创建统计项
        self.total_label = self.create_stat_item("总端口", "0", "#3498db")
        self.tcp_label = self.create_stat_item("TCP", "0", "#27ae60")
        self.udp_label = self.create_stat_item("UDP", "0", "#f39c12")
        self.listening_label = self.create_stat_item("监听中", "0", "#9b59b6")
        self.established_label = self.create_stat_item("已建立", "0", "#e74c3c")
        
        # 添加到网格布局
        stats_grid.addWidget(self.total_label, 0, 0)
        stats_grid.addWidget(self.tcp_label, 0, 1)
        stats_grid.addWidget(self.udp_label, 1, 0)
        stats_grid.addWidget(self.listening_label, 1, 1)
        stats_grid.addWidget(self.established_label, 2, 0, 1, 2)
        
        stats_layout.addWidget(stats_container)
        layout.addWidget(self.stats_group)
        
        # 系统信息组
        self.system_group = QGroupBox("系统信息")
        self.system_group.setStyleSheet("""
            QGroupBox {
                font-weight: 600;
                border: 1px solid #e1e8ed;
                border-radius: 12px;
                margin-top: 16px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
                color: #34495e;
                background-color: transparent;
                font-size: 13px;
            }
        """)
        
        system_layout = QVBoxLayout(self.system_group)
        system_layout.setSpacing(8)
        system_layout.setContentsMargins(12, 20, 12, 12)
        
        import platform
        import psutil
        
        # 系统信息显示
        system_container = QWidget()
        system_form = QFormLayout(system_container)
        system_form.setSpacing(6)
        
        self.os_label = QLabel(f"{platform.system()} {platform.release()}")
        self.os_label.setStyleSheet("""
            QLabel { 
                color: #5a6c7d; 
                font-size: 12px;
                padding: 4px 0;
            }
        """)
        
        # CPU和内存使用率显示
        self.cpu_container = self.create_progress_item("CPU", "N/A", "#e67e22")
        self.memory_container = self.create_progress_item("内存", "N/A", "#8e44ad")
        
        system_form.addRow("系统:", self.os_label)
        system_form.addRow(self.cpu_container)
        system_form.addRow(self.memory_container)
        
        system_layout.addWidget(system_container)
        layout.addWidget(self.system_group)
        
        # 更新系统信息的定时器
        self.system_timer = QTimer()
        self.system_timer.timeout.connect(self.update_system_info)
        self.system_timer.start(5000)  # 5秒更新一次
        
        layout.addStretch()
    
    def create_stat_item(self, title: str, value: str, color: str) -> QWidget:
        """创建统计项组件"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)
        
        # 标题
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            QLabel {{
                color: {color};
                font-size: 11px;
                font-weight: 500;
            }}
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 数值
        value_label = QLabel(value)
        value_label.setStyleSheet(f"""
            QLabel {{
                color: {color};
                font-size: 18px;
                font-weight: 600;
            }}
        """)
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        # 背景样式
        widget.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 {color}08);
                border: 1px solid {color}20;
                border-radius: 8px;
            }}
            QWidget:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 {color}12);
                border: 1px solid {color}40;
            }}
        """)
        
        # 存储数值标签引用
        widget.value_label = value_label
        
        return widget
    
    def create_progress_item(self, title: str, value: str, color: str) -> QWidget:
        """创建进度条项组件"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)
        
        # 标题和数值
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"QLabel {{ color: {color}; font-weight: 600; font-size: 12px; }}")
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"QLabel {{ color: {color}; font-weight: 600; font-size: 12px; }}")
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(value_label)
        
        # 进度条
        progress = QProgressBar()
        progress.setMaximum(100)
        progress.setValue(0)
        progress.setTextVisible(False)
        progress.setFixedHeight(8)
        progress.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                border-radius: 4px;
                background-color: #f0f0f0;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {color}, stop:1 {color}cc);
                border-radius: 4px;
            }}
        """)
        
        layout.addWidget(header)
        layout.addWidget(progress)
        
        # 背景样式
        widget.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 {color}08);
                border: 1px solid {color}20;
                border-radius: 8px;
            }}
            QWidget:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 {color}12);
                border: 1px solid {color}40;
            }}
        """)
        
        # 存储引用
        widget.value_label = value_label
        widget.progress_bar = progress
        
        return widget
    
    def toggle_stats_group(self):
        """切换统计信息组显示"""
        self.stats_group_visible = not self.stats_group_visible
        self.stats_group.setVisible(self.stats_group_visible)
        
        # 更新按钮状态
        if self.stats_group_visible:
            self.toggle_stats_btn.setStyleSheet("""
                QPushButton {
                    border: 1px solid #3498db;
                    border-radius: 14px;
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #3498db, stop:1 #2980b9);
                    color: white;
                    font-size: 11px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #5dade2, stop:1 #3498db);
                }
                QPushButton:pressed {
                    background: #2471a3;
                }
            """)
        else:
            self.toggle_stats_btn.setStyleSheet("""
                QPushButton {
                    border: 1px solid #3498db;
                    border-radius: 14px;
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #ffffff, stop:1 #f8f9fa);
                    color: #3498db;
                    font-size: 11px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #e8f4f8, stop:1 #d6eaf8);
                }
                QPushButton:pressed {
                    background: #3498db;
                    color: white;
                }
            """)
    
    def toggle_system_group(self):
        """切换系统信息组显示"""
        self.system_group_visible = not self.system_group_visible
        self.system_group.setVisible(self.system_group_visible)
        
        # 更新按钮状态
        if self.system_group_visible:
            self.toggle_system_btn.setStyleSheet("""
                QPushButton {
                    border: 1px solid #27ae60;
                    border-radius: 14px;
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #27ae60, stop:1 #229954);
                    color: white;
                    font-size: 11px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #58d68d, stop:1 #27ae60);
                }
                QPushButton:pressed {
                    background: #1e8449;
                }
            """)
        else:
            self.toggle_system_btn.setStyleSheet("""
                QPushButton {
                    border: 1px solid #27ae60;
                    border-radius: 14px;
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #ffffff, stop:1 #f8f9fa);
                    color: #27ae60;
                    font-size: 11px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #e8f5e8, stop:1 #c8e6c9);
                }
                QPushButton:pressed {
                    background: #27ae60;
                    color: white;
                }
            """)
    
    def update_statistics(self, stats: dict):
        """更新统计信息"""
        try:
            self.total_label.value_label.setText(str(stats.get('total', 0)))
            self.tcp_label.value_label.setText(str(stats.get('tcp', 0)))
            self.udp_label.value_label.setText(str(stats.get('udp', 0)))
            self.listening_label.value_label.setText(str(stats.get('listening', 0)))
            self.established_label.value_label.setText(str(stats.get('established', 0)))
        except Exception as e:
            # 安全处理，避免崩溃
            pass
    
    def update_system_info(self):
        """更新系统信息"""
        try:
            import psutil
            
            # 安全获取CPU使用率
            try:
                cpu_percent = psutil.cpu_percent(interval=0.1)  # 使用短间隔避免阻塞
                if cpu_percent is None or cpu_percent < 0 or cpu_percent > 100:
                    cpu_percent = 0.0
            except Exception:
                cpu_percent = 0.0
            
            # 安全获取内存使用率
            try:
                memory_info = psutil.virtual_memory()
                memory_percent = memory_info.percent if memory_info else 0.0
                if memory_percent is None or memory_percent < 0 or memory_percent > 100:
                    memory_percent = 0.0
            except Exception:
                memory_percent = 0.0
            
            # 安全更新UI
            try:
                self.cpu_container.value_label.setText(f"{cpu_percent:.1f}%")
                self.cpu_container.progress_bar.setValue(int(cpu_percent))
            except Exception:
                self.cpu_container.value_label.setText("N/A")
                self.cpu_container.progress_bar.setValue(0)
                
            try:
                self.memory_container.value_label.setText(f"{memory_percent:.1f}%")
                self.memory_container.progress_bar.setValue(int(memory_percent))
            except Exception:
                self.memory_container.value_label.setText("N/A")
                self.memory_container.progress_bar.setValue(0)
                
        except Exception as e:
            # 最终安全网，确保不崩溃
            try:
                self.cpu_container.value_label.setText("N/A")
                self.memory_container.value_label.setText("N/A")
                self.cpu_container.progress_bar.setValue(0)
                self.memory_container.progress_bar.setValue(0)
            except Exception:
                pass  # 即使这里失败也不崩溃
    
    def __del__(self):
        """析构函数，确保定时器停止"""
        try:
            if hasattr(self, 'system_timer') and self.system_timer:
                self.system_timer.stop()
        except Exception:
            pass


class CustomStatusBar(QStatusBar):
    """自定义状态栏"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_statusbar()
    
    def setup_statusbar(self):
        """设置状态栏"""
        # 主状态消息
        self.status_label = QLabel("就绪")
        self.addWidget(self.status_label)
        
        # 分隔符
        separator1 = QFrame()
        separator1.setFrameShape(QFrame.Shape.VLine)
        self.addPermanentWidget(separator1)
        
        # 端口计数
        self.port_count_label = QLabel("端口: 0")
        self.addPermanentWidget(self.port_count_label)
        
        # 分隔符
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.Shape.VLine)
        self.addPermanentWidget(separator2)
        
        # 监控状态
        self.monitor_status_label = QLabel("●")
        self.monitor_status_label.setStyleSheet("""
            QLabel { 
                color: #dc3545; 
                font-size: 14px;
                padding: 2px;
            }
        """)  # 红色表示停止
        self.addPermanentWidget(self.monitor_status_label)
        
        # 权限状态
        self.permission_label = QLabel("用户")
        self.permission_label.setStyleSheet("""
            QLabel {
                color: #6c757d;
                font-size: 11px;
                padding: 2px 6px;
                background: #f8f9fa;
                border-radius: 3px;
            }
        """)
        self.addPermanentWidget(self.permission_label)
        
        # 更新权限状态
        self.update_permission_status()
    
    def set_status_message(self, message: str):
        """设置状态消息"""
        self.status_label.setText(message)
    
    def set_port_count(self, count: int, total: int = None):
        """设置端口计数"""
        if total is not None and count != total:
            self.port_count_label.setText(f"端口: {count}/{total}")
        else:
            self.port_count_label.setText(f"端口: {count}")
    
    def set_monitoring_status(self, active: bool):
        """设置监控状态"""
        if active:
            self.monitor_status_label.setText("●")
            self.monitor_status_label.setStyleSheet("""
                QLabel { 
                    color: #28a745; 
                    font-size: 14px;
                    padding: 2px;
                }
            """)  # 绿色表示运行
            self.monitor_status_label.setToolTip("监控已启动")
        else:
            self.monitor_status_label.setText("●")
            self.monitor_status_label.setStyleSheet("""
                QLabel { 
                    color: #dc3545; 
                    font-size: 14px;
                    padding: 2px;
                }
            """)  # 红色表示停止
            self.monitor_status_label.setToolTip("监控已停止")
    
    def update_permission_status(self):
        """更新权限状态"""
        try:
            import os
            if os.geteuid() == 0:  # Unix系统
                self.permission_label.setText("管理员")
                self.permission_label.setStyleSheet("""
                    QLabel {
                        color: #721c24;
                        font-size: 11px;
                        padding: 2px 6px;
                        background: #f5c6cb;
                        border-radius: 3px;
                    }
                """)
                self.permission_label.setToolTip("管理员权限")
            else:
                self.permission_label.setText("用户")
                self.permission_label.setStyleSheet("""
                    QLabel {
                        color: #6c757d;
                        font-size: 11px;
                        padding: 2px 6px;
                        background: #f8f9fa;
                        border-radius: 3px;
                    }
                """)
                self.permission_label.setToolTip("普通用户权限")
        except AttributeError:
            # Windows系统
            try:
                import ctypes
                if ctypes.windll.shell32.IsUserAnAdmin():
                    self.permission_label.setText("管理员")
                    self.permission_label.setStyleSheet("""
                        QLabel {
                            color: #721c24;
                            font-size: 11px;
                            padding: 2px 6px;
                            background: #f5c6cb;
                            border-radius: 3px;
                        }
                    """)
                    self.permission_label.setToolTip("管理员权限")
                else:
                    self.permission_label.setText("用户")
                    self.permission_label.setStyleSheet("""
                        QLabel {
                            color: #6c757d;
                            font-size: 11px;
                            padding: 2px 6px;
                            background: #f8f9fa;
                            border-radius: 3px;
                        }
                    """)
                    self.permission_label.setToolTip("普通用户权限")
            except:
                self.permission_label.setText("未知")
                self.permission_label.setStyleSheet("""
                    QLabel {
                        color: #856404;
                        font-size: 11px;
                        padding: 2px 6px;
                        background: #fff3cd;
                        border-radius: 3px;
                    }
                """)
                self.permission_label.setToolTip("权限状态未知")


class ProcessDetailsPanel(QWidget):
    """进程详细信息面板"""
    
    def __init__(self):
        super().__init__()
        self.current_pid = None
        self.setup_ui()
        self.setup_timer()
    
    def setup_ui(self):
        """设置 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        
        # 标题栏和关闭按钮
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        # 标题
        self.title_label = QLabel("进程详情")
        self.title_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: 600;
                color: #2c3e50;
                padding: 8px 0;
            }
        """)
        header_layout.addWidget(self.title_label)
        
        header_layout.addStretch()
        
        # 右上角关闭按钮
        self.close_btn = QPushButton("×")
        self.close_btn.setFixedSize(28, 28)
        self.close_btn.setToolTip("关闭进程详情")
        self.close_btn.setStyleSheet("""
            QPushButton {
                border: none;
                border-radius: 14px;
                background-color: #f8f9fa;
                color: #6c757d;
                font-size: 16px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #dc3545;
                color: white;
            }
            QPushButton:pressed {
                background-color: #c82333;
            }
        """)
        self.close_btn.clicked.connect(self.hide_panel)
        header_layout.addWidget(self.close_btn)
        
        layout.addWidget(header_widget)
        
        # 创建主内容区域
        main_widget = QWidget()
        main_widget.setStyleSheet("""
            QWidget {
                background-color: #fafafa;
                border: 1px solid #e9ecef;
                border-radius: 8px;
            }
        """)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setMaximumHeight(280)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        # 内容组件
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setSpacing(12)
        
        # 基本信息组
        basic_group = self.create_info_group("基本信息", "#f8fbff", "#4a90e2")
        basic_layout = QVBoxLayout(basic_group)
        basic_layout.setSpacing(8)
        
        # 创建信息项
        basic_container = QWidget()
        basic_grid = QGridLayout(basic_container)
        basic_grid.setSpacing(8)
        
        self.pid_item = self.create_info_item("PID", "N/A", "#4a90e2")
        self.name_item = self.create_info_item("进程名", "N/A", "#52c41a")
        self.status_item = self.create_info_item("状态", "N/A", "#fa8c16")
        self.user_item = self.create_info_item("用户", "N/A", "#722ed1")
        self.time_item = self.create_info_item("创建时间", "N/A", "#f5222d")
        
        basic_grid.addWidget(self.pid_item, 0, 0)
        basic_grid.addWidget(self.name_item, 0, 1)
        basic_grid.addWidget(self.status_item, 1, 0)
        basic_grid.addWidget(self.user_item, 1, 1)
        basic_grid.addWidget(self.time_item, 2, 0, 1, 2)
        
        basic_layout.addWidget(basic_container)
        content_layout.addWidget(basic_group)
        
        # 性能信息组
        performance_group = self.create_info_group("性能信息", "#f6ffed", "#52c41a")
        performance_layout = QVBoxLayout(performance_group)
        performance_layout.setSpacing(8)
        
        # 性能指标
        perf_container = QWidget()
        perf_layout = QVBoxLayout(perf_container)
        perf_layout.setSpacing(6)
        
        self.cpu_progress = self.create_progress_item("CPU", "N/A", "#ff7875")
        self.memory_progress = self.create_progress_item("内存", "N/A", "#b37feb")
        self.threads_item = self.create_info_item("线程数", "N/A", "#73d13d")
        
        perf_layout.addWidget(self.cpu_progress)
        perf_layout.addWidget(self.memory_progress)
        perf_layout.addWidget(self.threads_item)
        
        performance_layout.addWidget(perf_container)
        content_layout.addWidget(performance_group)
        
        # 路径信息组
        path_group = self.create_info_group("路径信息", "#fff7e6", "#fa8c16")
        path_layout = QVBoxLayout(path_group)
        path_layout.setSpacing(8)
        
        # 可执行文件
        exe_label = QLabel("可执行文件:")
        exe_label.setStyleSheet("QLabel { font-weight: 600; color: #fa8c16; font-size: 12px; }")
        path_layout.addWidget(exe_label)
        
        self.exe_label = QLabel("N/A")
        self.exe_label.setWordWrap(True)
        self.exe_label.setStyleSheet("""
            QLabel {
                background-color: white;
                padding: 8px;
                border: 1px solid #dee2e6;
                border-radius: 6px;
                font-size: 10px;
                color: #495057;
            }
        """)
        path_layout.addWidget(self.exe_label)
        
        # 命令行
        cmd_label = QLabel("命令行:")
        cmd_label.setStyleSheet("QLabel { font-weight: 600; color: #fa8c16; font-size: 12px; }")
        path_layout.addWidget(cmd_label)
        
        self.cmdline_text = QTextEdit()
        self.cmdline_text.setMaximumHeight(60)
        self.cmdline_text.setReadOnly(True)
        self.cmdline_text.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 6px;
                font-size: 10px;
                font-family: 'Consolas', 'Monaco', monospace;
                color: #495057;
            }
        """)
        path_layout.addWidget(self.cmdline_text)
        
        content_layout.addWidget(path_group)
        
        # 操作按钮区域
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 8, 0, 0)
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #40a9ff;
            }
            QPushButton:pressed {
                background-color: #096dd9;
            }
        """)
        self.refresh_btn.clicked.connect(self.refresh_info)
        
        button_layout.addWidget(self.refresh_btn)
        button_layout.addStretch()
        
        content_layout.addWidget(button_container)
        
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
        layout.addWidget(main_widget)
        
        # 默认隐藏
        self.hide()
    
    def create_info_group(self, title: str, bg_color: str, border_color: str) -> QGroupBox:
        """创建信息组"""
        group = QGroupBox(title)
        group.setStyleSheet(f"""
            QGroupBox {{
                font-weight: 600;
                border: 1px solid {border_color}40;
                border-radius: 8px;
                margin-top: 12px;
                background-color: {bg_color};
                padding-top: 8px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px;
                color: {border_color};
                background-color: {bg_color};
                font-size: 13px;
            }}
        """)
        return group
    
    def create_info_item(self, title: str, value: str, color: str) -> QWidget:
        """创建信息项组件"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)
        
        # 标题
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            QLabel {{
                color: {color};
                font-size: 11px;
                font-weight: 500;
            }}
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 数值
        value_label = QLabel(value)
        value_label.setStyleSheet(f"""
            QLabel {{
                color: {color};
                font-size: 14px;
                font-weight: 600;
            }}
        """)
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setWordWrap(True)
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        # 背景样式
        widget.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 {color}08);
                border: 1px solid {color}20;
                border-radius: 8px;
            }}
            QWidget:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 {color}12);
                border: 1px solid {color}40;
            }}
        """)
        
        # 存储数值标签引用
        widget.value_label = value_label
        
        return widget
    
    def create_progress_item(self, title: str, value: str, color: str) -> QWidget:
        """创建进度条项组件"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(6)
        
        # 标题和数值
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"QLabel {{ color: {color}; font-weight: 600; font-size: 12px; }}")
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"QLabel {{ color: {color}; font-weight: 600; font-size: 12px; }}")
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(value_label)
        
        # 进度条
        progress = QProgressBar()
        progress.setMaximum(100)
        progress.setValue(0)
        progress.setTextVisible(False)
        progress.setFixedHeight(8)
        progress.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                border-radius: 4px;
                background-color: #f0f0f0;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {color}, stop:1 {color}cc);
                border-radius: 4px;
            }}
        """)
        
        layout.addWidget(header)
        layout.addWidget(progress)
        
        # 背景样式
        widget.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 {color}08);
                border: 1px solid {color}20;
                border-radius: 8px;
            }}
            QWidget:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 {color}12);
                border: 1px solid {color}40;
            }}
        """)
        
        # 存储引用
        widget.value_label = value_label
        widget.progress_bar = progress
        
        return widget
    
    def setup_timer(self):
        """设置定时器用于实时更新"""
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.refresh_info)
        self.update_timer.setInterval(2000)  # 2秒更新一次
    
    def show_process_details(self, pid: int):
        """显示进程详情"""
        self.current_pid = pid
        self.title_label.setText(f"进程详情 - PID: {pid}")
        self.refresh_info()
        self.show()
        self.update_timer.start()
    
    def hide_panel(self):
        """隐藏面板"""
        self.update_timer.stop()
        self.current_pid = None
        self.hide()
    
    def refresh_info(self):
        """刷新进程信息"""
        if not self.current_pid:
            return
        
        try:
            import psutil
            process = psutil.Process(self.current_pid)
            
            # 基本信息
            self.pid_item.value_label.setText(str(self.current_pid))
            self.name_item.value_label.setText(process.name())
            self.status_item.value_label.setText(process.status())
            
            try:
                self.user_item.value_label.setText(process.username())
            except:
                self.user_item.value_label.setText("N/A")
            
            try:
                from datetime import datetime
                create_time = datetime.fromtimestamp(process.create_time())
                self.time_item.value_label.setText(create_time.strftime("%Y-%m-%d %H:%M:%S"))
            except:
                self.time_item.value_label.setText("N/A")
            
            # 性能信息
            try:
                cpu_percent = process.cpu_percent(interval=0.1)
                self.cpu_progress.value_label.setText(f"{cpu_percent:.1f}%")
                self.cpu_progress.progress_bar.setValue(int(cpu_percent))
            except:
                self.cpu_progress.value_label.setText("N/A")
                self.cpu_progress.progress_bar.setValue(0)
            
            try:
                memory_info = process.memory_info()
                memory_mb = memory_info.rss / 1024 / 1024
                memory_percent = process.memory_percent()
                self.memory_progress.value_label.setText(f"{memory_mb:.1f}MB ({memory_percent:.1f}%)")
                self.memory_progress.progress_bar.setValue(int(memory_percent))
            except:
                self.memory_progress.value_label.setText("N/A")
                self.memory_progress.progress_bar.setValue(0)
            
            try:
                self.threads_item.value_label.setText(str(process.num_threads()))
            except:
                self.threads_item.value_label.setText("N/A")
            
            # 路径信息
            try:
                exe = process.exe()
                self.exe_label.setText(exe if exe else "N/A")
            except:
                self.exe_label.setText("N/A")
            
            try:
                cmdline = ' '.join(process.cmdline())
                self.cmdline_text.setPlainText(cmdline if cmdline else "N/A")
            except:
                self.cmdline_text.setPlainText("N/A")
                
        except psutil.NoSuchProcess:
            self.title_label.setText("进程已退出")
            self.hide_panel()
        except Exception as e:
            self.title_label.setText(f"获取进程信息失败: {e}")
    
    def __del__(self):
        """析构函数，确保定时器停止"""
        try:
            if hasattr(self, 'update_timer'):
                self.update_timer.stop()
        except Exception:
            pass