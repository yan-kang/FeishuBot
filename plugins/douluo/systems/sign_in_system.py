from typing import Dict, Any, Optional, Tuple, TYPE_CHECKING
from douluo.utils.time_helper import TimeHelper
from douluo.utils.random_helper import RandomHelper
from douluo.core.player import Player

if TYPE_CHECKING:
    from douluo.core.item import Item


class SignInSystem:
    """签到系统类"""
    
    def __init__(self, player: Player):
        """初始化签到系统
        
        Args:
            player: 玩家对象
        """
        self.mPlayer = player
        self.mBaseRewards = {
            "gold": 100,
            "exp": 50
        }
        self.mConsecutiveRewards = {
            3: {"gold": 50},
            7: {"gold": 200, "item": "随机道具"},
            15: {"gold": 500, "soul_stone": 10},
            30: {"gold": 1000, "soul_ring_fragment": 1}
        }
        self.mRewardPool = ["经验丹", "魂力药剂", "魂石", "魂环碎片"]
    
    def CanSignIn(self) -> bool:
        """检查是否可以签到
        
        Returns:
            如果今天还未签到则返回True，否则返回False
        """
        current_time = TimeHelper.GetCurrentTimestamp()
        return not TimeHelper.IsSameDay(self.mPlayer.mLastSignTime, current_time)
    
    def SignIn(self) -> Dict[str, Any]:
        """执行签到
        
        Returns:
            签到奖励字典
        """
        if not self.CanSignIn():
            return {"error": "今天已经签到过了！"}
        
        # 更新签到时间和连续签到天数
        current_time = TimeHelper.GetCurrentTimestamp()
        
        # 检查是否是连续签到
        days_since_last_sign = TimeHelper.GetDaysBetween(self.mPlayer.mLastSignTime, current_time)
        if days_since_last_sign == 1:
            # 连续签到
            self.mPlayer.mConsecutiveSignDays += 1
        else:
            # 中断了连续签到，重置为1
            self.mPlayer.mConsecutiveSignDays = 1
        
        self.mPlayer.mLastSignTime = current_time
        
        # 计算签到奖励
        rewards = self.CalculateRewards()
        
        # 发放奖励
        self.GiveRewards(rewards)
        
        # 更新任务进度并自动领取奖励
        from douluo.data.task_manager import TaskManager
        from douluo.core.task import TaskStatus
        task_manager = TaskManager()
        for task in task_manager.GetAllTasks():
            if "sign_in" in task.mTarget:
                task.UpdateProgress("sign_in", 1)
                # 如果任务完成，自动领取奖励
                if task.mStatus == TaskStatus.COMPLETED:
                    task_rewards = task.ClaimReward()
                    if task_rewards:
                        self.GiveRewards(task_rewards)
                        print(f"任务'{task.mName}'奖励已自动领取！")
                task_manager.UpdateTask(task)
        
        # 计算连续签到奖励
        consecutive_days = self.mPlayer.mConsecutiveSignDays
        if consecutive_days in self.mConsecutiveRewards:
            print(f"恭喜！达成连续签到{consecutive_days}天里程碑！")
        
        return rewards
    
    def CalculateRewards(self) -> Dict[str, Any]:
        """计算签到奖励
        
        Returns:
            签到奖励字典
        """
        rewards = {}
        
        # 基础奖励
        rewards.update(self.mBaseRewards)
        
        # 连续签到奖励
        consecutive_days = self.mPlayer.mConsecutiveSignDays
        if consecutive_days in self.mConsecutiveRewards:
            consecutive_reward = self.mConsecutiveRewards[consecutive_days]
            rewards.update(consecutive_reward)
            
            # 如果有随机道具，从奖励池中随机选择
            if "item" in consecutive_reward:
                rewards["item"] = RandomHelper.RandomChoice(self.mRewardPool)
        
        return rewards
    
    def GiveRewards(self, rewards: Dict[str, Any]) -> None:
        """发放奖励
        
        Args:
            rewards: 奖励字典
        """
        # 发放金币
        if "gold" in rewards:
            gold = rewards["gold"]
            self.mPlayer.AddGold(gold)
        
        # 发放经验
        if "exp" in rewards:
            exp = rewards["exp"]
            self.mPlayer.AddExp(exp)
        
        # 发放魂石
        if "soul_stone" in rewards:
            soul_stone = rewards["soul_stone"]
            self.mPlayer.AddSoulStone(soul_stone)
        
        # 发放物品
        if "item" in rewards:
            item_name = rewards["item"]
            self.GiveItemToPlayer(item_name)
        
        # 发放魂环碎片
        if "soul_ring_fragment" in rewards:
            fragment_count = rewards["soul_ring_fragment"]
            self.GiveItemToPlayer("魂环碎片", fragment_count)
    
    def GiveItemToPlayer(self, item_name: str, count: int = 1) -> None:
        """发放物品给玩家
        
        Args:
            item_name: 物品名称
            count: 物品数量
        """
        from douluo.core.item import Item
        from douluo.core.data_types import ItemType
        from douluo.data.item_manager import ItemManager
        
        item_manager = ItemManager()
        
        # 查找物品
        for item in item_manager.GetAllItems():
            if item.mName == item_name:
                # 创建新的物品实例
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
                print(f"获得物品：{item_name}×{count}")
                return
        
        # 如果物品不存在于物品管理器中，创建一个默认物品
        new_item = Item(
            mId=9999,
            mName=item_name,
            mType=ItemType.SPECIAL,
            mDesc=f"特殊物品：{item_name}",
            mPrice=100,
            mEffectValue=0,
            mCount=count
        )
        self.AddItemToInventory(new_item)
        print(f"获得物品：{item_name}×{count}")
    
    def AddItemToInventory(self, item: "Item") -> None:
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
        # 使用物品ID作为key，如果ID冲突则使用新的ID
        new_id = item.mId
        while new_id in inventory:
            new_id += 1000
        inventory[new_id] = item
    
    def GetSignInStatus(self) -> Dict[str, Any]:
        """获取签到状态
        
        Returns:
            签到状态字典
        """
        current_time = TimeHelper.GetCurrentTimestamp()
        can_sign_in = self.CanSignIn()
        
        # 计算下次签到时间
        last_sign_date = TimeHelper.TimestampToDatetime(self.mPlayer.mLastSignTime)
        next_sign_date = TimeHelper.TimestampToDatetime(current_time)
        
        status = {
            "can_sign_in": can_sign_in,
            "consecutive_days": self.mPlayer.mConsecutiveSignDays,
            "last_sign_time": TimeHelper.FormatTimestamp(self.mPlayer.mLastSignTime),
            "next_sign_time": TimeHelper.FormatTimestamp(current_time + 86400)  # 24小时后
        }
        
        # 显示即将到来的连续签到奖励
        upcoming_rewards = []
        for days, reward in self.mConsecutiveRewards.items():
            if days > self.mPlayer.mConsecutiveSignDays:
                upcoming_rewards.append({"days": days, "reward": reward})
        
        if upcoming_rewards:
            status["upcoming_rewards"] = upcoming_rewards
        
        return status
    
    def HandleSignIn(self) -> str:
        """处理签到操作
        
        Returns:
            签到结果字符串
        """
        if not self.CanSignIn():
            return "今天已经签到过了！"
        
        rewards = self.SignIn()
        
        if "error" in rewards:
            return rewards["error"]
        
        # 构建奖励信息
        reward_info = "签到成功！获得以下奖励：\n"
        
        if "gold" in rewards:
            reward_info += f"- 金币×{rewards['gold']}\n"
        
        if "exp" in rewards:
            reward_info += f"- 经验×{rewards['exp']}\n"
        
        if "soul_stone" in rewards:
            reward_info += f"- 魂石×{rewards['soul_stone']}\n"
        
        if "item" in rewards:
            reward_info += f"- {rewards['item']}×1\n"
        
        if "soul_ring_fragment" in rewards:
            reward_info += f"- 魂环碎片×{rewards['soul_ring_fragment']}\n"
        
        reward_info += f"连续签到{self.mPlayer.mConsecutiveSignDays}天！"
        
        return reward_info
