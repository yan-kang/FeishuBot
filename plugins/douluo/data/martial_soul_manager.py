#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
武魂数据管理器
负责从配置文件加载和管理武魂数据
"""

import json
import os
from typing import Dict, Any, Optional, List
from douluo.core.data_types import MartialSoulType, MartialSoulQuality


class MartialSoulManager:
    """武魂数据管理器
    
    从 JSON 配置文件加载武魂数据，提供随机选择等功能
    """
    
    def __init__(self):
        """初始化武魂数据管理器"""
        self.mSoulData = {}
        # 数据文件在当前文件的同一目录下（douluo/data/martial_souls.json）
        self.mFilePath = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "martial_souls.json"
        )
        self.LoadData()
    
    def LoadData(self) -> bool:
        """加载武魂数据
        
        Returns:
            加载是否成功
        """
        try:
            if os.path.exists(self.mFilePath):
                with open(self.mFilePath, 'r', encoding='utf-8') as f:
                    self.mSoulData = json.load(f)
                print(f"[武魂数据] 加载成功：{len(self.mSoulData.get('martial_souls', {}))} 种类型")
                return True
            else:
                print(f"[警告] 武魂数据文件不存在：{self.mFilePath}")
                return False
        except Exception as e:
            print(f"[错误] 加载武魂数据失败：{e}")
            return False
    
    def GetAllSoulTypes(self) -> List[str]:
        """获取所有武魂类型
        
        Returns:
            武魂类型列表
        """
        return list(self.mSoulData.get("martial_souls", {}).keys())
    
    def GetSoulsByType(self, soul_type: str) -> List[Dict[str, Any]]:
        """根据类型获取武魂列表
        
        Args:
            soul_type: 武魂类型 (weapon/beast/plant/body/food)
            
        Returns:
            武魂数据列表
        """
        souls = self.mSoulData.get("martial_souls", {}).get(soul_type, {})
        return souls.get("souls", [])
    
    def GetRandomSoul(self, soul_type: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """随机获取一个武魂
        
        Args:
            soul_type: 可选，指定武魂类型
            
        Returns:
            武魂数据字典（包含 type 字段），如果未找到则返回 None
        """
        import random
        
        if soul_type:
            souls = self.GetSoulsByType(soul_type)
            if souls:
                soul = random.choice(souls)
                # 添加 type 字段到武魂数据中
                soul_copy = soul.copy()
                soul_copy["type"] = self.mSoulData.get("martial_souls", {}).get(soul_type, {}).get("type", "WEAPON")
                return soul_copy
            return None
        
        # 随机选择类型
        all_types = self.GetAllSoulTypes()
        if not all_types:
            return None
        
        random_type = random.choice(all_types)
        souls = self.GetSoulsByType(random_type)
        
        if souls:
            soul = random.choice(souls)
            # 添加 type 字段到武魂数据中
            soul_copy = soul.copy()
            soul_copy["type"] = self.mSoulData.get("martial_souls", {}).get(random_type, {}).get("type", "WEAPON")
            return soul_copy
        return None
    
    def GetSoulByName(self, name: str) -> Optional[Dict[str, Any]]:
        """根据名称获取武魂
        
        Args:
            name: 武魂名称
            
        Returns:
            武魂数据字典，如果未找到则返回 None
        """
        for type_key, type_data in self.mSoulData.get("martial_souls", {}).items():
            for soul in type_data.get("souls", []):
                if soul.get("name") == name:
                    return soul
        return None
    
    def GetQualityWeight(self, quality: str) -> int:
        """获取品质权重（用于概率选择）
        
        Args:
            quality: 品质名称
            
        Returns:
            权重值，数值越高概率越高
        """
        quality_weights = {
            "COMMON": 50,      # 普通 50%
            "EXCELLENT": 25,   # 优秀 25%
            "RARE": 15,        # 稀有 15%
            "EPIC": 7,         # 史诗 7%
            "LEGENDARY": 2.5,  # 传说 2.5%
            "DIVINE": 0.5      # 神级 0.5%
        }
        return quality_weights.get(quality, 50)
    
    def GetRandomSoulWithQuality(self) -> Optional[Dict[str, Any]]:
        """随机获取一个武魂（带品质概率）
        
        Returns:
            武魂数据字典（包含 type 字段）
        """
        import random
        
        # 先随机品质
        qualities = ["COMMON", "EXCELLENT", "RARE", "EPIC", "LEGENDARY", "DIVINE"]
        weights = [self.GetQualityWeight(q) for q in qualities]
        
        selected_quality = random.choices(qualities, weights=weights, k=1)[0]
        
        # 从该品质中随机选择武魂（带 type 信息）
        all_souls = []
        martial_souls = self.mSoulData.get("martial_souls", {})
        
        for type_key, type_data in martial_souls.items():
            type_value = type_data.get("type", "WEAPON")
            for soul in type_data.get("souls", []):
                if soul.get("quality") == selected_quality:
                    # 复制武魂数据并添加 type 字段
                    soul_copy = soul.copy()
                    soul_copy["type"] = type_value
                    all_souls.append(soul_copy)
        
        if all_souls:
            return random.choice(all_souls)
        
        # 如果该品质没有武魂，返回任意武魂
        return self.GetRandomSoul()
    
    def GetTypeEnum(self, type_str: str) -> MartialSoulType:
        """将字符串类型转换为枚举
        
        Args:
            type_str: 类型字符串
            
        Returns:
            MartialSoulType 枚举
        """
        type_mapping = {
            "WEAPON": MartialSoulType.WEAPON,
            "BEAST": MartialSoulType.BEAST,
            "PLANT": MartialSoulType.PLANT,
            "BODY": MartialSoulType.BODY
        }
        return type_mapping.get(type_str, MartialSoulType.WEAPON)
    
    def GetQualityEnum(self, quality_str: str) -> MartialSoulQuality:
        """将字符串品质转换为枚举
        
        Args:
            quality_str: 品质字符串
            
        Returns:
            MartialSoulQuality 枚举
        """
        quality_mapping = {
            "COMMON": MartialSoulQuality.COMMON,
            "EXCELLENT": MartialSoulQuality.EXCELLENT,
            "RARE": MartialSoulQuality.RARE,
            "EPIC": MartialSoulQuality.EPIC,
            "LEGENDARY": MartialSoulQuality.LEGENDARY,
            "DIVINE": MartialSoulQuality.DIVINE
        }
        return quality_mapping.get(quality_str, MartialSoulQuality.COMMON)


# 单例实例
_soul_manager_instance = None


def GetSoulManager() -> MartialSoulManager:
    """获取武魂管理器单例
    
    Returns:
        MartialSoulManager 实例
    """
    global _soul_manager_instance
    if _soul_manager_instance is None:
        _soul_manager_instance = MartialSoulManager()
    return _soul_manager_instance
