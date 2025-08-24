# -*- coding: utf-8 -*-
"""
端口监控服务

负责扫描系统端口状态，关联进程信息，提供实时监控功能
"""

import psutil
import socket
import threading
import time
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Callable, Set
from dataclasses import dataclass

from ..models.enums import Protocol, PortState, ProcessStatus
from ..models.port_model import PortInfo, PortScanResult, NetworkConnection
from ..models.process_model import ProcessInfo


logger = logging.getLogger(__name__)


@dataclass
class MonitoringConfig:
    """监控配置"""
    refresh_interval: float = 1.0  # 刷新间隔（秒）
    enable_incremental: bool = True  # 启用增量扫描
    cache_timeout: float = 5.0  # 缓存超时（秒）
    max_cache_size: int = 1000  # 最大缓存条目数
    enable_process_details: bool = True  # 启用进程详情
    monitor_ipv6: bool = False  # 监控IPv6


class PortMonitor:
    """端口监控器"""
    
    def __init__(self, config: MonitoringConfig = None):
        self.config = config or MonitoringConfig()
        self.cache = {}
        self.last_scan_time = None
        self.lock = threading.Lock()
        self.is_monitoring = False
        self.monitor_thread = None
        self.callbacks = []
        self.process_cache = {}
        
        # 状态映射
        self.psutil_status_map = {
            psutil.CONN_LISTEN: PortState.LISTENING,
            psutil.CONN_ESTABLISHED: PortState.ESTABLISHED,
            psutil.CONN_SYN_SENT: PortState.SYN_SENT,
            psutil.CONN_SYN_RECV: PortState.SYN_RECV,
            psutil.CONN_FIN_WAIT1: PortState.FIN_WAIT1,
            psutil.CONN_FIN_WAIT2: PortState.FIN_WAIT2,
            psutil.CONN_TIME_WAIT: PortState.TIME_WAIT,
            psutil.CONN_CLOSE: PortState.CLOSED,
            psutil.CONN_CLOSE_WAIT: PortState.CLOSE_WAIT,
            psutil.CONN_LAST_ACK: PortState.LAST_ACK,
            psutil.CONN_CLOSING: PortState.CLOSING,
        }
    
    def add_callback(self, callback: Callable[[PortScanResult], None]):
        """添加监控回调函数"""
        self.callbacks.append(callback)
    
    def remove_callback(self, callback: Callable[[PortScanResult], None]):
        """移除监控回调函数"""
        if callback in self.callbacks:
            self.callbacks.remove(callback)
    
    def _notify_callbacks(self, result: PortScanResult):
        """通知所有回调函数"""
        for callback in self.callbacks:
            try:
                callback(result)
            except Exception as e:
                logger.error(f"回调函数执行失败: {e}")
    
    def start_monitoring(self):
        """开始监控"""
        if self.is_monitoring:
            return
        
        self.is_monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("端口监控已启动")
    
    def stop_monitoring(self):
        """停止监控"""
        self.is_monitoring = False
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=2.0)
        logger.info("端口监控已停止")
    
    def _monitoring_loop(self):
        """监控循环"""
        while self.is_monitoring:
            try:
                result = self.scan_ports()
                self._notify_callbacks(result)
                time.sleep(self.config.refresh_interval)
            except Exception as e:
                logger.error(f"监控循环出错: {e}")
                time.sleep(1.0)  # 出错时延迟重试
    
    def scan_ports(self, use_cache: bool = True) -> PortScanResult:
        """扫描端口"""
        with self.lock:
            # 检查缓存
            if use_cache and self._is_cache_valid():
                cached_result = self.cache.get('scan_result')
                if cached_result:
                    return cached_result
            
            # 执行扫描
            if self.config.enable_incremental and self.last_scan_time:
                result = self._incremental_scan()
            else:
                result = self._full_scan()
            
            # 更新缓存
            self.cache['scan_result'] = result
            self.cache['timestamp'] = datetime.now()
            self.last_scan_time = datetime.now()
            
            return result
    
    def _is_cache_valid(self) -> bool:
        """检查缓存是否有效"""
        if 'scan_result' not in self.cache or 'timestamp' not in self.cache:
            return False
        
        cache_age = datetime.now() - self.cache['timestamp']
        return cache_age.total_seconds() < self.config.cache_timeout
    
    def _full_scan(self) -> PortScanResult:
        """全量扫描"""
        start_time = datetime.now()
        logger.debug("开始全量端口扫描")
        
        # 获取网络连接
        connections = self._get_network_connections()
        
        # 转换为 PortInfo 对象
        ports = []
        for conn in connections:
            port_info = self._connection_to_port_info(conn)
            if port_info:
                ports.append(port_info)
        
        # 去重和排序
        ports = self._deduplicate_ports(ports)
        ports.sort(key=lambda p: (p.port, p.protocol.value))
        
        result = PortScanResult(ports=ports, scan_time=start_time)
        
        scan_duration = (datetime.now() - start_time).total_seconds()
        logger.debug(f"全量扫描完成，耗时 {scan_duration:.2f}秒，发现 {len(ports)} 个端口")
        
        return result
    
    def _incremental_scan(self) -> PortScanResult:
        """增量扫描（简化实现，实际可以优化）"""
        # 简化实现：目前直接执行全量扫描
        # 实际项目中可以实现真正的增量逻辑
        return self._full_scan()
    
    def _get_network_connections(self) -> List:
        """获取网络连接"""
        try:
            # 获取所有网络连接
            kind = 'inet'
            if self.config.monitor_ipv6:
                kind = 'all'
            
            connections = psutil.net_connections(kind=kind)
            return connections
        except psutil.AccessDenied:
            logger.warning("获取网络连接需要管理员权限")
            # 尝试获取当前进程的连接
            try:
                return psutil.Process().connections()
            except:
                return []
        except Exception as e:
            logger.error(f"获取网络连接失败: {e}")
            return []
    
    def _connection_to_port_info(self, conn) -> Optional[PortInfo]:
        """将连接信息转换为端口信息"""
        try:
            # 检查是否有本地地址
            if not conn.laddr:
                return None
            
            # 确定协议类型
            if conn.type == socket.SOCK_STREAM:
                protocol = Protocol.TCP
            elif conn.type == socket.SOCK_DGRAM:
                protocol = Protocol.UDP
            else:
                return None
            
            # 确定端口状态
            if hasattr(conn, 'status') and conn.status:
                state = self.psutil_status_map.get(conn.status, PortState.NONE)
            else:
                # UDP 连接通常没有状态
                state = PortState.LISTENING if protocol == Protocol.UDP else PortState.NONE
            
            # 获取进程信息
            process_id = conn.pid if hasattr(conn, 'pid') else None
            process_name = None
            
            if process_id and self.config.enable_process_details:
                process_name = self._get_process_name(process_id)
            
            # 构建地址信息
            local_address = f"{conn.laddr.ip}:{conn.laddr.port}"
            remote_address = None
            if conn.raddr:
                remote_address = f"{conn.raddr.ip}:{conn.raddr.port}"
            
            return PortInfo(
                port=conn.laddr.port,
                protocol=protocol,
                state=state,
                process_id=process_id,
                process_name=process_name,
                local_address=local_address,
                remote_address=remote_address,
                timestamp=datetime.now()
            )
            
        except Exception as e:
            logger.debug(f"转换连接信息失败: {e}")
            return None
    
    def _get_process_name(self, pid: int) -> Optional[str]:
        """获取进程名称（带缓存）"""
        # 检查缓存
        if pid in self.process_cache:
            cache_entry = self.process_cache[pid]
            # 缓存5分钟
            if datetime.now() - cache_entry['timestamp'] < timedelta(minutes=5):
                return cache_entry['name']
        
        try:
            process = psutil.Process(pid)
            name = process.name()
            
            # 更新缓存
            self.process_cache[pid] = {
                'name': name,
                'timestamp': datetime.now()
            }
            
            # 清理过期缓存
            if len(self.process_cache) > self.config.max_cache_size:
                self._cleanup_process_cache()
            
            return name
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None
        except Exception as e:
            logger.debug(f"获取进程名称失败 PID:{pid}: {e}")
            return None
    
    def _cleanup_process_cache(self):
        """清理进程缓存"""
        now = datetime.now()
        expired_pids = []
        
        for pid, cache_entry in self.process_cache.items():
            if now - cache_entry['timestamp'] > timedelta(minutes=10):
                expired_pids.append(pid)
        
        for pid in expired_pids:
            del self.process_cache[pid]
    
    def _deduplicate_ports(self, ports: List[PortInfo]) -> List[PortInfo]:
        """去重端口信息"""
        seen = set()
        unique_ports = []
        
        for port in ports:
            # 使用端口号、协议和本地地址作为唯一标识
            key = (port.port, port.protocol, port.local_address)
            if key not in seen:
                seen.add(key)
                unique_ports.append(port)
        
        return unique_ports
    
    def get_port_details(self, port: int, protocol: Protocol) -> List[PortInfo]:
        """获取指定端口的详细信息"""
        result = self.scan_ports()
        return [p for p in result.ports 
                if p.port == port and p.protocol == protocol]
    
    def is_port_in_use(self, port: int, protocol: Protocol) -> bool:
        """检查端口是否被占用"""
        details = self.get_port_details(port, protocol)
        return len(details) > 0
    
    def get_listening_ports(self) -> List[PortInfo]:
        """获取所有监听端口"""
        result = self.scan_ports()
        return [p for p in result.ports if p.is_listening]
    
    def get_ports_by_process(self, process_id: int) -> List[PortInfo]:
        """获取指定进程占用的端口"""
        result = self.scan_ports()
        return [p for p in result.ports if p.process_id == process_id]


class ProcessMonitor:
    """进程监控器"""
    
    def __init__(self):
        self.lock = threading.Lock()
        self.process_cache = {}
    
    def get_process_info(self, pid: int) -> Optional[ProcessInfo]:
        """获取进程详细信息"""
        try:
            process = psutil.Process(pid)
            
            # 获取基本信息
            info = ProcessInfo(
                pid=pid,
                name=process.name(),
                status=self._map_process_status(process.status()),
                create_time=datetime.fromtimestamp(process.create_time())
            )
            
            # 获取可选信息
            try:
                info.cpu_percent = process.cpu_percent(interval=None)
            except:
                pass
            
            try:
                memory_info = process.memory_info()
                info.memory_info_rss = memory_info.rss
                info.memory_info_vms = memory_info.vms
                info.memory_percent = process.memory_percent()
            except:
                pass
            
            try:
                info.exe = process.exe()
            except:
                pass
            
            try:
                info.cmdline = process.cmdline()
            except:
                pass
            
            try:
                info.username = process.username()
            except:
                pass
            
            try:
                info.parent_pid = process.ppid()
            except:
                pass
            
            try:
                info.num_threads = process.num_threads()
            except:
                pass
            
            return info
            
        except psutil.NoSuchProcess:
            return None
        except Exception as e:
            logger.error(f"获取进程信息失败 PID:{pid}: {e}")
            return None
    
    def _map_process_status(self, psutil_status: str) -> ProcessStatus:
        """映射进程状态"""
        status_map = {
            psutil.STATUS_RUNNING: ProcessStatus.RUNNING,
            psutil.STATUS_SLEEPING: ProcessStatus.SLEEPING,
            psutil.STATUS_DISK_SLEEP: ProcessStatus.DISK_SLEEP,
            psutil.STATUS_STOPPED: ProcessStatus.STOPPED,
            psutil.STATUS_ZOMBIE: ProcessStatus.ZOMBIE,
            psutil.STATUS_DEAD: ProcessStatus.DEAD,
            psutil.STATUS_WAKE_KILL: ProcessStatus.WAKE_KILL,
            psutil.STATUS_WAKING: ProcessStatus.WAKING,
            psutil.STATUS_IDLE: ProcessStatus.IDLE,
            psutil.STATUS_LOCKED: ProcessStatus.LOCKED,
            psutil.STATUS_WAITING: ProcessStatus.WAITING,
            psutil.STATUS_SUSPENDED: ProcessStatus.SUSPENDED,
        }
        return status_map.get(psutil_status, ProcessStatus.RUNNING)
    
    def get_all_processes(self) -> List[ProcessInfo]:
        """获取所有进程信息"""
        processes = []
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                pid = proc.info['pid']
                process_info = self.get_process_info(pid)
                if process_info:
                    processes.append(process_info)
            except:
                continue
        
        return processes


class MonitoringService:
    """监控服务 - 统一的监控服务接口"""
    
    def __init__(self, config: MonitoringConfig = None):
        self.port_monitor = PortMonitor(config)
        self.process_monitor = ProcessMonitor()
        self.logger = logging.getLogger(__name__)
    
    def start_monitoring(self):
        """开始监控"""
        self.port_monitor.start_monitoring()
    
    def stop_monitoring(self):
        """停止监控"""
        self.port_monitor.stop_monitoring()
    
    def add_port_callback(self, callback: Callable[[PortScanResult], None]):
        """添加端口监控回调"""
        self.port_monitor.add_callback(callback)
    
    def remove_port_callback(self, callback: Callable[[PortScanResult], None]):
        """移除端口监控回调"""
        self.port_monitor.remove_callback(callback)
    
    def scan_ports_now(self) -> PortScanResult:
        """立即扫描端口"""
        return self.port_monitor.scan_ports(use_cache=False)
    
    def get_port_details(self, port: int, protocol: Protocol) -> List[PortInfo]:
        """获取端口详情"""
        return self.port_monitor.get_port_details(port, protocol)
    
    def get_process_info(self, pid: int) -> Optional[ProcessInfo]:
        """获取进程信息"""
        return self.process_monitor.get_process_info(pid)
    
    def is_monitoring_active(self) -> bool:
        """检查监控是否活跃"""
        return self.port_monitor.is_monitoring