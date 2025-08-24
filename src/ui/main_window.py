# -*- coding: utf-8 -*-
"""
主窗口UI

应用程序的主窗口界面
"""

import logging
from typing import Optional, List
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QTableWidget, QTableWidgetItem, QLineEdit, QPushButton,
    QLabel, QStatusBar, QMenuBar, QMenu, QMessageBox,
    QSplitter, QFrame, QGroupBox, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, pyqtSlot, pyqtSignal
from PyQt6.QtGui import QAction, QFont

from .components import (
    CustomMenuBar, CustomToolBar, AdvancedPortTable, 
    StatusPanel, CustomStatusBar, ProcessDetailsPanel
)
from .dialogs import (
    ProcessDetailsDialog, FirewallManagementDialog, 
    SettingsDialog, AboutDialog
)
from ..utils.error_handling import (
    get_error_handler, get_permission_manager, 
    error_handler, permission_required
)

from ..models.enums import AppEvent, ThemeType, Protocol
from ..models.port_model import PortInfo, PortScanResult
from ..services.port_monitor import MonitoringService
from ..services.firewall_manager import FirewallService
from ..services.process_manager import ProcessService
from ..services.search_service import SearchService
from ..utils.event_bus import get_event_bus, get_state_manager
from .themes import get_theme_manager


logger = logging.getLogger(__name__)


class PortTableWidget(QTableWidget):
    """端口表格组件"""
    
    def __init__(self):
        super().__init__()
        self.setup_table()
    
    def setup_table(self):
        """设置表格"""
        # 设置列
        headers = ["端口", "协议", "状态", "进程名", "PID", "本地地址", "远程地址", "操作"]
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        
        # 设置表格属性
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSortingEnabled(True)
        
        # 设置列宽
        self.setColumnWidth(0, 80)   # 端口
        self.setColumnWidth(1, 60)   # 协议
        self.setColumnWidth(2, 100)  # 状态
        self.setColumnWidth(3, 150)  # 进程名
        self.setColumnWidth(4, 80)   # PID
        self.setColumnWidth(5, 140)  # 本地地址
        self.setColumnWidth(6, 140)  # 远程地址
        self.setColumnWidth(7, 120)  # 操作
    
    def update_ports(self, ports: List[PortInfo]):
        """更新端口数据"""
        self.setRowCount(len(ports))
        
        for row, port in enumerate(ports):
            # 端口
            self.setItem(row, 0, QTableWidgetItem(str(port.port)))
            
            # 协议
            self.setItem(row, 1, QTableWidgetItem(port.protocol.value.upper()))
            
            # 状态
            self.setItem(row, 2, QTableWidgetItem(port.state.value))
            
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
            
            # 操作按钮
            self.setup_action_buttons(row, port)
    
    def setup_action_buttons(self, row: int, port: PortInfo):
        """设置操作按钮"""
        button_widget = QWidget()
        layout = QHBoxLayout(button_widget)
        layout.setContentsMargins(4, 2, 4, 2)
        
        # 终止进程按钮
        if port.process_id:
            kill_btn = QPushButton("终止")
            kill_btn.setProperty("class", "danger")
            kill_btn.clicked.connect(lambda: self.kill_process(port.process_id))
            layout.addWidget(kill_btn)
        
        # 防火墙按钮
        fw_btn = QPushButton("防火墙")
        fw_btn.clicked.connect(lambda: self.manage_firewall(port.port, port.protocol))
        layout.addWidget(fw_btn)
        
        self.setCellWidget(row, 7, button_widget)
    
    def kill_process(self, pid: int):
        """终止进程"""
        get_event_bus().emit_event(AppEvent.KILL_PROCESS, pid)
    
    def manage_firewall(self, port: int, protocol: Protocol):
        """管理防火墙"""
        get_event_bus().emit_event(AppEvent.OPEN_PORT, {
            'port': port,
            'protocol': protocol.value
        })


class SearchWidget(QWidget):
    """搜索组件"""
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 搜索标签
        search_label = QLabel("搜索:")
        layout.addWidget(search_label)
        
        # 搜索输入框
        self.search_input = QLineEdit()
        self.search_input.setProperty("class", "search")
        self.search_input.setPlaceholderText("输入端口号、进程名或协议...")
        self.search_input.textChanged.connect(self.on_search_changed)
        layout.addWidget(self.search_input)
        
        # 清空按钮
        clear_btn = QPushButton("清空")
        clear_btn.clicked.connect(self.clear_search)
        layout.addWidget(clear_btn)
    
    def on_search_changed(self, text: str):
        """搜索变化处理"""
        get_event_bus().emit_event(AppEvent.SEARCH_PORTS, text)
    
    def clear_search(self):
        """清空搜索"""
        self.search_input.clear()


class ControlPanel(QWidget):
    """控制面板"""
    
    def __init__(self):
        super().__init__()
        self.monitoring_active = False
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        layout = QHBoxLayout(self)
        
        # 监控控制
        self.monitor_btn = QPushButton("开始监控")
        self.monitor_btn.setProperty("class", "success")
        self.monitor_btn.clicked.connect(self.toggle_monitoring)
        layout.addWidget(self.monitor_btn)
        
        # 刷新按钮
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.refresh_data)
        layout.addWidget(refresh_btn)
        
        # 主题切换
        theme_btn = QPushButton("切换主题")
        theme_btn.clicked.connect(self.toggle_theme)
        layout.addWidget(theme_btn)
        
        # 弹性空间
        layout.addStretch()
        
        # 状态标签
        self.status_label = QLabel("就绪")
        self.status_label.setProperty("class", "info")
        layout.addWidget(self.status_label)
    
    def toggle_monitoring(self):
        """切换监控状态"""
        if self.monitoring_active:
            get_event_bus().emit_event(AppEvent.STOP_MONITORING)
            self.monitor_btn.setText("开始监控")
            self.monitor_btn.setProperty("class", "success")
            self.status_label.setText("监控已停止")
            self.monitoring_active = False
        else:
            get_event_bus().emit_event(AppEvent.START_MONITORING)
            self.monitor_btn.setText("停止监控")
            self.monitor_btn.setProperty("class", "danger")
            self.status_label.setText("监控中...")
            self.monitoring_active = True
        
        # 刷新样式
        self.monitor_btn.style().unpolish(self.monitor_btn)
        self.monitor_btn.style().polish(self.monitor_btn)
    
    def refresh_data(self):
        """刷新数据"""
        get_event_bus().emit_event(AppEvent.REFRESH_DATA)
        self.status_label.setText("正在刷新...")
    
    def toggle_theme(self):
        """切换主题"""
        get_theme_manager().toggle_theme()
        current_theme = get_theme_manager().get_current_theme()
        get_event_bus().emit_event(AppEvent.THEME_CHANGED, current_theme.value)


class MainWindow(QMainWindow):
    """主窗口"""
    
    # 定义信号用于线程安全的GUI更新
    ports_updated_signal = pyqtSignal(object)  # PortScanResult
    
    def __init__(self):
        super().__init__()
        
        # 初始化服务
        self.monitoring_service = MonitoringService()
        self.firewall_service = FirewallService()
        self.process_service = ProcessService()
        self.search_service = SearchService()
        
        # 当前数据
        self.current_ports = []
        self.filtered_ports = []
        
        # 设置窗口
        self.setup_window()
        self.setup_ui()
        self.setup_connections()
        
        # 应用默认主题
        get_theme_manager().apply_theme(ThemeType.LIGHT)
    
    def setup_window(self):
        """设置窗口属性"""
        self.setWindowTitle("端口监控管理器 v1.0")
        self.setGeometry(100, 100, 1200, 800)
        self.setMinimumSize(800, 600)
    
    def setup_ui(self):
        """设置UI界面"""
        # 创建菜单栏
        self.menu_bar = CustomMenuBar(self)
        self.setMenuBar(self.menu_bar)
        
        # 创建工具栏
        self.tool_bar = CustomToolBar(self)
        self.addToolBar(self.tool_bar)
        
        # 创建中央窗口
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(4)
        main_layout.setContentsMargins(4, 4, 4, 4)
        
        # 分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # 左侧区域（表格和进程详情）
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # 端口表格
        self.port_table = AdvancedPortTable()
        left_layout.addWidget(self.port_table)
        
        # 进程详细信息面板
        self.process_details_panel = ProcessDetailsPanel()
        left_layout.addWidget(self.process_details_panel)
        
        splitter.addWidget(left_widget)
        
        # 状态面板
        self.status_panel = StatusPanel()
        splitter.addWidget(self.status_panel)
        
        # 设置分割器比例
        splitter.setSizes([900, 300])
        
        # 自定义状态栏
        self.status_bar = CustomStatusBar(self)
        self.setStatusBar(self.status_bar)
        
        # 添加状态标签和进度条到状态栏
        self.status_label = QLabel("就绪")
        self.status_bar.addWidget(self.status_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setMaximumWidth(200)
        self.status_bar.addPermanentWidget(self.progress_bar)
    
    def setup_details_panel(self, splitter):
        """设置详情面板"""
        details_widget = QWidget()
        details_layout = QVBoxLayout(details_widget)
        
        # 端口详情组
        port_group = QGroupBox("端口详情")
        port_layout = QVBoxLayout(port_group)
        self.port_details_label = QLabel("选择一个端口查看详情")
        port_layout.addWidget(self.port_details_label)
        details_layout.addWidget(port_group)
        
        # 防火墙状态组
        firewall_group = QGroupBox("防火墙状态")
        firewall_layout = QVBoxLayout(firewall_group)
        self.firewall_status_label = QLabel("检查中...")
        firewall_layout.addWidget(self.firewall_status_label)
        details_layout.addWidget(firewall_group)
        
        # 统计信息组
        stats_group = QGroupBox("统计信息")
        stats_layout = QVBoxLayout(stats_group)
        self.stats_label = QLabel("总端口: 0\nTCP: 0\nUDP: 0\n监听: 0")
        stats_layout.addWidget(self.stats_label)
        details_layout.addWidget(stats_group)
        
        details_layout.addStretch()
        splitter.addWidget(details_widget)
    
    def setup_status_bar(self):
        """设置状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # 状态标签
        self.status_label = QLabel("就绪")
        self.status_bar.addWidget(self.status_label)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.status_bar.addPermanentWidget(self.progress_bar)
        
        # 端口计数
        self.port_count_label = QLabel("端口: 0")
        self.status_bar.addPermanentWidget(self.port_count_label)
    
    def setup_connections(self):
        """设置信号连接"""
        event_bus = get_event_bus()
        
        # 监控事件
        event_bus.start_monitoring.connect(self.start_monitoring)
        event_bus.stop_monitoring.connect(self.stop_monitoring)
        event_bus.refresh_data.connect(self.refresh_data)
        
        # 进程操作
        event_bus.kill_process.connect(self.kill_process)
        
        # 搜索事件
        event_bus.search_ports.connect(self.search_ports)
        
        # 筛选事件
        event_bus.filter_changed.connect(self.on_filter_changed)
        
        # 面板切换事件
        event_bus.toggle_side_panel.connect(self.toggle_side_panel)
        
        # 防火墙事件
        event_bus.open_port.connect(self.manage_firewall)
        
        # 监控回调 - 使用线程安全的包装器
        self.monitoring_service.add_port_callback(self._thread_safe_ports_callback)
        
        # 连接内部信号到槽函数
        self.ports_updated_signal.connect(self.on_ports_updated)
        
        # 表格信号连接
        self.port_table.port_selected.connect(self.on_port_selected)
        self.port_table.process_kill_requested.connect(self.kill_process)
        self.port_table.firewall_toggle_requested.connect(self.manage_firewall_direct)
        self.port_table.process_details_requested.connect(self.show_process_details)
        
        # 工具栏状态同步
        self.tool_bar.start_action.triggered.connect(self.sync_toolbar_status)
    
    @pyqtSlot()
    def start_monitoring(self):
        """开始监控"""
        try:
            self.monitoring_service.start_monitoring()
            self.status_label.setText("监控已启动")
            logger.info("端口监控已启动")
        except Exception as e:
            self.show_error(f"启动监控失败: {e}")
    
    @pyqtSlot()
    def stop_monitoring(self):
        """停止监控"""
        try:
            self.monitoring_service.stop_monitoring()
            self.status_label.setText("监控已停止")
            logger.info("端口监控已停止")
        except Exception as e:
            self.show_error(f"停止监控失败: {e}")
    
    @pyqtSlot()
    def refresh_data(self):
        """刷新数据"""
        try:
            self.status_label.setText("正在刷新...")
            self.progress_bar.setVisible(True)
            
            # 扫描端口
            scan_result = self.monitoring_service.scan_ports_now()
            self.on_ports_updated(scan_result)
            
            self.progress_bar.setVisible(False)
            self.status_label.setText("刷新完成")
        except Exception as e:
            self.progress_bar.setVisible(False)
            self.show_error(f"刷新失败: {e}")
    
    @pyqtSlot(int)
    @error_handler(context="终止进程")
    @permission_required("kill_process")
    def kill_process(self, pid: int):
        """终止进程"""
        try:
            # 显示确认对话框
            reply = QMessageBox.question(
                self, "确认终止进程",
                f"确定要终止进程 PID: {pid} 吗？\n\n注意：终止系统进程可能导致系统不稳定。",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                result = self.process_service.terminate_process(pid)
                if result.success:
                    QMessageBox.information(self, "成功", f"进程已终止: {result.message}")
                    # 刷新数据
                    self.refresh_data()
                else:
                    QMessageBox.warning(self, "失败", f"终止进程失败: {result.message}")
        except Exception as e:
            self.show_error(f"终止进程时发生错误: {e}")
    
    @pyqtSlot(str)
    def search_ports(self, query: str):
        """搜索端口"""
        try:
            if not query.strip():
                # 显示所有端口
                self.filtered_ports = self.current_ports
            else:
                # 执行搜索
                if self.current_ports:
                    scan_result = PortScanResult(ports=self.current_ports)
                    search_result = self.search_service.search(scan_result, query)
                    self.filtered_ports = search_result.ports
                else:
                    self.filtered_ports = []
            
            # 更新表格
            self.port_table.update_ports(self.filtered_ports)
            self.update_port_count()
            
        except Exception as e:
            self.show_error(f"搜索失败: {e}")
    
    @pyqtSlot(dict)
    def on_filter_changed(self, filters: dict):
        """处理筛选条件变化"""
        try:
            if not filters:
                return
                
            # 获取筛选条件
            protocol_filter = filters.get('protocol', '全部协议')
            state_filter = filters.get('state', '全部状态')
            
            # 应用筛选
            filtered_ports = self.current_ports
            
            # 协议筛选
            if protocol_filter != '全部协议':
                protocol_value = protocol_filter.upper()
                filtered_ports = [port for port in filtered_ports 
                                if port.protocol.value.upper() == protocol_value]
            
            # 状态筛选
            if state_filter != '全部状态':
                # 映射显示文本到内部状态值
                state_mapping = {
                    '监听中': 'LISTEN',
                    '已建立': 'ESTABLISHED', 
                    '等待中': 'TIME_WAIT'
                }
                state_value = state_mapping.get(state_filter)
                if state_value:
                    filtered_ports = [port for port in filtered_ports 
                                    if port.state.value == state_value]
            
            # 保存筛选结果
            self.filtered_ports = filtered_ports
            
            # 更新表格
            self.port_table.update_ports(self.filtered_ports)
            self.update_port_count()
            
        except Exception as e:
            self.show_error(f"筛选失败: {e}")
    
    @pyqtSlot()
    def toggle_side_panel(self):
        """切换右侧面板显示"""
        try:
            is_visible = self.status_panel.isVisible()
            self.status_panel.setVisible(not is_visible)
            
            # 更新工具栏按钮状态
            if hasattr(self.tool_bar, 'panel_action'):
                self.tool_bar.panel_action.setChecked(not is_visible)
            
        except Exception as e:
            self.show_error(f"切换面板失败: {e}")
    
    @pyqtSlot(int, str)
    @error_handler(context="防火墙管理")
    @permission_required("modify_firewall")
    def manage_firewall(self, port: int, protocol: str):
        """管理防火墙"""
        try:
            protocol_enum = Protocol.TCP if protocol.upper() == "TCP" else Protocol.UDP
            
            # 检查当前状态
            is_open = self.firewall_service.is_port_open(port, protocol_enum)
            
            if is_open:
                # 关闭端口
                if self.firewall_service.close_port(port, protocol_enum):
                    QMessageBox.information(self, "成功", f"端口 {port}/{protocol} 已关闭")
                else:
                    QMessageBox.warning(self, "失败", f"关闭端口 {port}/{protocol} 失败")
            else:
                # 开放端口
                if self.firewall_service.open_port(port, protocol_enum):
                    QMessageBox.information(self, "成功", f"端口 {port}/{protocol} 已开放")
                else:
                    QMessageBox.warning(self, "失败", f"开放端口 {port}/{protocol} 失败")
            
        except Exception as e:
            self.show_error(f"防火墙操作失败: {e}")
    
    def _thread_safe_ports_callback(self, scan_result: PortScanResult):
        """线程安全的端口更新回调包装器
        
        在子线程中被调用，只发出信号，不直接操作GUI
        """
        try:
            # 发出信号到主线程，由Qt的事件循环处理
            self.ports_updated_signal.emit(scan_result)
        except Exception as e:
            logger.error(f"发出端口更新信号失败: {e}")
    
    @pyqtSlot(object)
    def on_ports_updated(self, scan_result: PortScanResult):
        """端口更新回调"""
        try:
            if not scan_result or not hasattr(scan_result, 'ports'):
                logger.warning("接收到无效的扫描结果")
                return
                
            self.current_ports = scan_result.ports or []
            
            # 安全应用当前搜索过滤器和筛选条件
            try:
                if hasattr(self, 'tool_bar') and hasattr(self.tool_bar, 'search_input'):
                    current_query = self.tool_bar.search_input.text()
                else:
                    current_query = ""
            except Exception:
                current_query = ""
            
            # 应用搜索过滤器
            if current_query.strip():
                try:
                    search_result = self.search_service.search(scan_result, current_query)
                    self.filtered_ports = search_result.ports if search_result else []
                except Exception as e:
                    logger.debug(f"搜索过滤失败: {e}")
                    self.filtered_ports = self.current_ports
            else:
                self.filtered_ports = self.current_ports
            
            # 应用协议和状态筛选
            try:
                if hasattr(self, 'tool_bar'):
                    protocol_filter = self.tool_bar.protocol_combo.currentText() if hasattr(self.tool_bar, 'protocol_combo') else '全部协议'
                    state_filter = self.tool_bar.state_combo.currentText() if hasattr(self.tool_bar, 'state_combo') else '全部状态'
                    
                    # 协议筛选
                    if protocol_filter != '全部协议':
                        protocol_value = protocol_filter.upper()
                        self.filtered_ports = [port for port in self.filtered_ports 
                                            if port.protocol.value.upper() == protocol_value]
                    
                    # 状态筛选
                    if state_filter != '全部状态':
                        state_mapping = {
                            '监听中': 'LISTEN',
                            '已建立': 'ESTABLISHED', 
                            '等待中': 'TIME_WAIT'
                        }
                        state_value = state_mapping.get(state_filter)
                        if state_value:
                            self.filtered_ports = [port for port in self.filtered_ports 
                                                if port.state.value == state_value]
            except Exception as e:
                logger.debug(f"应用筛选条件失败: {e}")
            
            # 安全更新UI
            try:
                if hasattr(self, 'port_table'):
                    self.port_table.update_ports(self.filtered_ports)
            except Exception as e:
                logger.debug(f"更新端口表格失败: {e}")
                
            try:
                if hasattr(self, 'status_panel'):
                    self.update_statistics(scan_result)
            except Exception as e:
                logger.debug(f"更新统计信息失败: {e}")
                
            try:
                self.update_port_count()
            except Exception as e:
                logger.debug(f"更新端口计数失败: {e}")
            
        except Exception as e:
            # 最终安全网，记录错误但不崩溃
            logger.error(f"更新端口数据失败: {e}")
    
    def on_port_selected(self, port_info):
        """端口选择处理"""
        try:
            # 更新状态栏
            self.status_bar.set_status_message(f"已选择端口: {port_info.port}/{port_info.protocol.value.upper()}")
            
            # 如果端口有关联的进程，在底部面板显示进程详情
            if port_info.process_id:
                self.show_process_details(port_info.process_id)
            else:
                # 如果没有进程，隐藏进程详情面板
                self.process_details_panel.hide_panel()
            
        except Exception as e:
            get_error_handler().handle_error(e, "端口选择处理")
    
    def update_port_details(self, port_info: PortInfo):
        """更新端口详情"""
        details = f"""
端口: {port_info.port}
协议: {port_info.protocol.value.upper()}
状态: {port_info.state.value}
进程: {port_info.process_display_name}
本地地址: {port_info.local_address}
远程地址: {port_info.remote_address or '无'}
时间: {port_info.timestamp.strftime('%H:%M:%S')}
        """.strip()
        
        self.port_details_label.setText(details)
    
    def update_statistics(self, scan_result: PortScanResult):
        """更新统计信息"""
        stats = scan_result.get_statistics()
        self.status_panel.update_statistics(stats)
    
    def update_port_count(self):
        """更新端口计数"""
        count = len(self.filtered_ports)
        total = len(self.current_ports)
        
        self.status_bar.set_port_count(count, total)
    def manage_firewall_direct(self, port: int, protocol: str):
        """直接管理防火墙（不通过事件总线）"""
        try:
            protocol_enum = Protocol.TCP if protocol.upper() == "TCP" else Protocol.UDP
            dialog = FirewallManagementDialog(port, protocol_enum, self)
            dialog.exec()
        except Exception as e:
            get_error_handler().handle_error(e, "直接防火墙管理")
    
    def sync_toolbar_status(self):
        """同步工具栏状态"""
        is_monitoring = self.monitoring_service.is_monitoring_active()
        self.status_bar.set_monitoring_status(is_monitoring)
    
    def show_process_details(self, pid: int):
        """显示进程详情在下方面板中"""
        try:
            self.process_details_panel.show_process_details(pid)
        except Exception as e:
            get_error_handler().handle_error(e, "显示进程详情")
    
    def show_settings(self):
        """显示设置对话框"""
        try:
            dialog = SettingsDialog(self)
            dialog.exec()
        except Exception as e:
            get_error_handler().handle_error(e, "显示设置")
    
    def show_error(self, message: str):
        """显示错误消息"""
        QMessageBox.critical(self, "错误", message)
        logger.error(message)
    
    def closeEvent(self, event):
        """关闭事件"""
        try:
            # 停止监控
            if self.monitoring_service.is_monitoring_active():
                self.monitoring_service.stop_monitoring()
            
            logger.info("应用程序正常关闭")
            event.accept()
        except Exception as e:
            logger.error(f"关闭应用程序时发生错误: {e}")
            event.accept()