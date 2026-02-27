from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from douluo.core.data_types import SkillType

@dataclass
class SoulSkill:
    """魂技类"""
    mName: str                       # 魂技名称
    mDesc: str                       # 魂技描述
    mDamage: int                     # 魂技伤害（基于基础攻击力计算）
    mMpCost: int                     # 魂力消耗
    mType: SkillType                 # 魂技类型
    mLevel: int = 1                  # 魂技等级
    mCooldown: int = 0               # 冷却时间（回合）
    mCurrentCooldown: int = 0        # 当前冷却时间
    mDamageMultiplier: float = 1.0   # 伤害倍率（来自魂环）
    
    def LevelUp(self) -> None:
        """魂技升级
        
        魂技升级后增加伤害倍率
        """
        self.mLevel += 1
        self.mDamageMultiplier *= 1.1
        if self.mMpCost > 5:
            self.mMpCost = max(5, int(self.mMpCost * 0.95))
        
        print(f"魂技 {self.mName} 升级了！现在是{self.mLevel}级！伤害倍率：{self.mDamageMultiplier:.1f}x")
    
    def CalculateDamage(self, base_attack: int) -> int:
        """计算魂技实际伤害
        
        Args:
            base_attack: 基础攻击力
            
        Returns:
            魂技伤害值
        """
        self.mDamage = int(base_attack * self.mDamageMultiplier)
        return self.mDamage
    
    def IsAvailable(self) -> bool:
        """检查魂技是否可用
        
        Returns:
            如果魂技可用则返回True，否则返回False
        """
        return self.mCurrentCooldown <= 0
    
    def Use(self, base_attack: int = 0) -> int:
        """使用魂技
        
        Args:
            base_attack: 基础攻击力（用于计算伤害）
            
        Returns:
            魂技伤害值，如果魂技不可用则返回0
        """
        if not self.IsAvailable():
            print(f"魂技 {self.mName} 正在冷却中！")
            return 0
        
        self.mCurrentCooldown = self.mCooldown
        
        damage = self.CalculateDamage(base_attack) if base_attack > 0 else self.mDamage
        print(f"使用魂技：{self.mName}，造成{damage}点伤害！")
        return damage
    
    def ReduceCooldown(self) -> None:
        """减少冷却时间
        
        每回合结束时调用，减少魂技的冷却时间
        """
        if self.mCurrentCooldown > 0:
            self.mCurrentCooldown -= 1
    
    def GetStatus(self) -> Dict[str, Any]:
        """获取魂技状态
        
        Returns:
            魂技状态字典
        """
        return {
            "名称": self.mName,
            "描述": self.mDesc,
            "伤害倍率": f"{self.mDamageMultiplier:.1f}x",
            "魂力消耗": self.mMpCost,
            "类型": self.mType.value,
            "等级": self.mLevel,
            "冷却时间": self.mCooldown,
            "当前冷却": self.mCurrentCooldown,
            "可用": self.IsAvailable()
        }
    
    def ToDict(self) -> Dict[str, Any]:
        """转换为字典格式，用于保存数据
        
        Returns:
            魂技数据字典
        """
        return {
            "name": self.mName,
            "desc": self.mDesc,
            "damage": self.mDamage,
            "mp_cost": self.mMpCost,
            "type": self.mType.name,
            "level": self.mLevel,
            "cooldown": self.mCooldown,
            "current_cooldown": self.mCurrentCooldown,
            "damage_multiplier": self.mDamageMultiplier
        }
    
    @classmethod
    def FromDict(cls, data: Dict[str, Any]) -> "SoulSkill":
        """从字典创建魂技对象
        
        Args:
            data: 魂技数据字典
            
        Returns:
            魂技对象
        """
        type_name = data.get("type", "ATTACK")
        
        try:
            skill_type = SkillType[type_name]
        except KeyError:
            skill_type = SkillType.ATTACK
        
        return cls(
            mName=data.get("name", "未知魂技"),
            mDesc=data.get("desc", ""),
            mDamage=data.get("damage", 0),
            mMpCost=data.get("mp_cost", 0),
            mType=skill_type,
            mLevel=data.get("level", 1),
            mCooldown=data.get("cooldown", 0),
            mCurrentCooldown=data.get("current_cooldown", 0),
            mDamageMultiplier=data.get("damage_multiplier", 1.0)
        )
