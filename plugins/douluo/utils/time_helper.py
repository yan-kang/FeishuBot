import time
import datetime
from typing import Optional

class TimeHelper:
    """时间工具类"""
    
    @staticmethod
    def GetCurrentTimestamp() -> float:
        """获取当前时间戳（秒）
        
        Returns:
            当前时间戳
        """
        return time.time()
    
    @staticmethod
    def GetCurrentDatetime() -> datetime.datetime:
        """获取当前日期时间
        
        Returns:
            当前日期时间对象
        """
        return datetime.datetime.now()
    
    @staticmethod
    def GetCurrentDate() -> datetime.date:
        """获取当前日期
        
        Returns:
            当前日期对象
        """
        return datetime.date.today()
    
    @staticmethod
    def TimestampToDatetime(timestamp: float) -> datetime.datetime:
        """将时间戳转换为日期时间对象
        
        Args:
            timestamp: 时间戳
            
        Returns:
            日期时间对象
        """
        return datetime.datetime.fromtimestamp(timestamp)
    
    @staticmethod
    def DatetimeToTimestamp(dt: datetime.datetime) -> float:
        """将日期时间对象转换为时间戳
        
        Args:
            dt: 日期时间对象
            
        Returns:
            时间戳
        """
        return dt.timestamp()
    
    @staticmethod
    def IsSameDay(timestamp1: float, timestamp2: float) -> bool:
        """判断两个时间戳是否为同一天
        
        Args:
            timestamp1: 第一个时间戳
            timestamp2: 第二个时间戳
            
        Returns:
            如果是同一天则返回True，否则返回False
        """
        dt1 = TimeHelper.TimestampToDatetime(timestamp1)
        dt2 = TimeHelper.TimestampToDatetime(timestamp2)
        return dt1.year == dt2.year and dt1.month == dt2.month and dt1.day == dt2.day
    
    @staticmethod
    def GetDaysBetween(timestamp1: float, timestamp2: float) -> int:
        """计算两个时间戳之间的天数差
        
        Args:
            timestamp1: 第一个时间戳
            timestamp2: 第二个时间戳
            
        Returns:
            天数差（正数表示timestamp2在timestamp1之后）
        """
        dt1 = TimeHelper.TimestampToDatetime(timestamp1).date()
        dt2 = TimeHelper.TimestampToDatetime(timestamp2).date()
        delta = dt2 - dt1
        return delta.days
    
    @staticmethod
    def FormatDatetime(dt: datetime.datetime, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
        """格式化日期时间为字符串
        
        Args:
            dt: 日期时间对象
            fmt: 格式字符串
            
        Returns:
            格式化后的字符串
        """
        return dt.strftime(fmt)
    
    @staticmethod
    def FormatTimestamp(timestamp: float, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
        """格式化时间戳为字符串
        
        Args:
            timestamp: 时间戳
            fmt: 格式字符串
            
        Returns:
            格式化后的字符串
        """
        dt = TimeHelper.TimestampToDatetime(timestamp)
        return TimeHelper.FormatDatetime(dt, fmt)
    
    @staticmethod
    def ParseDatetime(date_str: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> Optional[datetime.datetime]:
        """解析字符串为日期时间对象
        
        Args:
            date_str: 日期时间字符串
            fmt: 格式字符串
            
        Returns:
            日期时间对象，如果解析失败则返回None
        """
        try:
            return datetime.datetime.strptime(date_str, fmt)
        except ValueError:
            return None
    
    @staticmethod
    def GetStartOfDay(timestamp: float) -> float:
        """获取指定时间戳所在天的开始时间戳
        
        Args:
            timestamp: 时间戳
            
        Returns:
            当天开始时间戳（00:00:00）
        """
        dt = TimeHelper.TimestampToDatetime(timestamp)
        start_of_day = dt.replace(hour=0, minute=0, second=0, microsecond=0)
        return TimeHelper.DatetimeToTimestamp(start_of_day)
    
    @staticmethod
    def GetEndOfDay(timestamp: float) -> float:
        """获取指定时间戳所在天的结束时间戳
        
        Args:
            timestamp: 时间戳
            
        Returns:
            当天结束时间戳（23:59:59.999999）
        """
        dt = TimeHelper.TimestampToDatetime(timestamp)
        end_of_day = dt.replace(hour=23, minute=59, second=59, microsecond=999999)
        return TimeHelper.DatetimeToTimestamp(end_of_day)
