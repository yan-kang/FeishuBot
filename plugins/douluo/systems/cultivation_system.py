from typing import Dict, Any, Optional
import time
from datetime import datetime, timedelta
from douluo.core.player import Player
from douluo.core.data_types import CultivationPlace
from douluo.ui.ui_helper import UIHelper

class CultivationSystem:
    """修炼系统类"""
    
    def __init__(self, player: Player):
        """初始化修炼系统
        
        Args:
            player: 玩家对象
        """
        self.mPlayer = player
        self.mCultivationPlaces = {
            CultivationPlace.NEWBIE_VILLAGE: {
                "name": "新手村",
                "unlock_level": 1,
                "exp_multiplier": 1.0,
                "description": "适合新手的修炼场所"
            },
            CultivationPlace.SOUL_HUNTING_FOREST: {
                "name": "猎魂森林",
                "unlock_level": 10,
                "exp_multiplier": 1.5,
                "description": "适合中级魂师的修炼场所"
            },
            CultivationPlace.STAR_DOU_FOREST: {
                "name": "星斗大森林",
                "unlock_level": 30,
                "exp_multiplier": 2.0,
                "description": "适合高级魂师的修炼场所"
            },
            CultivationPlace.SUNSET_FOREST: {
                "name": "落日森林",
                "unlock_level": 50,
                "exp_multiplier": 2.5,
                "description": "适合魂王级别的修炼场所"
            },
            CultivationPlace.SEA_GOD_ISLAND: {
                "name": "海神岛",
                "unlock_level": 70,
                "exp_multiplier": 3.0,
                "description": "适合魂圣级别的修炼场所"
            }
        }
    
    def GetAvailablePlaces(self) -> Dict[CultivationPlace, Dict[str, Any]]:
        """获取可使用的修炼地点
        
        Returns:
            可使用的修炼地点字典
        """
        available_places = {}
        for place, info in self.mCultivationPlaces.items():
            if self.mPlayer.mLevel >= info["unlock_level"]:
                available_places[place] = info
        return available_places
    
    def CanCultivateToday(self) -> tuple[bool, int]:
        """检查今天是否还可以修炼
        
        Returns:
            (是否可以修炼，剩余次数)
        """
        today = datetime.now().strftime("%Y-%m-%d")
        last_date = self.mPlayer.mLastCultivationDate if hasattr(self.mPlayer, 'mLastCultivationDate') else None
        count = self.mPlayer.mCultivationCountToday if hasattr(self.mPlayer, 'mCultivationCountToday') else 0
        
        # 如果日期不同，重置计数
        if last_date != today:
            return True, 3
        
        # 检查剩余次数
        remaining = 3 - count
        return remaining > 0, remaining
    
    def RecordCultivation(self, hours: int):
        """记录修炼
        
        Args:
            hours: 修炼时长
        """
        today = datetime.now().strftime("%Y-%m-%d")
        self.mPlayer.mLastCultivationDate = today
        
        if not hasattr(self.mPlayer, 'mCultivationCountToday'):
            self.mPlayer.mCultivationCountToday = 0
        
        self.mPlayer.mCultivationCountToday += 1
    
    def CalculateExp(self, level: int, hours: int, multiplier: float) -> int:
        """计算修炼获得的经验
        
        设计目标：24 小时修炼≈升 1 级
        升级所需经验 = level * 100
        每小时经验 = (level * 100) / 24 * 地点倍率
        
        Args:
            level: 玩家等级
            hours: 修炼时长
            multiplier: 地点倍率
            
        Returns:
            获得的经验值
        """
        # 基础经验：升级所需经验 / 24 小时
        base_exp_per_hour = (level * 100) / 24
        
        # 应用地点倍率
        total_exp = int(base_exp_per_hour * hours * multiplier)
        
        # 最少获得 1 点经验
        return max(1, total_exp)
    
    def Cultivate(self, place: CultivationPlace, hours: int, use_potion: bool = False) -> Dict[str, Any]:
        """执行修炼
        
        Args:
            place: 修炼地点
            hours: 修炼时间（小时）
            use_potion: 是否使用魂力药剂加速
            
        Returns:
            修炼结果字典
        """
        # 检查每日修炼次数
        can_cultivate, remaining = self.CanCultivateToday()
        if not can_cultivate:
            return {"error": "今日修炼次数已达上限（3 次/天），请明日再来！"}
        
        # 检查修炼地点是否可用
        if place not in self.mCultivationPlaces:
            return {"error": "无效的修炼地点！"}
        
        place_info = self.mCultivationPlaces[place]
        if self.mPlayer.mLevel < place_info["unlock_level"]:
            return {"error": f"需要{place_info['unlock_level']}级才能在{place_info['name']}修炼！"}
        
        # 检查修炼时间是否有效
        if hours <= 0 or hours > 24:
            return {"error": "修炼时间必须在 1-24 小时之间！"}
        
        # 计算经验（根据等级动态调整）
        total_exp = self.CalculateExp(self.mPlayer.mLevel, hours, place_info["exp_multiplier"])
        
        # 如果使用魂力药剂，额外增加 50% 经验
        if use_potion:
            # 检查背包是否有魂力药剂
            has_potion = False
            for item_id, item in list(self.mPlayer.mInventory.items()):
                if item.mName == "魂力药剂" and item.mCount > 0:
                    item.mCount -= 1
                    if item.mCount <= 0:
                        del self.mPlayer.mInventory[item_id]
                    has_potion = True
                    break
            
            if has_potion:
                bonus_exp = int(total_exp * 0.5)
                total_exp += bonus_exp
                print("使用了魂力药剂，经验获得额外 50% 加成！")
            else:
                print("背包中没有魂力药剂，无法获得额外加成！")
        
        # 模拟修炼过程
        print(f"在{place_info['name']}开始修炼，预计获得{total_exp}点经验...")
        
        # 显示修炼进度
        for i in range(1, min(hours, 5) + 1):  # 最多显示 5 次进度
            time.sleep(0.1)  # 模拟时间流逝
            progress = i / max(hours, 5) * 100
            print(f"修炼进度：{int(progress)}%", end="\r")
        print()
        
        # 发放经验
        self.mPlayer.AddExp(total_exp)
        
        # 记录修炼
        self.RecordCultivation(hours)
        
        # 修炼时恢复生命值和魂力值（使用包含武魂加成的总属性）
        hp_recover_per_hour = int(self.mPlayer.GetTotalMaxHp() * 0.1)
        mp_recover_per_hour = int(self.mPlayer.GetTotalMaxMp() * 0.15)
        total_hp_recover = hp_recover_per_hour * hours
        total_mp_recover = mp_recover_per_hour * hours
        self.mPlayer.Heal(total_hp_recover)
        self.mPlayer.RestoreMp(total_mp_recover)
        print(f"修炼期间恢复：生命 +{total_hp_recover}，魂力 +{total_mp_recover}")
        
        # 更新任务进度
        from douluo.data.task_manager import TaskManager
        task_manager = TaskManager()
        for task in task_manager.GetAllTasks():
            if "cultivation" in task.mTarget:
                current_value = task.mProgress.get("cultivation", 0)
                task.mProgress["cultivation"] = current_value + hours
                task_manager.UpdateTask(task)
        
        return {
            "success": True,
            "place": place_info["name"],
            "hours": hours,
            "exp_gained": total_exp,
            "multiplier": place_info["exp_multiplier"],
            "hp_recovered": total_hp_recover,
            "mp_recovered": total_mp_recover,
            "remaining_today": remaining - 1
        }
    
    def ShowCultivationMenu(self) -> None:
        """显示修炼菜单
        
        让玩家选择修炼地点和时间
        """
        UIHelper.PrintTitle("修炼系统")
        
        # 显示每日修炼次数
        can_cultivate, remaining = self.CanCultivateToday()
        print(f"📅 今日修炼次数：{remaining}/3")
        if not can_cultivate:
            print("❌ 今日修炼次数已用完，请明日再来")
            return
        
        UIHelper.PrintSeparator()
        
        # 显示可使用的修炼地点
        available_places = self.GetAvailablePlaces()
        if not available_places:
            print("没有可用的修炼地点！")
            return
        
        print("可使用的修炼地点：")
        UIHelper.PrintSeparator()
        
        for i, (place, info) in enumerate(available_places.items(), 1):
            print(f"{i}. {info['name']}")
            print(f"   解锁等级：{info['unlock_level']}级")
            print(f"   经验倍率：{info['exp_multiplier']}x")
            print(f"   描述：{info['description']}")
            # 显示预估经验（24 小时）
            est_exp = self.CalculateExp(self.mPlayer.mLevel, 24, info["exp_multiplier"])
            print(f"   24 小时预估经验：{est_exp}（约升{est_exp / (self.mPlayer.mLevel * 100):.1f}级）")
            UIHelper.PrintSeparator()
        
        # 让玩家选择修炼地点
        choice = UIHelper.GetIntegerInput("请选择修炼地点", 1, len(available_places))
        if choice is None:
            return
        
        selected_place = list(available_places.keys())[choice - 1]
        place_info = available_places[selected_place]
        
        # 让玩家选择修炼时间
        hours = UIHelper.GetIntegerInput("请输入修炼时间（1-24 小时）", 1, 24)
        if hours is None:
            return
        
        # 显示预估经验
        est_exp = self.CalculateExp(self.mPlayer.mLevel, hours, place_info["exp_multiplier"])
        print(f"\n预估获得经验：{est_exp}点")
        
        # 询问是否使用魂力药剂
        use_potion_input = UIHelper.GetInput("是否使用魂力药剂加速修炼？(y/n)")
        use_potion = use_potion_input.lower() == 'y'
        
        # 执行修炼
        result = self.Cultivate(selected_place, hours, use_potion)
        
        if "error" in result:
            print(f"修炼失败：{result['error']}")
        else:
            print(f"\n✅ 修炼成功！")
            print(f"在{result['place']}修炼了{result['hours']}小时")
            print(f"获得了{result['exp_gained']}点经验")
            print(f"经验倍率：{result['multiplier']}x")
            print(f"恢复生命：{result['hp_recovered']}，恢复魂力：{result['mp_recovered']}")
            print(f"今日剩余修炼次数：{result['remaining_today']}次")
