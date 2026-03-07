from dataclasses import dataclass, field
from typing import List, Dict, Optional, TYPE_CHECKING, Any
from douluo.core.data_types import PlayerLevelTitle
from douluo.utils.time_helper import TimeHelper

if TYPE_CHECKING:
    from douluo.core.martial_soul import MartialSoul
    from douluo.core.soul_ring import SoulRing
    from douluo.core.soul_skill import SoulSkill
    from douluo.core.item import Item

@dataclass
class Player:
    """玩家类"""
    mName: str                       # 玩家名称
    mLevel: int = 1                  # 魂力等级
    mExp: int = 0                    # 当前经验
    mMaxExp: int = 100               # 升级所需经验
    mHp: int = 100                   # 生命值
    mMaxHp: int = 100                # 最大生命值
    mMp: int = 50                    # 魂力值
    mMaxMp: int = 50                 # 最大魂力值
    mAttack: int = 10                # 攻击力
    mDefense: int = 5                # 防御力
    mSpeed: int = 10                 # 速度
    mGold: int = 0                   # 金币
    mSoulStone: int = 0              # 魂石
    mTitle: str = ""                 # 称号
    mConsecutiveSignDays: int = 0    # 连续签到天数
    mLastSignTime: float = 0.0       # 上次签到时间
    mLastCultivationDate: str = ""   # 上次修炼日期（YYYY-MM-DD）
    mCultivationCountToday: int = 0  # 今日修炼次数
    mLastTowerDate: str = ""         # 上次传灵塔挑战日期
    mTowerCountToday: int = 0        # 今日传灵塔挑战次数
    mMartialSoul: Optional["MartialSoul"] = None  # 武魂
    mSoulRings: List["SoulRing"] = field(default_factory=list)  # 魂环列表
    mSoulSkills: List["SoulSkill"] = field(default_factory=list)  # 魂技列表
    mInventory: Dict[int, "Item"] = field(default_factory=dict)  # 背包物品
    mOverflowExp: int = 0            # 溢出经验（瓶颈期积累）
    mPendingSoulRing: Optional["SoulRing"] = None  # 待吸收的魂环（战斗掉落）
    mHuntYearAdjustment: int = 0     # 猎杀魂兽年限调整值（成功 +，失败 -）
    
    def GetTotalMaxHp(self) -> int:
        """获取包含武魂加成的最大生命值
        
        Returns:
            总最大生命值
        """
        base = self.mMaxHp
        if self.mMartialSoul:
            base += self.mMartialSoul.GetBonusHp()
        return base
    
    def GetTotalMaxMp(self) -> int:
        """获取包含武魂加成的最大魂力值
        
        Returns:
            总最大魂力值
        """
        base = self.mMaxMp
        if self.mMartialSoul:
            base += self.mMartialSoul.GetBonusMp()
        return base
    
    def GetTotalAttack(self) -> int:
        """获取包含武魂加成的攻击力
        
        Returns:
            总攻击力
        """
        base = self.mAttack
        if self.mMartialSoul:
            base += self.mMartialSoul.GetBonusAttack()
        return base
    
    def GetTotalDefense(self) -> int:
        """获取包含武魂加成的防御力
        
        Returns:
            总防御力
        """
        base = self.mDefense
        if self.mMartialSoul:
            base += self.mMartialSoul.GetBonusDefense()
        return base
    
    def GetTotalSpeed(self) -> int:
        """获取包含武魂加成的速度
        
        Returns:
            总速度
        """
        base = self.mSpeed
        if self.mMartialSoul:
            base += self.mMartialSoul.GetBonusSpeed()
        return base
    
    def GetCritRate(self) -> int:
        """获取暴击率
        
        Returns:
            暴击率（百分比）
        """
        if self.mMartialSoul:
            return self.mMartialSoul.GetBonusCritRate()
        return 0
    
    def GetCritDamage(self) -> int:
        """获取暴击伤害加成
        
        Returns:
            暴击伤害加成（百分比，基础暴击伤害为 150%）
        """
        base = 50  # 基础暴击伤害加成 50%（即暴击造成 150% 伤害）
        if self.mMartialSoul:
            base += self.mMartialSoul.GetBonusCritDamage()
        return base
    
    def GetSoulRingsDisplay(self) -> str:
        """获取魂环颜色显示字符串
        
        Returns:
            魂环颜色字符串，如"黄 紫 黑"
        """
        if not self.mSoulRings:
            return "无"
        
        color_short = {
            "WHITE": "白",
            "YELLOW": "黄",
            "PURPLE": "紫",
            "BLACK": "黑",
            "RED": "红",
            "ORANGE": "橙",
            "GOLD": "金"
        }
        
        colors = []
        for ring in self.mSoulRings:
            color_name = ring.mColor.name
            colors.append(color_short.get(color_name, "白"))
        
        return " ".join(colors)
    
    def GetLevelCap(self) -> int:
        """获取当前等级上限（需要吸收魂环才能突破）
        
        Returns:
            等级上限（最高 100 级）
        """
        cap = (len(self.mSoulRings) + 1) * 10
        return min(cap, 100)  # 最高 100 级
    
    def IsAtLevelCap(self) -> bool:
        """检查是否处于等级瓶颈期
        
        Returns:
            如果处于瓶颈期返回 True
        """
        # 100 级为绝对上限
        if self.mLevel >= 100:
            return True
        return self.mLevel >= self.GetLevelCap()
    
    def CanLevelUp(self) -> bool:
        """检查是否可以升级
        
        Returns:
            如果可以升级返回 True
        """
        # 100 级为绝对上限，无法继续升级
        if self.mLevel >= 100:
            return False
        return not self.IsAtLevelCap()
    
    def LevelUp(self) -> None:
        """玩家升级
        
        升级后更新玩家属性，包括生命值、魂力值、攻击力、防御力、速度等
        """
        # 100 级为绝对上限
        if self.mLevel >= 100:
            print(f"你已达到等级上限 100 级，无法继续升级！")
            return
        
        if self.IsAtLevelCap():
            print(f"你已达到当前等级上限{self.mLevel}级，需要吸收第{len(self.mSoulRings) + 1}个魂环才能继续突破！")
            return
        
        self.mLevel += 1
        self.mExp -= self.mMaxExp
        # 升级所需经验线性增长：等级 × 100
        # 1 级：100, 2 级：200, 10 级：1000, 40 级：4000
        self.mMaxExp = self.mLevel * 100
        
        # 升级属性加成
        self.mMaxHp += 20
        self.mHp = self.mMaxHp
        self.mMaxMp += 10
        self.mMp = self.mMaxMp
        self.mAttack += 3
        self.mDefense += 2
        self.mSpeed += 1
        
        self.UpdateTitle()
        
        print(f"恭喜你升级了！现在是{self.mLevel}级，{self.mTitle}！")
        
        if self.IsAtLevelCap():
            print(f"你已达到当前等级上限，需要吸收第{len(self.mSoulRings) + 1}个魂环才能继续突破！")
        
        from douluo.data.task_manager import TaskManager
        task_manager = TaskManager()
        for task in task_manager.GetAllTasks():
            if "reach_level" in task.mTarget:
                if self.mLevel >= task.mTarget["reach_level"]:
                    task.UpdateProgress("reach_level", self.mLevel)
                    task_manager.UpdateTask(task)
    
    def OnAbsorbSoulRing(self) -> None:
        """吸收魂环后解除等级瓶颈
        
        处理溢出经验，允许继续升级
        """
        print(f"吸收魂环后，你的等级上限提升至{self.GetLevelCap()}级！")
        
        # 更新称号
        self.UpdateTitle()
        print(f"当前称号：{self.mTitle}")
        
        # 处理溢出经验
        if self.mOverflowExp > 0:
            print(f"积累的{self.mOverflowExp}点溢出经验已转化为正常经验！")
            self.mExp += self.mOverflowExp
            self.mOverflowExp = 0
            
            # 检查是否可以升级
            while self.mExp >= self.mMaxExp and self.CanLevelUp():
                self.LevelUp()
    
    def AddExp(self, amount: int) -> Dict[str, Any]:
        """增加经验值
        
        Args:
            amount: 增加的经验值
            
        Returns:
            包含升级信息的字典 {"leveled_up": bool, "new_level": int, "title": str}
        """
        result = {"leveled_up": False, "new_level": self.mLevel, "title": self.mTitle, "overflow_exp": 0}
        
        # 100 级为绝对上限，无法获得经验
        if self.mLevel >= 100:
            result["overflow_exp"] = amount  # 显示获得的经验
            return result
        
        if self.IsAtLevelCap():
            # 瓶颈期，经验积累到溢出经验中
            self.mOverflowExp += amount
            result["overflow_exp"] = self.mOverflowExp
        else:
            self.mExp += amount
            
            # 检查是否升级
            while self.mExp >= self.mMaxExp and self.CanLevelUp():
                self.LevelUp()
                result["leveled_up"] = True
                result["new_level"] = self.mLevel
                result["title"] = self.mTitle
        
        return result
    
    def TakeDamage(self, damage: int) -> int:
        """受到伤害
        
        Args:
            damage: 伤害值
            
        Returns:
            实际受到的伤害值
        """
        actual_damage = max(1, damage - self.GetTotalDefense() // 2)
        self.mHp = max(0, self.mHp - actual_damage)
        return actual_damage
    
    def Heal(self, amount: int) -> int:
        """恢复生命值
        
        Args:
            amount: 恢复的生命值
            
        Returns:
            实际恢复的生命值
        """
        total_max_hp = self.GetTotalMaxHp()
        healed = min(amount, total_max_hp - self.mHp)
        self.mHp += healed
        return healed
    
    def RestoreMp(self, amount: int) -> int:
        """恢复魂力值
        
        Args:
            amount: 恢复的魂力值
            
        Returns:
            实际恢复的魂力值
        """
        total_max_mp = self.GetTotalMaxMp()
        restored = min(amount, total_max_mp - self.mMp)
        self.mMp += restored
        return restored
    
    def IsAlive(self) -> bool:
        """检查玩家是否存活
        
        Returns:
            如果存活则返回 True，否则返回 False
        """
        return self.mHp > 0
    
    def Revive(self, hp_percent: int = 50, mp_percent: int = 50) -> None:
        """复活玩家
        
        Args:
            hp_percent: 复活后生命值百分比
            mp_percent: 复活后魂力值百分比
        """
        if self.IsAlive():
            return
        
        self.mHp = int(self.GetTotalMaxHp() * hp_percent / 100)
        self.mMp = int(self.GetTotalMaxMp() * mp_percent / 100)
        print(f"你已复活！生命值恢复至{self.mHp}，魂力值恢复至{self.mMp}！")
    
    def AutoRecover(self) -> None:
        """自动恢复生命值和魂力值
        
        每次调用恢复一定比例的生命值和魂力值
        """
        # 检查是否存活
        if not self.IsAlive():
            return
        
        # 恢复生命值（总最大生命值的 5%）
        hp_recover = max(1, int(self.GetTotalMaxHp() * 0.05))
        healed = self.Heal(hp_recover)
        
        # 恢复魂力值（总最大魂力值的 10%）
        mp_recover = max(1, int(self.GetTotalMaxMp() * 0.1))
        restored = self.RestoreMp(mp_recover)
        
        if healed > 0 or restored > 0:
            print(f"自动恢复：生命+{healed}，魂力+{restored}")
    
    def FullRecover(self) -> None:
        """完全恢复生命值和魂力值"""
        self.mHp = self.GetTotalMaxHp()
        self.mMp = self.GetTotalMaxMp()
        print(f"生命值和魂力值已完全恢复！")
    
    def OnBattleEnd(self, is_victory: bool) -> None:
        """战斗结束后的处理
        
        Args:
            is_victory: 是否胜利
        """
        if is_victory:
            # 胜利后恢复部分生命值和魂力值
            hp_recover = int(self.GetTotalMaxHp() * 0.2)
            mp_recover = int(self.GetTotalMaxMp() * 0.3)
            self.Heal(hp_recover)
            self.RestoreMp(mp_recover)
            print(f"战斗胜利！恢复生命{hp_recover}，魂力{mp_recover}")
    
    def AddGold(self, amount: int) -> None:
        """增加金币
        
        Args:
            amount: 增加的金币数量
        """
        self.mGold += amount
        print(f"获得{amount}金币！")
    
    def AddSoulStone(self, amount: int) -> None:
        """增加魂石
        
        Args:
            amount: 增加的魂石数量
        """
        self.mSoulStone += amount
        print(f"获得{amount}魂石！")
    
    def UpdateTitle(self) -> None:
        """更新玩家称号

        斗罗大陆设定：必须吸收魂环才能突破境界，称号根据魂环数量决定
        0 个魂环：魂士 (1-9 级)
        1 个魂环：魂师 (吸收第 1 魂环后)
        2 个魂环：大魂师 (吸收第 2 魂环后)
        3 个魂环：魂尊 (吸收第 3 魂环后)
        4 个魂环：魂宗
        5 个魂环：魂王
        6 个魂环：魂帝
        7 个魂环：魂圣
        8 个魂环：魂斗罗
        9 个魂环：封号斗罗
        10 个魂环且100级：神
        """
        ring_count = len(self.mSoulRings)
        
        if ring_count == 0:
            self.mTitle = PlayerLevelTitle.SOUL_WARRIOR.value  # 魂士 (未吸收魂环)
        elif ring_count == 1:
            self.mTitle = PlayerLevelTitle.SOUL_MASTER.value  # 魂师
        elif ring_count == 2:
            self.mTitle = PlayerLevelTitle.GREAT_SOUL_MASTER.value  # 大魂师
        elif ring_count == 3:
            self.mTitle = PlayerLevelTitle.SOUL_ELDER.value  # 魂尊
        elif ring_count == 4:
            self.mTitle = PlayerLevelTitle.SOUL_ANCESTOR.value  # 魂宗
        elif ring_count == 5:
            self.mTitle = PlayerLevelTitle.SOUL_KING.value  # 魂王
        elif ring_count == 6:
            self.mTitle = PlayerLevelTitle.SOUL_EMPEROR.value  # 魂帝
        elif ring_count == 7:
            self.mTitle = PlayerLevelTitle.SOUL_SAINT.value  # 魂圣
        elif ring_count == 8:
            self.mTitle = PlayerLevelTitle.SOUL_DOULUO.value  # 魂斗罗
        elif ring_count == 9:
            self.mTitle = PlayerLevelTitle.TITLE_DOULUO.value  # 封号斗罗
        elif ring_count >= 10 and self.mLevel >= 100:
            self.mTitle = PlayerLevelTitle.GOD.value  # 神（10环100级成神）
        else:
            self.mTitle = PlayerLevelTitle.TITLE_DOULUO.value  # 默认封号斗罗
    
    def GetStatus(self) -> Dict[str, any]:
        """获取玩家状态
        
        Returns:
            玩家状态字典
        """
        # 100 级后显示 MAX/MAX
        if self.mLevel >= 100:
            exp_display = "MAX/MAX"
        elif self.IsAtLevelCap():
            # 瓶颈期显示：当前经验/升级所需经验（剩余经验在 mExp 中）
            exp_display = f"{self.mExp}/{self.mMaxExp}"
        else:
            exp_display = f"{self.mExp}/{self.mMaxExp}"
        
        status = {
            "名称": self.mName,
            "等级": self.mLevel,
            "经验": exp_display,
            "生命值": f"{self.mHp}/{self.GetTotalMaxHp()}",
            "魂力值": f"{self.mMp}/{self.GetTotalMaxMp()}",
            "攻击力": f"{self.GetTotalAttack()}（基础{self.mAttack}）",
            "防御力": f"{self.GetTotalDefense()}（基础{self.mDefense}）",
            "速度": f"{self.GetTotalSpeed()}（基础{self.mSpeed}）",
            "暴击率": f"{self.GetCritRate()}%",
            "暴击伤害": f"{100 + self.GetCritDamage()}%",
            "金币": self.mGold,
            "魂石": self.mSoulStone,
            "称号": self.mTitle,
            "连续签到天数": self.mConsecutiveSignDays,
            "武魂": f"{self.mMartialSoul.mName}（{self.mMartialSoul.mQuality.value}）" if self.mMartialSoul else "无",
            "魂环": self.GetSoulRingsDisplay(),
            "魂技数量": len(self.mSoulSkills)
        }
        
        if self.IsAtLevelCap():
            status["等级上限"] = f"{self.mLevel}级（需吸收魂环突破）"
            if self.mOverflowExp > 0:
                status["溢出经验"] = self.mOverflowExp
        
        return status
    
    def ToDict(self) -> Dict[str, any]:
        """转换为字典格式，用于保存数据
        
        Returns:
            玩家数据字典
        """
        return {
            "name": self.mName,
            "level": self.mLevel,
            "exp": self.mExp,
            "max_exp": self.mMaxExp,
            "hp": self.mHp,
            "max_hp": self.mMaxHp,
            "mp": self.mMp,
            "max_mp": self.mMaxMp,
            "attack": self.mAttack,
            "defense": self.mDefense,
            "speed": self.mSpeed,
            "gold": self.mGold,
            "soul_stone": self.mSoulStone,
            "title": self.mTitle,
            "consecutive_sign_days": self.mConsecutiveSignDays,
            "last_sign_time": self.mLastSignTime,
            "last_cultivation_date": self.mLastCultivationDate,
            "cultivation_count_today": self.mCultivationCountToday,
            "last_tower_date": self.mLastTowerDate,
            "tower_count_today": self.mTowerCountToday,
            "martial_soul": self.mMartialSoul.ToDict() if self.mMartialSoul else None,
            "soul_rings": [ring.ToDict() for ring in self.mSoulRings],
            "soul_skills": [skill.ToDict() for skill in self.mSoulSkills],
            "inventory": {k: v.ToDict() for k, v in self.mInventory.items()},
            "overflow_exp": self.mOverflowExp,
            "pending_soul_ring": self.mPendingSoulRing.ToDict() if self.mPendingSoulRing else None,
            "hunt_year_adjustment": self.mHuntYearAdjustment
        }
    
    @classmethod
    def FromDict(cls, data: Dict[str, any]) -> "Player":
        """从字典创建玩家对象
        
        Args:
            data: 玩家数据字典
            
        Returns:
            玩家对象
        """
        from douluo.core.martial_soul import MartialSoul
        from douluo.core.soul_ring import SoulRing
        from douluo.core.soul_skill import SoulSkill
        from douluo.core.item import Item
        
        player = cls(
            mName=data.get("name", "未知"),
            mLevel=data.get("level", 1),
            mExp=data.get("exp", 0),
            mMaxExp=data.get("max_exp", 100),
            mHp=data.get("hp", 100),
            mMaxHp=data.get("max_hp", 100),
            mMp=data.get("mp", 50),
            mMaxMp=data.get("max_mp", 50),
            mAttack=data.get("attack", 10),
            mDefense=data.get("defense", 5),
            mSpeed=data.get("speed", 10),
            mGold=data.get("gold", 0),
            mSoulStone=data.get("soul_stone", 0),
            mTitle=data.get("title", ""),
            mConsecutiveSignDays=data.get("consecutive_sign_days", 0),
            mLastSignTime=data.get("last_sign_time", 0.0),
            mLastCultivationDate=data.get("last_cultivation_date", ""),
            mCultivationCountToday=data.get("cultivation_count_today", 0),
            mLastTowerDate=data.get("last_tower_date", ""),
            mTowerCountToday=data.get("tower_count_today", 0),
            mOverflowExp=data.get("overflow_exp", 0),
            mHuntYearAdjustment=data.get("hunt_year_adjustment", 0)
        )
        
        # 加载武魂
        martial_soul_data = data.get("martial_soul")
        if martial_soul_data:
            player.mMartialSoul = MartialSoul.FromDict(martial_soul_data)
        
        # 加载魂环
        soul_rings_data = data.get("soul_rings", [])
        for ring_data in soul_rings_data:
            player.mSoulRings.append(SoulRing.FromDict(ring_data))
        
        # 加载魂技
        soul_skills_data = data.get("soul_skills", [])
        for skill_data in soul_skills_data:
            player.mSoulSkills.append(SoulSkill.FromDict(skill_data))
        
        # 加载背包
        inventory_data = data.get("inventory", {})
        for item_id_str, item_data in inventory_data.items():
            item_id = int(item_id_str)
            player.mInventory[item_id] = Item.FromDict(item_data)
        
        # 加载待吸收魂环
        pending_soul_ring_data = data.get("pending_soul_ring")
        if pending_soul_ring_data:
            player.mPendingSoulRing = SoulRing.FromDict(pending_soul_ring_data)

        # 重新计算称号（确保升级后称号正确）
        player.UpdateTitle()

        return player
