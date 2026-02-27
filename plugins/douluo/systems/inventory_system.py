from typing import Dict, List, Optional, Tuple
from douluo.core.item import Item
from douluo.core.player import Player
from douluo.ui.ui_helper import UIHelper
from douluo.data.item_manager import ItemManager

class InventorySystem:
    """背包系统类"""
    
    def __init__(self, player: Player, item_manager: ItemManager):
        """初始化背包系统
        
        Args:
            player: 玩家对象
            item_manager: 物品管理器
        """
        self.mPlayer = player
        self.mItemManager = item_manager
    
    def GetInventoryList(self) -> List[Tuple[int, Item]]:
        """获取背包物品列表
        
        Returns:
            物品列表 [(item_id, Item), ...]
        """
        return list(self.mPlayer.mInventory.items())
    
    def ShowInventory(self) -> None:
        """显示背包
        
        显示玩家背包中的所有物品，支持使用物品
        """
        while True:
            UIHelper.PrintTitle("背包系统")
            
            inventory = self.mPlayer.mInventory
            
            if not inventory:
                print("你的背包是空的！")
                input("按回车返回...")
                return
            
            print("背包物品：")
            UIHelper.PrintSeparator()
            
            items_list = list(inventory.items())
            for i, (item_id, item) in enumerate(items_list, 1):
                print(f"{i}. {item.mName}（{item.mType.value}）×{item.mCount}")
                print(f"   描述：{item.mDesc}")
                print(f"   价格：{item.mPrice}金币")
                UIHelper.PrintSeparator()
            
            print("1. 使用物品")
            print("2. 出售物品")
            print("3. 返回")
            
            choice = UIHelper.GetInput("请选择操作")
            
            if choice == "1":
                # 使用物品
                item_choice = UIHelper.GetInput("请选择物品编号")
                if item_choice.isdigit():
                    item_index = int(item_choice) - 1
                    if 0 <= item_index < len(items_list):
                        item_id = list(inventory.keys())[item_index]
                        item = inventory[item_id]
                        self.UseItem(item_id, item)
                    else:
                        print("无效的物品编号！")
                else:
                    print("请输入有效的数字！")
                    
            elif choice == "2":
                # 出售物品
                item_choice = UIHelper.GetInput("请选择物品编号")
                if item_choice.isdigit():
                    item_index = int(item_choice) - 1
                    if 0 <= item_index < len(items_list):
                        item_id = list(inventory.keys())[item_index]
                        item = inventory[item_id]
                        self.ItemOperation(item_id, item)
                    else:
                        print("无效的物品编号！")
                else:
                    print("请输入有效的数字！")
                    
            elif choice == "3":
                # 返回
                break
            else:
                print("无效的选择！")
    
    def ItemOperation(self, item_id: int, item: Item) -> None:
        """物品操作
        
        Args:
            item_id: 物品ID
            item: 物品对象
        """
        UIHelper.PrintTitle(f"物品操作：{item.mName}")
        
        print("1. 使用物品")
        print("2. 出售物品")
        print("3. 取消")
        
        choice = UIHelper.GetIntegerInput("请选择操作", 1, 3)
        if choice is None:
            return
        
        if choice == 1:
            # 使用物品
            self.UseItem(item_id, item)
        elif choice == 2:
            # 出售物品
            self.SellItem(item_id, item)
        elif choice == 3:
            # 取消
            return

    def UseItem(self, item_id: int, item: Item) -> None:
        """使用物品
        
        Args:
            item_id: 物品ID
            item: 物品对象
        """
        if item.mCount <= 0:
            print("物品数量不足！")
            return
        
        # 根据物品类型执行不同的效果
        if item.mType.name == "CONSUMABLE":
            # 调用物品自身的Use方法
            if item.Use(self.mPlayer):
                # 物品使用成功，如果数量为0，从背包中移除
                if item.mCount <= 0:
                    del self.mPlayer.mInventory[item_id]
                    print("物品已使用完毕，从背包中移除！")
        else:
            print(f"{item.mName}不是可使用的消耗品！")
    
    def SellItem(self, item_id: int, item: Item) -> None:
        """出售物品
        
        Args:
            item_id: 物品ID
            item: 物品对象
        """
        # 计算出售价格（这里简化处理，实际应该有出售价格计算逻辑）
        sell_price = int(item.mPrice * 0.8)  # 出售价格为原价的80%
        
        print(f"确定要出售{item.mName}×{item.mCount}吗？")
        print(f"出售价格：{sell_price}金币/个，总计{sell_price * item.mCount}金币")
        
        choice = UIHelper.GetInput("确认出售？(y/n)")
        if choice.lower() == 'y':
            # 发放金币
            self.mPlayer.AddGold(sell_price * item.mCount)
            
            # 从背包中移除物品
            del self.mPlayer.mInventory[item_id]
            
            print(f"成功出售{item.mName}×{item.mCount}，获得{sell_price * item.mCount}金币！")
        else:
            print("取消出售！")
    
    def AddItem(self, item: Item) -> None:
        """添加物品到背包
        
        Args:
            item: 物品对象
        """
        inventory = self.mPlayer.mInventory
        
        # 检查背包中是否已有相同物品
        for existing_item_id, existing_item in inventory.items():
            if existing_item.mName == item.mName and existing_item.mType.name == item.mType.name:
                # 叠加物品数量
                existing_item.mCount += item.mCount
                print(f"获得{item.mName}×{item.mCount}，已叠加到现有物品中！")
                return
        
        # 背包中没有相同物品，添加新物品
        inventory[item.mId] = item
        print(f"获得{item.mName}×{item.mCount}！")
    
    def RemoveItem(self, item_id: int) -> bool:
        """从背包中移除物品
        
        Args:
            item_id: 物品ID
            
        Returns:
            如果移除成功则返回True，否则返回False
        """
        if item_id in self.mPlayer.mInventory:
            del self.mPlayer.mInventory[item_id]
            return True
        return False
    
    def GetItemCount(self, item_name: str) -> int:
        """获取物品数量
        
        Args:
            item_name: 物品名称
            
        Returns:
            物品数量
        """
        count = 0
        for item in self.mPlayer.mInventory.values():
            if item.mName == item_name:
                count += item.mCount
        return count
    
    def HasItem(self, item_name: str, count: int = 1) -> bool:
        """检查背包是否有足够数量的物品
        
        Args:
            item_name: 物品名称
            count: 物品数量
            
        Returns:
            如果有足够数量的物品则返回True，否则返回False
        """
        return self.GetItemCount(item_name) >= count
