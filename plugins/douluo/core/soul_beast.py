from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from douluo.core.data_types import SoulRingColor, SkillType
from douluo.utils.random_helper import RandomHelper

@dataclass
class SoulBeast:
    """魂兽类"""
    mName: str                       # 魂兽名称
    mYearLimit: int                  # 年限
    mHp: int                         # 生命值
    mAttack: int                     # 攻击力
    mDefense: int                    # 防御力
    mSpeed: int                      # 速度
    mExpReward: int                  # 经验奖励
    mGoldReward: int                 # 金币奖励
    mRingColor: SoulRingColor        # 掉落魂环颜色
    mLevel: int = 1                  # 魂兽等级
    mMaxHp: int = 0                  # 最大生命值
    mSkillName: str = ""             # 魂技名称
    mSkillDesc: str = ""             # 魂技描述
    mSkillType: SkillType = SkillType.ATTACK  # 魂技类型
    mDamageBonus: float = 1.0        # 伤害加成倍率
    
    def __post_init__(self):
        """初始化后处理"""
        if self.mMaxHp == 0:
            self.mMaxHp = self.mHp
    
    def GetYearLimitDesc(self) -> str:
        """获取年限描述
        
        Returns:
            年限描述字符串
        """
        return f"{self.mYearLimit}年"
    
    def TakeDamage(self, damage: int) -> int:
        """受到伤害
        
        Args:
            damage: 伤害值
            
        Returns:
            实际受到的伤害值
        """
        actual_damage = max(1, damage - self.mDefense // 2)
        self.mHp = max(0, self.mHp - actual_damage)
        return actual_damage
    
    def IsAlive(self) -> bool:
        """检查魂兽是否存活
        
        Returns:
            如果存活则返回True，否则返回False
        """
        return self.mHp > 0
    
    def Attack(self) -> int:
        """魂兽攻击
        
        Returns:
            攻击力
        """
        if RandomHelper.RandomPercent(10):
            print(f"{self.mName} 触发了暴击！")
            return self.mAttack * 2
        return self.mAttack
    
    def GetStatus(self) -> Dict[str, Any]:
        """获取魂兽状态
        
        Returns:
            魂兽状态字典
        """
        return {
            "名称": self.mName,
            "年限": self.mYearLimit,
            "年限描述": self.GetYearLimitDesc(),
            "生命值": self.mHp,
            "攻击力": self.mAttack,
            "防御力": self.mDefense,
            "速度": self.mSpeed,
            "经验奖励": self.mExpReward,
            "金币奖励": self.mGoldReward,
            "魂环颜色": self.mRingColor.value,
            "魂技名称": self.mSkillName,
            "魂技描述": self.mSkillDesc,
            "魂技类型": self.mSkillType.value if self.mSkillType else "攻击型"
        }
    
    def ToDict(self) -> Dict[str, Any]:
        """转换为字典格式，用于保存数据
        
        Returns:
            魂兽数据字典
        """
        return {
            "name": self.mName,
            "year_limit": self.mYearLimit,
            "hp": self.mHp,
            "attack": self.mAttack,
            "defense": self.mDefense,
            "speed": self.mSpeed,
            "exp_reward": self.mExpReward,
            "gold_reward": self.mGoldReward,
            "ring_color": self.mRingColor.name,
            "level": self.mLevel,
            "skill_name": self.mSkillName,
            "skill_desc": self.mSkillDesc,
            "skill_type": self.mSkillType.name if self.mSkillType else "ATTACK",
            "damage_bonus": self.mDamageBonus
        }
    
    @classmethod
    def FromDict(cls, data: Dict[str, Any]) -> "SoulBeast":
        """从字典创建魂兽对象
        
        Args:
            data: 魂兽数据字典
            
        Returns:
            魂兽对象
        """
        color_name = data.get("ring_color", "WHITE")
        skill_type_name = data.get("skill_type", "ATTACK")
        
        try:
            ring_color = SoulRingColor[color_name]
            skill_type = SkillType[skill_type_name]
        except KeyError:
            ring_color = SoulRingColor.WHITE
            skill_type = SkillType.ATTACK
        
        return cls(
            mName=data.get("name", "未知魂兽"),
            mYearLimit=data.get("year_limit", 10),
            mHp=data.get("hp", 100),
            mAttack=data.get("attack", 20),
            mDefense=data.get("defense", 10),
            mSpeed=data.get("speed", 15),
            mExpReward=data.get("exp_reward", 50),
            mGoldReward=data.get("gold_reward", 20),
            mRingColor=ring_color,
            mLevel=data.get("level", 1),
            mSkillName=data.get("skill_name", ""),
            mSkillDesc=data.get("skill_desc", ""),
            mSkillType=skill_type,
            mDamageBonus=data.get("damage_bonus", 1.0)
        )
    
    @classmethod
    def GenerateRandomSoulBeast(cls, player_level: int, hunt_adjustment: int = 0) -> "SoulBeast":
        """随机生成魂兽（从配置文件读取数据）
        
        Args:
            player_level: 玩家等级
            hunt_adjustment: 猎杀年限调整值（成功 +，失败 -）
            
        Returns:
            随机生成的魂兽对象
        """
        from douluo.data.soul_beast_manager import SoulBeastManager
        
        manager = SoulBeastManager()
        
        # 根据玩家等级生成魂兽年限
        base_year = player_level * 100
        # 应用猎杀调整值
        adjusted_year = base_year + hunt_adjustment
        # 随机波动 ±20%
        min_year = int(adjusted_year * 0.8)
        max_year = int(adjusted_year * 1.2)
        random_year = RandomHelper.RandomInt(max(10, min_year), max_year)
        year_limit = max(10, random_year)
        
        # 魂兽年限上限为 9999999 年
        MAX_YEAR_LIMIT = 9999999
        if year_limit > MAX_YEAR_LIMIT:
            year_limit = MAX_YEAR_LIMIT
        
        # 根据年限确定魂兽颜色
        ring_color = manager.GetColorByYearLimit(year_limit)
        
        # 获取该颜色的随机魂兽
        beast_data = manager.GetRandomBeast(ring_color)
        
        if not beast_data:
            return cls(
                mName="未知魂兽",
                mYearLimit=year_limit,
                mHp=100,
                mAttack=20,
                mDefense=10,
                mSpeed=15,
                mExpReward=50,
                mGoldReward=20,
                mRingColor=ring_color,
                mLevel=1
            )
        
        # 获取魂兽属性加成
        damage_bonus = beast_data.get("damage_bonus", 1.0)
        hp_multiplier = beast_data.get("hp_multiplier", 1.0)
        attack_multiplier = beast_data.get("attack_multiplier", 1.0)
        defense_multiplier = beast_data.get("defense_multiplier", 1.0)
        speed_multiplier = beast_data.get("speed_multiplier", 1.0)
        
        # 基础属性（与玩家属性匹配）
        base_hp = 10
        base_attack = 2
        base_defense = 1
        base_speed = 5
        
        # 使用管理器计算属性（传入年限而非等级）
        hp = manager.CalculateBeastHp(base_hp, ring_color, hp_multiplier, year_limit)
        attack = manager.CalculateBeastAttack(base_attack, ring_color, attack_multiplier, year_limit)
        defense = manager.CalculateBeastDefense(base_defense, ring_color, defense_multiplier, year_limit)
        speed = manager.CalculateBeastSpeed(base_speed, ring_color, speed_multiplier, year_limit)
        exp_reward = manager.CalculateExpReward(ring_color, year_limit, 1)
        gold_reward = manager.CalculateGoldReward(ring_color, year_limit, 1)
        
        # 获取魂技信息
        skill_name = beast_data.get("skill_name", "基础攻击")
        skill_desc = beast_data.get("skill_desc", "造成伤害")
        skill_type_str = beast_data.get("skill_type", "ATTACK")
        
        try:
            skill_type = SkillType[skill_type_str]
        except KeyError:
            skill_type = SkillType.ATTACK
        
        return cls(
            mName=beast_data.get("name", "未知魂兽"),
            mYearLimit=year_limit,
            mHp=hp,
            mAttack=attack,
            mDefense=defense,
            mSpeed=speed,
            mExpReward=exp_reward,
            mGoldReward=gold_reward,
            mRingColor=ring_color,
            mLevel=1,
            mSkillName=skill_name,
            mSkillDesc=skill_desc,
            mSkillType=skill_type,
            mDamageBonus=damage_bonus
        )
