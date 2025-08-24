# -*- coding: utf-8 -*-
"""
Qt主题管理器

提供深色和浅色主题的样式表管理
"""

import logging
from typing import Dict, Optional
from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QApplication
from ..models.enums import ThemeType


logger = logging.getLogger(__name__)


class ThemeManager(QObject):
    """主题管理器"""
    
    theme_changed = pyqtSignal(str)  # theme_name
    
    def __init__(self):
        super().__init__()
        self.current_theme = ThemeType.DARK
        self.themes = self._init_themes()
    
    def _init_themes(self) -> Dict[ThemeType, str]:
        """初始化主题样式表"""
        return {
            ThemeType.DARK: self._get_dark_theme(),
            ThemeType.LIGHT: self._get_light_theme()
        }
    
    def _get_dark_theme(self) -> str:
        """获取深色主题样式表"""
        return """
        /* 主窗口样式 */
        QMainWindow {
            background-color: #1e1e1e;
            color: #ffffff;
            font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
            font-size: 10pt;
        }
        
        /* 菜单栏样式 */
        QMenuBar {
            background-color: #2d2d2d;
            color: #ffffff;
            border-bottom: 1px solid #404040;
            padding: 2px;
        }
        
        QMenuBar::item {
            background-color: transparent;
            padding: 8px 12px;
            border-radius: 3px;
        }
        
        QMenuBar::item:selected {
            background-color: #404040;
        }
        
        QMenu {
            background-color: #2d2d2d;
            color: #ffffff;
            border: 1px solid #404040;
            border-radius: 3px;
        }
        
        QMenu::item {
            padding: 8px 16px;
        }
        
        QMenu::item:selected {
            background-color: #007acc;
        }
        
        /* 工具栏样式 */
        QToolBar {
            background-color: #2d2d2d;
            color: #ffffff;
            border: none;
            spacing: 4px;
            padding: 4px;
        }
        
        QToolBar::separator {
            background-color: #404040;
            width: 1px;
            margin: 4px;
        }
        
        /* 状态栏样式 */
        QStatusBar {
            background-color: #2d2d2d;
            color: #ffffff;
            border-top: 1px solid #404040;
        }
        
        QStatusBar::item {
            border: none;
        }
        
        /* 表格样式 */
        QTableWidget {
            background-color: #2d2d2d;
            color: #ffffff;
            border: 1px solid #404040;
            gridline-color: #404040;
            selection-background-color: #007acc;
            alternate-background-color: #252525;
        }
        
        QTableWidget::item {
            padding: 8px;
            border-bottom: 1px solid #404040;
        }
        
        QTableWidget::item:selected {
            background-color: #007acc;
            color: #ffffff;
        }
        
        QTableWidget::item:hover {
            background-color: #404040;
        }
        
        QHeaderView::section {
            background-color: #404040;
            color: #ffffff;
            padding: 8px;
            border: none;
            border-right: 1px solid #2d2d2d;
            border-bottom: 1px solid #2d2d2d;
            font-weight: bold;
        }
        
        QHeaderView::section:hover {
            background-color: #4a4a4a;
        }
        
        /* 按钮样式 */
        QPushButton {
            background-color: #007acc;
            color: #ffffff;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
            min-width: 60px;
        }
        
        QPushButton:hover {
            background-color: #005a9e;
        }
        
        QPushButton:pressed {
            background-color: #004578;
        }
        
        QPushButton:disabled {
            background-color: #555555;
            color: #999999;
        }
        
        /* 危险按钮样式 */
        QPushButton[class="danger"] {
            background-color: white;
            color: #dc3545;
            border: 1px solid #dc3545;
        }
        
        QPushButton[class="danger"]:hover {
            background-color: #c82333;
        }
        
        QPushButton[class="danger"]:pressed {
            background-color: #bd2130;
        }
        
        /* 成功按钮样式 */
        QPushButton[class="success"] {
            background-color: white;
            color: #28a745;
            border: 1px solid #28a745;
        }
        
        QPushButton[class="success"]:hover {
            background-color: #218838;
        }
        
        QPushButton[class="success"]:pressed {
            background-color: #1e7e34;
        }
        
        /* 输入框样式 */
        QLineEdit {
            background-color: #3d3d3d;
            color: #ffffff;
            border: 1px solid #555555;
            padding: 8px;
            border-radius: 4px;
            font-size: 10pt;
        }
        
        QLineEdit:focus {
            border: 2px solid #007acc;
        }
        
        QLineEdit:disabled {
            background-color: #2d2d2d;
            color: #666666;
        }
        
        /* 搜索框样式 */
        QLineEdit[class="search"] {
            background-color: #3d3d3d;
            border: 2px solid #555555;
            border-radius: 20px;
            padding: 8px 16px;
            font-size: 11pt;
        }
        
        QLineEdit[class="search"]:focus {
            border: 2px solid #007acc;
            background-color: #404040;
        }
        
        /* 组合框样式 */
        QComboBox {
            background-color: #3d3d3d;
            color: #ffffff;
            border: 1px solid #555555;
            padding: 6px 12px;
            border-radius: 4px;
            min-width: 100px;
        }
        
        QComboBox:hover {
            border: 1px solid #007acc;
        }
        
        QComboBox::drop-down {
            subcontrol-origin: padding;
            subcontrol-position: top right;
            width: 20px;
            border: none;
        }
        
        QComboBox::down-arrow {
            image: none;
            border-style: solid;
            border-width: 3px;
            border-color: #ffffff transparent transparent transparent;
        }
        
        QComboBox QAbstractItemView {
            background-color: #3d3d3d;
            color: #ffffff;
            border: 1px solid #555555;
            selection-background-color: #007acc;
        }
        
        /* 标签样式 */
        QLabel {
            color: #ffffff;
            font-size: 10pt;
        }
        
        QLabel[class="title"] {
            font-size: 14pt;
            font-weight: bold;
            color: #007acc;
        }
        
        QLabel[class="subtitle"] {
            font-size: 12pt;
            font-weight: bold;
            color: #cccccc;
        }
        
        QLabel[class="info"] {
            color: #17a2b8;
        }
        
        QLabel[class="warning"] {
            color: #ffc107;
        }
        
        QLabel[class="error"] {
            color: #dc3545;
        }
        
        QLabel[class="success"] {
            color: #28a745;
        }
        
        /* 分组框样式 */
        QGroupBox {
            color: #ffffff;
            border: 1px solid #555555;
            border-radius: 6px;
            margin-top: 8px;
            font-weight: 500;
            background: #2d2d2d;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 8px 0 8px;
            color: #007acc;
        }
        
        /* 进度条样式 */
        QProgressBar {
            background-color: #3d3d3d;
            border: 1px solid #555555;
            border-radius: 4px;
            text-align: center;
            color: #ffffff;
        }
        
        QProgressBar::chunk {
            background-color: #007acc;
            border-radius: 3px;
        }
        
        /* 滚动条样式 */
        QScrollBar:vertical {
            background-color: #2d2d2d;
            width: 12px;
            border-radius: 6px;
        }
        
        QScrollBar::handle:vertical {
            background-color: #555555;
            border-radius: 6px;
            min-height: 20px;
        }
        
        QScrollBar::handle:vertical:hover {
            background-color: #666666;
        }
        
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {
            height: 0px;
        }
        
        QScrollBar:horizontal {
            background-color: #2d2d2d;
            height: 12px;
            border-radius: 6px;
        }
        
        QScrollBar::handle:horizontal {
            background-color: #555555;
            border-radius: 6px;
            min-width: 20px;
        }
        
        QScrollBar::handle:horizontal:hover {
            background-color: #666666;
        }
        
        QScrollBar::add-line:horizontal,
        QScrollBar::sub-line:horizontal {
            width: 0px;
        }
        
        /* 选项卡样式 */
        QTabWidget::pane {
            border: 1px solid #555555;
            background-color: #2d2d2d;
        }
        
        QTabBar::tab {
            background-color: #404040;
            color: #ffffff;
            padding: 8px 16px;
            margin-right: 2px;
            border-radius: 4px 4px 0 0;
        }
        
        QTabBar::tab:selected {
            background-color: #007acc;
        }
        
        QTabBar::tab:hover {
            background-color: #4a4a4a;
        }
        
        /* 分割器样式 */
        QSplitter::handle {
            background-color: #555555;
        }
        
        QSplitter::handle:horizontal {
            width: 3px;
        }
        
        QSplitter::handle:vertical {
            height: 3px;
        }
        
        QSplitter::handle:hover {
            background-color: #007acc;
        }
        
        /* 对话框样式 */
        QDialog {
            background-color: #1e1e1e;
            color: #ffffff;
        }
        
        /* 消息框样式 */
        QMessageBox {
            background-color: #1e1e1e;
            color: #ffffff;
        }
        
        QMessageBox QPushButton {
            min-width: 80px;
            padding: 6px 12px;
        }
        """
    
    def _get_light_theme(self) -> str:
        """获取浅色主题样式表"""
        return """
        /* 主窗口样式 */
        QMainWindow {
            background-color: #ffffff;
            color: #333333;
            font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
            font-size: 10pt;
        }
        
        /* 菜单栏样式 */
        QMenuBar {
            background-color: #f8f9fa;
            color: #333333;
            border-bottom: 1px solid #dee2e6;
            padding: 2px;
        }
        
        QMenuBar::item {
            background-color: transparent;
            padding: 8px 12px;
            border-radius: 3px;
        }
        
        QMenuBar::item:selected {
            background-color: #e9ecef;
        }
        
        QMenu {
            background-color: #ffffff;
            color: #333333;
            border: 1px solid #dee2e6;
            border-radius: 3px;
        }
        
        QMenu::item {
            padding: 8px 16px;
        }
        
        QMenu::item:selected {
            background-color: #007bff;
            color: #ffffff;
        }
        
        /* 工具栏样式 */
        QToolBar {
            background-color: #f8f9fa;
            color: #333333;
            border: none;
            spacing: 4px;
            padding: 4px;
        }
        
        QToolBar::separator {
            background-color: #dee2e6;
            width: 1px;
            margin: 4px;
        }
        
        /* 状态栏样式 */
        QStatusBar {
            background-color: #f8f9fa;
            color: #333333;
            border-top: 1px solid #dee2e6;
        }
        
        QStatusBar::item {
            border: none;
        }
        
        /* 表格样式 */
        QTableWidget {
            background-color: #ffffff;
            color: #333333;
            border: 1px solid #dee2e6;
            gridline-color: #dee2e6;
            selection-background-color: #007bff;
            selection-color: #ffffff;
            alternate-background-color: #f8f9fa;
        }
        
        QTableWidget::item {
            padding: 8px;
            border-bottom: 1px solid #dee2e6;
        }
        
        QTableWidget::item:selected {
            background-color: #007bff;
            color: #ffffff;
        }
        
        QTableWidget::item:hover {
            background-color: #e9ecef;
        }
        
        QHeaderView::section {
            background-color: #e9ecef;
            color: #333333;
            padding: 8px;
            border: none;
            border-right: 1px solid #dee2e6;
            border-bottom: 1px solid #dee2e6;
            font-weight: bold;
        }
        
        QHeaderView::section:hover {
            background-color: #dee2e6;
        }
        
        /* 按钮样式 */
        QPushButton {
            background-color: white;
            color: #495057;
            border: 1px solid #dee2e6;
            padding: 6px 12px;
            border-radius: 4px;
            font-weight: 500;
            min-width: 60px;
        }
        
        QPushButton:hover {
            background-color: #0056b3;
        }
        
        QPushButton:pressed {
            background-color: #004085;
        }
        
        QPushButton:disabled {
            background-color: #6c757d;
            color: #ffffff;
        }
        
        /* 危险按钮样式 */
        QPushButton[class="danger"] {
            background-color: #dc3545;
        }
        
        QPushButton[class="danger"]:hover {
            background-color: #c82333;
        }
        
        QPushButton[class="danger"]:pressed {
            background-color: #bd2130;
        }
        
        /* 成功按钮样式 */
        QPushButton[class="success"] {
            background-color: #28a745;
        }
        
        QPushButton[class="success"]:hover {
            background-color: #218838;
        }
        
        QPushButton[class="success"]:pressed {
            background-color: #1e7e34;
        }
        
        /* 输入框样式 */
        QLineEdit {
            background-color: #ffffff;
            color: #333333;
            border: 1px solid #ced4da;
            padding: 8px;
            border-radius: 4px;
            font-size: 10pt;
        }
        
        QLineEdit:focus {
            border: 2px solid #007bff;
            outline: none;
        }
        
        QLineEdit:disabled {
            background-color: #e9ecef;
            color: #6c757d;
        }
        
        /* 搜索框样式 */
        QLineEdit[class="search"] {
            background-color: #ffffff;
            border: 2px solid #ced4da;
            border-radius: 20px;
            padding: 8px 16px;
            font-size: 11pt;
        }
        
        QLineEdit[class="search"]:focus {
            border: 2px solid #007bff;
            background-color: #ffffff;
        }
        
        /* 组合框样式 */
        QComboBox {
            background-color: #ffffff;
            color: #333333;
            border: 1px solid #ced4da;
            padding: 6px 12px;
            border-radius: 4px;
            min-width: 100px;
        }
        
        QComboBox:hover {
            border: 1px solid #007bff;
        }
        
        QComboBox::drop-down {
            subcontrol-origin: padding;
            subcontrol-position: top right;
            width: 20px;
            border: none;
        }
        
        QComboBox::down-arrow {
            image: none;
            border-style: solid;
            border-width: 3px;
            border-color: #333333 transparent transparent transparent;
        }
        
        QComboBox QAbstractItemView {
            background-color: #ffffff;
            color: #333333;
            border: 1px solid #ced4da;
            selection-background-color: #007bff;
            selection-color: #ffffff;
        }
        
        /* 标签样式 */
        QLabel {
            color: #333333;
            font-size: 10pt;
        }
        
        QLabel[class="title"] {
            font-size: 14pt;
            font-weight: bold;
            color: #007bff;
        }
        
        QLabel[class="subtitle"] {
            font-size: 12pt;
            font-weight: bold;
            color: #495057;
        }
        
        QLabel[class="info"] {
            color: #17a2b8;
        }
        
        QLabel[class="warning"] {
            color: #ffc107;
        }
        
        QLabel[class="error"] {
            color: #dc3545;
        }
        
        QLabel[class="success"] {
            color: #28a745;
        }
        
        /* 分组框样式 */
        QGroupBox {
            color: #333333;
            border: 1px solid #dee2e6;
            border-radius: 6px;
            margin-top: 8px;
            font-weight: 500;
            background: white;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 8px 0 8px;
            color: #007bff;
        }
        
        /* 进度条样式 */
        QProgressBar {
            background-color: #e9ecef;
            border: 1px solid #ced4da;
            border-radius: 4px;
            text-align: center;
            color: #333333;
        }
        
        QProgressBar::chunk {
            background-color: #007bff;
            border-radius: 3px;
        }
        
        /* 滚动条样式 */
        QScrollBar:vertical {
            background-color: #f8f9fa;
            width: 12px;
            border-radius: 6px;
        }
        
        QScrollBar::handle:vertical {
            background-color: #ced4da;
            border-radius: 6px;
            min-height: 20px;
        }
        
        QScrollBar::handle:vertical:hover {
            background-color: #adb5bd;
        }
        
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {
            height: 0px;
        }
        
        QScrollBar:horizontal {
            background-color: #f8f9fa;
            height: 12px;
            border-radius: 6px;
        }
        
        QScrollBar::handle:horizontal {
            background-color: #ced4da;
            border-radius: 6px;
            min-width: 20px;
        }
        
        QScrollBar::handle:horizontal:hover {
            background-color: #adb5bd;
        }
        
        QScrollBar::add-line:horizontal,
        QScrollBar::sub-line:horizontal {
            width: 0px;
        }
        
        /* 选项卡样式 */
        QTabWidget::pane {
            border: 1px solid #ced4da;
            background-color: #ffffff;
        }
        
        QTabBar::tab {
            background-color: #e9ecef;
            color: #333333;
            padding: 8px 16px;
            margin-right: 2px;
            border-radius: 4px 4px 0 0;
        }
        
        QTabBar::tab:selected {
            background-color: #007bff;
            color: #ffffff;
        }
        
        QTabBar::tab:hover {
            background-color: #dee2e6;
        }
        
        /* 分割器样式 */
        QSplitter::handle {
            background-color: #dee2e6;
        }
        
        QSplitter::handle:horizontal {
            width: 3px;
        }
        
        QSplitter::handle:vertical {
            height: 3px;
        }
        
        QSplitter::handle:hover {
            background-color: #007bff;
        }
        
        /* 对话框样式 */
        QDialog {
            background-color: #ffffff;
            color: #333333;
        }
        
        /* 消息框样式 */
        QMessageBox {
            background-color: #ffffff;
            color: #333333;
        }
        
        QMessageBox QPushButton {
            min-width: 80px;
            padding: 6px 12px;
        }
        """
    
    def apply_theme(self, theme_type: ThemeType):
        """应用主题"""
        if theme_type not in self.themes:
            logger.warning(f"未知主题类型: {theme_type}")
            return
        
        self.current_theme = theme_type
        stylesheet = self.themes[theme_type]
        
        app = QApplication.instance()
        if app:
            app.setStyleSheet(stylesheet)
            logger.info(f"已应用主题: {theme_type.value}")
            self.theme_changed.emit(theme_type.value)
    
    def get_current_theme(self) -> ThemeType:
        """获取当前主题"""
        return self.current_theme
    
    def toggle_theme(self):
        """切换主题"""
        if self.current_theme == ThemeType.DARK:
            self.apply_theme(ThemeType.LIGHT)
        else:
            self.apply_theme(ThemeType.DARK)
    
    def get_theme_stylesheet(self, theme_type: ThemeType) -> Optional[str]:
        """获取指定主题的样式表"""
        return self.themes.get(theme_type)
    
    def add_custom_theme(self, theme_type: ThemeType, stylesheet: str):
        """添加自定义主题"""
        self.themes[theme_type] = stylesheet
        logger.info(f"添加自定义主题: {theme_type.value}")
    
    def get_available_themes(self) -> list:
        """获取可用主题列表"""
        return list(self.themes.keys())


# 全局主题管理器实例
_theme_manager = None


def get_theme_manager() -> ThemeManager:
    """获取全局主题管理器实例"""
    global _theme_manager
    if _theme_manager is None:
        _theme_manager = ThemeManager()
    return _theme_manager


def apply_theme(theme_type: ThemeType):
    """应用全局主题"""
    get_theme_manager().apply_theme(theme_type)


def toggle_theme():
    """切换全局主题"""
    get_theme_manager().toggle_theme()


def get_current_theme() -> ThemeType:
    """获取当前全局主题"""
    return get_theme_manager().get_current_theme()