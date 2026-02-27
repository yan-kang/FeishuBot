import os
from typing import Dict, Any, List, Optional
from douluo.utils.json_helper import JsonHelper
from douluo.core.data_types import SoulRingColor, SkillType
import math


class SoulBeastManager:
    """魂兽管理器
    
    负责从配置文件加载魂兽数据，并提供魂兽生成功能
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if SoulBeastManager._initialized:
            # 如果已初始化但数据为空，重新加载数据
            if not self.mSoulBeastsData:
                self.LoadData()
            return
        
        SoulBeastManager._initialized = True
        self.mSoulBeastsData: Dict[str, Any] = {}
        self.mColorBonus: Dict[str, int] = {}
        self.LoadData()
    
    def LoadData(self) -> None:
        """从配置文件加载魂兽数据"""
        # 使用绝对路径加载数据文件
        data_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "soul_beasts.json")
        data = JsonHelper.LoadJsonFile(data_file)
        if data:
            self.mSoulBeastsData = data.get("soul_beasts", {})
            self.mColorBonus = data.get("color_bonus", {})
    
    def GetColorData(self, color: SoulRingColor) -> Optional[Dict[str, Any]]:
        """获取指定颜色的魂兽数据
        
        Args:
            color: 魂环颜色
            
        Returns:
            颜色数据字典
        """
        color_key = color.name.lower()
        return self.mSoulBeastsData.get(color_key)
    
    def GetColorBonus(self, color: SoulRingColor) -> int:
        """获取颜色基础加成
        
        Args:
            color: 魂环颜色
            
        Returns:
            颜色加成值
        """
        return self.mColorBonus.get(color.name, 1)
    
    def GetBeastData(self, beast_name: str) -> Optional[Dict[str, Any]]:
        """获取指定魂兽的数据
        
        Args:
            beast_name: 魂兽名称
            
        Returns:
            魂兽数据字典
        """
        for color_data in self.mSoulBeastsData.values():
            for beast in color_data.get("beasts", []):
                if beast.get("name") == beast_name:
                    return beast
        return None
    
    def GetAllBeastsByColor(self, color: SoulRingColor) -> List[Dict[str, Any]]:
        """获取指定颜色的所有魂兽
        
        Args:
            color: 魂环颜色
            
        Returns:
            魂兽列表
        """
        color_data = self.GetColorData(color)
        if color_data:
            return color_data.get("beasts", [])
        return []
    
    def GetRandomBeast(self, color: SoulRingColor) -> Optional[Dict[str, Any]]:
        """获取指定颜色的随机魂兽
        
        Args:
            color: 魂环颜色
            
        Returns:
            随机魂兽数据字典
        """
        from douluo.utils.random_helper import RandomHelper
        
        beasts = self.GetAllBeastsByColor(color)
        if beasts:
            return RandomHelper.RandomChoice(beasts)
        return None
    
    def GetColorByYearLimit(self, year_limit: int) -> SoulRingColor:
        """根据年限获取魂环颜色（直接按年限判断）
        
        Args:
            year_limit: 魂兽年限
            
        Returns:
            魂环颜色
        """
        if year_limit <= 100:
            return SoulRingColor.WHITE
        elif year_limit <= 1000:
            return SoulRingColor.YELLOW
        elif year_limit <= 10000:
            return SoulRingColor.PURPLE
        elif year_limit <= 100000:
            return SoulRingColor.BLACK
        elif year_limit <= 200000:
            return SoulRingColor.RED
        elif year_limit <= 1000000:
            return SoulRingColor.ORANGE
        else:
            return SoulRingColor.GOLD
    
    def GetYearRangeByColor(self, color: SoulRingColor) -> tuple:
        """获取颜色对应的年限范围
        
        Args:
            color: 魂环颜色
            
        Returns:
            年限范围元组 (min, max)
        """
        color_data = self.GetColorData(color)
        if color_data:
            return tuple(color_data.get("year_range", [1, 100]))
        return (1, 100)
    
    def CalculateSkillDamage(self, color: SoulRingColor, year_limit: int, damage_bonus: float) -> int:
        """计算魂技伤害
        
        Args:
            color: 魂环颜色
            year_limit: 魂兽年限
            damage_bonus: 魂兽伤害加成
            
        Returns:
            魂技伤害值
        """
        color_data = self.GetColorData(color)
        if color_data:
            base_multiplier = color_data.get("base_damage_multiplier", 1.0)
            year_factor = max(1, year_limit // 10000 + 1)
            return int(base_multiplier * damage_bonus * year_factor * 10)
        return 10
    
    def CalculateMpCost(self, color: SoulRingColor, year_limit: int) -> int:
        """计算魂力消耗
        
        Args:
            color: 魂环颜色
            year_limit: 魂兽年限
            
        Returns:
            魂力消耗值
        """
        color_data = self.GetColorData(color)
        if color_data:
            base_multiplier = color_data.get("base_mp_cost_multiplier", 1.0)
            year_factor = max(1, year_limit // 10000 + 1)
            return int(base_multiplier * year_factor * 5)
        return 5
    
    def GetYearMultiplier(self, year_limit: int) -> float:
        """获取年限倍率（对数增长，避免跨度太大）
        
        Args:
            year_limit: 魂兽年限
            
        Returns:
            年限倍率
        """
        # 使用对数增长，避免 9 万到 10 万年的巨大跳跃
        # 10 年=1 倍，100 年=2 倍，1000 年=3 倍，1 万年=4 倍，10 万年=5 倍
        if year_limit < 10:
            return 1.0
        log_multiplier = math.log10(year_limit)
        return max(1.0, log_multiplier * 1.5)  # 系数 1.5 让增长更平滑
    
    def CalculateBeastHp(self, base_hp: int, color: SoulRingColor, hp_multiplier: float, year_limit: int) -> int:
        """计算魂兽生命值（对数增长）
        
        Args:
            base_hp: 基础生命值
            color: 魂环颜色
            hp_multiplier: 魂兽生命加成
            year_limit: 魂兽年限
            
        Returns:
            魂兽生命值
        """
        color_factor = {
            SoulRingColor.WHITE: 1.0,
            SoulRingColor.YELLOW: 2.0,
            SoulRingColor.PURPLE: 4.0,
            SoulRingColor.BLACK: 8.0,
            SoulRingColor.RED: 16.0,
            SoulRingColor.ORANGE: 32.0,
            SoulRingColor.GOLD: 64.0
        }
        year_multiplier = self.GetYearMultiplier(year_limit)
        color_mult = color_factor.get(color, 1.0)
        return int(base_hp * color_mult * year_multiplier * hp_multiplier)
    
    def CalculateBeastAttack(self, base_attack: int, color: SoulRingColor, attack_multiplier: float, year_limit: int) -> int:
        """计算魂兽攻击力（对数增长）
        
        Args:
            base_attack: 基础攻击力
            color: 魂环颜色
            attack_multiplier: 魂兽攻击加成
            year_limit: 魂兽年限
            
        Returns:
            魂兽攻击力
        """
        color_factor = {
            SoulRingColor.WHITE: 1.0,
            SoulRingColor.YELLOW: 2.0,
            SoulRingColor.PURPLE: 4.0,
            SoulRingColor.BLACK: 8.0,
            SoulRingColor.RED: 16.0,
            SoulRingColor.ORANGE: 32.0,
            SoulRingColor.GOLD: 64.0
        }
        year_multiplier = self.GetYearMultiplier(year_limit)
        color_mult = color_factor.get(color, 1.0)
        return int(base_attack * color_mult * year_multiplier * attack_multiplier)
    
    def CalculateBeastDefense(self, base_defense: int, color: SoulRingColor, defense_multiplier: float, year_limit: int) -> int:
        """计算魂兽防御力（对数增长）
        
        Args:
            base_defense: 基础防御力
            color: 魂环颜色
            defense_multiplier: 魂兽防御加成
            year_limit: 魂兽年限
            
        Returns:
            魂兽防御力
        """
        color_factor = {
            SoulRingColor.WHITE: 1.0,
            SoulRingColor.YELLOW: 2.0,
            SoulRingColor.PURPLE: 4.0,
            SoulRingColor.BLACK: 8.0,
            SoulRingColor.RED: 16.0,
            SoulRingColor.ORANGE: 32.0,
            SoulRingColor.GOLD: 64.0
        }
        year_multiplier = self.GetYearMultiplier(year_limit)
        color_mult = color_factor.get(color, 1.0)
        return int(base_defense * color_mult * year_multiplier * defense_multiplier)
    
    def CalculateBeastSpeed(self, base_speed: int, color: SoulRingColor, speed_multiplier: float, year_limit: int) -> int:
        """计算魂兽速度（对数增长）
        
        Args:
            base_speed: 基础速度
            color: 魂环颜色
            speed_multiplier: 魂兽速度加成
            year_limit: 魂兽年限
            
        Returns:
            魂兽速度
        """
        color_factor = {
            SoulRingColor.WHITE: 1.0,
            SoulRingColor.YELLOW: 2.0,
            SoulRingColor.PURPLE: 4.0,
            SoulRingColor.BLACK: 8.0,
            SoulRingColor.RED: 16.0,
            SoulRingColor.ORANGE: 32.0,
            SoulRingColor.GOLD: 64.0
        }
        year_multiplier = self.GetYearMultiplier(year_limit) ** 0.5
        color_mult = color_factor.get(color, 1.0)
        return int(base_speed * color_mult * year_multiplier * speed_multiplier)
    
    def CalculateExpReward(self, color: SoulRingColor, year_limit: int, level: int) -> int:
        """计算经验奖励（对数增长）
        
        Args:
            color: 魂环颜色
            year_limit: 魂兽年限
            level: 玩家等级
            
        Returns:
            经验奖励值
        """
        color_data = self.GetColorData(color)
        if color_data:
            base_exp = color_data.get("base_exp_reward", 100)
            year_multiplier = self.GetYearMultiplier(year_limit)
            return int(base_exp * year_multiplier * level)
        return 100 * level
    
    def CalculateGoldReward(self, color: SoulRingColor, year_limit: int, level: int) -> int:
        """计算金币奖励（对数增长）
        
        Args:
            color: 魂环颜色
            year_limit: 魂兽年限
            level: 玩家等级
            
        Returns:
            金币奖励值
        """
        color_data = self.GetColorData(color)
        if color_data:
            base_gold = color_data.get("base_gold_reward", 50)
            year_multiplier = self.GetYearMultiplier(year_limit)
            return int(base_gold * year_multiplier * level)
        return 50 * level
