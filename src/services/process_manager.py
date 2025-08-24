# -*- coding: utf-8 -*-
"""
进程管理服务

负责进程终止、权限检查、安全控制等功能
"""

import os
import signal
import platform
import subprocess
import psutil
import logging
from typing import Optional, List, Dict, Tuple
from dataclasses import dataclass
from enum import Enum

from ..models.process_model import ProcessInfo
from ..models.enums import ProcessStatus


logger = logging.getLogger(__name__)


class TerminationMethod(Enum):
    """终止方法"""
    GRACEFUL = "graceful"  # 优雅终止
    FORCE = "force"        # 强制终止
    KILL = "kill"          # 强制杀死


class PermissionLevel(Enum):
    """权限级别"""
    USER = "user"          # 用户权限
    ADMIN = "admin"        # 管理员权限
    SYSTEM = "system"      # 系统权限


@dataclass
class TerminationResult:
    """终止结果"""
    success: bool
    message: str
    pid: int
    method_used: TerminationMethod
    required_permission: PermissionLevel


class ProcessManager:
    """进程管理器"""
    
    def __init__(self):
        self.system = platform.system()
        self.is_windows = self.system == "Windows"
        self.is_linux = self.system == "Linux"
        self.is_macos = self.system == "Darwin"
        
        # 受保护的进程列表
        self.protected_processes = {
            "Windows": {
                "System", "Registry", "smss.exe", "csrss.exe", "wininit.exe",
                "services.exe", "lsass.exe", "winlogon.exe", "explorer.exe",
                "dwm.exe", "svchost.exe"
            },
            "Linux": {
                "init", "kthreadd", "migration", "rcu_gp", "rcu_par_gp",
                "systemd", "kernel", "swapper", "ksoftirqd"
            },
            "Darwin": {
                "kernel_task", "launchd", "kextd", "DirectoryService",
                "WindowServer", "loginwindow", "Dock", "Finder"
            }
        }
    
    def can_terminate_process(self, process_info: ProcessInfo) -> Tuple[bool, str, PermissionLevel]:
        """检查是否可以终止进程"""
        # 检查进程是否存在
        try:
            process = psutil.Process(process_info.pid)
            if not process.is_running():
                return False, "进程不存在或已终止", PermissionLevel.USER
        except psutil.NoSuchProcess:
            return False, "进程不存在", PermissionLevel.USER
        except Exception as e:
            return False, f"检查进程状态失败: {e}", PermissionLevel.USER
        
        # 检查是否为受保护进程
        if self._is_protected_process(process_info):
            return False, "这是系统关键进程，不能终止", PermissionLevel.SYSTEM
        
        # 检查进程状态
        if process_info.status in [ProcessStatus.ZOMBIE, ProcessStatus.DEAD]:
            return False, "进程已经终止", PermissionLevel.USER
        
        # 检查权限需求
        required_permission = self._get_required_permission(process_info)
        
        # 检查当前用户权限
        if not self._has_permission(required_permission):
            permission_names = {
                PermissionLevel.USER: "普通用户",
                PermissionLevel.ADMIN: "管理员",
                PermissionLevel.SYSTEM: "系统"
            }
            return False, f"需要{permission_names[required_permission]}权限", required_permission
        
        return True, "可以终止", required_permission
    
    def _is_protected_process(self, process_info: ProcessInfo) -> bool:
        """检查是否为受保护进程"""
        if not process_info.name:
            return False
        
        protected_set = self.protected_processes.get(self.system, set())
        
        # 检查进程名
        if process_info.name in protected_set:
            return True
        
        # 检查PID（通常系统关键进程PID较小）
        if process_info.pid <= 4:
            return True
        
        # Windows 特殊检查
        if self.is_windows:
            if process_info.name.lower().endswith('.exe'):
                base_name = process_info.name[:-4]
                if base_name in protected_set:
                    return True
        
        # 检查是否为内核进程
        if process_info.name.startswith('[') and process_info.name.endswith(']'):
            return True
        
        return False
    
    def _get_required_permission(self, process_info: ProcessInfo) -> PermissionLevel:
        """获取终止进程所需的权限级别"""
        try:
            process = psutil.Process(process_info.pid)
            
            # 获取进程用户
            try:
                process_username = process.username()
                current_username = psutil.Process().username()
                
                # 如果是当前用户的进程
                if process_username == current_username:
                    return PermissionLevel.USER
                
                # Windows 系统进程
                if self.is_windows and process_username.upper() in ['SYSTEM', 'NT AUTHORITY\\SYSTEM']:
                    return PermissionLevel.SYSTEM
                
                # Linux/macOS root 进程
                if (self.is_linux or self.is_macos) and process_username == 'root':
                    return PermissionLevel.ADMIN
                
                # 其他用户的进程需要管理员权限
                return PermissionLevel.ADMIN
                
            except psutil.AccessDenied:
                # 无法获取用户信息，可能需要更高权限
                return PermissionLevel.ADMIN
            
        except Exception:
            return PermissionLevel.ADMIN
    
    def _has_permission(self, required_permission: PermissionLevel) -> bool:
        """检查当前用户是否有所需权限"""
        if required_permission == PermissionLevel.USER:
            return True
        
        if required_permission == PermissionLevel.SYSTEM:
            return False  # 通常不允许终止系统进程
        
        # 检查管理员权限
        if required_permission == PermissionLevel.ADMIN:
            return self._is_admin()
        
        return False
    
    def _is_admin(self) -> bool:
        """检查当前用户是否为管理员"""
        try:
            if self.is_windows:
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin() != 0
            else:
                return os.geteuid() == 0
        except:
            return False
    
    def terminate_process(self, pid: int, method: TerminationMethod = TerminationMethod.GRACEFUL) -> TerminationResult:
        """终止进程"""
        try:
            # 获取进程信息
            try:
                process = psutil.Process(pid)
                process_info = ProcessInfo(
                    pid=pid,
                    name=process.name(),
                    status=ProcessStatus.RUNNING
                )
            except psutil.NoSuchProcess:
                return TerminationResult(
                    success=False,
                    message="进程不存在",
                    pid=pid,
                    method_used=method,
                    required_permission=PermissionLevel.USER
                )
            
            # 检查是否可以终止
            can_terminate, reason, required_permission = self.can_terminate_process(process_info)
            if not can_terminate:
                return TerminationResult(
                    success=False,
                    message=reason,
                    pid=pid,
                    method_used=method,
                    required_permission=required_permission
                )
            
            # 执行终止操作
            success, message = self._execute_termination(process, method)
            
            return TerminationResult(
                success=success,
                message=message,
                pid=pid,
                method_used=method,
                required_permission=required_permission
            )
            
        except Exception as e:
            logger.error(f"终止进程失败 PID:{pid}: {e}")
            return TerminationResult(
                success=False,
                message=f"终止进程时发生错误: {e}",
                pid=pid,
                method_used=method,
                required_permission=PermissionLevel.USER
            )
    
    def _execute_termination(self, process: psutil.Process, method: TerminationMethod) -> Tuple[bool, str]:
        """执行终止操作"""
        try:
            if method == TerminationMethod.GRACEFUL:
                return self._graceful_terminate(process)
            elif method == TerminationMethod.FORCE:
                return self._force_terminate(process)
            elif method == TerminationMethod.KILL:
                return self._kill_process(process)
            else:
                return False, f"不支持的终止方法: {method}"
                
        except psutil.NoSuchProcess:
            return True, "进程已经不存在"
        except psutil.AccessDenied:
            return False, "权限不足，无法终止进程"
        except Exception as e:
            return False, f"终止进程失败: {e}"
    
    def _graceful_terminate(self, process: psutil.Process) -> Tuple[bool, str]:
        """优雅终止进程"""
        try:
            # 发送 SIGTERM 信号（Unix）或 WM_CLOSE 消息（Windows）
            process.terminate()
            
            # 等待进程结束，最多等待5秒
            try:
                process.wait(timeout=5)
                return True, "进程已优雅终止"
            except psutil.TimeoutExpired:
                # 如果5秒后进程仍在运行，尝试强制终止
                logger.warning(f"进程 {process.pid} 优雅终止超时，尝试强制终止")
                return self._force_terminate(process)
                
        except Exception as e:
            return False, f"优雅终止失败: {e}"
    
    def _force_terminate(self, process: psutil.Process) -> Tuple[bool, str]:
        """强制终止进程"""
        try:
            if self.is_windows:
                # Windows: 使用 taskkill
                result = subprocess.run(
                    f"taskkill /F /PID {process.pid}",
                    shell=True,
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    return True, "进程已强制终止"
                else:
                    return False, f"taskkill 失败: {result.stderr}"
            else:
                # Unix: 发送 SIGKILL 信号
                process.kill()
                try:
                    process.wait(timeout=3)
                    return True, "进程已强制终止"
                except psutil.TimeoutExpired:
                    return False, "强制终止超时"
                    
        except Exception as e:
            return False, f"强制终止失败: {e}"
    
    def _kill_process(self, process: psutil.Process) -> Tuple[bool, str]:
        """直接杀死进程"""
        try:
            if self.is_windows:
                # Windows: 使用系统调用
                import ctypes
                handle = ctypes.windll.kernel32.OpenProcess(1, False, process.pid)
                if handle:
                    result = ctypes.windll.kernel32.TerminateProcess(handle, 1)
                    ctypes.windll.kernel32.CloseHandle(handle)
                    if result:
                        return True, "进程已被杀死"
                    else:
                        return False, "系统调用失败"
                else:
                    return False, "无法获取进程句柄"
            else:
                # Unix: 发送 SIGKILL
                os.kill(process.pid, signal.SIGKILL)
                return True, "进程已被杀死"
                
        except PermissionError:
            return False, "权限不足"
        except ProcessLookupError:
            return True, "进程已经不存在"
        except Exception as e:
            return False, f"杀死进程失败: {e}"
    
    def terminate_process_tree(self, parent_pid: int, method: TerminationMethod = TerminationMethod.GRACEFUL) -> List[TerminationResult]:
        """终止进程树（父进程及所有子进程）"""
        results = []
        
        try:
            parent_process = psutil.Process(parent_pid)
            
            # 获取所有子进程
            children = parent_process.children(recursive=True)
            
            # 先终止子进程（从叶子节点开始）
            for child in reversed(children):
                result = self.terminate_process(child.pid, method)
                results.append(result)
            
            # 最后终止父进程
            result = self.terminate_process(parent_pid, method)
            results.append(result)
            
        except psutil.NoSuchProcess:
            results.append(TerminationResult(
                success=False,
                message="父进程不存在",
                pid=parent_pid,
                method_used=method,
                required_permission=PermissionLevel.USER
            ))
        except Exception as e:
            results.append(TerminationResult(
                success=False,
                message=f"获取进程树失败: {e}",
                pid=parent_pid,
                method_used=method,
                required_permission=PermissionLevel.USER
            ))
        
        return results
    
    def get_process_children(self, pid: int) -> List[ProcessInfo]:
        """获取进程的子进程列表"""
        try:
            process = psutil.Process(pid)
            children = process.children(recursive=False)
            
            child_infos = []
            for child in children:
                try:
                    child_info = ProcessInfo(
                        pid=child.pid,
                        name=child.name(),
                        parent_pid=pid
                    )
                    child_infos.append(child_info)
                except:
                    continue
            
            return child_infos
            
        except Exception as e:
            logger.error(f"获取子进程失败 PID:{pid}: {e}")
            return []
    
    def is_process_running(self, pid: int) -> bool:
        """检查进程是否在运行"""
        try:
            process = psutil.Process(pid)
            return process.is_running()
        except psutil.NoSuchProcess:
            return False
        except Exception:
            return False


class ProcessService:
    """进程服务 - 提供统一的进程管理接口"""
    
    def __init__(self):
        self.manager = ProcessManager()
        self.logger = logging.getLogger(__name__)
    
    def terminate_process(self, pid: int, force: bool = False) -> TerminationResult:
        """终止进程"""
        method = TerminationMethod.FORCE if force else TerminationMethod.GRACEFUL
        return self.manager.terminate_process(pid, method)
    
    def can_terminate_process(self, process_info: ProcessInfo) -> Tuple[bool, str]:
        """检查是否可以终止进程"""
        can_terminate, reason, _ = self.manager.can_terminate_process(process_info)
        return can_terminate, reason
    
    def terminate_process_tree(self, parent_pid: int, force: bool = False) -> List[TerminationResult]:
        """终止进程树"""
        method = TerminationMethod.FORCE if force else TerminationMethod.GRACEFUL
        return self.manager.terminate_process_tree(parent_pid, method)
    
    def get_process_children(self, pid: int) -> List[ProcessInfo]:
        """获取子进程"""
        return self.manager.get_process_children(pid)
    
    def is_process_running(self, pid: int) -> bool:
        """检查进程运行状态"""
        return self.manager.is_process_running(pid)
    
    def is_admin(self) -> bool:
        """检查当前用户是否为管理员"""
        return self.manager._is_admin()