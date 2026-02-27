from dataclasses import dataclass, field
from typing import List, Dict, Any
from douluo.core.data_types import MartialSoulType, MartialSoulQuality

@dataclass
class MartialSoul:
    """武魂类"""
    mName: str                           # 武魂名称
    mType: MartialSoulType               # 武魂类型
    mQuality: MartialSoulQuality         # 武魂品质
    mLevel: int = 1                      # 武魂等级
    mBonusAttrs: List[int] = field(default_factory=list)  # 属性加成
    
    def __post_init__(self):
        """初始化后处理
        
        根据武魂品质和类型初始化属性加成
        """
        if not self.mBonusAttrs:
            self.InitBonusAttrs()
    
    def GetTypeBonusMultiplier(self) -> Dict[str, float]:
        """获取武魂类型加成倍率
        
        不同武魂类型有不同的属性倾向：
        - 器武魂：攻击力和暴击伤害加成高
        - 兽武魂：生命值和攻击力加成高
        - 植物武魂：魂力值和控制能力加成高
        - 本体武魂：全面均衡，特殊能力加成高
        
        Returns:
            属性加成倍率字典
        """
        type_multipliers = {
            MartialSoulType.WEAPON: {
                "hp": 0.8,
                "mp": 1.0,
                "attack": 1.5,
                "defense": 0.9,
                "speed": 1.1,
                "crit_rate": 1.2,
                "crit_damage": 1.5
            },
            MartialSoulType.BEAST: {
                "hp": 1.5,
                "mp": 0.9,
                "attack": 1.3,
                "defense": 1.2,
                "speed": 1.0,
                "crit_rate": 1.0,
                "crit_damage": 1.1
            },
            MartialSoulType.PLANT: {
                "hp": 1.0,
                "mp": 1.5,
                "attack": 0.9,
                "defense": 1.1,
                "speed": 0.8,
                "crit_rate": 0.9,
                "crit_damage": 1.0
            },
            MartialSoulType.BODY: {
                "hp": 1.2,
                "mp": 1.2,
                "attack": 1.1,
                "defense": 1.1,
                "speed": 1.2,
                "crit_rate": 1.3,
                "crit_damage": 1.2
            }
        }
        return type_multipliers.get(self.mType, type_multipliers[MartialSoulType.WEAPON])
    
    def InitBonusAttrs(self) -> None:
        """初始化属性加成
        
        根据武魂品质和类型设置初始属性加成
        属性加成顺序：生命值、魂力值、攻击力、防御力、速度、暴击率、暴击伤害
        """
        quality_bonus = {
            MartialSoulQuality.COMMON: 1,
            MartialSoulQuality.EXCELLENT: 2,
            MartialSoulQuality.RARE: 3,
            MartialSoulQuality.EPIC: 4,
            MartialSoulQuality.LEGENDARY: 5,
            MartialSoulQuality.DIVINE: 6
        }
        
        base_bonus = quality_bonus.get(self.mQuality, 1)
        type_mult = self.GetTypeBonusMultiplier()
        
        self.mBonusAttrs = [
            int(base_bonus * 10 * type_mult["hp"]),           # 生命值加成
            int(base_bonus * 5 * type_mult["mp"]),            # 魂力值加成
            int(base_bonus * 3 * type_mult["attack"]),        # 攻击力加成
            int(base_bonus * 2 * type_mult["defense"]),       # 防御力加成
            int(base_bonus * type_mult["speed"]),             # 速度加成
            int(base_bonus * type_mult["crit_rate"]),         # 暴击率加成（百分比）
            int(base_bonus * 5 * type_mult["crit_damage"])    # 暴击伤害加成（百分比）
        ]
    
    def LevelUp(self) -> None:
        """武魂升级
        
        武魂升级后增加属性加成
        """
        self.mLevel += 1
        
        type_mult = self.GetTypeBonusMultiplier()
        
        self.mBonusAttrs[0] += int(5 * type_mult["hp"])
        self.mBonusAttrs[1] += int(3 * type_mult["mp"])
        self.mBonusAttrs[2] += int(2 * type_mult["attack"])
        self.mBonusAttrs[3] += int(1 * type_mult["defense"])
        self.mBonusAttrs[4] += int(1 * type_mult["speed"])
        self.mBonusAttrs[5] += int(1 * type_mult["crit_rate"])
        self.mBonusAttrs[6] += int(2 * type_mult["crit_damage"])
        
        print(f"武魂 {self.mName} 升级了！现在是{self.mLevel}级！")
    
    def GetBonusHp(self) -> int:
        """获取生命值加成
        
        Returns:
            生命值加成值
        """
        return self.mBonusAttrs[0] if len(self.mBonusAttrs) > 0 else 0
    
    def GetBonusMp(self) -> int:
        """获取魂力值加成
        
        Returns:
            魂力值加成值
        """
        return self.mBonusAttrs[1] if len(self.mBonusAttrs) > 1 else 0
    
    def GetBonusAttack(self) -> int:
        """获取攻击力加成
        
        Returns:
            攻击力加成值
        """
        return self.mBonusAttrs[2] if len(self.mBonusAttrs) > 2 else 0
    
    def GetBonusDefense(self) -> int:
        """获取防御力加成
        
        Returns:
            防御力加成值
        """
        return self.mBonusAttrs[3] if len(self.mBonusAttrs) > 3 else 0
    
    def GetBonusSpeed(self) -> int:
        """获取速度加成
        
        Returns:
            速度加成值
        """
        return self.mBonusAttrs[4] if len(self.mBonusAttrs) > 4 else 0
    
    def GetBonusCritRate(self) -> int:
        """获取暴击率加成
        
        Returns:
            暴击率加成值（百分比）
        """
        return self.mBonusAttrs[5] if len(self.mBonusAttrs) > 5 else 0
    
    def GetBonusCritDamage(self) -> int:
        """获取暴击伤害加成
        
        Returns:
            暴击伤害加成值（百分比）
        """
        return self.mBonusAttrs[6] if len(self.mBonusAttrs) > 6 else 0
    
    def GetTypeDesc(self) -> str:
        """获取武魂类型描述
        
        Returns:
            武魂类型特点描述
        """
        type_desc = {
            MartialSoulType.WEAPON: "器武魂：攻击力和暴击伤害加成高，适合输出型战斗风格",
            MartialSoulType.BEAST: "兽武魂：生命值和攻击力加成高，适合近战肉搏风格",
            MartialSoulType.PLANT: "植物武魂：魂力值和控制能力加成高，适合持久战和控制",
            MartialSoulType.BODY: "本体武魂：全面均衡，各项属性都有不错加成，适合全能型发展"
        }
        return type_desc.get(self.mType, "未知武魂类型")
    
    def GetQualityColor(self) -> str:
        """获取武魂品质对应的颜色
        
        Returns:
            品质颜色代码
        """
        color_map = {
            MartialSoulQuality.COMMON: "白色",
            MartialSoulQuality.EXCELLENT: "绿色",
            MartialSoulQuality.RARE: "蓝色",
            MartialSoulQuality.EPIC: "紫色",
            MartialSoulQuality.LEGENDARY: "橙色",
            MartialSoulQuality.DIVINE: "红色"
        }
        return color_map.get(self.mQuality, "白色")
    
    def GetStatus(self) -> Dict[str, Any]:
        """获取武魂状态
        
        Returns:
            武魂状态字典
        """
        return {
            "名称": self.mName,
            "类型": self.mType.value,
            "类型特点": self.GetTypeDesc(),
            "品质": self.mQuality.value,
            "品质颜色": self.GetQualityColor(),
            "等级": self.mLevel,
            "生命值加成": self.GetBonusHp(),
            "魂力值加成": self.GetBonusMp(),
            "攻击力加成": self.GetBonusAttack(),
            "防御力加成": self.GetBonusDefense(),
            "速度加成": self.GetBonusSpeed(),
            "暴击率加成": f"{self.GetBonusCritRate()}%",
            "暴击伤害加成": f"{self.GetBonusCritDamage()}%"
        }
    
    def ToDict(self) -> Dict[str, Any]:
        """转换为字典格式，用于保存数据
        
        Returns:
            武魂数据字典
        """
        return {
            "name": self.mName,
            "type": self.mType.name,
            "quality": self.mQuality.name,
            "level": self.mLevel,
            "bonus_attrs": self.mBonusAttrs
        }
    
    @classmethod
    def FromDict(cls, data: Dict[str, Any]) -> "MartialSoul":
        """从字典创建武魂对象
        
        Args:
            data: 武魂数据字典
            
        Returns:
            武魂对象
        """
        # 解析枚举类型
        type_name = data.get("type", "WEAPON")
        quality_name = data.get("quality", "COMMON")
        
        try:
            soul_type = MartialSoulType[type_name]
            soul_quality = MartialSoulQuality[quality_name]
        except ValueError:
            soul_type = MartialSoulType.WEAPON
            soul_quality = MartialSoulQuality.COMMON
        
        return cls(
            mName=data.get("name", "未知武魂"),
            mType=soul_type,
            mQuality=soul_quality,
            mLevel=data.get("level", 1),
            mBonusAttrs=data.get("bonus_attrs", [])
        )
