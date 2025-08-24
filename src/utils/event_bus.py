# -*- coding: utf-8 -*-
"""
事件总线系统

提供应用程序内的事件通信机制
"""

import logging
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from ..models.enums import AppEvent


logger = logging.getLogger(__name__)


@dataclass
class EventData:
    """事件数据"""
    event_type: AppEvent
    data: Any = None
    source: Optional[str] = None
    timestamp: float = 0.0


class EventBus(QObject):
    """事件总线"""
    
    # 定义Qt信号
    start_monitoring = pyqtSignal()
    stop_monitoring = pyqtSignal()
    refresh_data = pyqtSignal()
    kill_process = pyqtSignal(int)  # pid
    open_port = pyqtSignal(int, str)  # port, protocol
    close_port = pyqtSignal(int, str)  # port, protocol
    search_ports = pyqtSignal(str)  # query
    filter_changed = pyqtSignal(dict)  # filter
    theme_changed = pyqtSignal(str)  # theme_name
    toggle_side_panel = pyqtSignal()  # toggle side panel
    
    # 通用事件信号
    event_occurred = pyqtSignal(object)  # EventData
    
    def __init__(self):
        super().__init__()
        self.subscribers = {}
        self.event_history = []
        self.max_history = 100
        
        # 信号映射
        self.signal_map = {
            AppEvent.START_MONITORING: self.start_monitoring,
            AppEvent.STOP_MONITORING: self.stop_monitoring,
            AppEvent.REFRESH_DATA: self.refresh_data,
            AppEvent.KILL_PROCESS: self.kill_process,
            AppEvent.OPEN_PORT: self.open_port,
            AppEvent.CLOSE_PORT: self.close_port,
            AppEvent.SEARCH_PORTS: self.search_ports,
            AppEvent.FILTER_CHANGED: self.filter_changed,
            AppEvent.THEME_CHANGED: self.theme_changed,
            AppEvent.TOGGLE_SIDE_PANEL: self.toggle_side_panel,
        }
    
    def subscribe(self, event_type: AppEvent, callback: Callable[[EventData], None]):
        """订阅事件"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        
        if callback not in self.subscribers[event_type]:
            self.subscribers[event_type].append(callback)
            logger.debug(f"订阅事件: {event_type.value}")
    
    def unsubscribe(self, event_type: AppEvent, callback: Callable[[EventData], None]):
        """取消订阅事件"""
        if event_type in self.subscribers:
            if callback in self.subscribers[event_type]:
                self.subscribers[event_type].remove(callback)
                logger.debug(f"取消订阅事件: {event_type.value}")
    
    def emit_event(self, event_type: AppEvent, data: Any = None, source: str = None):
        """发送事件"""
        import time
        
        event_data = EventData(
            event_type=event_type,
            data=data,
            source=source,
            timestamp=time.time()
        )
        
        # 记录事件历史
        self._add_to_history(event_data)
        
        # 发送Qt信号
        self._emit_qt_signal(event_type, data)
        
        # 发送通用事件信号
        self.event_occurred.emit(event_data)
        
        # 通知订阅者
        self._notify_subscribers(event_data)
        
        logger.debug(f"发送事件: {event_type.value}, 数据: {data}")
    
    def _emit_qt_signal(self, event_type: AppEvent, data: Any):
        """发送Qt信号"""
        signal = self.signal_map.get(event_type)
        if not signal:
            return
        
        try:
            if event_type in [AppEvent.KILL_PROCESS]:
                signal.emit(data)
            elif event_type in [AppEvent.OPEN_PORT, AppEvent.CLOSE_PORT]:
                if isinstance(data, dict) and 'port' in data and 'protocol' in data:
                    signal.emit(data['port'], data['protocol'])
            elif event_type in [AppEvent.SEARCH_PORTS, AppEvent.THEME_CHANGED]:
                signal.emit(str(data) if data else "")
            elif event_type == AppEvent.FILTER_CHANGED:
                signal.emit(data if isinstance(data, dict) else {})
            else:
                signal.emit()
        except Exception as e:
            logger.error(f"发送Qt信号失败: {e}")
    
    def _notify_subscribers(self, event_data: EventData):
        """通知订阅者"""
        subscribers = self.subscribers.get(event_data.event_type, [])
        
        for callback in subscribers:
            try:
                callback(event_data)
            except Exception as e:
                logger.error(f"事件回调执行失败: {e}")
    
    def _add_to_history(self, event_data: EventData):
        """添加到事件历史"""
        self.event_history.append(event_data)
        
        # 限制历史数量
        if len(self.event_history) > self.max_history:
            self.event_history = self.event_history[-self.max_history:]
    
    def get_event_history(self, event_type: Optional[AppEvent] = None) -> List[EventData]:
        """获取事件历史"""
        if event_type:
            return [e for e in self.event_history if e.event_type == event_type]
        return self.event_history.copy()
    
    def clear_history(self):
        """清空事件历史"""
        self.event_history.clear()


class StateManager(QObject):
    """状态管理器"""
    
    # 状态变化信号
    state_changed = pyqtSignal(str, object)  # key, value
    
    def __init__(self):
        super().__init__()
        self.states = {}
        self.watchers = {}
        
        # 初始化默认状态
        self._init_default_states()
    
    def _init_default_states(self):
        """初始化默认状态"""
        self.states = {
            'monitoring_active': False,
            'current_theme': 'dark',
            'search_query': '',
            'selected_port': None,
            'filter_options': {},
            'sort_criteria': None,
            'window_geometry': None,
            'refresh_interval': 1.0,
            'auto_refresh': True,
            'show_system_processes': False,
            'firewall_enabled': False,
            'admin_mode': False,
        }
    
    def set_state(self, key: str, value: Any, emit_signal: bool = True):
        """设置状态"""
        old_value = self.states.get(key)
        self.states[key] = value
        
        if emit_signal and old_value != value:
            self.state_changed.emit(key, value)
            self._notify_watchers(key, value, old_value)
        
        logger.debug(f"状态更新: {key} = {value}")
    
    def get_state(self, key: str, default: Any = None) -> Any:
        """获取状态"""
        return self.states.get(key, default)
    
    def has_state(self, key: str) -> bool:
        """检查状态是否存在"""
        return key in self.states
    
    def remove_state(self, key: str):
        """移除状态"""
        if key in self.states:
            del self.states[key]
            logger.debug(f"移除状态: {key}")
    
    def get_all_states(self) -> Dict[str, Any]:
        """获取所有状态"""
        return self.states.copy()
    
    def reset_states(self):
        """重置所有状态"""
        self.states.clear()
        self._init_default_states()
        logger.info("状态已重置")
    
    def watch_state(self, key: str, callback: Callable[[Any, Any], None]):
        """监视状态变化"""
        if key not in self.watchers:
            self.watchers[key] = []
        
        if callback not in self.watchers[key]:
            self.watchers[key].append(callback)
    
    def unwatch_state(self, key: str, callback: Callable[[Any, Any], None]):
        """取消监视状态"""
        if key in self.watchers:
            if callback in self.watchers[key]:
                self.watchers[key].remove(callback)
    
    def _notify_watchers(self, key: str, new_value: Any, old_value: Any):
        """通知状态监视器"""
        watchers = self.watchers.get(key, [])
        
        for callback in watchers:
            try:
                callback(new_value, old_value)
            except Exception as e:
                logger.error(f"状态监视器回调失败: {e}")
    
    # 便捷方法
    def is_monitoring_active(self) -> bool:
        """检查监控是否活跃"""
        return self.get_state('monitoring_active', False)
    
    def set_monitoring_active(self, active: bool):
        """设置监控状态"""
        self.set_state('monitoring_active', active)
    
    def get_current_theme(self) -> str:
        """获取当前主题"""
        return self.get_state('current_theme', 'dark')
    
    def set_current_theme(self, theme: str):
        """设置当前主题"""
        self.set_state('current_theme', theme)
    
    def get_search_query(self) -> str:
        """获取搜索查询"""
        return self.get_state('search_query', '')
    
    def set_search_query(self, query: str):
        """设置搜索查询"""
        self.set_state('search_query', query)
    
    def get_selected_port(self):
        """获取选中的端口"""
        return self.get_state('selected_port')
    
    def set_selected_port(self, port_info):
        """设置选中的端口"""
        self.set_state('selected_port', port_info)


class ApplicationState:
    """应用程序状态 - 全局状态管理"""
    
    _instance = None
    _event_bus = None
    _state_manager = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @classmethod
    def get_event_bus(cls) -> EventBus:
        """获取事件总线实例"""
        if cls._event_bus is None:
            cls._event_bus = EventBus()
        return cls._event_bus
    
    @classmethod
    def get_state_manager(cls) -> StateManager:
        """获取状态管理器实例"""
        if cls._state_manager is None:
            cls._state_manager = StateManager()
        return cls._state_manager
    
    @classmethod
    def cleanup(cls):
        """清理资源"""
        if cls._event_bus:
            cls._event_bus.clear_history()
        if cls._state_manager:
            cls._state_manager.reset_states()


# 全局实例
def get_event_bus() -> EventBus:
    """获取全局事件总线"""
    return ApplicationState.get_event_bus()


def get_state_manager() -> StateManager:
    """获取全局状态管理器"""
    return ApplicationState.get_state_manager()


def emit_event(event_type: AppEvent, data: Any = None, source: str = None):
    """发送全局事件"""
    get_event_bus().emit_event(event_type, data, source)


def subscribe_event(event_type: AppEvent, callback: Callable[[EventData], None]):
    """订阅全局事件"""
    get_event_bus().subscribe(event_type, callback)


def set_global_state(key: str, value: Any):
    """设置全局状态"""
    get_state_manager().set_state(key, value)


def get_global_state(key: str, default: Any = None) -> Any:
    """获取全局状态"""
    return get_state_manager().get_state(key, default)