import random
from typing import List, Optional, TypeVar, Generic

T = TypeVar('T')

class RandomHelper:
    """随机数工具类"""
    
    @staticmethod
    def RandomInt(min_value: int, max_value: int) -> int:
        """生成指定范围内的随机整数
        
        Args:
            min_value: 最小值（包含）
            max_value: 最大值（包含）
            
        Returns:
            随机整数
        """
        return random.randint(min_value, max_value)
    
    @staticmethod
    def RandomFloat(min_value: float, max_value: float) -> float:
        """生成指定范围内的随机浮点数
        
        Args:
            min_value: 最小值（包含）
            max_value: 最大值（不包含）
            
        Returns:
            随机浮点数
        """
        return random.uniform(min_value, max_value)
    
    @staticmethod
    def RandomChoice(items: List[T]) -> Optional[T]:
        """从列表中随机选择一个元素
        
        Args:
            items: 元素列表
            
        Returns:
            随机选择的元素，如果列表为空则返回None
        """
        if not items:
            return None
        return random.choice(items)
    
    @staticmethod
    def RandomSample(items: List[T], k: int) -> List[T]:
        """从列表中随机选择k个不重复的元素
        
        Args:
            items: 元素列表
            k: 选择的元素个数
            
        Returns:
            随机选择的元素列表
        """
        if k <= 0:
            return []
        if k >= len(items):
            return items.copy()
        return random.sample(items, k)
    
    @staticmethod
    def RandomPercent(percent: int) -> bool:
        """根据百分比判断是否成功
        
        Args:
            percent: 成功的百分比（0-100）
            
        Returns:
            如果随机数小于等于percent则返回True，否则返回False
        """
        return random.randint(1, 100) <= percent
    
    @staticmethod
    def Shuffle(items: List[T]) -> None:
        """打乱列表元素的顺序
        
        Args:
            items: 要打乱的列表
        """
        random.shuffle(items)
