# -*- coding: utf-8 -*-
"""
对话框组件

包含各种功能对话框，如进程详情、防火墙管理等
"""

import logging
from typing import Optional, List, Dict, Any
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QComboBox, QSpinBox,
    QCheckBox, QTableWidget, QTableWidgetItem, QTabWidget, QWidget,
    QGroupBox, QProgressBar, QSlider, QDialogButtonBox, QMessageBox,
    QListWidget, QListWidgetItem, QTreeWidget, QTreeWidgetItem,
    QSplitter, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QThread, pyqtSlot
from PyQt6.QtGui import QFont, QPixmap, QPainter, QColor, QIcon

from ..models.enums import Protocol, PortState, ProcessStatus
from ..models.port_model import PortInfo
from ..models.process_model import ProcessInfo
from ..services.process_manager import ProcessService
from ..services.firewall_manager import FirewallService


logger = logging.getLogger(__name__)


class ProcessDetailsDialog(QDialog):
    """进程详情对话框"""
    
    def __init__(self, pid: int, parent=None):
        super().__init__(parent)
        self.pid = pid
        self.process_service = ProcessService()
        self.process_info = None
        self.setup_ui()
        self.load_process_info()
    
    def setup_ui(self):
        """设置UI"""
        self.setWindowTitle(f"进程详情 - PID: {self.pid}")
        self.setModal(True)
        self.resize(600, 500)
        
        layout = QVBoxLayout(self)
        
        # 选项卡
        tab_widget = QTabWidget()
        
        # 基本信息标签页
        basic_tab = self.create_basic_tab()
        tab_widget.addTab(basic_tab, "基本信息")
        
        # 性能信息标签页
        performance_tab = self.create_performance_tab()
        tab_widget.addTab(performance_tab, "性能信息")
        
        # 连接信息标签页
        connections_tab = self.create_connections_tab()
        tab_widget.addTab(connections_tab, "网络连接")
        
        # 详细信息标签页
        details_tab = self.create_details_tab()
        tab_widget.addTab(details_tab, "详细信息")
        
        layout.addWidget(tab_widget)
        
        # 按钮栏
        button_layout = QHBoxLayout()
        
        # 刷新按钮
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.load_process_info)
        button_layout.addWidget(refresh_btn)
        
        # 终止进程按钮
        self.kill_btn = QPushButton("终止进程")
        self.kill_btn.setProperty("class", "danger")
        self.kill_btn.clicked.connect(self.kill_process)
        button_layout.addWidget(self.kill_btn)
        
        button_layout.addStretch()
        
        # 关闭按钮
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        # 自动刷新定时器
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.safe_load_process_info)  # 使用安全版本
        self.refresh_timer.start(5000)  # 5秒自动刷新
    
    def create_basic_tab(self) -> QWidget:
        """创建基本信息标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        self.name_label = QLabel("加载中...")
        self.pid_label = QLabel(str(self.pid))
        self.status_label = QLabel("加载中...")
        self.parent_label = QLabel("加载中...")
        self.user_label = QLabel("加载中...")
        self.create_time_label = QLabel("加载中...")
        self.exe_label = QLabel("加载中...")
        
        layout.addRow("进程名:", self.name_label)
        layout.addRow("进程ID:", self.pid_label)
        layout.addRow("状态:", self.status_label)
        layout.addRow("父进程:", self.parent_label)
        layout.addRow("用户:", self.user_label)
        layout.addRow("创建时间:", self.create_time_label)
        layout.addRow("可执行文件:", self.exe_label)
        
        return widget
    
    def create_performance_tab(self) -> QWidget:
        """创建性能信息标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        self.cpu_label = QLabel("加载中...")
        self.memory_label = QLabel("加载中...")
        self.memory_rss_label = QLabel("加载中...")
        self.memory_vms_label = QLabel("加载中...")
        self.threads_label = QLabel("加载中...")
        
        layout.addRow("CPU使用率:", self.cpu_label)
        layout.addRow("内存使用率:", self.memory_label)
        layout.addRow("物理内存(RSS):", self.memory_rss_label)
        layout.addRow("虚拟内存(VMS):", self.memory_vms_label)
        layout.addRow("线程数:", self.threads_label)
        
        return widget
    
    def create_connections_tab(self) -> QWidget:
        """创建网络连接标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 连接表格
        self.connections_table = QTableWidget()
        self.connections_table.setColumnCount(5)
        self.connections_table.setHorizontalHeaderLabels([
            "协议", "本地地址", "远程地址", "状态", "端口"
        ])
        
        layout.addWidget(QLabel("网络连接:"))
        layout.addWidget(self.connections_table)
        
        return widget
    
    def create_details_tab(self) -> QWidget:
        """创建详细信息标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 命令行
        layout.addWidget(QLabel("命令行:"))
        self.cmdline_text = QTextEdit()
        self.cmdline_text.setMaximumHeight(100)
        self.cmdline_text.setReadOnly(True)
        layout.addWidget(self.cmdline_text)
        
        # 环境变量
        layout.addWidget(QLabel("环境变量:"))
        self.env_text = QTextEdit()
        self.env_text.setReadOnly(True)
        layout.addWidget(self.env_text)
        
        return widget
    
    def load_process_info(self):
        """加载进程信息"""
        try:
            if not self.process_service.is_process_running(self.pid):
                QMessageBox.warning(self, "警告", "进程已不存在")
                self.kill_btn.setEnabled(False)
                return
            
            self.process_info = self.process_service.get_process_info(self.pid)
            if not self.process_info:
                QMessageBox.warning(self, "错误", "无法获取进程信息")
                return
            
            self.update_basic_info()
            self.update_performance_info()
            self.update_connections_info()
            self.update_details_info()
            
            # 检查是否可以终止
            can_terminate, reason = self.process_service.can_terminate_process(self.process_info)
            self.kill_btn.setEnabled(can_terminate)
            if not can_terminate:
                self.kill_btn.setToolTip(reason)
            
        except Exception as e:
            logger.error(f"加载进程信息失败: {e}")
            QMessageBox.critical(self, "错误", f"加载进程信息失败: {e}")
    
    def safe_load_process_info(self):
        """安全加载进程信息（用于定时器回调）"""
        try:
            self.load_process_info()
        except Exception as e:
            # 静默处理定时器回调中的异常，避免崩溃
            logger.debug(f"定时器回调加载进程信息失败: {e}")
            # 在UI线程中安全更新状态
            try:
                if hasattr(self, 'kill_btn'):
                    self.kill_btn.setEnabled(False)
                    self.kill_btn.setToolTip("进程信息获取失败")
            except Exception:
                pass  # 即使这里失败也不影响
    
    def update_basic_info(self):
        """更新基本信息"""
        if not self.process_info:
            return
        
        self.name_label.setText(self.process_info.name)
        self.status_label.setText(self.process_info.status.value)
        self.parent_label.setText(str(self.process_info.parent_pid) if self.process_info.parent_pid else "N/A")
        self.user_label.setText(self.process_info.username or "N/A")
        self.create_time_label.setText(self.process_info.create_time.strftime("%Y-%m-%d %H:%M:%S"))
        self.exe_label.setText(self.process_info.exe or "N/A")
    
    def update_performance_info(self):
        """更新性能信息"""
        if not self.process_info:
            return
        
        self.cpu_label.setText(f"{self.process_info.cpu_percent:.1f}%")
        self.memory_label.setText(f"{self.process_info.memory_percent:.1f}%")
        self.memory_rss_label.setText(f"{self.process_info.memory_mb:.1f} MB")
        self.memory_vms_label.setText(f"{self.process_info.memory_info_vms / (1024*1024):.1f} MB")
        self.threads_label.setText(str(self.process_info.num_threads))
    
    def update_connections_info(self):
        """更新连接信息"""
        # TODO: 获取进程的网络连接信息
        self.connections_table.setRowCount(0)
        
        # 示例数据 - 实际应该从进程服务获取
        # connections = self.process_service.get_process_connections(self.pid)
        # self.connections_table.setRowCount(len(connections))
        # for row, conn in enumerate(connections):
        #     self.connections_table.setItem(row, 0, QTableWidgetItem(conn.protocol))
        #     ...
    
    def update_details_info(self):
        """更新详细信息"""
        if not self.process_info:
            return
        
        # 命令行
        cmdline = ' '.join(self.process_info.cmdline) if self.process_info.cmdline else "N/A"
        self.cmdline_text.setPlainText(cmdline)
        
        # 环境变量 (示例)
        self.env_text.setPlainText("环境变量信息需要特殊权限获取...")
    
    def kill_process(self):
        """终止进程"""
        reply = QMessageBox.question(
            self, "确认终止", 
            f"确定要终止进程 {self.process_info.name} (PID: {self.pid}) 吗？\n\n"
            "注意：终止进程可能导致数据丢失或系统不稳定。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                result = self.process_service.terminate_process(self.pid)
                if result.success:
                    QMessageBox.information(self, "成功", f"进程已终止: {result.message}")
                    self.accept()
                else:
                    QMessageBox.warning(self, "失败", f"终止进程失败: {result.message}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"终止进程时发生错误: {e}")
    
    def closeEvent(self, event):
        """关闭事件"""
        try:
            if hasattr(self, 'refresh_timer') and self.refresh_timer:
                self.refresh_timer.stop()
                self.refresh_timer.deleteLater()
                self.refresh_timer = None
        except Exception:
            pass  # 即使定时器停止失败也不影响关闭
        event.accept()
    
    def __del__(self):
        """析构函数"""
        try:
            if hasattr(self, 'refresh_timer') and self.refresh_timer:
                self.refresh_timer.stop()
        except Exception:
            pass


class FirewallManagementDialog(QDialog):
    """防火墙管理对话框"""
    
    def __init__(self, port: int = None, protocol: Protocol = None, parent=None):
        super().__init__(parent)
        self.port = port
        self.protocol = protocol
        self.firewall_service = FirewallService()
        self.setup_ui()
        self.load_firewall_info()
    
    def setup_ui(self):
        """设置UI"""
        title = "防火墙管理"
        if self.port:
            title += f" - 端口 {self.port}"
        self.setWindowTitle(title)
        self.setModal(True)
        self.resize(500, 400)
        
        layout = QVBoxLayout(self)
        
        # 防火墙状态组
        status_group = QGroupBox("防火墙状态")
        status_layout = QFormLayout(status_group)
        
        self.firewall_enabled_label = QLabel("检查中...")
        self.platform_label = QLabel("检查中...")
        
        status_layout.addRow("防火墙状态:", self.firewall_enabled_label)
        status_layout.addRow("平台:", self.platform_label)
        
        layout.addWidget(status_group)
        
        # 端口控制组
        if self.port:
            port_group = QGroupBox(f"端口控制 - {self.port}/{self.protocol.value.upper()}")
            port_layout = QVBoxLayout(port_group)
            
            # 当前状态
            self.port_status_label = QLabel("检查中...")
            port_layout.addWidget(QLabel("当前状态:"))
            port_layout.addWidget(self.port_status_label)
            
            # 操作按钮
            button_layout = QHBoxLayout()
            
            self.open_btn = QPushButton("开放端口")
            self.open_btn.setProperty("class", "success")
            self.open_btn.clicked.connect(self.open_port)
            button_layout.addWidget(self.open_btn)
            
            self.close_btn = QPushButton("关闭端口")
            self.close_btn.setProperty("class", "danger")
            self.close_btn.clicked.connect(self.close_port)
            button_layout.addWidget(self.close_btn)
            
            port_layout.addLayout(button_layout)
            layout.addWidget(port_group)
        
        # 规则列表组
        rules_group = QGroupBox("防火墙规则")
        rules_layout = QVBoxLayout(rules_group)
        
        # 规则表格
        self.rules_table = QTableWidget()
        self.rules_table.setColumnCount(5)
        self.rules_table.setHorizontalHeaderLabels([
            "规则名", "端口", "协议", "方向", "动作"
        ])
        rules_layout.addWidget(self.rules_table)
        
        # 刷新按钮
        refresh_rules_btn = QPushButton("刷新规则")
        refresh_rules_btn.clicked.connect(self.load_firewall_rules)
        rules_layout.addWidget(refresh_rules_btn)
        
        layout.addWidget(rules_group)
        
        # 按钮栏
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        button_box.rejected.connect(self.accept)
        layout.addWidget(button_box)
    
    def load_firewall_info(self):
        """加载防火墙信息"""
        try:
            # 检查防火墙状态
            is_enabled = self.firewall_service.is_firewall_enabled()
            self.firewall_enabled_label.setText("已启用" if is_enabled else "已禁用")
            
            # 显示平台信息
            platform_info = self.firewall_service.get_platform_info()
            self.platform_label.setText(platform_info)
            
            # 检查特定端口状态
            if self.port and self.protocol:
                is_open = self.firewall_service.is_port_open(self.port, self.protocol)
                status_text = "开放" if is_open else "关闭"
                self.port_status_label.setText(f"端口 {self.port} 当前状态: {status_text}")
                
                # 更新按钮状态
                self.open_btn.setEnabled(not is_open)
                self.close_btn.setEnabled(is_open)
            
            # 加载规则列表
            self.load_firewall_rules()
            
        except Exception as e:
            logger.error(f"加载防火墙信息失败: {e}")
            QMessageBox.critical(self, "错误", f"加载防火墙信息失败: {e}")
    
    def load_firewall_rules(self):
        """加载防火墙规则"""
        try:
            rules = self.firewall_service.get_firewall_rules()
            self.rules_table.setRowCount(len(rules))
            
            for row, rule in enumerate(rules):
                self.rules_table.setItem(row, 0, QTableWidgetItem(rule.name))
                self.rules_table.setItem(row, 1, QTableWidgetItem(str(rule.port)))
                self.rules_table.setItem(row, 2, QTableWidgetItem(rule.protocol.value.upper()))
                self.rules_table.setItem(row, 3, QTableWidgetItem(rule.direction))
                self.rules_table.setItem(row, 4, QTableWidgetItem(rule.action))
                
        except Exception as e:
            logger.error(f"加载防火墙规则失败: {e}")
            QMessageBox.warning(self, "警告", f"加载防火墙规则失败: {e}")
    
    def open_port(self):
        """开放端口"""
        try:
            result = self.firewall_service.open_port(self.port, self.protocol)
            if result:
                QMessageBox.information(self, "成功", f"端口 {self.port} 已开放")
                self.load_firewall_info()
            else:
                QMessageBox.warning(self, "失败", f"开放端口 {self.port} 失败")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"开放端口时发生错误: {e}")
    
    def close_port(self):
        """关闭端口"""
        try:
            result = self.firewall_service.close_port(self.port, self.protocol)
            if result:
                QMessageBox.information(self, "成功", f"端口 {self.port} 已关闭")
                self.load_firewall_info()
            else:
                QMessageBox.warning(self, "失败", f"关闭端口 {self.port} 失败")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"关闭端口时发生错误: {e}")


class SettingsDialog(QDialog):
    """设置对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_settings()
    
    def setup_ui(self):
        """设置UI"""
        self.setWindowTitle("设置")
        self.setModal(True)
        self.resize(400, 300)
        
        layout = QVBoxLayout(self)
        
        # 选项卡
        tab_widget = QTabWidget()
        
        # 监控设置
        monitor_tab = self.create_monitor_tab()
        tab_widget.addTab(monitor_tab, "监控")
        
        # 界面设置
        ui_tab = self.create_ui_tab()
        tab_widget.addTab(ui_tab, "界面")
        
        # 高级设置
        advanced_tab = self.create_advanced_tab()
        tab_widget.addTab(advanced_tab, "高级")
        
        layout.addWidget(tab_widget)
        
        # 按钮栏
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel | 
            QDialogButtonBox.StandardButton.Apply
        )
        button_box.accepted.connect(self.save_and_close)
        button_box.rejected.connect(self.reject)
        button_box.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self.apply_settings)
        
        layout.addWidget(button_box)
    
    def create_monitor_tab(self) -> QWidget:
        """创建监控设置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # 刷新间隔
        self.refresh_interval_spin = QSpinBox()
        self.refresh_interval_spin.setRange(1, 60)
        self.refresh_interval_spin.setSuffix(" 秒")
        layout.addRow("刷新间隔:", self.refresh_interval_spin)
        
        # 自动刷新
        self.auto_refresh_check = QCheckBox("启用自动刷新")
        layout.addRow("", self.auto_refresh_check)
        
        # 显示系统进程
        self.show_system_check = QCheckBox("显示系统进程")
        layout.addRow("", self.show_system_check)
        
        # 监控IPv6
        self.monitor_ipv6_check = QCheckBox("监控IPv6连接")
        layout.addRow("", self.monitor_ipv6_check)
        
        return widget
    
    def create_ui_tab(self) -> QWidget:
        """创建界面设置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # 主题选择
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["深色主题", "浅色主题"])
        layout.addRow("主题:", self.theme_combo)
        
        # 字体大小
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 20)
        self.font_size_spin.setSuffix(" pt")
        layout.addRow("字体大小:", self.font_size_spin)
        
        # 启动时最小化到托盘
        self.minimize_to_tray_check = QCheckBox("启动时最小化到系统托盘")
        layout.addRow("", self.minimize_to_tray_check)
        
        return widget
    
    def create_advanced_tab(self) -> QWidget:
        """创建高级设置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # 日志级别
        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        layout.addRow("日志级别:", self.log_level_combo)
        
        # 缓存大小
        self.cache_size_spin = QSpinBox()
        self.cache_size_spin.setRange(100, 10000)
        self.cache_size_spin.setSuffix(" 条")
        layout.addRow("缓存大小:", self.cache_size_spin)
        
        # 启用增量扫描
        self.incremental_scan_check = QCheckBox("启用增量扫描")
        layout.addRow("", self.incremental_scan_check)
        
        return widget
    
    def load_settings(self):
        """加载设置"""
        from ..utils.event_bus import get_state_manager
        state_manager = get_state_manager()
        
        # 监控设置
        self.refresh_interval_spin.setValue(int(state_manager.get_state('refresh_interval', 1.0)))
        self.auto_refresh_check.setChecked(state_manager.get_state('auto_refresh', True))
        self.show_system_check.setChecked(state_manager.get_state('show_system_processes', False))
        self.monitor_ipv6_check.setChecked(state_manager.get_state('monitor_ipv6', False))
        
        # 界面设置
        current_theme = state_manager.get_state('current_theme', 'dark')
        theme_index = 0 if current_theme == 'dark' else 1
        self.theme_combo.setCurrentIndex(theme_index)
        self.font_size_spin.setValue(10)  # 默认字体大小
        self.minimize_to_tray_check.setChecked(state_manager.get_state('minimize_to_tray', False))
        
        # 高级设置
        self.log_level_combo.setCurrentText("INFO")
        self.cache_size_spin.setValue(1000)
        self.incremental_scan_check.setChecked(True)
    
    def apply_settings(self):
        """应用设置"""
        from ..utils.event_bus import get_state_manager, get_event_bus
        from ..models.enums import AppEvent
        
        state_manager = get_state_manager()
        event_bus = get_event_bus()
        
        # 保存监控设置
        state_manager.set_state('refresh_interval', float(self.refresh_interval_spin.value()))
        state_manager.set_state('auto_refresh', self.auto_refresh_check.isChecked())
        state_manager.set_state('show_system_processes', self.show_system_check.isChecked())
        state_manager.set_state('monitor_ipv6', self.monitor_ipv6_check.isChecked())
        
        # 保存界面设置
        theme_name = 'dark' if self.theme_combo.currentIndex() == 0 else 'light'
        if theme_name != state_manager.get_state('current_theme'):
            state_manager.set_state('current_theme', theme_name)
            event_bus.emit_event(AppEvent.THEME_CHANGED, theme_name)
        
        state_manager.set_state('minimize_to_tray', self.minimize_to_tray_check.isChecked())
        
        # 发送设置变化事件
        event_bus.emit_event(AppEvent.FILTER_CHANGED, {
            'settings_changed': True
        })
        
        QMessageBox.information(self, "成功", "设置已保存")
    
    def save_and_close(self):
        """保存并关闭"""
        self.apply_settings()
        self.accept()


class AboutDialog(QDialog):
    """关于对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        self.setWindowTitle("关于")
        self.setModal(True)
        self.setFixedSize(400, 300)
        
        layout = QVBoxLayout(self)
        
        # 应用图标和名称
        title_layout = QHBoxLayout()
        
        # 这里可以添加应用图标
        # icon_label = QLabel()
        # icon_label.setPixmap(QPixmap(":/icons/app.png"))
        # title_layout.addWidget(icon_label)
        
        title_label = QLabel("端口监控管理器")
        title_label.setProperty("class", "title")
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        layout.addLayout(title_layout)
        
        # 版本信息
        info_text = """
版本: 1.0.0
作者: NetPort Team
许可证: MIT License

一个现代化、美观的跨平台桌面端口监控管理程序。

技术栈:
• Python 3.7+
• PyQt6
• psutil

功能特性:
• 实时端口监控
• 进程管理
• 防火墙控制
• 智能搜索
• 现代化UI
• 跨平台支持

感谢您使用本软件！
        """.strip()
        
        info_label = QLabel(info_text)
        info_label.setWordWrap(True)
        info_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.addWidget(info_label)
        
        # 按钮
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        button_box.accepted.connect(self.accept)
        layout.addWidget(button_box)