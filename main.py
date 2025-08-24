#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
端口监控管理器 - 主程序入口

跨平台端口监控管理桌面程序
"""

import sys
import os
import logging
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ui.main_window import MainWindow
from src.ui.themes import get_theme_manager, ThemeType
from src.utils.event_bus import ApplicationState


def setup_logging():
    """设置日志"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('netport.log', encoding='utf-8')
        ]
    )


def check_dependencies():
    """检查依赖"""
    missing_deps = []
    
    try:
        import PyQt6
    except ImportError:
        missing_deps.append("PyQt6")
    
    try:
        import psutil
    except ImportError:
        missing_deps.append("psutil")
    
    if missing_deps:
        msg = f"缺少必要的依赖包: {', '.join(missing_deps)}\n\n"
        msg += "请运行以下命令安装:\n"
        msg += "pip install -r requirements.txt"
        
        print(msg)
        return False
    
    return True


def setup_application():
    """设置应用程序"""
    app = QApplication(sys.argv)
    
    # 设置应用程序信息
    app.setApplicationName("端口监控管理器")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("NetPort Team")
    app.setOrganizationDomain("netport.local")
    
    # PyQt6中Qt6默认启用高DPI支持，无需手动设置
    # 如果需要设置高DPI像素图，可以使用以下代码（可选）：
    try:
        app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps)
    except AttributeError:
        # 在某些PyQt6版本中此属性可能不存在
        pass
    
    return app


def main():
    """主函数"""
    # 设置日志
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("=== 端口监控管理器启动 ===")
    
    try:
        # 检查依赖
        if not check_dependencies():
            sys.exit(1)
        
        # 创建应用程序
        app = setup_application()
        
        # 应用默认主题
        theme_manager = get_theme_manager()
        theme_manager.apply_theme(ThemeType.LIGHT)
        
        # 创建主窗口
        window = MainWindow()
        
        # 显示窗口
        window.show()
        
        logger.info("主窗口已显示")
        
        # 运行应用程序
        exit_code = app.exec()
        
        # 清理资源
        ApplicationState.cleanup()
        
        logger.info(f"应用程序退出，退出码: {exit_code}")
        return exit_code
        
    except Exception as e:
        logger.exception(f"应用程序启动失败: {e}")
        
        # 尝试显示错误对话框
        try:
            app = QApplication.instance() or QApplication(sys.argv)
            QMessageBox.critical(
                None, 
                "启动错误", 
                f"应用程序启动失败:\n\n{str(e)}\n\n请查看日志文件获取详细信息。"
            )
        except:
            print(f"严重错误: {e}")
        
        return 1


if __name__ == "__main__":
    sys.exit(main())