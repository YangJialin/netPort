# -*- coding: utf-8 -*-
"""
端口信息数据模型

定义端口和网络连接相关的数据结构
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
from .enums import Protocol, PortState


@dataclass
class PortInfo:
    """端口信息数据模型"""
    port: int
    protocol: Protocol
    state: PortState
    process_id: Optional[int] = None
    process_name: Optional[str] = None
    local_address: str = ""
    remote_address: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """初始化后处理"""
        if not self.local_address and hasattr(self, '_raw_local_addr'):
            self.local_address = f"{self._raw_local_addr[0]}:{self._raw_local_addr[1]}"
        
        if self.remote_address is None and hasattr(self, '_raw_remote_addr') and self._raw_remote_addr:
            self.remote_address = f"{self._raw_remote_addr[0]}:{self._raw_remote_addr[1]}"
    
    @property
    def display_name(self) -> str:
        """显示名称"""
        return f"{self.protocol.value.upper()}:{self.port}"
    
    @property
    def is_listening(self) -> bool:
        """是否为监听状态"""
        return self.state == PortState.LISTENING
    
    @property
    def has_process(self) -> bool:
        """是否关联了进程"""
        return self.process_id is not None
    
    @property
    def process_display_name(self) -> str:
        """进程显示名称"""
        if self.process_name and self.process_id:
            return f"{self.process_name} ({self.process_id})"
        elif self.process_id:
            return f"PID:{self.process_id}"
        else:
            return "未知进程"
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'port': self.port,
            'protocol': self.protocol.value,
            'state': self.state.value,
            'process_id': self.process_id,
            'process_name': self.process_name,
            'local_address': self.local_address,
            'remote_address': self.remote_address,
            'timestamp': self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PortInfo':
        """从字典创建实例"""
        return cls(
            port=data['port'],
            protocol=Protocol(data['protocol']),
            state=PortState(data['state']),
            process_id=data.get('process_id'),
            process_name=data.get('process_name'),
            local_address=data.get('local_address', ''),
            remote_address=data.get('remote_address'),
            timestamp=datetime.fromisoformat(data['timestamp']) if 'timestamp' in data else datetime.now()
        )
    
    def matches_filter(self, filter_text: str) -> bool:
        """检查是否匹配过滤条件"""
        if not filter_text:
            return True
        
        filter_text = filter_text.lower()
        
        # 检查端口号
        if str(self.port) == filter_text:
            return True
        
        # 检查协议
        if self.protocol.value.lower().startswith(filter_text):
            return True
        
        # 检查状态
        if self.state.value.lower().startswith(filter_text):
            return True
        
        # 检查进程名
        if self.process_name and filter_text in self.process_name.lower():
            return True
        
        # 检查PID
        if self.process_id and str(self.process_id) == filter_text:
            return True
        
        # 检查地址
        if filter_text in self.local_address.lower():
            return True
        
        if self.remote_address and filter_text in self.remote_address.lower():
            return True
        
        return False


@dataclass
class NetworkConnection:
    """网络连接信息（扩展的端口信息）"""
    port_info: PortInfo
    family: int  # socket.AF_INET, socket.AF_INET6
    type: int    # socket.SOCK_STREAM, socket.SOCK_DGRAM
    laddr: tuple
    raddr: Optional[tuple] = None
    status: Optional[str] = None
    pid: Optional[int] = None
    
    @property
    def is_ipv6(self) -> bool:
        """是否为IPv6连接"""
        return self.family == 10  # socket.AF_INET6
    
    @property
    def connection_info(self) -> str:
        """连接信息字符串"""
        local = f"{self.laddr[0]}:{self.laddr[1]}"
        if self.raddr:
            remote = f"{self.raddr[0]}:{self.raddr[1]}"
            return f"{local} -> {remote}"
        return local


@dataclass
class PortScanResult:
    """端口扫描结果"""
    ports: List[PortInfo] = field(default_factory=list)
    scan_time: datetime = field(default_factory=datetime.now)
    total_ports: int = 0
    tcp_ports: int = 0
    udp_ports: int = 0
    listening_ports: int = 0
    
    def __post_init__(self):
        """计算统计信息"""
        self.total_ports = len(self.ports)
        self.tcp_ports = sum(1 for p in self.ports if p.protocol == Protocol.TCP)
        self.udp_ports = sum(1 for p in self.ports if p.protocol == Protocol.UDP)
        self.listening_ports = sum(1 for p in self.ports if p.is_listening)
    
    def get_ports_by_protocol(self, protocol: Protocol) -> List[PortInfo]:
        """按协议获取端口列表"""
        return [p for p in self.ports if p.protocol == protocol]
    
    def get_listening_ports(self) -> List[PortInfo]:
        """获取监听端口列表"""
        return [p for p in self.ports if p.is_listening]
    
    def get_statistics(self) -> Dict[str, int]:
        """获取统计信息"""
        return {
            'total': self.total_ports,
            'tcp': self.tcp_ports,
            'udp': self.udp_ports,
            'listening': self.listening_ports,
            'established': sum(1 for p in self.ports if p.state == PortState.ESTABLISHED)
        }