from typing import Optional, Dict, Any
import os
from douluo.core.player import Player
from douluo.core.martial_soul import MartialSoul
from douluo.ui.ui_helper import UIHelper
from douluo.ui.menu_manager import MenuManager
from douluo.utils.json_helper import JsonHelper
from douluo.core.data_types import MartialSoulType, MartialSoulQuality

class Game:
    """游戏主类"""
    
    def __init__(self):
        """初始化游戏"""
        self.mPlayer: Optional[Player] = None
        self.mIsRunning: bool = False
        self.mMenuManager: MenuManager = MenuManager()
        self.mCommandHandlers: Dict[str, callable] = {}
        self.mDataDir: str = "data/players"
        
        # 初始化命令处理器
        self.InitCommandHandlers()
        # 初始化菜单
        self.InitMenus()
    
    def InitCommandHandlers(self) -> None:
        """初始化命令处理器
        
        注册各种游戏命令及其对应的处理函数
        """
        self.mCommandHandlers = {
            "菜单": self.ShowMainMenu,
            "签到": self.HandleSignIn,
            "状态": self.HandleStatus,
            "修炼": self.HandleCultivation,
            "猎魂": self.HandleSoulHunt,
            "背包": self.HandleInventory,
            "商店": self.HandleShop,
            "任务": self.HandleTask,
            "魂环": self.HandleSoulRing,
            "魂技": self.HandleSoulSkill,
            "恢复": self.HandleRecover,
            "好友": self.HandleFriend,
            "排行": self.HandleRanking,
            "帮助": self.HandleHelp,
            "退出": self.HandleExit
        }
    
    def InitMenus(self) -> None:
        """初始化菜单
        
        设置游戏的各种菜单及其选项
        """
        # 主菜单
        main_menu_options = {
            "签到": self.HandleSignIn,
            "状态": self.HandleStatus,
            "修炼": self.HandleCultivation,
            "猎魂": self.HandleSoulHunt,
            "背包": self.HandleInventory,
            "商店": self.HandleShop,
            "任务": self.HandleTask,
            "魂环": self.HandleSoulRing,
            "魂技": self.HandleSoulSkill,
            "帮助": self.HandleHelp,
            "退出": self.HandleExit
        }
        self.mMenuManager.AddMenu("主菜单", main_menu_options)
    
    def Initialize(self) -> bool:
        """初始化游戏
        
        加载玩家数据，如果没有则创建新玩家
        
        Returns:
            如果初始化成功则返回True，否则返回False
        """
        print("欢迎来到斗罗大陆文字游戏！")
        print("正在初始化游戏...")
        
        # 确保数据目录存在
        os.makedirs(self.mDataDir, exist_ok=True)
        
        # 尝试加载玩家数据
        player_files = [f for f in os.listdir(self.mDataDir) if f.endswith('.json')]
        
        if player_files:
            # 有存档，询问是否加载
            load_choice = UIHelper.GetInput("检测到存档，是否加载？(y/n)")
            if load_choice.lower() == 'y':
                # 加载第一个存档
                player_file = os.path.join(self.mDataDir, player_files[0])
                if self.LoadPlayer(player_file):
                    print(f"成功加载玩家 {self.mPlayer.mName}！")
                    return True
        
        # 没有存档或加载失败，创建新玩家
        if self.CreatePlayer():
            print(f"成功创建新玩家 {self.mPlayer.mName}！")
            return True
        
        return False
    
    def CreatePlayer(self) -> bool:
        """创建新玩家
        
        引导用户输入玩家信息，创建新的玩家角色
        
        Returns:
            如果创建成功则返回True，否则返回False
        """
        UIHelper.PrintTitle("创建新角色")
        
        # 获取玩家名称
        name = UIHelper.GetInput("请输入玩家名称")
        if not name:
            print("玩家名称不能为空！")
            return False
        
        # 创建玩家对象
        self.mPlayer = Player(mName=name)
        
        # 随机生成武魂
        self.GenerateMartialSoul()
        
        # 保存玩家数据
        if self.SavePlayer():
            return True
        
        return False
    
    def GenerateMartialSoul(self) -> None:
        """随机生成武魂
        
        为新玩家随机生成一个武魂，包括类型和品质
        从武魂数据文件中读取武魂列表
        """
        from douluo.data.martial_soul_manager import GetSoulManager
        from douluo.utils.random_helper import RandomHelper
        
        # 使用武魂管理器从数据文件读取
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
            
            # 创建武魂对象
            self.mPlayer.mMartialSoul = MartialSoul(
                mName=soul_name,
                mType=soul_type,
                mQuality=soul_quality
            )
            
            print(f"恭喜你获得了武魂：{soul_name}（{soul_type.value}，{soul_quality.value}品质）！")
            print(f"描述：{soul_data.get('description', '暂无描述')}")
        else:
            # 数据文件加载失败，使用默认武魂
            print("[警告] 武魂数据加载失败，使用默认武魂")
            self.mPlayer.mMartialSoul = MartialSoul(
                mName="蓝银草",
                mType=MartialSoulType.PLANT,
                mQuality=MartialSoulQuality.COMMON
            )
            print(f"恭喜你获得了武魂：蓝银草（植物武魂，普通品质）！")
    
    def Run(self) -> None:
        """游戏主循环
        
        处理用户输入的命令，执行对应的游戏逻辑
        """
        self.mIsRunning = True
        
        while self.mIsRunning:
            # 显示游戏标题和玩家信息
            self.ShowGameHeader()
            
            # 获取用户命令
            command = UIHelper.GetInput("请输入命令（输入'帮助'查看所有命令）")
            
            # 处理命令
            self.ProcessCommand(command)
    
    def ShowGameHeader(self) -> None:
        """显示游戏标题和玩家信息
        
        在每次命令输入前显示游戏标题和玩家当前状态
        """
        UIHelper.PrintSeparator()
        UIHelper.PrintCenter("斗罗大陆文字游戏")
        UIHelper.PrintSeparator()
        
        if self.mPlayer:
            print(f"玩家：{self.mPlayer.mName}  等级：{self.mPlayer.mLevel}")
            print(f"生命：{self.mPlayer.mHp}/{self.mPlayer.GetTotalMaxHp()}  魂力：{self.mPlayer.mMp}/{self.mPlayer.GetTotalMaxHp()}")
            print(f"攻击：{self.mPlayer.GetTotalAttack()}  防御：{self.mPlayer.GetTotalDefense()}")
            print(f"武魂：{self.mPlayer.mMartialSoul.mName if self.mPlayer.mMartialSoul else '无'}")
            print(f"魂环：{self.mPlayer.GetSoulRingsDisplay()}  金币：{self.mPlayer.mGold}")
        
        UIHelper.PrintSeparator()
    
    def ProcessCommand(self, command: str) -> None:
        """处理用户命令
        
        根据用户输入的命令，调用对应的处理函数
        
        Args:
            command: 用户输入的命令
        """
        # 去除命令两边的空格
        command = command.strip()
        
        # 检查玩家是否死亡，限制可执行的操作
        # 死亡期间只允许不涉及角色活动的操作（查看类、系统类）
        if self.mPlayer and not self.mPlayer.IsAlive():
            allowed_commands_when_dead = [
                "签到",      # 系统奖励
                "背包",      # 查看背包
                "商店",      # 查看商店
                "状态",      # 查看状态
                "魂环",      # 查看魂环
                "魂技",      # 查看魂技
                "任务",      # 查看任务
                "排行",      # 查看排行
                "好友",      # 查看好友
                "菜单",      # 显示菜单
                "帮助",      # 查看帮助
                "退出"       # 退出游戏
            ]
            if command not in allowed_commands_when_dead:
                print("您已死亡！无法进行需要角色活动的操作。")
                print("请在背包中使用复活丹复活，或前往恢复系统进行复活。")
                print("当前可操作：签到、背包、商店、状态、魂环、魂技、任务、排行、好友、菜单、帮助、退出")
                return
        
        # 查找命令处理器
        if command in self.mCommandHandlers:
            handler = self.mCommandHandlers[command]
            try:
                handler()
            except Exception as e:
                print(f"执行命令时出错: {e}")
        else:
            print(f"未知命令: {command}")
            print("输入'帮助'查看所有可用命令")
    
    def ShowMainMenu(self) -> None:
        """显示主菜单
        
        显示游戏的主菜单，让用户选择要执行的操作
        """
        self.mMenuManager.ShowMainMenu()
    
    def HandleSignIn(self) -> None:
        """处理签到命令
        
        执行每日签到逻辑，领取签到奖励
        """
        from douluo.systems.sign_in_system import SignInSystem
        
        if not self.mPlayer:
            print("玩家未初始化！")
            return
        
        sign_in_system = SignInSystem(self.mPlayer)
        result = sign_in_system.HandleSignIn()
        print(result)
        
        # 保存玩家数据
        self.SavePlayer()
    
    def HandleStatus(self) -> None:
        """处理状态命令
        
        显示玩家当前状态信息
        """
        if not self.mPlayer:
            print("玩家未初始化！")
            return
        
        UIHelper.PrintTitle("角色状态")
        status = self.mPlayer.GetStatus()
        
        for key, value in status.items():
            UIHelper.PrintKeyValue(key, str(value))
        
        # 如果有武魂，显示武魂状态
        if self.mPlayer.mMartialSoul:
            UIHelper.PrintSeparator()
            UIHelper.PrintCenter("武魂状态")
            soul_status = self.mPlayer.mMartialSoul.GetStatus()
            for key, value in soul_status.items():
                UIHelper.PrintKeyValue(key, str(value))
    
    def HandleCultivation(self) -> None:
        """处理修炼命令
        
        执行修炼逻辑，获取经验值
        """
        from douluo.systems.cultivation_system import CultivationSystem
        
        if not self.mPlayer:
            print("玩家未初始化！")
            return
        
        cultivation_system = CultivationSystem(self.mPlayer)
        cultivation_system.ShowCultivationMenu()
        
        # 保存玩家数据
        self.SavePlayer()
    
    def HandleSoulHunt(self) -> None:
        """处理猎魂命令
        
        进入猎魂森林，猎杀魂兽获取魂环
        """
        from douluo.systems.hunt_system import HuntSystem
        
        if not self.mPlayer:
            print("玩家未初始化！")
            return
        
        hunt_system = HuntSystem(self.mPlayer)
        hunt_system.ShowHuntMenu()
        
        # 保存玩家数据
        self.SavePlayer()
    
    def HandleInventory(self) -> None:
        """处理背包命令
        
        显示玩家背包中的物品
        """
        from douluo.systems.inventory_system import InventorySystem
        from douluo.data.item_manager import ItemManager
        
        if not self.mPlayer:
            print("玩家未初始化！")
            return
        
        # 初始化物品管理器
        item_manager = ItemManager()
        inventory_system = InventorySystem(self.mPlayer, item_manager)
        inventory_system.ShowInventory()
        
        # 保存玩家数据
        self.SavePlayer()
    
    def HandleSoulSkill(self) -> None:
        """处理魂技命令
        
        显示玩家的魂技信息，支持查看详情和升级魂技
        """
        if not self.mPlayer:
            print("玩家未初始化！")
            return
        
        while True:
            UIHelper.PrintTitle("魂技系统")
            
            if not self.mPlayer.mSoulSkills:
                print("你还没有学习魂技！")
                print("提示：获取魂环时会自动领悟对应的魂技。")
                input("按回车返回...")
                return
            
            # 显示魂技列表
            for i, skill in enumerate(self.mPlayer.mSoulSkills, 1):
                status_icon = "✓" if skill.IsAvailable() else "⏳"
                print(f"[{i}] {skill.mName}（{skill.mType.value}）{status_icon}")
                print(f"    伤害：{skill.mDamage}  魂力消耗：{skill.mMpCost}  等级：{skill.mLevel}")
            
            print("\n1. 查看魂技详情")
            print("2. 升级魂技")
            print("3. 返回")
            
            choice = UIHelper.GetInput("请选择操作")
            
            if choice == "1":
                # 查看魂技详情
                skill_choice = UIHelper.GetInput("请选择魂技编号")
                if skill_choice.isdigit():
                    index = int(skill_choice) - 1
                    if 0 <= index < len(self.mPlayer.mSoulSkills):
                        skill = self.mPlayer.mSoulSkills[index]
                        UIHelper.PrintTitle(f"{skill.mName} 详情")
                        skill_status = skill.GetStatus()
                        for key, value in skill_status.items():
                            UIHelper.PrintKeyValue(key, str(value))
                        input("\n按回车返回...")
                    else:
                        print("无效的魂技编号！")
                else:
                    print("请输入有效的数字！")
                    
            elif choice == "2":
                # 升级魂技
                skill_choice = UIHelper.GetInput("请选择要升级的魂技编号")
                if skill_choice.isdigit():
                    index = int(skill_choice) - 1
                    if 0 <= index < len(self.mPlayer.mSoulSkills):
                        skill = self.mPlayer.mSoulSkills[index]
                        
                        upgrade_cost = skill.mLevel * 5  # 升级消耗魂石
                        
                        print(f"\n升级 {skill.mName} 到 {skill.mLevel + 1} 级")
                        print(f"需要消耗：{upgrade_cost} 魂石")
                        print(f"当前魂石：{self.mPlayer.mSoulStone}")
                        
                        if self.mPlayer.mSoulStone >= upgrade_cost:
                            confirm = UIHelper.GetInput("确认升级？(y/n)")
                            if confirm.lower() == 'y':
                                self.mPlayer.mSoulStone -= upgrade_cost
                                skill.LevelUp()
                                print(f"升级成功！剩余魂石：{self.mPlayer.mSoulStone}")
                                self.SavePlayer()
                            else:
                                print("取消升级！")
                        else:
                            print(f"魂石不足！还需要 {upgrade_cost - self.mPlayer.mSoulStone} 魂石")
                    else:
                        print("无效的魂技编号！")
                else:
                    print("请输入有效的数字！")
                    
            elif choice == "3":
                # 返回
                break
            else:
                print("无效的选择！")
    
    def HandleShop(self) -> None:
        """处理商店命令
        
        进入商店购买物品
        """
        from douluo.systems.shop_system import ShopSystem
        from douluo.data.item_manager import ItemManager
        
        if not self.mPlayer:
            print("玩家未初始化！")
            return
        
        # 初始化物品管理器
        item_manager = ItemManager()
        shop_system = ShopSystem(self.mPlayer, item_manager)
        shop_system.ShowShop()
        
        # 保存玩家数据
        self.SavePlayer()
    
    def HandleTask(self) -> None:
        """处理任务命令
        
        显示任务列表，领取任务奖励
        """
        from douluo.data.task_manager import TaskManager
        from douluo.core.task import TaskStatus
        from douluo.ui.ui_helper import UIHelper
        
        if not self.mPlayer:
            print("玩家未初始化！")
            return
        
        # 初始化任务管理器
        task_manager = TaskManager()
        
        while True:
            UIHelper.PrintTitle("任务系统")
            
            # 获取玩家可用的任务
            available_tasks = task_manager.GetAvailableTasks(self.mPlayer.mLevel)
            
            # 显示任务列表
            if not available_tasks:
                print("当前没有可用的任务！")
                break
            
            print("\n可用任务列表：")
            UIHelper.PrintSeparator()
            
            for i, task in enumerate(available_tasks, 1):
                print(f"[{i}] {task.mName} ({task.mType.value})")
                print(f"  状态: {task.mStatus.value}")
                print(f"  描述: {task.mDesc}")
                # 格式化目标和进度显示
                target_str = self.FormatTaskTarget(task.mTarget, task.mProgress)
                print(f"  {target_str}")
                # 格式化奖励显示
                reward_str = self.FormatTaskRewards(task.mRewards)
                print(f"  奖励: {reward_str}")
                UIHelper.PrintSeparator()
            
            # 提供操作选项
            print("\n操作选项：")
            print("1. 查看任务详情")
            print("2. 领取任务奖励")
            print("3. 刷新任务")
            print("4. 退出任务系统")
            
            choice = UIHelper.GetInput("请选择操作")
            
            if choice == "1":
                # 查看任务详情
                task_index = UIHelper.GetInput("请输入任务编号")
                if task_index.isdigit():
                    index = int(task_index) - 1
                    if 0 <= index < len(available_tasks):
                        task = available_tasks[index]
                        UIHelper.PrintTitle(f"任务详情: {task.mName}")
                        print(f"编号: {task.mId}")
                        print(f"名称: {task.mName}")
                        print(f"类型: {task.mType.value}")
                        print(f"描述: {task.mDesc}")
                        print(f"状态: {task.mStatus.value}")
                        target_str = self.FormatTaskTarget(task.mTarget, task.mProgress)
                        print(f"目标与进度: {target_str}")
                        reward_str = self.FormatTaskRewards(task.mRewards)
                        print(f"奖励: {reward_str}")
                        print(f"等级要求: {task.mLevelRequirement}")
                        input("按回车键返回...")
                    else:
                        print("无效的任务编号！")
            
            elif choice == "2":
                # 领取任务奖励
                task_index = UIHelper.GetInput("请输入任务编号")
                if task_index.isdigit():
                    index = int(task_index) - 1
                    if 0 <= index < len(available_tasks):
                        task = available_tasks[index]
                        if task.CanClaimReward():
                            rewards = task.ClaimReward()
                            # 发放奖励
                            for reward_type, amount in rewards.items():
                                if reward_type == "gold":
                                    self.mPlayer.AddGold(amount)
                                elif reward_type == "exp":
                                    self.mPlayer.AddExp(amount)
                                elif reward_type == "soul_stone":
                                    self.mPlayer.AddSoulStone(amount)
                            print("任务奖励领取成功！")
                            # 更新任务状态
                            task_manager.UpdateTask(task)
                            # 保存玩家数据
                            self.SavePlayer()
                        else:
                            print("该任务无法领取奖励！")
                    else:
                        print("无效的任务编号！")
            
            elif choice == "3":
                # 刷新任务
                task_manager.LoadTasks()
                print("任务列表已刷新！")
            
            elif choice == "4":
                # 退出任务系统
                break
            
            else:
                print("无效的选择！")
    
    def HandleRecover(self) -> None:
        """处理恢复命令
        
        提供生命值和魂力值恢复选项
        """
        if not self.mPlayer:
            print("玩家未初始化！")
            return
        
        UIHelper.PrintTitle("恢复系统")
        
        # 显示当前状态
        print(f"当前生命值：{self.mPlayer.mHp}/{self.mPlayer.mMaxHp}")
        print(f"当前魂力值：{self.mPlayer.mMp}/{self.mPlayer.mMaxMp}")
        UIHelper.PrintSeparator()
        
        # 检查是否死亡
        if not self.mPlayer.IsAlive():
            print("你已经死亡！需要复活。")
            print("1. 复活（恢复30%生命和20%魂力，无金币惩罚）")
            print("2. 返回")
            
            choice = UIHelper.GetInput("请选择")
            if choice == "1":
                self.mPlayer.Revive(30, 20)
                print("复活成功！")
            return
        
        # 提供恢复选项
        print("恢复选项：")
        print("1. 自动恢复（恢复5%生命和10%魂力）")
        print("2. 完全恢复（恢复全部生命和魂力）")
        print("3. 返回")
        
        choice = UIHelper.GetInput("请选择")
        
        if choice == "1":
            self.mPlayer.AutoRecover()
        elif choice == "2":
            self.mPlayer.FullRecover()
        
        # 保存玩家数据
        self.SavePlayer()
    
    def HandleSoulRing(self) -> None:
        """处理魂环命令
        
        显示玩家的魂环信息，支持查看详情和强化魂环
        """
        if not self.mPlayer:
            print("玩家未初始化！")
            return
        
        while True:
            UIHelper.PrintTitle("魂环系统")
            
            if not self.mPlayer.mSoulRings:
                print("你还没有魂环！")
                print("提示：通过猎魂击败魂兽可以获得魂环。")
                input("按回车返回...")
                return
            
            # 显示魂环列表
            print("魂环列表：")
            for i, ring in enumerate(self.mPlayer.mSoulRings, 1):
                print(f"[{i}] {ring.mName}（{ring.mColor.value}）Lv.{ring.mLevel}")
            
            print("\n1. 查看魂环详情")
            print("2. 强化魂环")
            print("3. 返回")
            
            choice = UIHelper.GetInput("请选择操作")
            
            if choice == "1":
                # 查看魂环详情
                ring_choice = UIHelper.GetInput("请选择魂环编号")
                if ring_choice.isdigit():
                    index = int(ring_choice) - 1
                    if 0 <= index < len(self.mPlayer.mSoulRings):
                        ring = self.mPlayer.mSoulRings[index]
                        UIHelper.PrintTitle(f"{ring.mName} 详情")
                        ring_status = ring.GetStatus()
                        for key, value in ring_status.items():
                            UIHelper.PrintKeyValue(key, str(value))
                        input("\n按回车返回...")
                    else:
                        print("无效的魂环编号！")
                else:
                    print("请输入有效的数字！")
                    
            elif choice == "2":
                # 强化魂环
                ring_choice = UIHelper.GetInput("请选择要强化的魂环编号")
                if ring_choice.isdigit():
                    index = int(ring_choice) - 1
                    if 0 <= index < len(self.mPlayer.mSoulRings):
                        ring = self.mPlayer.mSoulRings[index]
                        
                        # 计算强化消耗
                        upgrade_cost = ring.mLevel * 10  # 强化消耗魂石
                        
                        print(f"\n强化 {ring.mName} 到 {ring.mLevel + 1} 级")
                        print(f"需要消耗：{upgrade_cost} 魂石")
                        print(f"当前魂石：{self.mPlayer.mSoulStone}")
                        
                        if self.mPlayer.mSoulStone >= upgrade_cost:
                            confirm = UIHelper.GetInput("确认强化？(y/n)")
                            if confirm.lower() == 'y':
                                self.mPlayer.mSoulStone -= upgrade_cost
                                ring.LevelUp()
                                print(f"强化成功！剩余魂石：{self.mPlayer.mSoulStone}")
                                self.SavePlayer()
                            else:
                                print("取消强化！")
                        else:
                            print(f"魂石不足！还需要 {upgrade_cost - self.mPlayer.mSoulStone} 魂石")
                    else:
                        print("无效的魂环编号！")
                else:
                    print("请输入有效的数字！")
                    
            elif choice == "3":
                # 返回
                break
            else:
                print("无效的选择！")
    
    def HandleFriend(self) -> None:
        """处理好友命令
        
        显示好友列表，管理好友关系
        """
        print("好友系统开发中...")
    
    def HandleRanking(self) -> None:
        """处理排行命令
        
        显示各种排行榜
        """
        print("排行榜系统开发中...")
    
    def HandleHelp(self) -> None:
        """处理帮助命令
        
        显示游戏帮助信息，包括所有可用命令
        """
        UIHelper.PrintTitle("游戏帮助")
        print("可用命令列表：")
        UIHelper.PrintSeparator()
        
        for command in self.mCommandHandlers:
            print(f"- {command}")
        
        UIHelper.PrintSeparator()
        print("输入命令名称即可执行对应操作")
        print("\n常用命令说明：")
        print("- 签到：每日签到领取奖励")
        print("- 状态：查看角色详细信息")
        print("- 修炼：通过修炼获得经验和恢复状态")
        print("- 猎魂：猎杀魂兽获取魂环和魂技")
        print("- 恢复：恢复生命值和魂力值，或复活角色")
        print("- 魂技：查看和升级魂技")
        print("- 退出：保存并退出游戏")
    
    def HandleExit(self) -> None:
        """处理退出命令
        
        保存游戏数据并退出游戏
        """
        print("正在保存游戏数据...")
        if self.SavePlayer():
            print("游戏数据保存成功！")
        else:
            print("游戏数据保存失败！")
        
        print("感谢游玩斗罗大陆文字游戏，再见！")
        self.mIsRunning = False
    
    def SavePlayer(self) -> bool:
        """保存玩家数据
        
        将玩家数据保存到JSON文件中
        
        Returns:
            如果保存成功则返回True，否则返回False
        """
        if not self.mPlayer:
            return False
        
        # 确保数据目录存在
        os.makedirs(self.mDataDir, exist_ok=True)
        
        # 生成文件名
        file_name = f"{self.mPlayer.mName}.json"
        file_path = os.path.join(self.mDataDir, file_name)
        
        # 转换玩家数据为字典
        player_data = self.mPlayer.ToDict()
        
        # 保存到文件
        return JsonHelper.SaveJsonFile(file_path, player_data)
    
    def LoadPlayer(self, file_path: str) -> bool:
        """加载玩家数据
        
        从JSON文件中加载玩家数据
        
        Args:
            file_path: 玩家数据文件路径
            
        Returns:
            如果加载成功则返回True，否则返回False
        """
        # 加载文件数据
        player_data = JsonHelper.LoadJsonFile(file_path)
        if not player_data:
            return False
        
        # 创建玩家对象（FromDict已包含完整的反序列化逻辑）
        self.mPlayer = Player.FromDict(player_data)
        
        return True
    
    def Shutdown(self) -> None:
        """关闭游戏
        
        执行游戏关闭前的清理工作
        """
        print("正在关闭游戏...")
        # 这里可以添加一些清理工作，如关闭文件、释放资源等
        self.mIsRunning = False
    
    def FormatTaskTarget(self, target: Dict[str, int], progress: Dict[str, int]) -> str:
        """格式化任务目标和进度显示
        
        Args:
            target: 任务目标字典
            progress: 任务进度字典
            
        Returns:
            格式化后的目标和进度字符串
        """
        target_names = {
            "sign_in": "签到",
            "cultivation": "修炼",
            "hunt_soul": "猎杀魂兽",
            "spend_gold": "消费金币",
            "reach_level": "达到等级"
        }
        
        parts = []
        for target_type, target_value in target.items():
            target_name = target_names.get(target_type, target_type)
            current_progress = progress.get(target_type, 0)
            parts.append(f"{target_name}: {current_progress}/{target_value}")
        
        return "  ".join(parts)
    
    def FormatTaskRewards(self, rewards: Dict[str, int]) -> str:
        """格式化任务奖励显示
        
        Args:
            rewards: 任务奖励字典
            
        Returns:
            格式化后的奖励字符串
        """
        reward_names = {
            "gold": "金币",
            "exp": "经验",
            "soul_stone": "魂石",
            "soul_ring_fragment": "魂环碎片"
        }
        
        parts = []
        for reward_type, reward_value in rewards.items():
            reward_name = reward_names.get(reward_type, reward_type)
            parts.append(f"{reward_name}×{reward_value}")
        
        return "、".join(parts) if parts else "无"