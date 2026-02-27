from typing import Dict, List, Optional
import json
import os
from douluo.core.item import Item
from douluo.core.data_types import ItemType

class ItemManager:
    """物品管理器类"""
    
    def __init__(self, data_file: str = None):
        """初始化物品管理器
        
        Args:
            data_file: 物品数据文件路径（默认使用插件目录下的 data/items.json）
        """
        if data_file is None:
            # 使用插件目录下的数据文件
            plugin_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            data_file = os.path.join(plugin_dir, "data", "items.json")
        
        self.mDataFile = data_file
        self.mItems: Dict[int, Item] = {}
        self.mNextItemId = 1
        
        # 加载物品数据
        self.LoadItems()
    
    def LoadItems(self) -> None:
        """加载物品数据
        
        从JSON文件中加载物品数据
        """
        if os.path.exists(self.mDataFile):
            try:
                with open(self.mDataFile, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for item_data in data.get("items", []):
                        item = Item.FromDict(item_data)
                        self.mItems[item.mId] = item
                        if item.mId >= self.mNextItemId:
                            self.mNextItemId = item.mId + 1
            except Exception as e:
                print(f"加载物品数据失败: {e}")
        
        # 如果没有物品数据，初始化默认物品
        if not self.mItems:
            self.InitDefaultItems()
    
    def InitDefaultItems(self) -> None:
        """初始化默认物品
        
        创建一些默认的物品
        """
        default_items = [
            {
                "id": 1,
                "name": "经验丹",
                "type": "CONSUMABLE",
                "desc": "使用后获得100点经验",
                "price": 100,
                "effect_value": 100,
                "count": 1
            },
            {
                "id": 2,
                "name": "魂力药剂",
                "type": "CONSUMABLE",
                "desc": "使用后恢复50点魂力",
                "price": 50,
                "effect_value": 50,
                "count": 1
            },
            {
                "id": 3,
                "name": "治疗药水",
                "type": "CONSUMABLE",
                "desc": "使用后恢复100点生命值",
                "price": 80,
                "effect_value": 100,
                "count": 1
            },
            {
                "id": 4,
                "name": "魂石",
                "type": "MATERIAL",
                "desc": "用于强化魂环",
                "price": 100,
                "effect_value": 0,
                "count": 1
            },
            {
                "id": 5,
                "name": "魂环碎片",
                "type": "MATERIAL",
                "desc": "用于合成魂环",
                "price": 200,
                "effect_value": 0,
                "count": 1
            }
        ]
        
        for item_data in default_items:
            item = Item.FromDict(item_data)
            self.mItems[item.mId] = item
            if item.mId >= self.mNextItemId:
                self.mNextItemId = item.mId + 1
        
        # 保存默认物品数据
        self.SaveItems()
    
    def SaveItems(self) -> None:
        """保存物品数据
        
        将物品数据保存到JSON文件中
        """
        try:
            # 确保目录存在
            directory = os.path.dirname(self.mDataFile)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            data = {
                "items": [item.ToDict() for item in self.mItems.values()]
            }
            
            with open(self.mDataFile, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存物品数据失败: {e}")
    
    def GetItem(self, item_id: int) -> Optional[Item]:
        """获取物品
        
        Args:
            item_id: 物品ID
            
        Returns:
            物品对象，如果不存在则返回None
        """
        return self.mItems.get(item_id)
    
    def GetItemsByType(self, item_type: ItemType) -> List[Item]:
        """根据类型获取物品
        
        Args:
            item_type: 物品类型
            
        Returns:
            物品列表
        """
        return [item for item in self.mItems.values() if item.mType == item_type]
    
    def GetAllItems(self) -> List[Item]:
        """获取所有物品
        
        Returns:
            物品列表
        """
        return list(self.mItems.values())
    
    def CreateItem(self, item_data: Dict) -> Item:
        """创建物品
        
        Args:
            item_data: 物品数据
            
        Returns:
            物品对象
        """
        # 分配物品ID
        item_id = self.mNextItemId
        self.mNextItemId += 1
        
        # 创建物品
        item_data["id"] = item_id
        item = Item.FromDict(item_data)
        self.mItems[item_id] = item
        
        # 保存物品数据
        self.SaveItems()
        
        return item
    
    def RemoveItem(self, item_id: int) -> bool:
        """移除物品
        
        Args:
            item_id: 物品ID
            
        Returns:
            如果移除成功则返回True，否则返回False
        """
        if item_id in self.mItems:
            del self.mItems[item_id]
            self.SaveItems()
            return True
        return False
    
    def UpdateItem(self, item: Item) -> bool:
        """更新物品
        
        Args:
            item: 物品对象
            
        Returns:
            如果更新成功则返回True，否则返回False
        """
        if item.mId in self.mItems:
            self.mItems[item.mId] = item
            self.SaveItems()
            return True
        return False
