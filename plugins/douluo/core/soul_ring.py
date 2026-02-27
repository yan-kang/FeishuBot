from dataclasses import dataclass, field
from typing import Dict, Any, Optional, TYPE_CHECKING
from douluo.core.data_types import SoulRingColor, SkillType

if TYPE_CHECKING:
    from douluo.core.soul_beast import SoulBeast

@dataclass
class SoulRing:
    """魂环类"""
    mName: str                       # 魂环名称
    mColor: SoulRingColor            # 魂环颜色
    mYearLimit: int                  # 年限
    mLevel: int = 1                  # 魂环等级
    mSkillName: str = ""             # 魂技名称
    mSkillDesc: str = ""             # 魂技描述
    mSkillDamage: int = 0            # 魂技伤害（基于基础攻击力计算）
    mMpCost: int = 0                 # 魂力消耗
    mSkillType: Optional[SkillType] = None  # 魂技类型
    mSourceBeast: str = ""           # 来源魂兽名称
    mDamageBonus: float = 1.0        # 伤害加成倍率（来自魂兽）
    mDamageMultiplier: float = 1.0   # 伤害倍率（颜色×年限）
    
    def __post_init__(self):
        """初始化后处理
        
        根据魂环年限和颜色初始化魂技属性
        """
        # 计算伤害倍率和魂力消耗
        self.CalculateSkillStats()
        
        # 如果没有设置魂技名称，使用默认值
        if not self.mSkillName:
            self.SetDefaultSkill()
    
    def CalculateSkillStats(self) -> None:
        """计算魂技属性（基于基础攻击力×倍率）"""
        # 颜色倍率（每升一级颜色，伤害翻倍）
        color_multiplier = {
            SoulRingColor.WHITE: 1.0,
            SoulRingColor.YELLOW: 1.20,
            SoulRingColor.PURPLE: 1.40,
            SoulRingColor.BLACK: 1.80,
            SoulRingColor.RED: 2.6,
            SoulRingColor.ORANGE: 4.2,
            SoulRingColor.GOLD: 7.4
        }
        
        if self.mYearLimit < 100:
            year_multiplier = self.mYearLimit / 10.0
        elif self.mYearLimit < 1000:
            year_multiplier = self.mYearLimit / 100.0 + 10
        elif self.mYearLimit < 10000:
            year_multiplier = self.mYearLimit / 1000.0 + 20
        elif self.mYearLimit < 100000:
            year_multiplier = self.mYearLimit / 10000.0 + 30
        elif self.mYearLimit < 1000000:
            year_multiplier = self.mYearLimit / 100000.0 + 40
        else:
            year_multiplier = self.mYearLimit / 1000000.0 + 50
        print(year_multiplier)
        # 计算总伤害倍率
        self.mDamageMultiplier = color_multiplier.get(self.mColor, 1.0) * year_multiplier * self.mDamageBonus
        
        # 魂力消耗（基础值 × 年限倍率的平方根）
        base_mp_cost = {
            SoulRingColor.WHITE: 5,
            SoulRingColor.YELLOW: 10,
            SoulRingColor.PURPLE: 20,
            SoulRingColor.BLACK: 40,
            SoulRingColor.RED: 80,
            SoulRingColor.ORANGE: 150,
            SoulRingColor.GOLD: 300
        }
        base_mp = base_mp_cost.get(self.mColor, 5)
        year_factor = max(1.0, year_multiplier ** 0.3)
        self.mMpCost = int(base_mp * year_factor)
    
    def CalculateDamage(self, base_attack: int) -> int:
        """计算魂技实际伤害
        
        Args:
            base_attack: 基础攻击力
            
        Returns:
            魂技伤害值
        """
        damage = int(base_attack * self.mDamageMultiplier)
        return damage
    
    def SetDefaultSkill(self) -> None:
        """设置默认魂技（后备方案）
        
        当魂环没有从魂兽继承魂技时使用
        """
        color_skills = {
            SoulRingColor.WHITE: {
                "name": "缠绕",
                "desc": "用魂力缠绕敌人，造成伤害",
                "type": SkillType.CONTROL
            },
            SoulRingColor.YELLOW: {
                "name": "强化攻击",
                "desc": "强化魂力进行攻击",
                "type": SkillType.ATTACK
            },
            SoulRingColor.PURPLE: {
                "name": "魂力冲击",
                "desc": "释放魂力冲击敌人",
                "type": SkillType.ATTACK
            },
            SoulRingColor.BLACK: {
                "name": "魂技爆发",
                "desc": "爆发魂力造成大量伤害",
                "type": SkillType.ATTACK
            },
            SoulRingColor.RED: {
                "name": "魂技奥义",
                "desc": "释放奥义级魂技",
                "type": SkillType.ATTACK
            },
            SoulRingColor.ORANGE: {
                "name": "凶兽之力",
                "desc": "释放凶兽之力",
                "type": SkillType.ATTACK
            },
            SoulRingColor.GOLD: {
                "name": "神级魂技",
                "desc": "释放神级魂技",
                "type": SkillType.ATTACK
            }
        }
        
        skill_info = color_skills.get(self.mColor, {
            "name": "基础攻击",
            "desc": "造成伤害",
            "type": SkillType.ATTACK
        })
        
        self.mSkillName = skill_info["name"]
        self.mSkillDesc = f"{skill_info['desc']}，伤害倍率{self.mDamageMultiplier:.1f}x"
        self.mSkillType = skill_info["type"]
    
    @classmethod
    def FromSoulBeast(cls, beast: "SoulBeast") -> "SoulRing":
        """从魂兽创建魂环
        
        Args:
            beast: 魂兽对象
            
        Returns:
            魂环对象
        """
        ring = cls(
            mName=f"{beast.mName}魂环",
            mColor=beast.mRingColor,
            mYearLimit=beast.mYearLimit,
            mSkillName=beast.mSkillName,
            mSkillDesc=beast.mSkillDesc,
            mSkillType=beast.mSkillType,
            mSourceBeast=beast.mName,
            mDamageBonus=beast.mDamageBonus
        )
        
        # 更新魂技描述，显示伤害倍率而非固定伤害值
        ring.mSkillDesc = f"{beast.mSkillDesc}，伤害倍率{ring.mDamageMultiplier:.1f}x"
        
        return ring
    
    def LevelUp(self) -> None:
        """魂环升级
        
        魂环升级后增加魂技伤害和减少魂力消耗
        """
        self.mLevel += 1
        
        # 升级属性加成（百分比提升）
        self.mDamageMultiplier *= 1.1  # 伤害倍率提升10%
        if self.mMpCost > 5:
            self.mMpCost = max(5, int(self.mMpCost * 0.95))  # 魂力消耗减少5%
        
        print(f"魂环 {self.mName} 升级了！现在是{self.mLevel}级！")
    
    def GetYearLimitDesc(self) -> str:
        """获取年限描述
        
        Returns:
            年限描述字符串
        """
        return f"{self.mYearLimit}年"
    
    def GetStatus(self) -> Dict[str, Any]:
        """获取魂环状态
        
        Returns:
            魂环状态字典
        """
        return {
            "名称": self.mName,
            "颜色": self.mColor.value,
            "年限": self.mYearLimit,
            "年限描述": self.GetYearLimitDesc(),
            "等级": self.mLevel,
            "魂技名称": self.mSkillName,
            "魂技描述": self.mSkillDesc,
            "魂技伤害": self.mSkillDamage,
            "魂力消耗": self.mMpCost,
            "魂技类型": self.mSkillType.value if self.mSkillType else "未知",
            "来源魂兽": self.mSourceBeast
        }
    
    def ToDict(self) -> Dict[str, Any]:
        """转换为字典格式，用于保存数据
        
        Returns:
            魂环数据字典
        """
        return {
            "name": self.mName,
            "color": self.mColor.name,
            "year_limit": self.mYearLimit,
            "level": self.mLevel,
            "skill_name": self.mSkillName,
            "skill_desc": self.mSkillDesc,
            "skill_damage": self.mSkillDamage,
            "mp_cost": self.mMpCost,
            "skill_type": self.mSkillType.name if self.mSkillType else "ATTACK",
            "source_beast": self.mSourceBeast,
            "damage_bonus": self.mDamageBonus
        }
    
    @classmethod
    def FromDict(cls, data: Dict[str, Any]) -> "SoulRing":
        """从字典创建魂环对象
        
        Args:
            data: 魂环数据字典
            
        Returns:
            魂环对象
        """
        color_name = data.get("color", "WHITE")
        skill_type_name = data.get("skill_type", "ATTACK")
        
        try:
            ring_color = SoulRingColor[color_name]
            skill_type = SkillType[skill_type_name]
        except KeyError:
            ring_color = SoulRingColor.WHITE
            skill_type = SkillType.ATTACK
        
        return cls(
            mName=data.get("name", "未知魂环"),
            mColor=ring_color,
            mYearLimit=data.get("year_limit", 10),
            mLevel=data.get("level", 1),
            mSkillName=data.get("skill_name", ""),
            mSkillDesc=data.get("skill_desc", ""),
            mSkillDamage=data.get("skill_damage", 0),
            mMpCost=data.get("mp_cost", 0),
            mSkillType=skill_type,
            mSourceBeast=data.get("source_beast", ""),
            mDamageBonus=data.get("damage_bonus", 1.0)
        )
