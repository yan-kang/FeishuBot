from dataclasses import dataclass, field
from typing import Dict, Any
from douluo.core.data_types import ItemType

@dataclass
class Item:
    """物品类"""
    mId: int                         # 物品 ID
    mName: str                       # 物品名称
    mType: ItemType                  # 物品类型
    mDesc: str                       # 物品描述
    mPrice: int                      # 价格
    mEffectValue: int                # 效果值
    mCount: int = 1                  # 数量
    
    def __post_init__(self):
        """初始化后处理
        
        确保数量为正数
        """
        if self.mCount < 1:
            self.mCount = 1
    
    def Use(self, player: object) -> bool:
        """使用物品
        
        Args:
            player: 玩家对象
            
        Returns:
            如果使用成功则返回 True，否则返回 False
        """
        # 根据物品类型执行不同的使用逻辑
        if self.mType.name == "CONSUMABLE":
            return self.UseConsumable(player)
        elif self.mType.name == "EQUIPMENT":
            return self.Equip(player)
        elif self.mType.name == "SPECIAL":
            return self.UseSpecial(player)
        else:
            return False
    
    def UseConsumable(self, player: object) -> bool:
        """使用消耗品
        
        Args:
            player: 玩家对象
            
        Returns:
            如果使用成功则返回 True，否则返回 False
        """
        if self.mType.name != "CONSUMABLE":
            return False
        
        # 根据物品名称执行不同的效果
        if "经验" in self.mName or "丹" in self.mName:
            player.AddExp(self.mEffectValue)
            print(f"使用了{self.mName}，获得{self.mEffectValue}点经验！")
        elif "魂力" in self.mName or "药剂" in self.mName:
            player.RestoreMp(self.mEffectValue)
            print(f"使用了{self.mName}，恢复{self.mEffectValue}点魂力！")
        elif "生命" in self.mName or "治疗" in self.mName:
            player.Heal(self.mEffectValue)
            print(f"使用了{self.mName}，恢复{self.mEffectValue}点生命值！")
        elif "复活" in self.mName:
            if not player.IsAlive():
                player.Revive()
                print(f"使用了{self.mName}，成功复活！")
            else:
                print("只有在死亡状态下才能使用复活物品！")
                return False
        else:
            # 其他消耗品
            print(f"使用了{self.mName}，效果暂未实现！")
        
        # 减少物品数量
        self.mCount -= 1
        if self.mCount <= 0:
            # 物品数量为 0，从背包中移除
            return True
        
        return True
    
    def Equip(self, player: object) -> bool:
        """装备物品
        
        Args:
            player: 玩家对象
            
        Returns:
            如果装备成功则返回 True，否则返回 False
        """
        if self.mType.name != "EQUIPMENT":
            return False
        
        # 这里简化处理，实际应该有装备系统
        print(f"装备了{self.mName}！")
        return True
    
    def UseSpecial(self, player: object) -> str:
        """使用特殊物品
        
        Args:
            player: 玩家对象
            
        Returns:
            返回结果消息字符串
        """
        if self.mType.name != "SPECIAL":
            return "❌ 物品类型错误"
        
        # 根据物品名称执行不同的效果
        if "转生" in self.mName:
            return self.UseResetPill(player)
        elif "复活" in self.mName:
            if self.UseRevivePill(player):
                return "✅ 使用了复活丹！您已复活！"
            else:
                return "❌ 您还活着，无需使用复活丹！"
        elif "传灵塔令牌" in self.mName:
            return f"❌ 特殊物品 {self.mName} 不能直接使用！\n💡 请发送\"传灵塔\"进入传灵塔挑战"
        else:
            return f"❌ 特殊物品 {self.mName} 的功能暂未实现！"
    
    def UseResetPill(self, player: object) -> str:
        """使用转生丹重新觉醒武魂
        
        使用后会重置玩家所有状态（保留金币和背包物品）
        
        Args:
            player: 玩家对象
            
        Returns:
            返回结果消息字符串
        """
        from douluo.core.data_types import MartialSoulType, MartialSoulQuality
        from douluo.core.martial_soul import MartialSoul
        from douluo.data.martial_soul_manager import GetSoulManager
        
        # 保存旧武魂名称用于显示
        old_soul_name = player.mMartialSoul.mName if player.mMartialSoul else "无"
        
        # 保存金币、魂石和背包（转生丹数量需要减 1）
        saved_gold = player.mGold
        saved_soul_stone = player.mSoulStone  # 保留魂石
        saved_inventory = player.mInventory
        
        # 从背包中减少一个转生丹（已经通过引用修改了 player.mInventory）
        for item_id, item in list(player.mInventory.items()):
            if item.mName == "转生丹":
                item.mCount -= 1
                if item.mCount <= 0:
                    del player.mInventory[item_id]
                break
        
        # 重置玩家所有状态
        player.mLevel = 1
        player.mExp = 0
        player.mMaxExp = 100
        player.mHp = 100
        player.mMaxHp = 100
        player.mMp = 50
        player.mMaxMp = 50
        player.mAttack = 10
        player.mDefense = 5
        player.mSpeed = 10
        player.mSoulStone = saved_soul_stone  # 保留魂石数量
        player.mTitle = ""
        player.mConsecutiveSignDays = 0
        player.mLastSignTime = 0.0
        player.mLastCultivationDate = ""  # 重置修炼日期
        player.mCultivationCountToday = 0  # 重置修炼次数
        player.mSoulRings = []
        player.mSoulSkills = []
        player.mOverflowExp = 0
        player.mHuntYearAdjustment = 0  # 重置猎魂加成
        
        # 恢复金币和背包
        player.mGold = saved_gold
        player.mInventory = saved_inventory
        
        # 使用武魂管理器从数据文件读取武魂
        soul_manager = GetSoulManager()
        soul_data = soul_manager.GetRandomSoulWithQuality()
        
        if soul_data:
            # 从数据中获取武魂信息
            soul_name = soul_data.get("name", "未知武魂")
            type_str = soul_data.get("type", "WEAPON")
            quality_str = soul_data.get("quality", "COMMON")
            
            # 转换为枚举
            try:
                soul_type = MartialSoulType[type_str]
            except KeyError:
                soul_type = MartialSoulType.WEAPON
            
            try:
                soul_quality = MartialSoulQuality[quality_str]
            except KeyError:
                soul_quality = MartialSoulQuality.COMMON
            
            # 创建新武魂对象
            player.mMartialSoul = MartialSoul(
                mName=soul_name,
                mType=soul_type,
                mQuality=soul_quality
            )
            
            soul_desc = soul_data.get("description", "暂无描述")
        else:
            # 数据文件加载失败，使用默认武魂
            player.mMartialSoul = MartialSoul(
                mName="蓝银草",
                mType=MartialSoulType.PLANT,
                mQuality=MartialSoulQuality.COMMON
            )
            soul_name = "蓝银草"
            soul_type = MartialSoulType.PLANT
            soul_quality = MartialSoulQuality.COMMON
            soul_desc = "废武魂，可进化"
        
        # 构建返回消息
        message = f"【转生丹】\n"
        message += "━━━\n"
        message += f"🔮 使用了转生丹！武魂重新觉醒！\n\n"
        message += f"原武魂：{old_soul_name}\n"
        message += f"新武魂：{soul_name}（{soul_type.value}，{soul_quality.value}品质）\n\n"
        message += f"✨ 转生完成！\n"
        message += f"• 等级重置为 1 级\n"
        message += f"• 魂环、魂技已清空\n"
        message += f"• 猎魂加成已重置\n"
        message += f"• 修炼次数已重置\n"
        message += f"• 金币、魂石和背包物品已保留\n"
        message += "━━━"
        
        return message
    
    def UseRevivePill(self, player: object) -> bool:
        """使用复活丹复活玩家
        
        Args:
            player: 玩家对象
            
        Returns:
            如果使用成功则返回 True，否则返回 False
        """
        if player.IsAlive():
            print("您还活着，无需使用复活丹！")
            return False
        
        # 复活玩家，恢复 50% 生命值和魂力
        revive_hp_percent = self.mEffectValue if self.mEffectValue > 0 else 50
        revive_mp_percent = self.mEffectValue if self.mEffectValue > 0 else 50
        
        player.Revive(revive_hp_percent, revive_mp_percent)
        
        # 减少物品数量
        self.mCount -= 1
        
        print(f"使用了复活丹！您已复活！")
        
        return True
    
    def GetStatus(self) -> Dict[str, Any]:
        """获取物品状态
        
        Returns:
            物品状态字典
        """
        return {
            "编号": self.mId,
            "名称": self.mName,
            "类型": self.mType.value,
            "描述": self.mDesc,
            "价格": self.mPrice,
            "效果值": self.mEffectValue,
            "数量": self.mCount
        }
    
    def ToDict(self) -> Dict[str, Any]:
        """转换为字典格式，用于保存数据
        
        Returns:
            物品数据字典
        """
        return {
            "id": self.mId,
            "name": self.mName,
            "type": self.mType.name,
            "desc": self.mDesc,
            "price": self.mPrice,
            "effect_value": self.mEffectValue,
            "count": self.mCount
        }
    
    @classmethod
    def FromDict(cls, data: Dict[str, Any]) -> "Item":
        """从字典创建物品对象
        
        Args:
            data: 物品数据字典
            
        Returns:
            物品对象
        """
        # 解析枚举类型
        type_name = data.get("type", "CONSUMABLE")
        try:
            item_type = ItemType[type_name]
        except ValueError:
            item_type = ItemType.CONSUMABLE
        
        return cls(
            mId=data.get("id", 0),
            mName=data.get("name", "未知物品"),
            mType=item_type,
            mDesc=data.get("desc", ""),
            mPrice=data.get("price", 0),
            mEffectValue=data.get("effect_value", 0),
            mCount=data.get("count", 1)
        )
