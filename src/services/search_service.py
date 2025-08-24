# -*- coding: utf-8 -*-
"""
搜索引擎服务

提供多维度搜索和过滤功能
"""

import re
import logging
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from ..models.enums import FilterField, FilterOperator, SortCriteria, Protocol, PortState
from ..models.port_model import PortInfo, PortScanResult
from ..models.process_model import ProcessInfo


logger = logging.getLogger(__name__)


@dataclass
class SearchFilter:
    """搜索过滤器"""
    field: FilterField
    operator: FilterOperator
    value: str
    case_sensitive: bool = False


@dataclass
class SearchQuery:
    """搜索查询"""
    query_text: str = ""
    filters: List[SearchFilter] = field(default_factory=list)
    sort_criteria: Optional[SortCriteria] = None
    limit: Optional[int] = None


@dataclass
class SearchResult:
    """搜索结果"""
    ports: List[PortInfo] = field(default_factory=list)
    total_count: int = 0
    query: Optional[SearchQuery] = None
    execution_time: float = 0.0


class SearchEngine:
    """搜索引擎"""
    
    def __init__(self):
        self.search_history = []
        self.max_history = 50
    
    def search_ports(self, scan_result: PortScanResult, query: SearchQuery) -> SearchResult:
        """搜索端口"""
        import time
        start_time = time.time()
        
        # 从查询文本中解析过滤器
        if query.query_text:
            parsed_filters = self._parse_query_text(query.query_text)
            query.filters.extend(parsed_filters)
        
        # 应用过滤器
        filtered_ports = self._apply_filters(scan_result.ports, query.filters)
        
        # 应用排序
        if query.sort_criteria:
            filtered_ports = self._apply_sorting(filtered_ports, query.sort_criteria)
        
        # 应用限制
        if query.limit and query.limit > 0:
            filtered_ports = filtered_ports[:query.limit]
        
        # 记录搜索历史
        self._add_to_history(query)
        
        execution_time = time.time() - start_time
        
        return SearchResult(
            ports=filtered_ports,
            total_count=len(filtered_ports),
            query=query,
            execution_time=execution_time
        )
    
    def _parse_query_text(self, query_text: str) -> List[SearchFilter]:
        """解析查询文本为过滤器"""
        filters = []
        
        if not query_text.strip():
            return filters
        
        # 尝试解析为端口号
        if query_text.isdigit():
            port_num = int(query_text)
            filters.append(SearchFilter(
                field=FilterField.PORT,
                operator=FilterOperator.EQUALS,
                value=str(port_num)
            ))
            return filters
        
        # 尝试解析为协议
        if query_text.lower() in ['tcp', 'udp']:
            filters.append(SearchFilter(
                field=FilterField.PROTOCOL,
                operator=FilterOperator.EQUALS,
                value=query_text.upper()
            ))
            return filters
        
        # 尝试解析为状态
        state_keywords = {
            'listen': 'LISTEN',
            'listening': 'LISTEN',
            'established': 'ESTABLISHED',
            'connected': 'ESTABLISHED',
            'time_wait': 'TIME_WAIT',
            'close_wait': 'CLOSE_WAIT'
        }
        
        query_lower = query_text.lower()
        for keyword, state in state_keywords.items():
            if keyword in query_lower:
                filters.append(SearchFilter(
                    field=FilterField.STATE,
                    operator=FilterOperator.EQUALS,
                    value=state
                ))
                return filters
        
        # 检查是否包含IP地址模式
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        if re.search(ip_pattern, query_text):
            filters.append(SearchFilter(
                field=FilterField.LOCAL_ADDRESS,
                operator=FilterOperator.CONTAINS,
                value=query_text
            ))
            return filters
        
        # 检查是否为PID（数字前缀）
        if query_text.startswith('pid:') or query_text.startswith('PID:'):
            pid_str = query_text[4:]
            if pid_str.isdigit():
                filters.append(SearchFilter(
                    field=FilterField.PROCESS_ID,
                    operator=FilterOperator.EQUALS,
                    value=pid_str
                ))
                return filters
        
        # 默认作为进程名搜索
        filters.append(SearchFilter(
            field=FilterField.PROCESS_NAME,
            operator=FilterOperator.CONTAINS,
            value=query_text
        ))
        
        return filters
    
    def _apply_filters(self, ports: List[PortInfo], filters: List[SearchFilter]) -> List[PortInfo]:
        """应用过滤器"""
        if not filters:
            return ports
        
        filtered_ports = []
        for port in ports:
            if self._port_matches_filters(port, filters):
                filtered_ports.append(port)
        
        return filtered_ports
    
    def _port_matches_filters(self, port: PortInfo, filters: List[SearchFilter]) -> bool:
        """检查端口是否匹配所有过滤器"""
        for filter_item in filters:
            if not self._port_matches_filter(port, filter_item):
                return False
        return True
    
    def _port_matches_filter(self, port: PortInfo, filter_item: SearchFilter) -> bool:
        """检查端口是否匹配单个过滤器"""
        # 获取字段值
        field_value = self._get_port_field_value(port, filter_item.field)
        if field_value is None:
            return False
        
        # 转换为字符串
        field_str = str(field_value)
        filter_value = filter_item.value
        
        # 处理大小写
        if not filter_item.case_sensitive:
            field_str = field_str.lower()
            filter_value = filter_value.lower()
        
        # 应用操作符
        if filter_item.operator == FilterOperator.EQUALS:
            return field_str == filter_value
        elif filter_item.operator == FilterOperator.CONTAINS:
            return filter_value in field_str
        elif filter_item.operator == FilterOperator.STARTS_WITH:
            return field_str.startswith(filter_value)
        elif filter_item.operator == FilterOperator.ENDS_WITH:
            return field_str.endswith(filter_value)
        elif filter_item.operator == FilterOperator.REGEX:
            try:
                pattern = re.compile(filter_value, re.IGNORECASE if not filter_item.case_sensitive else 0)
                return bool(pattern.search(field_str))
            except re.error:
                return False
        elif filter_item.operator == FilterOperator.GREATER_THAN:
            try:
                return float(field_str) > float(filter_value)
            except ValueError:
                return False
        elif filter_item.operator == FilterOperator.LESS_THAN:
            try:
                return float(field_str) < float(filter_value)
            except ValueError:
                return False
        
        return False
    
    def _get_port_field_value(self, port: PortInfo, field: FilterField) -> Any:
        """获取端口字段值"""
        if field == FilterField.PORT:
            return port.port
        elif field == FilterField.PROTOCOL:
            return port.protocol.value.upper()
        elif field == FilterField.STATE:
            return port.state.value
        elif field == FilterField.PROCESS_NAME:
            return port.process_name or ""
        elif field == FilterField.PROCESS_ID:
            return port.process_id
        elif field == FilterField.LOCAL_ADDRESS:
            return port.local_address
        elif field == FilterField.REMOTE_ADDRESS:
            return port.remote_address or ""
        
        return None
    
    def _apply_sorting(self, ports: List[PortInfo], sort_criteria: SortCriteria) -> List[PortInfo]:
        """应用排序"""
        reverse = False
        key_func = None
        
        if sort_criteria == SortCriteria.PORT_ASC:
            key_func = lambda p: p.port
        elif sort_criteria == SortCriteria.PORT_DESC:
            key_func = lambda p: p.port
            reverse = True
        elif sort_criteria == SortCriteria.PROTOCOL_ASC:
            key_func = lambda p: p.protocol.value
        elif sort_criteria == SortCriteria.PROTOCOL_DESC:
            key_func = lambda p: p.protocol.value
            reverse = True
        elif sort_criteria == SortCriteria.STATE_ASC:
            key_func = lambda p: p.state.value
        elif sort_criteria == SortCriteria.STATE_DESC:
            key_func = lambda p: p.state.value
            reverse = True
        elif sort_criteria == SortCriteria.PROCESS_NAME_ASC:
            key_func = lambda p: p.process_name or ""
        elif sort_criteria == SortCriteria.PROCESS_NAME_DESC:
            key_func = lambda p: p.process_name or ""
            reverse = True
        elif sort_criteria == SortCriteria.PID_ASC:
            key_func = lambda p: p.process_id or 0
        elif sort_criteria == SortCriteria.PID_DESC:
            key_func = lambda p: p.process_id or 0
            reverse = True
        
        if key_func:
            return sorted(ports, key=key_func, reverse=reverse)
        
        return ports
    
    def _add_to_history(self, query: SearchQuery):
        """添加到搜索历史"""
        # 避免重复
        query_text = query.query_text.strip()
        if query_text and query_text not in self.search_history:
            self.search_history.insert(0, query_text)
            
            # 限制历史数量
            if len(self.search_history) > self.max_history:
                self.search_history = self.search_history[:self.max_history]
    
    def get_search_history(self) -> List[str]:
        """获取搜索历史"""
        return self.search_history.copy()
    
    def clear_search_history(self):
        """清空搜索历史"""
        self.search_history.clear()
    
    def get_search_suggestions(self, partial_query: str, scan_result: PortScanResult) -> List[str]:
        """获取搜索建议"""
        suggestions = []
        partial_lower = partial_query.lower()
        
        if not partial_query:
            return suggestions
        
        # 端口号建议
        if partial_query.isdigit():
            partial_port = int(partial_query)
            for port in scan_result.ports:
                if str(port.port).startswith(partial_query):
                    suggestions.append(str(port.port))
        
        # 进程名建议
        process_names = set()
        for port in scan_result.ports:
            if port.process_name:
                process_names.add(port.process_name)
        
        for name in process_names:
            if partial_lower in name.lower():
                suggestions.append(name)
        
        # 协议建议
        if partial_lower in 'tcp':
            suggestions.append('TCP')
        if partial_lower in 'udp':
            suggestions.append('UDP')
        
        # 状态建议
        state_suggestions = {
            'list': 'LISTENING',
            'listen': 'LISTENING',
            'est': 'ESTABLISHED',
            'estab': 'ESTABLISHED',
            'time': 'TIME_WAIT',
            'close': 'CLOSE_WAIT'
        }
        
        for key, state in state_suggestions.items():
            if partial_lower in key:
                suggestions.append(state)
        
        # 去重并排序
        suggestions = list(set(suggestions))
        suggestions.sort()
        
        return suggestions[:10]  # 最多返回10个建议


class QuickSearchEngine:
    """快速搜索引擎 - 针对简单查询优化"""
    
    def __init__(self):
        self.indexed_data = {}
    
    def index_ports(self, ports: List[PortInfo]):
        """为端口数据建立索引"""
        self.indexed_data = {
            'by_port': {},
            'by_protocol': {'TCP': [], 'UDP': []},
            'by_process_name': {},
            'by_state': {}
        }
        
        for port in ports:
            # 按端口号索引
            port_num = port.port
            if port_num not in self.indexed_data['by_port']:
                self.indexed_data['by_port'][port_num] = []
            self.indexed_data['by_port'][port_num].append(port)
            
            # 按协议索引
            protocol_key = port.protocol.value.upper()
            self.indexed_data['by_protocol'][protocol_key].append(port)
            
            # 按进程名索引
            if port.process_name:
                name = port.process_name.lower()
                if name not in self.indexed_data['by_process_name']:
                    self.indexed_data['by_process_name'][name] = []
                self.indexed_data['by_process_name'][name].append(port)
            
            # 按状态索引
            state = port.state.value
            if state not in self.indexed_data['by_state']:
                self.indexed_data['by_state'][state] = []
            self.indexed_data['by_state'][state].append(port)
    
    def quick_search(self, query: str) -> List[PortInfo]:
        """快速搜索"""
        query = query.strip()
        if not query:
            return []
        
        # 端口号搜索
        if query.isdigit():
            port_num = int(query)
            return self.indexed_data['by_port'].get(port_num, [])
        
        # 协议搜索
        if query.upper() in ['TCP', 'UDP']:
            return self.indexed_data['by_protocol'].get(query.upper(), [])
        
        # 进程名搜索
        query_lower = query.lower()
        matching_ports = []
        
        for process_name, ports in self.indexed_data['by_process_name'].items():
            if query_lower in process_name:
                matching_ports.extend(ports)
        
        return matching_ports


class SearchService:
    """搜索服务 - 统一搜索接口"""
    
    def __init__(self):
        self.search_engine = SearchEngine()
        self.quick_engine = QuickSearchEngine()
        self.logger = logging.getLogger(__name__)
    
    def search(self, scan_result: PortScanResult, query_text: str, **kwargs) -> SearchResult:
        """执行搜索"""
        query = SearchQuery(
            query_text=query_text,
            sort_criteria=kwargs.get('sort_criteria'),
            limit=kwargs.get('limit')
        )
        
        # 添加额外过滤器
        if 'filters' in kwargs:
            query.filters.extend(kwargs['filters'])
        
        return self.search_engine.search_ports(scan_result, query)
    
    def quick_search(self, scan_result: PortScanResult, query_text: str) -> List[PortInfo]:
        """快速搜索"""
        # 更新索引
        self.quick_engine.index_ports(scan_result.ports)
        return self.quick_engine.quick_search(query_text)
    
    def get_suggestions(self, partial_query: str, scan_result: PortScanResult) -> List[str]:
        """获取搜索建议"""
        return self.search_engine.get_search_suggestions(partial_query, scan_result)
    
    def get_history(self) -> List[str]:
        """获取搜索历史"""
        return self.search_engine.get_search_history()
    
    def clear_history(self):
        """清空搜索历史"""
        self.search_engine.clear_search_history()
    
    def create_filter(self, field: FilterField, operator: FilterOperator, value: str) -> SearchFilter:
        """创建搜索过滤器"""
        return SearchFilter(field=field, operator=operator, value=value)