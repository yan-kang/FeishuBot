from typing import Dict, List, Optional
from douluo.core.item import Item
from douluo.core.player import Player
from douluo.ui.ui_helper import UIHelper
from douluo.data.item_manager import ItemManager

class ShopSystem:
    """商店系统类"""
    
    def __init__(self, player: Player, item_manager: ItemManager):
        """初始化商店系统
        
        Args:
            player: 玩家对象
            item_manager: 物品管理器
        """
        self.mPlayer = player
        self.mItemManager = item_manager
        self.mShopItems = self._InitShopItems()
    
    def _InitShopItems(self) -> Dict[int, Item]:
        """初始化商店物品
        
        Returns:
            商店物品字典
        """
        return {}
    
    def GetShopItems(self) -> List[Item]:
        """获取商店物品列表
        
        Returns:
            物品列表
        """
        return list(self.mShopItems.values())
    
    def ShowShop(self) -> None:
        """显示商店
        
        显示商店中的所有商品
        """
        UIHelper.PrintTitle("商店系统")
        
        # 获取所有可购买的物品
        items = self.mItemManager.GetAllItems()
        
        if not items:
            print("商店暂时没有商品！")
            return
        
        print("商店商品：")
        UIHelper.PrintSeparator()
        
        for i, item in enumerate(items, 1):
            print(f"{i}. {item.mName}（{item.mType.value}）")
            print(f"   描述：{item.mDesc}")
            print(f"   价格：{item.mPrice}金币")
            UIHelper.PrintSeparator()
        
        # 询问是否要购买物品
        choice = UIHelper.GetInput("输入商品编号购买，按回车键退出")
        if choice.isdigit():
            item_index = int(choice) - 1
            if 0 <= item_index < len(items):
                item = items[item_index]
                self.BuyItem(item)
    
    def BuyItem(self, item: Item) -> None:
        """购买物品
        
        Args:
            item: 物品对象
        """
        # 询问购买数量
        max_affordable = self.mPlayer.mGold // item.mPrice if item.mPrice > 0 else 999
        if max_affordable <= 0:
            print("金币不足，无法购买！")
            return
        
        print(f"商品：{item.mName}")
        print(f"单价：{item.mPrice}金币")
        print(f"当前金币：{self.mPlayer.mGold}")
        print(f"最多可购买：{max_affordable}个")
        
        count_str = UIHelper.GetInput(f"请输入购买数量（1-{max_affordable}）")
        if not count_str.isdigit():
            print("无效的输入，取消购买！")
            return
        
        count = int(count_str)
        if count < 1 or count > max_affordable:
            print(f"购买数量必须在1到{max_affordable}之间！")
            return
        
        total_price = item.mPrice * count
        print(f"确定要购买{item.mName}×{count}吗？总价：{total_price}金币")
        
        choice = UIHelper.GetInput("确认购买？(y/n)")
        if choice.lower() == 'y':
            # 扣除金币
            self.mPlayer.mGold -= total_price
            
            # 创建一个新的物品实例（避免修改原始物品数据）
            new_item = Item(
                mId=item.mId,
                mName=item.mName,
                mType=item.mType,
                mDesc=item.mDesc,
                mPrice=item.mPrice,
                mEffectValue=item.mEffectValue,
                mCount=count
            )
            
            # 添加到背包
            self.AddItemToInventory(new_item)
            
            print(f"购买成功！获得{item.mName}×{count}，花费{total_price}金币")
            
            # 更新任务进度
            from douluo.data.task_manager import TaskManager
            task_manager = TaskManager()
            for task in task_manager.GetAllTasks():
                if "spend_gold" in task.mTarget:
                    task.UpdateProgress("spend_gold", total_price)
                    task_manager.UpdateTask(task)
        else:
            print("取消购买！")
    
    def AddItemToInventory(self, item: Item) -> None:
        """添加物品到背包
        
        Args:
            item: 物品对象
        """
        inventory = self.mPlayer.mInventory
        
        # 检查背包中是否已有相同物品
        for existing_item_id, existing_item in inventory.items():
            if existing_item.mName == item.mName and existing_item.mType == item.mType:
                # 叠加物品数量
                existing_item.mCount += item.mCount
                return
        
        # 背包中没有相同物品，添加新物品
        inventory[item.mId] = item
    
    def ShowSpecialShop(self) -> None:
        """显示特殊商店
        
        显示一些特殊的商品
        """
        UIHelper.PrintTitle("特殊商店")
        
        # 这里可以添加一些特殊商品，比如稀有物品、限时商品等
        print("特殊商店暂未开放！")
