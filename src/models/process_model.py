# -*- coding: utf-8 -*-
"""
进程信息数据模型

定义进程相关的数据结构
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
from .enums import ProcessStatus


@dataclass
class ProcessInfo:
    """进程信息数据模型"""
    pid: int
    name: str
    cpu_percent: float = 0.0
    memory_percent: float = 0.0
    status: ProcessStatus = ProcessStatus.RUNNING
    create_time: datetime = field(default_factory=datetime.now)
    exe: Optional[str] = None
    cmdline: List[str] = field(default_factory=list)
    username: Optional[str] = None
    parent_pid: Optional[int] = None
    num_threads: int = 0
    memory_info_rss: int = 0  # Resident Set Size
    memory_info_vms: int = 0  # Virtual Memory Size
    
    @property
    def display_name(self) -> str:
        """显示名称"""
        return f"{self.name} (PID: {self.pid})"
    
    @property
    def command_line(self) -> str:
        """命令行字符串"""
        if self.cmdline:
            return ' '.join(self.cmdline)
        return self.exe or ""
    
    @property
    def memory_mb(self) -> float:
        """内存使用量（MB）"""
        return self.memory_info_rss / (1024 * 1024) if self.memory_info_rss else 0.0
    
    @property
    def is_system_process(self) -> bool:
        """是否为系统进程"""
        if not self.name:
            return False
        
        system_processes = {
            'System', 'Registry', 'smss.exe', 'csrss.exe', 'wininit.exe',
            'services.exe', 'lsass.exe', 'winlogon.exe', 'explorer.exe',
            'kernel_task', 'launchd', 'kextd', 'DirectoryService',
            'init', 'kthreadd', 'migration', 'rcu_gp', 'rcu_par_gp',
            'systemd', 'dbus', 'NetworkManager', 'bluetooth'
        }
        
        return (self.name.lower() in [p.lower() for p in system_processes] or
                self.pid < 10 or  # 通常系统进程PID较小
                (self.username and self.username.lower() in ['system', 'root']))
    
    @property
    def can_terminate(self) -> bool:
        """是否可以终止"""
        return (not self.is_system_process and 
                self.status not in [ProcessStatus.ZOMBIE, ProcessStatus.DEAD])
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'pid': self.pid,
            'name': self.name,
            'cpu_percent': self.cpu_percent,
            'memory_percent': self.memory_percent,
            'status': self.status.value,
            'create_time': self.create_time.isoformat(),
            'exe': self.exe,
            'cmdline': self.cmdline,
            'username': self.username,
            'parent_pid': self.parent_pid,
            'num_threads': self.num_threads,
            'memory_info_rss': self.memory_info_rss,
            'memory_info_vms': self.memory_info_vms
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ProcessInfo':
        """从字典创建实例"""
        return cls(
            pid=data['pid'],
            name=data['name'],
            cpu_percent=data.get('cpu_percent', 0.0),
            memory_percent=data.get('memory_percent', 0.0),
            status=ProcessStatus(data.get('status', ProcessStatus.RUNNING.value)),
            create_time=datetime.fromisoformat(data['create_time']) if 'create_time' in data else datetime.now(),
            exe=data.get('exe'),
            cmdline=data.get('cmdline', []),
            username=data.get('username'),
            parent_pid=data.get('parent_pid'),
            num_threads=data.get('num_threads', 0),
            memory_info_rss=data.get('memory_info_rss', 0),
            memory_info_vms=data.get('memory_info_vms', 0)
        )
    
    def matches_filter(self, filter_text: str) -> bool:
        """检查是否匹配过滤条件"""
        if not filter_text:
            return True
        
        filter_text = filter_text.lower()
        
        # 检查PID
        if str(self.pid) == filter_text:
            return True
        
        # 检查进程名
        if filter_text in self.name.lower():
            return True
        
        # 检查可执行文件路径
        if self.exe and filter_text in self.exe.lower():
            return True
        
        # 检查命令行
        if filter_text in self.command_line.lower():
            return True
        
        # 检查用户名
        if self.username and filter_text in self.username.lower():
            return True
        
        return False


@dataclass
class ProcessPortMapping:
    """进程端口映射"""
    process_info: ProcessInfo
    port_numbers: List[int] = field(default_factory=list)
    total_connections: int = 0
    listening_ports: List[int] = field(default_factory=list)
    established_connections: int = 0
    
    @property
    def has_listening_ports(self) -> bool:
        """是否有监听端口"""
        return len(self.listening_ports) > 0
    
    @property
    def port_range_display(self) -> str:
        """端口范围显示"""
        if not self.port_numbers:
            return "无端口"
        
        if len(self.port_numbers) == 1:
            return str(self.port_numbers[0])
        
        sorted_ports = sorted(self.port_numbers)
        return f"{sorted_ports[0]}-{sorted_ports[-1]} ({len(sorted_ports)}个)"
    
    def get_port_summary(self) -> Dict[str, Any]:
        """获取端口摘要信息"""
        return {
            'total_ports': len(self.port_numbers),
            'listening_ports': len(self.listening_ports),
            'established_connections': self.established_connections,
            'port_range': self.port_range_display
        }


@dataclass
class ProcessTree:
    """进程树结构"""
    root_process: ProcessInfo
    children: List['ProcessTree'] = field(default_factory=list)
    parent: Optional['ProcessTree'] = None
    
    def add_child(self, child_tree: 'ProcessTree'):
        """添加子进程"""
        child_tree.parent = self
        self.children.append(child_tree)
    
    def get_all_descendants(self) -> List[ProcessInfo]:
        """获取所有后代进程"""
        descendants = []
        for child in self.children:
            descendants.append(child.root_process)
            descendants.extend(child.get_all_descendants())
        return descendants
    
    def find_process(self, pid: int) -> Optional['ProcessTree']:
        """查找指定PID的进程树节点"""
        if self.root_process.pid == pid:
            return self
        
        for child in self.children:
            result = child.find_process(pid)
            if result:
                return result
        
        return None
    
    @property
    def total_descendants(self) -> int:
        """后代进程总数"""
        return len(self.get_all_descendants())
    
    @property
    def depth(self) -> int:
        """树的深度"""
        if not self.children:
            return 1
        return 1 + max(child.depth for child in self.children)