from typing import Dict, Any, Optional
from douluo.core.player import Player
from douluo.core.soul_beast import SoulBeast
from douluo.systems.battle_system import BattleSystem
from douluo.ui.ui_helper import UIHelper
from douluo.utils.random_helper import RandomHelper

class HuntSystem:
    """猎魂系统类"""
    
    def __init__(self, player: Player):
        """初始化猎魂系统
        
        Args:
            player: 玩家对象
        """
        self.mPlayer = player
        self.mBattleSystem = BattleSystem(player)
    
    def EnterSoulHuntingForest(self) -> Dict[str, Any]:
        """进入猎魂森林
        
        Returns:
            猎魂结果字典
        """
        UIHelper.PrintTitle("猎魂森林")
        print("你进入了猎魂森林，这里充满了各种魂兽...")
        
        # 随机遇到魂兽的概率
        encounter_chance = 80  # 80%的概率遇到魂兽
        
        if RandomHelper.RandomPercent(encounter_chance):
            # 遇到魂兽
            soul_beast = SoulBeast.GenerateRandomSoulBeast(self.mPlayer.mLevel, self.mPlayer.mHuntYearAdjustment)
            print(f"你遇到了{soul_beast.mName}（{soul_beast.GetYearLimitDesc()}）！")
            
            # 询问是否战斗
            choice = UIHelper.GetInput("是否与之战斗？(y/n)")
            if choice.lower() == 'y':
                # 开始战斗
                battle_result = self.mBattleSystem.StartBattle(soul_beast)
                return battle_result
            else:
                print("你选择了离开。")
                return {"result": "escape"}
        else:
            # 没有遇到魂兽
            print("你在猎魂森林中搜索了一圈，没有遇到魂兽。")
            return {"result": "no_encounter"}
    
    def HuntSoulBeast(self) -> Dict[str, Any]:
        """主动猎魂
        
        Returns:
            猎魂结果字典
        """
        # 生成一个适合玩家等级的魂兽
        soul_beast = SoulBeast.GenerateRandomSoulBeast(self.mPlayer.mLevel, self.mPlayer.mHuntYearAdjustment)
        
        print(f"你发现了{soul_beast.mName}（{soul_beast.GetYearLimitDesc()}），准备战斗！")
        
        # 开始战斗
        battle_result = self.mBattleSystem.StartBattle(soul_beast)
        
        return battle_result
    
    def ShowHuntMenu(self) -> None:
        """显示猎魂菜单
        
        让玩家选择猎魂方式
        """
        UIHelper.PrintTitle("猎魂系统")
        
        # 显示魂环槽位信息
        current_soul_rings = len(self.mPlayer.mSoulRings)
        max_soul_rings = self.mPlayer.mLevel // 10
        available_slots = max(0, min(max_soul_rings, 10) - current_soul_rings)
        
        print(f"当前等级：{self.mPlayer.mLevel}级")
        print(f"魂环数量：{current_soul_rings}/10")
        print(f"可获取魂环：{available_slots}个")
        
        if current_soul_rings < max_soul_rings and current_soul_rings < 10:
            print("【提示】你现在可以获取新的魂环！")
        elif current_soul_rings >= 10:
            print("【提示】你的魂环已满！")
        else:
            next_ring_level = (current_soul_rings + 1) * 10
            print(f"【提示】需要达到{next_ring_level}级才能获取第{current_soul_rings + 1}个魂环")
        
        UIHelper.PrintSeparator()
        
        print("1. 进入猎魂森林（随机遇到魂兽）")
        print("2. 主动猎魂（直接挑战魂兽）")
        print("3. 退出")
        
        choice = UIHelper.GetIntegerInput("请选择选项", 1, 3)
        if choice is None:
            return
        
        if choice == 1:
            # 进入猎魂森林
            result = self.EnterSoulHuntingForest()
            self.ShowHuntResult(result)
        elif choice == 2:
            # 主动猎魂
            result = self.HuntSoulBeast()
            self.ShowHuntResult(result)
        elif choice == 3:
            # 退出
            return
    
    def ShowHuntResult(self, result: Dict[str, Any]) -> None:
        """显示猎魂结果
        
        Args:
            result: 猎魂结果字典
        """
        UIHelper.PrintSeparator()
        
        if result.get("result") == "win":
            print("猎魂成功！")
            print(f"获得经验：{result.get('exp_reward', 0)}")
            print(f"获得金币：{result.get('gold_reward', 0)}")
            print(f"获得魂环：{result.get('soul_ring', '无')}")
            
            # 更新任务进度
            from douluo.data.task_manager import TaskManager
            task_manager = TaskManager()
            for task in task_manager.GetAllTasks():
                if "hunt_soul" in task.mTarget:
                    task.UpdateProgress("hunt_soul", 1)
                    task_manager.UpdateTask(task)
        elif result.get("result") == "fail":
            print("猎魂失败！")
        elif result.get("result") == "escape":
            print("你选择了逃跑。")
        elif result.get("result") == "no_encounter":
            print("没有遇到魂兽。")
        
        # 更新任务进度
        from douluo.data.task_manager import TaskManager
        task_manager = TaskManager()
        for task in task_manager.GetAllTasks():
            if "hunt_soul" in task.mTarget:
                task.UpdateProgress("hunt_soul", 1)
                task_manager.UpdateTask(task)
        
        UIHelper.PrintSeparator()
