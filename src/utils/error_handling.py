# -*- coding: utf-8 -*-
"""
错误处理和权限提升机制

提供统一的错误处理、日志记录和权限管理功能
"""

import os
import sys
import platform
import subprocess
import logging
import traceback
from datetime import datetime
from typing import Optional, Callable, Any, Dict
from functools import wraps
from PyQt6.QtWidgets import QMessageBox, QDialog, QVBoxLayout, QLabel, QPushButton, QTextEdit
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from PyQt6.QtGui import QIcon


class ErrorLevel:
    """错误级别"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class PermissionManager:
    """权限管理器"""
    
    def __init__(self):
        self.system = platform.system()
        self.is_admin_cache = None
        self._check_admin_status()
    
    def _check_admin_status(self):
        """检查管理员状态"""
        try:
            if self.system == "Windows":
                import ctypes
                self.is_admin_cache = ctypes.windll.shell32.IsUserAnAdmin() != 0
            else:
                self.is_admin_cache = os.geteuid() == 0
        except Exception:
            self.is_admin_cache = False
    
    def is_admin(self) -> bool:
        """检查是否为管理员"""
        if self.is_admin_cache is None:
            self._check_admin_status()
        return self.is_admin_cache
    
    def request_admin_privileges(self, reason: str = "") -> bool:
        """请求管理员权限"""
        if self.is_admin():
            return True
        
        # 显示权限请求对话框
        dialog = PermissionRequestDialog(reason)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return self._elevate_privileges()
        
        return False
    
    def _elevate_privileges(self) -> bool:
        """提升权限"""
        try:
            if self.system == "Windows":
                return self._elevate_windows()
            else:
                return self._elevate_unix()
        except Exception as e:
            logging.error(f"权限提升失败: {e}")
            return False
    
    def _elevate_windows(self) -> bool:
        """Windows权限提升"""
        try:
            import ctypes
            # 尝试以管理员身份重新启动程序
            script_path = sys.argv[0]
            params = ' '.join(sys.argv[1:])
            
            result = ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable, f'"{script_path}" {params}', None, 1
            )
            
            if result > 32:  # 成功
                # 关闭当前实例
                sys.exit(0)
            
            return False
        except Exception as e:
            logging.error(f"Windows权限提升失败: {e}")
            return False
    
    def _elevate_unix(self) -> bool:
        """Unix/Linux权限提升"""
        try:
            # 使用sudo重新启动程序
            script_path = sys.argv[0]
            cmd = ['sudo', sys.executable, script_path] + sys.argv[1:]
            
            # 检查sudo是否可用
            if subprocess.call(['which', 'sudo'], stdout=subprocess.DEVNULL) == 0:
                subprocess.Popen(cmd)
                sys.exit(0)
            
            return False
        except Exception as e:
            logging.error(f"Unix权限提升失败: {e}")
            return False
    
    def check_operation_permission(self, operation: str) -> tuple[bool, str]:
        """检查操作权限"""
        operation_requirements = {
            "kill_process": "需要管理员权限来终止其他用户的进程",
            "modify_firewall": "需要管理员权限来修改防火墙规则",
            "access_system_ports": "需要管理员权限来访问系统端口信息",
            "monitor_all_processes": "需要管理员权限来监控所有进程"
        }
        
        if operation in operation_requirements:
            if not self.is_admin():
                return False, operation_requirements[operation]
        
        return True, ""


class ErrorHandler:
    """错误处理器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.error_callbacks = []
        self.setup_logging()
    
    def setup_logging(self):
        """设置日志"""
        # 创建文件处理器
        file_handler = logging.FileHandler('netport_error.log', encoding='utf-8')
        file_handler.setLevel(logging.ERROR)
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.WARNING)
        
        # 设置格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # 添加处理器
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        self.logger.setLevel(logging.DEBUG)
    
    def add_error_callback(self, callback: Callable[[str, str, str], None]):
        """添加错误回调"""
        self.error_callbacks.append(callback)
    
    def handle_error(self, error: Exception, context: str = "", show_dialog: bool = True):
        """处理错误"""
        error_message = str(error)
        error_type = type(error).__name__
        stack_trace = traceback.format_exc()
        
        # 记录日志
        self.logger.error(f"错误发生在 {context}: {error_type}: {error_message}")
        self.logger.debug(f"堆栈跟踪:\n{stack_trace}")
        
        # 调用回调函数
        for callback in self.error_callbacks:
            try:
                callback(error_type, error_message, context)
            except Exception as e:
                self.logger.error(f"错误回调执行失败: {e}")
        
        # 显示错误对话框
        if show_dialog:
            self.show_error_dialog(error_type, error_message, stack_trace, context)
    
    def show_error_dialog(self, error_type: str, error_message: str, 
                         stack_trace: str, context: str = ""):
        """显示错误对话框"""
        dialog = ErrorDialog(error_type, error_message, stack_trace, context)
        dialog.exec()
    
    def handle_permission_error(self, operation: str, required_permission: str):
        """处理权限错误"""
        message = f"操作 '{operation}' 需要更高权限：{required_permission}"
        self.logger.warning(message)
        
        # 显示权限错误对话框
        reply = QMessageBox.question(
            None, "权限不足", 
            f"{message}\n\n是否要以管理员权限重新启动程序？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            permission_manager = PermissionManager()
            permission_manager.request_admin_privileges(message)


class PermissionRequestDialog(QDialog):
    """权限请求对话框"""
    
    def __init__(self, reason: str = "", parent=None):
        super().__init__(parent)
        self.reason = reason
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        self.setWindowTitle("权限请求")
        self.setModal(True)
        self.resize(400, 200)
        
        layout = QVBoxLayout(self)
        
        # 图标和标题
        title_label = QLabel("需要管理员权限")
        title_label.setProperty("class", "title")
        layout.addWidget(title_label)
        
        # 原因说明
        reason_text = self.reason or "此操作需要管理员权限才能继续执行。"
        reason_label = QLabel(reason_text)
        reason_label.setWordWrap(True)
        layout.addWidget(reason_label)
        
        # 警告信息
        warning_label = QLabel(
            "⚠️ 程序将以管理员权限重新启动。\n"
            "请在用户账户控制(UAC)对话框中点击'是'。"
        )
        warning_label.setProperty("class", "warning")
        layout.addWidget(warning_label)
        
        # 按钮
        button_layout = QVBoxLayout()
        
        elevate_btn = QPushButton("以管理员身份重新启动")
        elevate_btn.setProperty("class", "success")
        elevate_btn.clicked.connect(self.accept)
        button_layout.addWidget(elevate_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)


class ErrorDialog(QDialog):
    """错误对话框"""
    
    def __init__(self, error_type: str, error_message: str, 
                 stack_trace: str, context: str = "", parent=None):
        super().__init__(parent)
        self.error_type = error_type
        self.error_message = error_message
        self.stack_trace = stack_trace
        self.context = context
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        self.setWindowTitle("发生错误")
        self.setModal(True)
        self.resize(500, 400)
        
        layout = QVBoxLayout(self)
        
        # 错误图标和标题
        title_label = QLabel(f"❌ {self.error_type}")
        title_label.setProperty("class", "error")
        layout.addWidget(title_label)
        
        # 上下文信息
        if self.context:
            context_label = QLabel(f"错误位置: {self.context}")
            layout.addWidget(context_label)
        
        # 错误消息
        message_label = QLabel(f"错误信息: {self.error_message}")
        message_label.setWordWrap(True)
        layout.addWidget(message_label)
        
        # 详细信息按钮
        self.details_btn = QPushButton("显示详细信息")
        self.details_btn.clicked.connect(self.toggle_details)
        layout.addWidget(self.details_btn)
        
        # 详细信息文本框
        self.details_text = QTextEdit()
        self.details_text.setPlainText(self.stack_trace)
        self.details_text.setVisible(False)
        self.details_text.setMaximumHeight(200)
        layout.addWidget(self.details_text)
        
        # 建议信息
        suggestions = self.get_error_suggestions()
        if suggestions:
            suggestion_label = QLabel(f"建议: {suggestions}")
            suggestion_label.setProperty("class", "info")
            suggestion_label.setWordWrap(True)
            layout.addWidget(suggestion_label)
        
        # 按钮
        button_layout = QVBoxLayout()
        
        copy_btn = QPushButton("复制错误信息")
        copy_btn.clicked.connect(self.copy_error_info)
        button_layout.addWidget(copy_btn)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def toggle_details(self):
        """切换详细信息显示"""
        if self.details_text.isVisible():
            self.details_text.setVisible(False)
            self.details_btn.setText("显示详细信息")
        else:
            self.details_text.setVisible(True)
            self.details_btn.setText("隐藏详细信息")
    
    def copy_error_info(self):
        """复制错误信息到剪贴板"""
        from PyQt6.QtGui import QGuiApplication
        
        error_info = f"""错误类型: {self.error_type}
错误消息: {self.error_message}
发生位置: {self.context}

详细堆栈信息:
{self.stack_trace}"""
        
        QGuiApplication.clipboard().setText(error_info)
        self.copy_btn = self.sender()
        self.copy_btn.setText("已复制!")
        
        # 2秒后恢复按钮文本
        QTimer.singleShot(2000, lambda: self.copy_btn.setText("复制错误信息"))
    
    def get_error_suggestions(self) -> str:
        """获取错误建议"""
        error_suggestions = {
            "PermissionError": "请尝试以管理员身份运行程序，或检查文件/目录权限。",
            "AccessDenied": "此操作需要更高权限，请以管理员身份重新运行程序。",
            "ConnectionRefusedError": "网络连接被拒绝，请检查网络设置和防火墙配置。",
            "FileNotFoundError": "找不到指定的文件或目录，请检查路径是否正确。",
            "ImportError": "模块导入失败，请检查依赖是否正确安装。",
            "OSError": "操作系统相关错误，请检查系统状态和权限设置。"
        }
        
        return error_suggestions.get(self.error_type, "请检查程序日志获取更多信息。")


def error_handler(show_dialog: bool = True, context: str = ""):
    """错误处理装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                handler = ErrorHandler()
                func_context = context or f"{func.__module__}.{func.__name__}"
                handler.handle_error(e, func_context, show_dialog)
                return None
        return wrapper
    return decorator


def permission_required(operation: str):
    """权限检查装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            permission_manager = PermissionManager()
            has_permission, reason = permission_manager.check_operation_permission(operation)
            
            if not has_permission:
                # 尝试请求权限
                if permission_manager.request_admin_privileges(reason):
                    return func(*args, **kwargs)
                else:
                    error_handler = ErrorHandler()
                    error_handler.handle_permission_error(operation, reason)
                    return None
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


class CrashReporter:
    """崩溃报告器"""
    
    def __init__(self):
        self.crash_log_file = "netport_crash.log"
    
    def report_crash(self, error: Exception, context: str = ""):
        """报告崩溃"""
        crash_info = {
            "timestamp": str(datetime.now()),
            "error_type": type(error).__name__,
            "error_message": str(error),
            "context": context,
            "platform": platform.platform(),
            "python_version": sys.version,
            "stack_trace": traceback.format_exc()
        }
        
        # 写入崩溃日志
        try:
            with open(self.crash_log_file, 'a', encoding='utf-8') as f:
                f.write(f"\n{'='*50}\n")
                f.write(f"崩溃时间: {crash_info['timestamp']}\n")
                f.write(f"错误类型: {crash_info['error_type']}\n")
                f.write(f"错误消息: {crash_info['error_message']}\n")
                f.write(f"上下文: {crash_info['context']}\n")
                f.write(f"平台: {crash_info['platform']}\n")
                f.write(f"Python版本: {crash_info['python_version']}\n")
                f.write(f"堆栈跟踪:\n{crash_info['stack_trace']}\n")
        except Exception as e:
            print(f"无法写入崩溃日志: {e}")
        
        # 显示崩溃对话框
        self.show_crash_dialog(crash_info)
    
    def show_crash_dialog(self, crash_info: Dict[str, Any]):
        """显示崩溃对话框"""
        from PyQt6.QtWidgets import QApplication
        
        # 确保有QApplication实例
        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)
        
        dialog = CrashDialog(crash_info)
        dialog.exec()


class CrashDialog(QDialog):
    """崩溃对话框"""
    
    def __init__(self, crash_info: Dict[str, Any], parent=None):
        super().__init__(parent)
        self.crash_info = crash_info
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        self.setWindowTitle("程序崩溃")
        self.setModal(True)
        self.resize(500, 400)
        
        layout = QVBoxLayout(self)
        
        # 崩溃图标和标题
        title_label = QLabel("💥 程序发生了意外错误")
        title_label.setProperty("class", "error")
        layout.addWidget(title_label)
        
        # 错误信息
        error_info = f"错误类型: {self.crash_info['error_type']}\n错误消息: {self.crash_info['error_message']}"
        error_label = QLabel(error_info)
        error_label.setWordWrap(True)
        layout.addWidget(error_label)
        
        # 崩溃详情
        details_text = QTextEdit()
        details_text.setPlainText(self.crash_info['stack_trace'])
        details_text.setMaximumHeight(200)
        layout.addWidget(details_text)
        
        # 说明文本
        info_label = QLabel(
            "程序遇到了无法恢复的错误。崩溃信息已保存到日志文件中。\n"
            "您可以将此信息反馈给开发者以帮助改进程序。"
        )
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        copy_btn = QPushButton("复制崩溃信息")
        copy_btn.clicked.connect(self.copy_crash_info)
        button_layout.addWidget(copy_btn)
        
        restart_btn = QPushButton("重新启动程序")
        restart_btn.setProperty("class", "success")
        restart_btn.clicked.connect(self.restart_program)
        button_layout.addWidget(restart_btn)
        
        exit_btn = QPushButton("退出程序")
        exit_btn.clicked.connect(self.close_program)
        button_layout.addWidget(exit_btn)
        
        layout.addLayout(button_layout)
    
    def copy_crash_info(self):
        """复制崩溃信息"""
        from PyQt6.QtGui import QGuiApplication
        
        crash_text = f"""程序崩溃报告
时间: {self.crash_info['timestamp']}
错误类型: {self.crash_info['error_type']}
错误消息: {self.crash_info['error_message']}
平台: {self.crash_info['platform']}
Python版本: {self.crash_info['python_version']}

堆栈跟踪:
{self.crash_info['stack_trace']}"""
        
        QGuiApplication.clipboard().setText(crash_text)
        self.sender().setText("已复制!")
    
    def restart_program(self):
        """重新启动程序"""
        try:
            import subprocess
            subprocess.Popen([sys.executable] + sys.argv)
        except Exception as e:
            print(f"重启失败: {e}")
        finally:
            sys.exit(1)
    
    def close_program(self):
        """关闭程序"""
        sys.exit(1)


# 全局错误处理器实例
_global_error_handler = ErrorHandler()
_global_permission_manager = PermissionManager()
_global_crash_reporter = CrashReporter()


def get_error_handler() -> ErrorHandler:
    """获取全局错误处理器"""
    return _global_error_handler


def get_permission_manager() -> PermissionManager:
    """获取全局权限管理器"""
    return _global_permission_manager


def get_crash_reporter() -> CrashReporter:
    """获取全局崩溃报告器"""
    return _global_crash_reporter


def setup_global_exception_handler():
    """设置全局异常处理器"""
    def handle_exception(exc_type, exc_value, exc_traceback):
        """全局异常处理函数"""
        if issubclass(exc_type, KeyboardInterrupt):
            # 允许键盘中断
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        
        # 处理其他异常
        _global_crash_reporter.report_crash(exc_value, "全局异常")
    
    sys.excepthook = handle_exception