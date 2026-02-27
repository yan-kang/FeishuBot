#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
传灵塔系统 - 爬塔模式
挑战层数越多，魂环年限提升越多
"""

import json
import os
import random
import math
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Tuple
from douluo.core.player import Player
from douluo.core.soul_ring import SoulRing
from douluo.core.soul_skill import SoulSkill
from douluo.core.data_types import SoulRingColor


class SpiritTowerSystem:
    """传灵塔系统类"""
    
    def __init__(self, player: Player):
        """初始化传灵塔系统
        
        Args:
            player: 玩家对象
        """
        self.mPlayer = player
        self.mTowerData = {}
        self.mFilePath = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "data",
            "spirit_tower.json"
        )
        self.LoadData()
    
    def LoadData(self) -> bool:
        """加载传灵塔数据
        
        Returns:
            加载是否成功
        """
        try:
            if os.path.exists(self.mFilePath):
                with open(self.mFilePath, 'r', encoding='utf-8') as f:
                    self.mTowerData = json.load(f)
                return True
            else:
                print(f"[警告] 传灵塔数据文件不存在：{self.mFilePath}")
                return False
        except Exception as e:
            print(f"[错误] 加载传灵塔数据失败：{e}")
            return False
    
    def HasTowerToken(self) -> bool:
        """检查是否有传灵塔令牌
        
        Returns:
            是否有令牌
        """
        for item in self.mPlayer.mInventory.values():
            if "传灵塔令牌" in item.mName and item.mCount > 0:
                return True
        return False
    
    def ConsumeTowerToken(self) -> bool:
        """消耗一个传灵塔令牌
        
        Returns:
            是否成功消耗
        """
        for item_id, item in list(self.mPlayer.mInventory.items()):
            if "传灵塔令牌" in item.mName and item.mCount > 0:
                item.mCount -= 1
                if item.mCount <= 0:
                    del self.mPlayer.mInventory[item_id]
                return True
        return False
    
    def CanChallengeToday(self) -> Tuple[bool, int]:
        """检查今日是否还可以挑战
        
        Returns:
            (是否可以挑战，剩余次数 - 始终返回 True 和 999)
        """
        # 不限制挑战次数，只要有令牌就可以挑战
        return True, 999
    
    def GetMaxFloorForRing(self, ring_year: int) -> int:
        """根据魂环年限获取可挑战的最高层数
        
        设计目标（主公钦定）:
        - 千年魂环平均消耗 10 枚令牌可升级到万年（1000→10000，+9000 年）
        - 万年魂环平均消耗 10 枚令牌可升级到 10 万年（10000→100000，+90000 年）
        - 10 万年魂环平均消耗 10 枚令牌可升级到百万年（100000→1000000，+900000 年）
        
        核心思路:
        - 每层奖励 = 当前年限 × 10%
        - 需要成功约 24 层完成 10 倍提升（1.1^24 ≈ 9.85）
        - 平均每次挑战成功 2-3 层，因此 10 次挑战可完成升级
        - 所以层数限制要足够高，让每次挑战能成功 2-3 层
        
        Args:
            ring_year: 当前魂环年限
            
        Returns:
            可挑战的最高层数
        """
        if ring_year < 10000:
            # 千年魂环（1000-9999 年）→ 最高 10 层
            # 每层 +100 年，成功 10 层 = +1000 年，10 次挑战约 +9000-10000 年
            return 10
        elif ring_year < 100000:
            # 万年魂环（10000-99999 年）→ 最高 20 层
            # 每层 +1000 年，成功 20 层 = +20000 年，10 次挑战约 +90000-100000 年
            return 20
        elif ring_year < 1000000:
            # 10 万年魂环（100000-999999 年）→ 最高 30 层
            # 每层 +10000 年，成功 30 层 = +300000 年，10 次挑战约 +900000-1000000 年
            return 30
        else:
            # 百万年魂环（1000000+ 年）→ 最高 40 层（终极挑战）
            return 40
    
    def GetChallengeSuccessRate(self, floor: int, player_level: int, ring_year: int) -> float:
        """计算挑战成功率
        
        设计思路:
        - 基础成功率 75%（保证平均每次能成功 2-3 层）
        - 每层递减 3%（适度增加紧张感）
        - 不随年限变化（年限通过限制层数来控制节奏）
        
        Args:
            floor: 当前层数
            player_level: 玩家等级
            ring_year: 当前魂环年限
            
        Returns:
            成功率 (0.0-1.0)
        """
        # 基础成功率 75%
        base_rate = 0.75
        
        # 每层递减 3%（鼓励见好就收）
        floor_penalty = (floor - 1) * 0.03
        
        # 最终成功率
        success_rate = base_rate - floor_penalty
        
        # 限制在 15%-90% 之间
        success_rate = max(0.15, min(0.90, success_rate))
        
        return success_rate
    
    def CalculateYearReward(self, floor: int, current_year: int) -> int:
        """计算年限奖励
        
        设计原则：
        - 每层奖励 = 当前年限 × 10%
        - 这样平均成功 24 层左右可完成 10 倍提升（1.1^24 ≈ 9.85）
        - 配合 80% 基础成功率，平均每次挑战成功 2-3 层
        - 因此平均消耗 8-12 枚令牌完成一个大境界
        
        Args:
            floor: 当前层数
            current_year: 当前魂环年限（挑战前的年限）
            
        Returns:
            增加的年限
        """
        # 基础奖励：当前年限的 10%
        # 千年 (1000): 每层 +100 年
        # 万年 (10000): 每层 +1000 年
        # 10 万年 (100000): 每层 +10000 年
        base_percent = 0.10
        year_increase = int(current_year * base_percent)
        
        # 最小奖励保证（避免千年以下魂环奖励太低）
        min_increase = 100
        year_increase = max(min_increase, year_increase)
        
        # 里程碑层数奖励额外加成（增加爽感）
        milestone_floors = [10, 20, 30, 50, 70, 100]
        if floor in milestone_floors:
            # 里程碑层数奖励 +50%
            year_increase = int(year_increase * 1.5)
        
        return year_increase
    
    def Challenge(self, target_ring_index: int, max_floors: int) -> Dict[str, Any]:
        """挑战传灵塔
        
        Args:
            target_ring_index: 目标魂环索引
            max_floors: 最大挑战层数（会被魂环年限限制）
            
        Returns:
            挑战结果字典
        """
        # 检查令牌
        if not self.HasTowerToken():
            return {"success": False, "error": "缺少传灵塔令牌！"}
        
        # 检查魂环
        if target_ring_index < 0 or target_ring_index >= len(self.mPlayer.mSoulRings):
            return {"success": False, "error": "无效的魂环！"}
        
        target_ring = self.mPlayer.mSoulRings[target_ring_index]
        
        # 根据魂环年限获取可挑战的最高层数
        max_floor_allowed = self.GetMaxFloorForRing(target_ring.mYearLimit)
        
        # 实际挑战层数取玩家设定和年限限制的较小值
        actual_max_floors = min(max_floors, max_floor_allowed)
        
        # 消耗令牌
        self.ConsumeTowerToken()
        
        # 记录挑战前的魂技倍率
        skill_damage_before = 0.0
        ring_index = target_ring_index
        if ring_index < len(self.mPlayer.mSoulSkills):
            skill = self.mPlayer.mSoulSkills[ring_index]
            skill_damage_before = skill.mDamageMultiplier
        
        # 开始挑战
        current_floor = 1
        highest_floor = 0
        total_year_increase = 0
        
        challenge_log = []
        
        # 添加层数限制提示
        if max_floors > max_floor_allowed:
            challenge_log.append({
                "type": "limit_notice",
                "message": f"魂环年限限制，最高只能挑战第{max_floor_allowed}层",
                "ring_year": target_ring.mYearLimit,
                "max_allowed": max_floor_allowed
            })
        
        while current_floor <= actual_max_floors:
            # 计算成功率（传入魂环年限）
            success_rate = self.GetChallengeSuccessRate(current_floor, self.mPlayer.mLevel, target_ring.mYearLimit)
            
            # 随机判定
            roll = random.random()
            success = roll < success_rate
            
            if success:
                # 挑战成功
                # 传入当前年限（增加前），计算基于当前年限 10% 的奖励
                year_increase = self.CalculateYearReward(current_floor, target_ring.mYearLimit)
                
                # 检查是否超过上限
                max_year = self.mTowerData.get("limits", {}).get("max_year_limit", 9999999)
                if target_ring.mYearLimit + year_increase > max_year:
                    year_increase = max_year - target_ring.mYearLimit
                
                # 记录增加前的年限（用于日志）
                year_before = target_ring.mYearLimit
                
                target_ring.mYearLimit += year_increase
                total_year_increase += year_increase
                
                # 更新魂环的魂技伤害倍率和魂力消耗
                self.UpdateRingSkills(target_ring)
                
                challenge_log.append({
                    "floor": current_floor,
                    "success": True,
                    "year_increase": year_increase,
                    "new_year": target_ring.mYearLimit,
                    "year_before": year_before
                })
                
                highest_floor = current_floor
                current_floor += 1
            else:
                # 挑战失败
                challenge_log.append({
                    "floor": current_floor,
                    "success": False,
                    "success_rate": success_rate
                })
                break
        
        # 记录挑战后的魂技倍率
        skill_damage_after = 0.0
        if ring_index < len(self.mPlayer.mSoulSkills):
            skill = self.mPlayer.mSoulSkills[ring_index]
            skill_damage_after = skill.mDamageMultiplier
        
        return {
            "success": True,
            "ring_name": target_ring.mName,
            "old_year": target_ring.mYearLimit - total_year_increase,
            "new_year": target_ring.mYearLimit,
            "total_increase": total_year_increase,
            "highest_floor": highest_floor,
            "challenge_log": challenge_log,
            "skill_damage_before": skill_damage_before,
            "skill_damage_after": skill_damage_after
        }
    
    def UpdateRingSkills(self, ring: SoulRing) -> None:
        """更新魂环对应的魂技伤害倍率和魂力消耗
        
        使用与获取魂环时相同的计算方式
        
        Args:
            ring: 魂环对象
        """
        from douluo.data.soul_beast_manager import SoulBeastManager
        
        # 根据新的年限重新计算魂环颜色
        beast_manager = SoulBeastManager()
        new_color = beast_manager.GetColorByYearLimit(ring.mYearLimit)
        
        # 如果颜色变化，更新颜色
        if ring.mColor != new_color:
            print(f"魂环颜色提升：{ring.mColor.value} → {new_color.value}")
            ring.mColor = new_color
        
        # 调用魂环的 CalculateSkillStats 方法重新计算伤害倍率和魂力消耗
        ring.CalculateSkillStats()
        
        # 更新对应的魂技（假设魂技索引与魂环对应）
        ring_index = self.mPlayer.mSoulRings.index(ring)
        if ring_index < len(self.mPlayer.mSoulSkills):
            skill = self.mPlayer.mSoulSkills[ring_index]
            # 更新伤害倍率
            skill.mDamageMultiplier = ring.mDamageMultiplier
            # 更新魂力消耗
            skill.mMpCost = ring.mMpCost
            # 更新魂技描述
            skill.mSkillDesc = f"{skill.mDesc}，伤害倍率{ring.mDamageMultiplier:.1f}x，魂力消耗{ring.mMpCost}"
    
    def GetTowerStatus(self) -> Dict[str, Any]:
        """获取传灵塔状态
        
        Returns:
            状态字典
        """
        return {
            "has_token": self.HasTowerToken(),
            "soul_rings_count": len(self.mPlayer.mSoulRings)
        }
