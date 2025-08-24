# -*- coding: utf-8 -*-
"""
跨平台防火墙管理器

提供统一的防火墙操作接口，支持 Windows、macOS、Linux
"""

import platform
import subprocess
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from ..models.enums import Protocol


logger = logging.getLogger(__name__)


@dataclass
class FirewallRule:
    """防火墙规则"""
    name: str
    port: int
    protocol: Protocol
    direction: str  # "in" or "out"
    action: str     # "allow" or "deny"
    enabled: bool = True
    profile: str = "all"  # "public", "private", "domain", "all"


class FirewallManager(ABC):
    """防火墙管理器抽象基类"""
    
    @abstractmethod
    def open_port(self, port: int, protocol: Protocol, rule_name: Optional[str] = None) -> bool:
        """开放端口"""
        pass
    
    @abstractmethod
    def close_port(self, port: int, protocol: Protocol) -> bool:
        """关闭端口"""
        pass
    
    @abstractmethod
    def is_port_open(self, port: int, protocol: Protocol) -> bool:
        """检查端口是否开放"""
        pass
    
    @abstractmethod
    def list_rules(self) -> List[FirewallRule]:
        """列出防火墙规则"""
        pass
    
    @abstractmethod
    def is_firewall_enabled(self) -> bool:
        """检查防火墙是否启用"""
        pass
    
    def get_rule_name(self, port: int, protocol: Protocol) -> str:
        """生成规则名称"""
        return f"NetPort-{protocol.value.upper()}-{port}"


class WindowsFirewall(FirewallManager):
    """Windows 防火墙管理器"""
    
    def __init__(self):
        self.system = "Windows"
    
    def _run_netsh_command(self, command: str) -> Tuple[bool, str]:
        """执行 netsh 命令"""
        try:
            full_command = f"netsh advfirewall firewall {command}"
            result = subprocess.run(
                full_command,
                shell=True,
                capture_output=True,
                text=True,
                encoding='gbk'  # Windows 中文系统编码
            )
            success = result.returncode == 0
            output = result.stdout if success else result.stderr
            return success, output
        except Exception as e:
            logger.error(f"执行 netsh 命令失败: {e}")
            return False, str(e)
    
    def open_port(self, port: int, protocol: Protocol, rule_name: Optional[str] = None) -> bool:
        """开放端口"""
        if not rule_name:
            rule_name = self.get_rule_name(port, protocol)
        
        # 先删除可能存在的同名规则
        self._delete_rule_by_name(rule_name)
        
        # 添加新规则
        command = (f'add rule name="{rule_name}" '
                  f'dir=in action=allow protocol={protocol.value} localport={port}')
        
        success, output = self._run_netsh_command(command)
        if success:
            logger.info(f"Windows防火墙: 成功开放端口 {port}/{protocol.value}")
        else:
            logger.error(f"Windows防火墙: 开放端口失败 {port}/{protocol.value}: {output}")
        
        return success
    
    def close_port(self, port: int, protocol: Protocol) -> bool:
        """关闭端口"""
        rule_name = self.get_rule_name(port, protocol)
        return self._delete_rule_by_name(rule_name)
    
    def _delete_rule_by_name(self, rule_name: str) -> bool:
        """根据规则名删除规则"""
        command = f'delete rule name="{rule_name}"'
        success, output = self._run_netsh_command(command)
        if success:
            logger.info(f"Windows防火墙: 成功删除规则 {rule_name}")
        return success
    
    def is_port_open(self, port: int, protocol: Protocol) -> bool:
        """检查端口是否开放"""
        command = f'show rule name=all protocol={protocol.value} localport={port}'
        success, output = self._run_netsh_command(command)
        
        if not success:
            return False
        
        # 检查输出中是否包含允许规则
        lines = output.split('\n')
        for line in lines:
            if 'Action:' in line and 'Allow' in line:
                return True
        
        return False
    
    def list_rules(self) -> List[FirewallRule]:
        """列出防火墙规则"""
        command = 'show rule name=all'
        success, output = self._run_netsh_command(command)
        
        if not success:
            return []
        
        rules = []
        current_rule = {}
        
        for line in output.split('\n'):
            line = line.strip()
            if not line:
                if current_rule and 'Rule Name' in current_rule:
                    rule = self._parse_rule_info(current_rule)
                    if rule:
                        rules.append(rule)
                current_rule = {}
                continue
            
            if ':' in line:
                key, value = line.split(':', 1)
                current_rule[key.strip()] = value.strip()
        
        return rules
    
    def _parse_rule_info(self, rule_info: Dict[str, str]) -> Optional[FirewallRule]:
        """解析规则信息"""
        try:
            name = rule_info.get('Rule Name', '')
            if not name.startswith('NetPort-'):
                return None
            
            # 从规则名解析端口和协议
            parts = name.split('-')
            if len(parts) >= 3:
                protocol_str = parts[1].lower()
                port_str = parts[2]
                
                protocol = Protocol.TCP if protocol_str == 'tcp' else Protocol.UDP
                port = int(port_str)
                
                return FirewallRule(
                    name=name,
                    port=port,
                    protocol=protocol,
                    direction=rule_info.get('Direction', 'in').lower(),
                    action=rule_info.get('Action', 'allow').lower(),
                    enabled=rule_info.get('Enabled', 'Yes') == 'Yes'
                )
        except (ValueError, KeyError):
            pass
        
        return None
    
    def is_firewall_enabled(self) -> bool:
        """检查防火墙是否启用"""
        command = 'show allprofiles state'
        success, output = self._run_netsh_command(command)
        
        if not success:
            return False
        
        # 检查是否有任何配置文件启用了防火墙
        return 'State ON' in output


class LinuxIptables(FirewallManager):
    """Linux iptables 防火墙管理器"""
    
    def __init__(self):
        self.system = "Linux"
    
    def _run_iptables_command(self, command: str, use_sudo: bool = True) -> Tuple[bool, str]:
        """执行 iptables 命令"""
        try:
            if use_sudo:
                full_command = f"sudo iptables {command}"
            else:
                full_command = f"iptables {command}"
            
            result = subprocess.run(
                full_command,
                shell=True,
                capture_output=True,
                text=True
            )
            success = result.returncode == 0
            output = result.stdout if success else result.stderr
            return success, output
        except Exception as e:
            logger.error(f"执行 iptables 命令失败: {e}")
            return False, str(e)
    
    def open_port(self, port: int, protocol: Protocol, rule_name: Optional[str] = None) -> bool:
        """开放端口"""
        # 添加允许规则
        command = f"-A INPUT -p {protocol.value} --dport {port} -j ACCEPT"
        success, output = self._run_iptables_command(command)
        
        if success:
            logger.info(f"Linux防火墙: 成功开放端口 {port}/{protocol.value}")
            # 保存规则
            self._save_iptables_rules()
        else:
            logger.error(f"Linux防火墙: 开放端口失败 {port}/{protocol.value}: {output}")
        
        return success
    
    def close_port(self, port: int, protocol: Protocol) -> bool:
        """关闭端口"""
        # 删除允许规则
        command = f"-D INPUT -p {protocol.value} --dport {port} -j ACCEPT"
        success, output = self._run_iptables_command(command)
        
        if success:
            logger.info(f"Linux防火墙: 成功关闭端口 {port}/{protocol.value}")
            self._save_iptables_rules()
        else:
            logger.warning(f"Linux防火墙: 关闭端口失败或规则不存在 {port}/{protocol.value}")
        
        return success
    
    def _save_iptables_rules(self):
        """保存 iptables 规则"""
        # 尝试不同的保存命令
        save_commands = [
            "sudo iptables-save > /etc/iptables/rules.v4",
            "sudo service iptables save",
            "sudo /sbin/iptables-save"
        ]
        
        for cmd in save_commands:
            try:
                subprocess.run(cmd, shell=True, capture_output=True)
                break
            except:
                continue
    
    def is_port_open(self, port: int, protocol: Protocol) -> bool:
        """检查端口是否开放"""
        command = f"-L INPUT -n | grep {protocol.value} | grep dpt:{port}"
        success, output = self._run_iptables_command(command, use_sudo=False)
        
        if success and output:
            # 检查是否有 ACCEPT 规则
            return 'ACCEPT' in output
        
        return False
    
    def list_rules(self) -> List[FirewallRule]:
        """列出防火墙规则"""
        command = "-L INPUT -n --line-numbers"
        success, output = self._run_iptables_command(command, use_sudo=False)
        
        if not success:
            return []
        
        rules = []
        lines = output.split('\n')[2:]  # 跳过标题行
        
        for line in lines:
            if not line.strip():
                continue
            
            rule = self._parse_iptables_rule(line)
            if rule:
                rules.append(rule)
        
        return rules
    
    def _parse_iptables_rule(self, rule_line: str) -> Optional[FirewallRule]:
        """解析 iptables 规则行"""
        try:
            parts = rule_line.split()
            if len(parts) < 4:
                return None
            
            action = parts[1]
            protocol_str = parts[2]
            
            if action == 'ACCEPT' and protocol_str in ['tcp', 'udp']:
                # 查找端口信息
                port = None
                for part in parts:
                    if part.startswith('dpt:'):
                        port = int(part.split(':')[1])
                        break
                
                if port:
                    protocol = Protocol.TCP if protocol_str == 'tcp' else Protocol.UDP
                    return FirewallRule(
                        name=f"iptables-{protocol_str}-{port}",
                        port=port,
                        protocol=protocol,
                        direction="in",
                        action="allow",
                        enabled=True
                    )
        except (ValueError, IndexError):
            pass
        
        return None
    
    def is_firewall_enabled(self) -> bool:
        """检查防火墙是否启用"""
        # 检查 iptables 是否有规则
        command = "-L INPUT"
        success, output = self._run_iptables_command(command, use_sudo=False)
        return success and len(output.split('\n')) > 3


class MacOSPf(FirewallManager):
    """macOS 防火墙管理器"""
    
    def __init__(self):
        self.system = "macOS"
    
    def _run_pfctl_command(self, command: str) -> Tuple[bool, str]:
        """执行 pfctl 命令"""
        try:
            full_command = f"sudo pfctl {command}"
            result = subprocess.run(
                full_command,
                shell=True,
                capture_output=True,
                text=True
            )
            success = result.returncode == 0
            output = result.stdout if success else result.stderr
            return success, output
        except Exception as e:
            logger.error(f"执行 pfctl 命令失败: {e}")
            return False, str(e)
    
    def _run_socketfilterfw_command(self, command: str) -> Tuple[bool, str]:
        """执行应用程序防火墙命令"""
        try:
            full_command = f"sudo /usr/libexec/ApplicationFirewall/socketfilterfw {command}"
            result = subprocess.run(
                full_command,
                shell=True,
                capture_output=True,
                text=True
            )
            success = result.returncode == 0
            output = result.stdout if success else result.stderr
            return success, output
        except Exception as e:
            logger.error(f"执行 socketfilterfw 命令失败: {e}")
            return False, str(e)
    
    def open_port(self, port: int, protocol: Protocol, rule_name: Optional[str] = None) -> bool:
        """开放端口（macOS 主要使用应用程序防火墙）"""
        # macOS 的防火墙主要是应用程序级别的
        # 这里提供一个基本实现，实际项目中可能需要更复杂的配置
        logger.warning("macOS 防火墙主要基于应用程序，端口级控制有限")
        return True
    
    def close_port(self, port: int, protocol: Protocol) -> bool:
        """关闭端口"""
        logger.warning("macOS 防火墙主要基于应用程序，端口级控制有限")
        return True
    
    def is_port_open(self, port: int, protocol: Protocol) -> bool:
        """检查端口是否开放"""
        # 在 macOS 上，主要检查应用程序防火墙状态
        success, output = self._run_socketfilterfw_command("--getglobalstate")
        if success and "enabled" in output.lower():
            return False  # 如果防火墙启用，假设端口被保护
        return True  # 防火墙未启用，端口开放
    
    def list_rules(self) -> List[FirewallRule]:
        """列出防火墙规则"""
        # macOS 应用程序防火墙规则
        success, output = self._run_socketfilterfw_command("--listapps")
        
        rules = []
        if success:
            # 这里只是示例，实际解析会更复杂
            lines = output.split('\n')
            for line in lines:
                if 'ALLOW' in line or 'DENY' in line:
                    # 简化的解析逻辑
                    pass
        
        return rules
    
    def is_firewall_enabled(self) -> bool:
        """检查防火墙是否启用"""
        success, output = self._run_socketfilterfw_command("--getglobalstate")
        return success and "enabled" in output.lower()


def get_firewall_manager() -> FirewallManager:
    """获取当前平台的防火墙管理器"""
    system = platform.system()
    
    if system == "Windows":
        return WindowsFirewall()
    elif system == "Linux":
        return LinuxIptables()
    elif system == "Darwin":
        return MacOSPf()
    else:
        raise NotImplementedError(f"不支持的操作系统: {system}")


class FirewallService:
    """防火墙服务 - 提供统一的防火墙操作接口"""
    
    def __init__(self):
        self.manager = get_firewall_manager()
        self.logger = logging.getLogger(__name__)
    
    def open_port(self, port: int, protocol: Protocol) -> bool:
        """开放端口"""
        try:
            return self.manager.open_port(port, protocol)
        except Exception as e:
            self.logger.error(f"开放端口失败 {port}/{protocol.value}: {e}")
            return False
    
    def close_port(self, port: int, protocol: Protocol) -> bool:
        """关闭端口"""
        try:
            return self.manager.close_port(port, protocol)
        except Exception as e:
            self.logger.error(f"关闭端口失败 {port}/{protocol.value}: {e}")
            return False
    
    def is_port_open(self, port: int, protocol: Protocol) -> bool:
        """检查端口是否开放"""
        try:
            return self.manager.is_port_open(port, protocol)
        except Exception as e:
            self.logger.error(f"检查端口状态失败 {port}/{protocol.value}: {e}")
            return False
    
    def get_firewall_rules(self) -> List[FirewallRule]:
        """获取防火墙规则列表"""
        try:
            return self.manager.list_rules()
        except Exception as e:
            self.logger.error(f"获取防火墙规则失败: {e}")
            return []
    
    def is_firewall_enabled(self) -> bool:
        """检查防火墙是否启用"""
        try:
            return self.manager.is_firewall_enabled()
        except Exception as e:
            self.logger.error(f"检查防火墙状态失败: {e}")
            return False
    
    def get_platform_info(self) -> str:
        """获取平台信息"""
        return f"{platform.system()} - {self.manager.__class__.__name__}"