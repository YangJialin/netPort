# -*- coding: utf-8 -*-
"""
枚举类型定义

定义项目中使用的所有枚举类型
"""

from enum import Enum, auto


class Protocol(Enum):
    """网络协议类型"""
    TCP = "tcp"
    UDP = "udp"


class PortState(Enum):
    """端口连接状态"""
    LISTENING = "LISTEN"
    ESTABLISHED = "ESTABLISHED"
    TIME_WAIT = "TIME_WAIT"
    CLOSE_WAIT = "CLOSE_WAIT"
    FIN_WAIT1 = "FIN_WAIT1"
    FIN_WAIT2 = "FIN_WAIT2"
    LAST_ACK = "LAST_ACK"
    SYN_SENT = "SYN_SENT"
    SYN_RECV = "SYN_RECV"
    CLOSING = "CLOSING"
    CLOSED = "CLOSED"
    NONE = "NONE"


class ProcessStatus(Enum):
    """进程状态"""
    RUNNING = "running"
    SLEEPING = "sleeping"
    DISK_SLEEP = "disk-sleep"
    STOPPED = "stopped"
    TRACING_STOP = "tracing-stop"
    ZOMBIE = "zombie"
    DEAD = "dead"
    WAKE_KILL = "wake-kill"
    WAKING = "waking"
    IDLE = "idle"
    LOCKED = "locked"
    WAITING = "waiting"
    SUSPENDED = "suspended"


class FilterField(Enum):
    """过滤字段类型"""
    PORT = auto()
    PROTOCOL = auto()
    STATE = auto()
    PROCESS_NAME = auto()
    PROCESS_ID = auto()
    LOCAL_ADDRESS = auto()
    REMOTE_ADDRESS = auto()


class FilterOperator(Enum):
    """过滤操作符"""
    EQUALS = auto()
    CONTAINS = auto()
    STARTS_WITH = auto()
    ENDS_WITH = auto()
    GREATER_THAN = auto()
    LESS_THAN = auto()
    REGEX = auto()


class SortCriteria(Enum):
    """排序标准"""
    PORT_ASC = auto()
    PORT_DESC = auto()
    PROTOCOL_ASC = auto()
    PROTOCOL_DESC = auto()
    STATE_ASC = auto()
    STATE_DESC = auto()
    PROCESS_NAME_ASC = auto()
    PROCESS_NAME_DESC = auto()
    PID_ASC = auto()
    PID_DESC = auto()


class AppEvent(Enum):
    """应用事件类型"""
    START_MONITORING = "start_monitoring"
    STOP_MONITORING = "stop_monitoring"
    REFRESH_DATA = "refresh_data"
    KILL_PROCESS = "kill_process"
    OPEN_PORT = "open_port"
    CLOSE_PORT = "close_port"
    SEARCH_PORTS = "search_ports"
    FILTER_CHANGED = "filter_changed"
    THEME_CHANGED = "theme_changed"
    TOGGLE_SIDE_PANEL = "toggle_side_panel"


class ThemeType(Enum):
    """主题类型"""
    LIGHT = "light"
    DARK = "dark"