from typing import Dict, Any, List
from models.logs import LoginLogs


class LoginLogsService:
    """登录日志服务类，提供登录日志相关的业务逻辑"""

    @staticmethod
    def get_table_data(
        pagination: Dict[str, int],
        sorter: Dict[str, Any],
        _filter: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        获取登录日志表数据
        
        Args:
            pagination: 分页参数，包含 current 和 pageSize
            sorter: 排序参数，包含 columns 和 orders
            _filter: 筛选参数
            
        Returns:
            处理后的登录日志数据列表
        """
        query_condition = LoginLogsService._build_query_condition(
            sorter, _filter
        )
        
        login_logs = LoginLogs.get_logs(
            limit=pagination["pageSize"],
            offset=(pagination["current"] - 1) * pagination["pageSize"],
            **query_condition
        )
        
        return LoginLogsService._format_table_data(login_logs)
    
    @staticmethod
    def _build_query_condition(
        sorter: Dict[str, Any],
        _filter: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        构建查询条件
        
        Args:
            sorter: 排序参数
            _filter: 筛选参数
            
        Returns:
            查询条件字典
        """
        query_condition = {}
        
        if sorter and sorter.get("columns"):
            query_condition["order_by"] = sorter["columns"][0]
            query_condition["order"] = sorter["orders"][0]
        
        if _filter:
            if _filter.get("user_name"):
                query_condition["user_name_keyword"] = _filter["user_name"][0]
        
        return query_condition
    
    @staticmethod
    def _format_table_data(login_logs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        格式化表数据，添加状态标签和格式化时间
        
        Args:
            login_logs: 原始登录日志数据列表
            
        Returns:
            格式化后的登录日志数据列表
        """
        return [
            {
                **item,
                "status": {
                    "tag": item["status"],
                    "color": "green" if item["status"] == "登录成功" else "red",
                },
                "login_datetime": item["login_datetime"].strftime("%Y-%m-%d %H:%M:%S"),
                "key": item["id"],
            }
            for item in login_logs
        ]
    
    @staticmethod
    def delete_logs(log_ids: List[str]) -> None:
        """
        删除指定的登录日志记录
        
        Args:
            log_ids: 要删除的日志记录ID列表
        """
        LoginLogs.delete_logs(log_ids=log_ids)
    
    @staticmethod
    def truncate_logs() -> None:
        """清空所有登录日志记录"""
        LoginLogs.truncate_logs()
    
    @staticmethod
    def get_total_count() -> int:
        """
        获取登录日志记录总数
        
        Returns:
            登录日志记录总数
        """
        return LoginLogs.get_count()
    
    @staticmethod
    def get_all_logs() -> List[Dict[str, Any]]:
        """
        获取所有登录日志记录
        
        Returns:
            所有登录日志数据列表
        """
        return LoginLogs.get_logs()
