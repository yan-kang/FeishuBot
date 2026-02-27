from typing import Dict, Optional, Any, List, Tuple
import re
import sys
from dataclasses import dataclass

from douluo.bot.player_manager import PlayerManager

@dataclass
class CommandResult:
    """命令执行结果"""
    mSuccess: bool
    mCommand: str
    mMessage: str
    mData: Optional[Dict[str, Any]] = None


class CommandAdapter:
    """命令适配器
    
    将用户输入转换为游戏命令，支持：
    - 关键字匹配
    - 别名支持
    - 参数解析
    """
    
    def __init__(self, playerManager: PlayerManager):
        """初始化命令适配器
        
        Args:
            playerManager: 玩家管理器
        """
        self.mPlayerManager = playerManager
        self.mCommandPatterns: Dict[str, List[str]] = {
            "签到": ["签到", "打卡", "每日签到"],
            "状态": ["状态", "查看状态", "我的状态", "状态查询", "查询状态"],
            "修炼": ["修炼", "开始修炼", "去修炼"],
            "猎魂": ["猎魂", "猎杀", "打怪", "战斗", "狩猎"],
            "攻击": ["攻击", "普攻", "普通攻击"],
            "技能": ["技能", "使用技能", "放技能"],
            "逃跑": ["逃跑", "逃", "跑"],
            "背包": ["背包", "背包查看", "物品", "道具", "背包列表"],
            "使用": ["使用", "使用物品"],
            "商店": ["商店", "购买", "买东西", "买", "逛商店"],
            "任务": ["任务", "查看任务", "日常任务", "任务列表"],
            "魂环": ["魂环", "查看魂环", "魂环列表"],
            "魂技": ["魂技", "查看魂技", "魂技列表"],
            "帮助": ["帮助", "help", "命令列表", "说明", "菜单"],
            "创建角色": ["创建角色", "注册", "开始游戏", "新游戏", "创角"],
            "设置名称": ["设置名称", "改名", "修改名称", "名称"],
            "排行榜": ["排行", "排行榜", "排名", "rank"],
            "恢复": ["恢复", "复活", "治疗"],
            "传灵塔": ["传灵塔", "进入传灵塔", "挑战传灵塔", "魂环升级"],
            "吸收魂环": ["吸收魂环", "吸收", "融合魂环"],
        }
        
        self.mCreateNamePattern = re.compile(r"^名称 [：:]?\s*(.+)$")

    def Parse(self, message: str) -> Tuple[str, Optional[Dict[str, Any]]]:
        """解析消息为游戏命令
        
        Args:
            message: 用户消息
            
        Returns:
            (命令名, 参数字典)
        """
        message = message.strip()
        
        if not message:
            return "帮助", None
        
        for command, patterns in self.mCommandPatterns.items():
            for pattern in patterns:
                if message.startswith(pattern) or message == pattern:
                    params = self._ParseParams(message, command)
                    return command, params
        
        if "名称" in message and ("创建" in message or "设置" in message or "改名" in message):
            return "设置名称", None
        
        nameMatch = self.mCreateNamePattern.match(message)
        if nameMatch:
            name = nameMatch.group(1) or nameMatch.group(2)
            if name:
                return "设置名称", {"name": name.strip()}
        
        return "帮助", None

    def _ParseParams(self, message: str, command: str) -> Optional[Dict[str, Any]]:
        """解析命令参数
        
        Args:
            message: 完整消息
            command: 命令名
            
        Returns:
            参数字典
        """
        params = {}
        
        commandLen = 0
        for pattern in self.mCommandPatterns.get(command, []):
            if message.startswith(pattern):
                commandLen = len(pattern)
                break
        
        remaining = message[commandLen:].strip()
        
        if remaining:
            if command == "修炼":
                timeMatch = re.search(r"(\d+)\s*分钟", remaining)
                if timeMatch:
                    params["time"] = int(timeMatch.group(1))
                elif remaining.isdigit():
                    params["time"] = int(remaining)
            
            elif command == "猎魂":
                if "高级" in remaining or "困难" in remaining:
                    params["level"] = "高级"
                elif "中级" in remaining or "普通" in remaining:
                    params["level"] = "中级"
                else:
                    params["level"] = "初级"
            
            elif command == "创建角色":
                # 提取名称（支持"创建角色 唐三"格式）
                if remaining:
                    params["name"] = remaining.strip()
            
            elif command == "传灵塔":
                # 提取魂环编号和最大层数（支持"传灵塔 1 20"格式）
                numbers = re.findall(r"(\d+)", remaining)
                if numbers:
                    params["ring_index"] = int(numbers[0]) - 1  # 转换为 0 基索引
                    if len(numbers) >= 2:
                        params["max_floors"] = int(numbers[1])  # 最大挑战层数
                    else:
                        params["max_floors"] = 10  # 默认挑战 10 层
            
            elif command == "商店":
                # 提取物品编号和数量（支持"购买 6 5"格式，6 是编号，5 是数量）
                numbers = re.findall(r"(\d+)", remaining)
                if numbers:
                    params["item_id"] = int(numbers[0])
                    if len(numbers) >= 2:
                        params["quantity"] = int(numbers[1])
            
            elif command == "背包":
                pass  # 无参数，显示列表
            
            elif command == "使用":
                # 解析格式：使用 [物品编号] [数量]
                numbers = re.findall(r"(\d+)", remaining)
                if numbers:
                    params["item_id"] = int(numbers[0])
                    if len(numbers) >= 2:
                        params["quantity"] = int(numbers[1])
                    else:
                        params["quantity"] = 1  # 默认使用 1 个
            
            elif command == "技能":
                skillMatch = re.search(r"(\d+)", remaining)
                if skillMatch:
                    params["index"] = int(skillMatch.group(1))
        
        return params if params else None

    def Execute(self, message: str, userId: str) -> CommandResult:
        """执行游戏命令
        
        Args:
            message: 用户消息
            userId: 用户ID
            
        Returns:
            命令执行结果
        """
        command, params = self.Parse(message)
        params = params or {}
        
        if command == "创建角色":
            return self._HandleCreateRole(userId, params)
        elif command == "设置名称":
            return self._HandleSetName(userId, params)
        elif command == "帮助":
            return self._HandleHelp()
        
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand=command,
                mMessage="您还没有创建角色，请发送\"创建角色\"或\"开始游戏\"来创建角色！"
            )
        
        if command == "签到":
            return self._HandleSignIn(userId)
        elif command == "状态":
            return self._HandleStatus(player)
        elif command == "修炼":
            return self._HandleCultivation(userId, params)
        elif command == "猎魂":
            return self._HandleHunt(userId, params)
        elif command == "攻击":
            return self._HandleAttack(userId, params)
        elif command == "技能":
            return self._HandleSkill(userId, params)
        elif command == "逃跑":
            return self._HandleEscape(userId)
        elif command == "背包":
            return self._HandleInventory(userId, params)
        elif command == "使用":
            return self._HandleUseItem(userId, player, params)
        elif command == "商店":
            return self._HandleShop(userId, params)
        elif command == "任务":
            return self._HandleTask(userId)
        elif command == "魂环":
            return self._HandleSoulRing(player)
        elif command == "魂技":
            return self._HandleSoulSkill(player)
        elif command == "吸收魂环":
            return self._HandleAbsorbSoulRing(userId, player)
        elif command == "恢复":
            return self._HandleRecover(userId)
        elif command == "传灵塔":
            return self._HandleSpiritTower(userId, player, params)
        elif command == "排行榜":
            return self._HandleRanking()
        else:
            return CommandResult(
                mSuccess=False,
                mCommand=command,
                mMessage=f"未知命令：{command}"
            )

    def _HandleCreateRole(self, userId: str, params: Dict[str, Any]) -> CommandResult:
        """处理创建角色"""
        player = self.mPlayerManager.GetPlayer(userId)
        
        # 如果已有角色，直接返回提示
        if player:
            return CommandResult(
                mSuccess=False,
                mCommand="创建角色",
                mMessage=f"【提示】\n━━━\n您已经创建过角色了！\n角色名称：{player.mName}\n发送\"状态\"查看角色信息。\n━━━"
            )
        
        # 尝试从参数中获取名称（支持"创建角色 唐三"格式）
        name = params.get("name", "").strip() if params else ""
        
        # 如果没有名称参数，提示用户输入
        if not name:
            return CommandResult(
                mSuccess=False,
                mCommand="创建角色",
                mMessage="【创建角色】\n" +
                        "━━━\n" +
                        "欢迎来到斗罗大陆世界！\n" +
                        "请发送：创建角色 唐三\n" +
                        "（唐三替换为您想要的角色名称）\n" +
                        "━━━"
            )
        
        # 直接创建角色
        from douluo.core.martial_soul import MartialSoul
        from douluo.utils.random_helper import RandomHelper
        from douluo.core.data_types import MartialSoulType, MartialSoulQuality
        
        newPlayer = self.mPlayerManager.RegisterPlayer(userId, playerName=name)
        
        soulTypes = list(MartialSoulType)
        soulType = RandomHelper.RandomChoice(soulTypes)
        
        qualityWeights = [50, 25, 15, 7, 2, 1]
        qualities = list(MartialSoulQuality)
        soulQuality = RandomHelper.RandomChoice([q for q, w in zip(qualities, qualityWeights) for _ in range(w)])
        
        soulNames = {
            MartialSoulType.WEAPON: ["昊天锤", "七杀剑", "破魂枪", "蓝银草"],
            MartialSoulType.BEAST: ["邪眸白虎", "邪火凤凰", "柔骨兔", "泰坦巨猿"],
            MartialSoulType.PLANT: ["蓝银皇", "相思断肠红", "九品紫芝"],
            MartialSoulType.BODY: ["本体武魂：眼睛", "本体武魂：心脏"]
        }
        soulName = RandomHelper.RandomChoice(soulNames.get(soulType, ["未知武魂"]))
        
        newPlayer.mMartialSoul = MartialSoul(
            mName=soulName,
            mType=soulType,
            mQuality=soulQuality
        )
        
        self.mPlayerManager.SavePlayer(userId)
        
        return CommandResult(
            mSuccess=True,
            mCommand="创建角色",
            mMessage=f"【角色创建成功】\n" +
                    "━━━\n" +
                    f"🧑 角色名称：{name}\n" +
                    f"⚔️ 武魂：{soulName}（{soulType.value}，{soulQuality.value}品质）\n" +
                    f"📊 等级：1 魂士\n" +
                    "━━━\n" +
                    "发送\"帮助\"查看所有命令，开始您的斗罗大陆之旅！"
        )

    def _HandleSetName(self, userId: str, params: Dict[str, Any]) -> CommandResult:
        """处理设置名称"""
        player = self.mPlayerManager.GetPlayer(userId)
        
        name = params.get("name", "").strip() if params else ""
        
        if not name:
            player = self.mPlayerManager.GetPlayer(userId)
            if player:
                return CommandResult(
                    mSuccess=False,
                    mCommand="设置名称",
                    mMessage="请输入您的新名称，如：\n名称唐三"
                )
            else:
                return CommandResult(
                    mSuccess=False,
                    mCommand="设置名称",
                    mMessage="请先创建角色！\n发送\"创建角色\"开始游戏。"
                )
        
        if len(name) > 10:
            return CommandResult(
                mSuccess=False,
                mCommand="设置名称",
                mMessage="角色名称太长了，请使用10个以内的字符。"
            )
        
        if player:
            self.mPlayerManager.SetPlayerName(userId, name)
            return CommandResult(
                mSuccess=True,
                mCommand="设置名称",
                mMessage=f"角色名称已修改为：{name}！"
            )
        else:
            from douluo.core.martial_soul import MartialSoul
            from douluo.utils.random_helper import RandomHelper
            from douluo.core.data_types import MartialSoulType, MartialSoulQuality
            
            newPlayer = self.mPlayerManager.RegisterPlayer(userId, playerName=name)
            
            soulTypes = list(MartialSoulType)
            soulType = RandomHelper.RandomChoice(soulTypes)
            
            qualityWeights = [50, 25, 15, 7, 2, 1]
            qualities = list(MartialSoulQuality)
            soulQuality = RandomHelper.RandomChoice([q for q, w in zip(qualities, qualityWeights) for _ in range(w)])
            
            soulNames = {
                MartialSoulType.WEAPON: ["昊天锤", "七杀剑", "破魂枪", "蓝银草"],
                MartialSoulType.BEAST: ["邪眸白虎", "邪火凤凰", "柔骨兔", "泰坦巨猿"],
                MartialSoulType.PLANT: ["蓝银皇", "相思断肠红", "九品紫芝"],
                MartialSoulType.BODY: ["本体武魂：眼睛", "本体武魂：心脏"]
            }
            soulName = RandomHelper.RandomChoice(soulNames.get(soulType, ["未知武魂"]))
            
            newPlayer.mMartialSoul = MartialSoul(
                mName=soulName,
                mType=soulType,
                mQuality=soulQuality
            )
            
            self.mPlayerManager.SavePlayer(userId)
            
            return CommandResult(
                mSuccess=True,
                mCommand="创建角色",
                mMessage=f"【角色创建成功】\n" +
                        "━━━\n" +
                        f"🧑 角色名称：{name}\n" +
                        f"⚔️ 武魂：{soulName}（{soulType.value}，{soulQuality.value}品质）\n" +
                        f"📊 等级：1 魂士\n" +
                        "━━━\n" +
                        "发送\"帮助\"查看所有命令，开始您的斗罗大陆之旅！"
            )

    def _HandleHelp(self) -> CommandResult:
        """处理帮助命令"""
        helpText = (
            "【斗罗大陆】命令帮助\n"
            "━━━\n"
            "📋 基础命令：\n"
            "  • 创建角色 - 开始新游戏\n"
            "  • 签到 - 每日签到奖励\n"
            "  • 状态 - 查看角色状态\n"
            "  • 帮助 - 查看命令列表\n"
            "\n⚔️ 战斗命令：\n"
            "  • 猎魂 - 开始猎杀魂兽\n"
            "  • 攻击 - 普通攻击\n"
            "  • 技能N - 使用第N个魂技\n"
            "  • 逃跑 - 逃离战斗\n"
            "\n📈 玩法命令：\n"
            "  • 修炼 - 获取经验\n"
            "  • 背包 - 查看物品\n"
            "  • 商店 - 购买道具\n"
            "  • 任务 - 日常任务\n"
            "  • 传灵塔 - 挑战传灵塔升级魂环\n"
            "\n🔮 角色命令：\n"
            "  • 魂环 - 查看魂环\n"
            "  • 魂技 - 查看魂技\n"
            "  • 吸收魂环 - 吸收战斗掉落的魂环\n"
            "  • 恢复 - 恢复生命/魂力\n"
            "  • 排行榜 - 查看排行榜\n"
            "━━━\n"
            "使用方式：直接发送命令"
        )
        return CommandResult(
            mSuccess=True,
            mCommand="帮助",
            mMessage=helpText
        )

    def _HandleSignIn(self, userId: str) -> CommandResult:
        """处理签到命令"""
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand="签到",
                mMessage="请先创建角色！"
            )
        
        from douluo.systems.sign_in_system import SignInSystem
        signInSystem = SignInSystem(player)
        result = signInSystem.HandleSignIn()
        
        self.mPlayerManager.SavePlayer(userId)
        
        return CommandResult(
            mSuccess=True,
            mCommand="签到",
            mMessage=f"【每日签到】\n" +
                    "━━━\n" +
                    f"{result}\n" +
                    f"📅 连续签到：{player.mConsecutiveSignDays}天\n" +
                    "━━━"
        )

    def _HandleStatus(self, player) -> CommandResult:
        """处理状态命令"""
        status = player.GetStatus()
        
        name = status.get("名称", "")
        level = status.get("等级", 1)
        title = status.get("称号", "")
        exp = status.get("经验", "0/0").split("/")[0]
        maxExp = status.get("经验", "0/0").split("/")[1]
        hp = status.get("生命值", "0/0").split("/")[0]
        maxHp = status.get("生命值", "0/0").split("/")[1]
        mp = status.get("魂力值", "0/0").split("/")[0]
        maxMp = status.get("魂力值", "0/0").split("/")[1]
        attack = status.get("攻击力", "0").split("（")[0]
        defense = status.get("防御力", "0").split("（")[0]
        speed = status.get("速度", "0").split("（")[0]
        gold = status.get("金币", 0)
        soulStone = status.get("魂石", 0)
        martialSoul = status.get("武魂", "无")
        soulRings = status.get("魂环", "无")
        skillCount = status.get("魂技数量", 0)
        
        statusText = (
            f"【角色状态】\n"
            "━━━\n"
            f"🧑 姓名：{name}\n"
            f"📊 等级：{level}（{title}）\n"
            f"⚡ 经验：{exp}/{maxExp}\n"
            f"❤️ 生命：{hp}/{maxHp}\n"
            f"💧 魂力：{mp}/{maxMp}\n"
            f"⚔️ 攻击：{attack}\n"
            f"🛡️ 防御：{defense}\n"
            f"🏃 速度：{speed}\n"
            f"💰 金币：{gold}\n"
            f"💎 魂石：{soulStone}\n"
            f"📛 称号：{title}\n"
            "━━━\n"
            f"🌿 武魂：{martialSoul}\n"
            f"🔮 魂环：{soulRings}\n"
            f"⚔️ 魂技：{skillCount}个\n"
            "━━━"
        )
        
        return CommandResult(
            mSuccess=True,
            mCommand="状态",
            mMessage=statusText
        )
        
    def _HandleCultivation(self, userId: str, params: Dict[str, Any]) -> CommandResult:
        """处理修炼命令"""
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand="修炼",
                mMessage="请先创建角色！"
            )
        
        cultivationTime = params.get("time", 10)
        
        from douluo.systems.cultivation_system import CultivationSystem
        from douluo.core.data_types import CultivationPlace
        
        cultivationSystem = CultivationSystem(player)
        
        # 检查今日修炼次数
        canCultivate, remaining = cultivationSystem.CanCultivateToday()
        if not canCultivate:
            return CommandResult(
                mSuccess=False,
                mCommand="修炼",
                mMessage="❌ 今日修炼次数已达上限（3 次/天），请明日再来！"
            )
        
        if player.mLevel < 10:
            place = CultivationPlace.NEWBIE_VILLAGE
        elif player.mLevel < 30:
            place = CultivationPlace.SOUL_HUNTING_FOREST
        elif player.mLevel < 50:
            place = CultivationPlace.STAR_DOU_FOREST
        elif player.mLevel < 70:
            place = CultivationPlace.SUNSET_FOREST
        else:
            place = CultivationPlace.SEA_GOD_ISLAND
        
        placeInfo = cultivationSystem.mCultivationPlaces[place]
        
        # 使用新的经验计算方法（参数：等级、小时数、倍率）
        totalExp = cultivationSystem.CalculateExp(player.mLevel, cultivationTime, placeInfo["exp_multiplier"])
        
        levelResult = player.AddExp(totalExp)
        
        hpRecover = int(player.GetTotalMaxHp() * 0.1 * cultivationTime)
        mpRecover = int(player.GetTotalMaxMp() * 0.15 * cultivationTime)
        player.Heal(hpRecover)
        player.RestoreMp(mpRecover)
        
        # 记录修炼
        cultivationSystem.RecordCultivation(cultivationTime)
        
        self.mPlayerManager.SavePlayer(userId)
        
        message = (
            f"【修炼完成】\n"
            "━━━\n"
            f"在{placeInfo['name']}修炼了 {cultivationTime} 小时\n"
            f"获得 {totalExp} 点经验！\n"
            f"恢复生命 {hpRecover}，魂力 {mpRecover}\n"
            f"今日剩余修炼次数：{remaining - 1}次\n"
        )
        
        if levelResult.get("leveled_up"):
            message += f"\n🎉 恭喜你升级了！现在是{levelResult.get('new_level')}级，{levelResult.get('title')}！\n"
        
        if levelResult.get("overflow_exp", 0) > 0:
            message += f"\n⚠️ 已达到等级瓶颈，溢出经验：{levelResult.get('overflow_exp', 0)}\n"
            message += f"需要吸收第{len(player.mSoulRings) + 1}个魂环才能继续升级！\n"
        
        message += "━━━"
        
        return CommandResult(
            mSuccess=True,
            mCommand="修炼",
            mMessage=message
        )

    def _HandleHunt(self, userId: str, params: Dict[str, Any]) -> CommandResult:
        """处理猎魂命令"""
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand="猎魂",
                mMessage="请先创建角色！"
            )
        
        if player.mHp <= 0:
            return CommandResult(
                mSuccess=False,
                mCommand="猎魂",
                mMessage="您已死亡！请先发送\"恢复\"复活后再继续战斗！"
            )
        
        if self.mPlayerManager.IsInBattle(userId):
            battleState = self.mPlayerManager.GetBattleState(userId)
            battleInfo = battleState.get("battle_system").GetBattleInfo() if battleState else {}
            
            statusText = "【战斗中】\n"
            statusText += "━━━\n"
            statusText += f"🦁 {battleInfo.get('beast_name', '魂兽')}：{battleInfo.get('beast_hp', 0)}/{battleInfo.get('beast_max_hp', 1)}\n"
            statusText += f"❤️ 你的生命：{battleInfo.get('player_hp', 0)}/{battleInfo.get('player_max_hp', 1)}\n"
            statusText += "━━━\n"
            statusText += "请选择行动：\n"
            statusText += "• 发送\"攻击\"进行普攻\n"
            skills = battleInfo.get("skills", [])
            if skills:
                for skill in skills:
                    avail = "✓" if skill.get("available") else "⏳"
                    statusText += f"• 发送\"技能{skill.get('index')}\"使用{skill.get('name')}{avail}\n"
            statusText += "• 发送\"逃跑\"逃离战斗\n"
            statusText += "━━━"
            
            return CommandResult(
                mSuccess=True,
                mCommand="猎魂",
                mMessage=statusText
            )
        
        from douluo.systems.battle_system import BattleSystem
        from douluo.core.soul_beast import SoulBeast
        
        soulBeast = SoulBeast.GenerateRandomSoulBeast(player.mLevel, player.mHuntYearAdjustment)
        
        battleSystem = BattleSystem(player)
        battleInfo = battleSystem.StartBattleBot(soulBeast)
        
        self.mPlayerManager.StartBattle(userId, soulBeast, battleSystem)
        
        statusText = f"【遭遇魂兽】\n"
        statusText += "━━━\n"
        statusText += f"🦁 你遭遇了{soulBeast.mName}（{soulBeast.GetYearLimitDesc()}）！\n\n"
        statusText += f"❤️ 你的生命：{battleInfo.get('player_hp', 0)}/{battleInfo.get('player_max_hp', 1)}\n"
        statusText += f"💧 你的魂力：{battleInfo.get('player_mp', 0)}/{battleInfo.get('player_max_mp', 1)}\n"
        statusText += f"🦁 {soulBeast.mName}：{battleInfo.get('beast_hp', 0)}/{battleInfo.get('beast_max_hp', 1)}\n"
        statusText += "━━━\n"
        statusText += "请选择行动：\n"
        statusText += "• 发送\"攻击\"进行普攻\n"
        skills = battleInfo.get("skills", [])
        if skills:
            for skill in skills:
                avail = "✓" if skill.get("available") else "⏳"
                statusText += f"• 发送\"技能{skill.get('index')}\"使用{skill.get('name')}{avail}\n"
        statusText += "• 发送\"逃跑\"逃离战斗\n"
        statusText += "━━━"
        
        return CommandResult(
            mSuccess=True,
            mCommand="猎魂",
            mMessage=statusText
        )
    
    def _HandleAttack(self, userId: str, params: Dict[str, Any]) -> CommandResult:
        """处理攻击命令（战斗中）"""
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand="攻击",
                mMessage="请先创建角色！"
            )
        
        battleState = self.mPlayerManager.GetBattleState(userId)
        if not battleState:
            return CommandResult(
                mSuccess=False,
                mCommand="攻击",
                mMessage="你不在战斗中！发送\"猎魂\"开始战斗。"
            )
        
        battleSystem = battleState.get("battle_system")
        if not battleSystem:
            return CommandResult(
                mSuccess=False,
                mCommand="攻击",
                mMessage="战斗系统异常，请重新开始战斗。"
            )
        
        result = battleSystem.ExecutePlayerAction("attack")
        
        return self._BuildBattleResult(userId, result)
    
    def _HandleSkill(self, userId: str, params: Dict[str, Any]) -> CommandResult:
        """处理技能命令（战斗中）"""
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand="技能",
                mMessage="请先创建角色！"
            )
        
        battleState = self.mPlayerManager.GetBattleState(userId)
        if not battleState:
            return CommandResult(
                mSuccess=False,
                mCommand="技能",
                mMessage="你不在战斗中！发送\"猎魂\"开始战斗。"
            )
        
        battleSystem = battleState.get("battle_system")
        if not battleSystem:
            return CommandResult(
                mSuccess=False,
                mCommand="技能",
                mMessage="战斗系统异常，请重新开始战斗。"
            )
        
        skillIndex = params.get("index", 0)
        result = battleSystem.ExecutePlayerAction("skill", skillIndex)
        
        return self._BuildBattleResult(userId, result)
    
    def _HandleEscape(self, userId: str) -> CommandResult:
        """处理逃跑命令（战斗中）"""
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand="逃跑",
                mMessage="请先创建角色！"
            )
        
        battleState = self.mPlayerManager.GetBattleState(userId)
        if not battleState:
            return CommandResult(
                mSuccess=False,
                mCommand="逃跑",
                mMessage="你不在战斗中！发送\"猎魂\"开始战斗。"
            )
        
        battleSystem = battleState.get("battle_system")
        if not battleSystem:
            return CommandResult(
                mSuccess=False,
                mCommand="逃跑",
                mMessage="战斗系统异常，请重新开始战斗。"
            )
        
        result = battleSystem.ExecutePlayerAction("escape")
        
        if "victory" in result or "defeat" in result:
            self.mPlayerManager.EndBattle(userId)
        
        message = result.get("message", "")
        
        if "成功逃跑" in message:
            self.mPlayerManager.EndBattle(userId)
        
        return CommandResult(
            mSuccess=True,
            mCommand="逃跑",
            mMessage=message
        )
    
    def _BuildBattleResult(self, userId: str, result: Dict[str, Any]) -> CommandResult:
        """构建战斗结果消息"""
        message = result.get("message", "")
        battleInfo = result.get("battle_info")
        battleResult = result.get("battle_result", "")
        
        sys.stdout.flush()
        
        if battleResult == "victory":
            self.mPlayerManager.EndBattle(userId)
            expReward = result.get("exp_reward", 0)
            goldReward = result.get("gold_reward", 0)
            soulRing = result.get("soul_ring", "无")
            soulRingInfo = result.get("soul_ring_info")
            canAbsorb = result.get("can_absorb", False)
            absorbHint = result.get("absorb_hint", "")
            levelResult = result.get("level_result", {})
            
            # 保存玩家数据（包括猎杀年限调整值）
            self.mPlayerManager.SavePlayer(userId)
            
            
            message += f"\n\n🎉 战斗胜利！\n"
            message += f"获得经验：{expReward}\n"
            message += f"获得金币：{goldReward}\n"
            
            # 显示升级提示
            if levelResult.get("leveled_up"):
                message += f"\n🎊 恭喜你升级了！现在是{levelResult.get('new_level')}级，{levelResult.get('title')}！\n"
            
            # 显示魂环信息
            if soulRingInfo:
                # 颜色转换为中文
                colorMap = {
                    "WHITE": "白色",
                    "YELLOW": "黄色",
                    "PURPLE": "紫色",
                    "BLACK": "黑色",
                    "RED": "红色",
                    "ORANGE": "橙色",
                    "GOLD": "金色"
                }
                colorCn = colorMap.get(soulRingInfo.get('color', ''), soulRingInfo.get('color', '未知'))
                
                message += f"\n🔮 魂环掉落：{soulRingInfo.get('name', soulRing)}（{colorCn} {soulRingInfo.get('year', 0)}年）\n"
                if canAbsorb:
                    message += f"   魂技：{soulRingInfo.get('skill_name', '')}（{soulRingInfo.get('damage_mult', 0):.1f}x 倍率）\n"
                    message += f"\n✅ {absorbHint}\n"
                else:
                    message += f"\n⚠️ {absorbHint}\n"
            else:
                message += f"\n⚠️ 无魂环掉落\n"
            
            self.mPlayerManager.SavePlayer(userId)
            return CommandResult(mSuccess=True, mCommand="战斗胜利", mMessage=message)
        
        if battleResult == "defeat":
            self.mPlayerManager.EndBattle(userId)
            message += "\n\n💀 你已阵亡！发送\"恢复\"复活"
            self.mPlayerManager.SavePlayer(userId)
            return CommandResult(mSuccess=True, mCommand="战斗失败", mMessage=message)
        
        # 如果没有 battleInfo，尝试从 battle_system 获取
        if not battleInfo:
            battleState = self.mPlayerManager.GetBattleState(userId)
            if battleState:
                battleSystem = battleState.get("battle_system")
                if battleSystem:
                    battleInfo = battleSystem.GetBattleInfo()
        
        if battleInfo:
            playerHp = battleInfo.get("player_hp", 0)
            playerMaxHp = battleInfo.get("player_max_hp", 1)
            playerMp = battleInfo.get("player_mp", 0)
            playerMaxMp = battleInfo.get("player_max_mp", 1)
            beastName = battleInfo.get("beast_name", "")
            beastHp = battleInfo.get("beast_hp", 0)
            beastMaxHp = battleInfo.get("beast_max_hp", 1)
            skills = battleInfo.get("skills", [])
            
            statusText = f"【战斗回合 {battleInfo.get('round', 1)}】\n"
            statusText += "━━━\n"
            statusText += f"❤️ 你的生命：{playerHp}/{playerMaxHp}\n"
            statusText += f"💧 你的魂力：{playerMp}/{playerMaxMp}\n"
            statusText += f"🦁 {beastName}：{beastHp}/{beastMaxHp}\n"
            statusText += "━━━\n"
            statusText += "请选择行动：\n"
            statusText += "• 发送\"攻击\"进行普攻\n"
            if skills:
                for skill in skills:
                    avail = "✓" if skill.get("available") else "⏳"
                    statusText += f"• 发送\"技能{skill.get('index')}\"使用{skill.get('name')}{avail}\n"
            statusText += "• 发送\"逃跑\"逃离战斗\n"
            statusText += "━━━"
            
            message += "\n\n" + statusText
        else:
            # 如果仍然没有战斗信息，返回错误提示
            message += "\n\n⚠️ 战斗状态异常，请重新猎魂"
        
        return CommandResult(mSuccess=True, mCommand="战斗", mMessage=message)

    def _HandleInventory(self, userId: str, params: Dict[str, Any]) -> CommandResult:
        """处理背包命令"""
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand="背包",
                mMessage="请先创建角色！"
            )
        
        from douluo.systems.inventory_system import InventorySystem
        from douluo.data.item_manager import ItemManager
        
        itemManager = ItemManager()
        inventorySystem = InventorySystem(player, itemManager)
        
        items = inventorySystem.GetInventoryList()
        
        if not items:
            inventoryText = "【背包】\n" + "━━━\n" + "背包是空的，快去猎杀魂兽获取物品吧！\n" + "━━━"
        else:
            inventoryText = "【背包】\n" + "━━━\n"
            for i, (itemId, item) in enumerate(items, 1):
                inventoryText += f"{i}. {item.mName} x{item.mCount}\n"
            inventoryText += "━━━\n"
            inventoryText += "发送\"使用+编号+数量\"使用物品\n"
            inventoryText += "例如：使用 1（使用 1 个）或 使用 1 5（使用 5 个）"
        
        return CommandResult(
            mSuccess=True,
            mCommand="背包",
            mMessage=inventoryText
        )

    def _HandleUseItem(self, userId: str, player, params) -> CommandResult:
        """处理使用物品命令"""
        item_id = params.get("item_id")
        quantity = params.get("quantity", 1)  # 默认使用 1 个
        
        if item_id is None:
            return CommandResult(
                mSuccess=False,
                mCommand="使用",
                mMessage="【使用物品】\n" +
                        "━━━\n" +
                        "❌ 请指定物品编号！\n" +
                        "格式：使用 N（N 为物品编号）\n" +
                        "━━━"
            )
        
        from douluo.systems.inventory_system import InventorySystem
        from douluo.data.item_manager import ItemManager
        
        itemManager = ItemManager()
        inventorySystem = InventorySystem(player, itemManager)
        
        items = inventorySystem.GetInventoryList()
        
        if item_id < 1 or item_id > len(items):
            return CommandResult(
                mSuccess=False,
                mCommand="使用",
                mMessage="【使用物品】\n" +
                        "━━━\n" +
                        f"❌ 无效的物品编号！请输入 1-{len(items)} 之间的数字\n" +
                        "━━━"
            )
        
        target_item_id, target_item = items[item_id - 1]
        
        if target_item.mCount <= 0:
            return CommandResult(
                mSuccess=False,
                mCommand="使用",
                mMessage="【使用物品】\n" +
                        "━━━\n" +
                        "❌ 物品数量不足！\n" +
                        "━━━"
            )
        
        if target_item.mType.name in ["CONSUMABLE", "SPECIAL"]:
            # 特殊物品（转生丹、复活丹）一次只能使用 1 个
            if target_item.mType.name == "SPECIAL":
                quantity = 1
                result_message = target_item.Use(player)
                # 特殊物品内部已处理数量扣减和删除，只需保存
                self.mPlayerManager.SavePlayer(userId)
                return CommandResult(
                    mSuccess=True,
                    mCommand="使用",
                    mMessage=result_message
                )
            
            # 消耗品可以批量使用
            if quantity > target_item.mCount:
                quantity = target_item.mCount  # 最多使用背包中全部数量
            
            # 批量使用消耗品，累计效果
            totalExp = 0
            totalMp = 0
            totalHp = 0
            startLevel = player.mLevel
            finalLevel = player.mLevel
            finalTitle = player.mTitle
            hasOverflow = False
            overflowExp = player.mOverflowExp  # 记录最终的溢出经验
            
            for i in range(quantity):
                if "经验" in target_item.mName or "丹" in target_item.mName:
                    result = player.AddExp(target_item.mEffectValue)
                    totalExp += target_item.mEffectValue
                    if result.get("leveled_up"):
                        finalLevel = result.get("new_level")
                        finalTitle = result.get("title")
                    if result.get("overflow_exp", 0) > 0:
                        hasOverflow = True
                        overflowExp = result.get("overflow_exp", 0)
                elif "魂力" in target_item.mName or "药剂" in target_item.mName:
                    player.RestoreMp(target_item.mEffectValue)
                    totalMp += target_item.mEffectValue
                elif "生命" in target_item.mName or "治疗" in target_item.mName:
                    player.Heal(target_item.mEffectValue)
                    totalHp += target_item.mEffectValue
                else:
                    target_item.Use(player)
            
            # 更新数量
            target_item.mCount -= quantity
            if target_item.mCount <= 0:
                if target_item_id in player.mInventory:
                    del player.mInventory[target_item_id]
            
            self.mPlayerManager.SavePlayer(userId)
            
            remaining = target_item.mCount if target_item.mCount > 0 else 0
            
            # 构建返回消息
            message = "【使用物品成功】\n" + "━━━\n"
            message += f"✅ 使用了 {target_item.mName} x{quantity}！\n"
            
            if totalExp > 0:
                message += f"✨ 获得经验：{totalExp}点\n"
            if totalMp > 0:
                message += f"💧 恢复魂力：{totalMp}点\n"
            if totalHp > 0:
                message += f"❤️ 恢复生命：{totalHp}点\n"
            
            # 只显示最终等级
            if finalLevel > startLevel:
                message += f"\n🎉 恭喜你升级到 {finalLevel} 级，{finalTitle}！\n"
            
            # 显示溢出经验
            if hasOverflow:
                rings_needed = len(player.mSoulRings) + 1
                message += f"\n⚠️ 已达到等级瓶颈，溢出经验：{overflowExp}点\n"
                message += f"需要吸收第{rings_needed}个魂环才能继续升级！\n"
            
            message += f"\n💊 剩余数量：{remaining}\n"
            message += "━━━"
            
            return CommandResult(
                mSuccess=True,
                mCommand="使用",
                mMessage=message
            )
        else:
            return CommandResult(
                mSuccess=False,
                mCommand="使用",
                mMessage="【使用物品】\n" +
                        "━━━\n" +
                        f"❌ {target_item.mName} 不是消耗品，无法使用！\n" +
                        "━━━"
            )

    def _HandleShop(self, userId: str, params: Dict[str, Any]) -> CommandResult:
        """处理商店命令"""
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand="商店",
                mMessage="请先创建角色！"
            )
        
        from douluo.systems.shop_system import ShopSystem
        from douluo.data.item_manager import ItemManager
        
        itemManager = ItemManager()
        shopSystem = ShopSystem(player, itemManager)
        
        items = itemManager.GetAllItems()
        
        # 检查是否有购买参数（支持"购买 1 5"格式，第二个数字为数量）
        item_id = params.get("item_id")
        quantity = params.get("quantity", 1)  # 默认购买 1 个
        
        if item_id is not None and items:
            # 执行购买
            if item_id < 1 or item_id > len(items):
                return CommandResult(
                    mSuccess=False,
                    mCommand="商店",
                    mMessage=f"【购买】\n━━━\n无效的商品编号！请输入 1-{len(items)} 之间的数字。\n━━━"
                )
            
            item = items[item_id - 1]
            
            # 特殊物品购买时不限制数量，只在使用时限制为 1 个
            total_price = item.mPrice * quantity
            
            if player.mGold < total_price:
                return CommandResult(
                    mSuccess=False,
                    mCommand="商店",
                    mMessage=f"【购买】\n━━━\n金币不足！\n商品单价：{item.mPrice}金币\n购买数量：{quantity}个\n总计：{total_price}金币\n您当前拥有：{player.mGold}金币\n━━━"
                )
            
            # 执行购买
            player.mGold -= total_price
            
            # 添加到背包
            from douluo.core.item import Item
            new_item = Item(
                mId=item.mId,
                mName=item.mName,
                mType=item.mType,
                mDesc=item.mDesc,
                mPrice=item.mPrice,
                mEffectValue=item.mEffectValue,
                mCount=quantity
            )
            
            # 检查背包中是否已有相同物品
            has_item = False
            for existing_id, existing_item in player.mInventory.items():
                if existing_item.mName == item.mName and existing_item.mType == item.mType:
                    existing_item.mCount += quantity
                    has_item = True
                    break
            
            if not has_item:
                player.mInventory[item.mId] = new_item
            
            self.mPlayerManager.SavePlayer(userId)
            
            return CommandResult(
                mSuccess=True,
                mCommand="商店",
                mMessage=f"【购买成功】\n━━━\n购买了：{item.mName} x{quantity}\n花费：{total_price}金币\n剩余金币：{player.mGold}\n━━━"
            )
        
        # 显示商店列表
        if not items:
            shopText = "【商店】\n" + "━━━\n" + "商店暂时没有商品！\n" + "━━━"
        else:
            shopText = "【商店】\n" + "━━━\n"
            for i, item in enumerate(items[:10], 1):
                shopText += f"{i}. {item.mName} - {item.mPrice}金币\n"
                shopText += f"   {item.mDesc}\n"
            shopText += "━━━\n"
            shopText += f"您当前拥有 {player.mGold} 金币\n"
            shopText += "发送\"购买+编号+数量\"进行购买\n"
            shopText += "例如：购买 1（买 1 个）或 购买 1 5（买 5 个）"
        
        return CommandResult(
            mSuccess=True,
            mCommand="商店",
            mMessage=shopText
        )

    def _HandleTask(self, userId: str) -> CommandResult:
        """处理任务命令"""
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand="任务",
                mMessage="请先创建角色！"
            )
        
        from douluo.data.task_manager import TaskManager
        
        taskManager = TaskManager()
        tasks = taskManager.GetAvailableTasks(player.mLevel)
        
        if not tasks:
            taskText = "【任务】\n" + "━━━\n" + "当前没有可用任务！\n" + "━━━"
        else:
            taskText = "【任务】\n" + "━━━\n"
            for task in tasks:
                taskText += f"• {task.mName} ({task.mType.value})\n"
                taskText += f"  {task.mDesc}\n"
            taskText += "━━━"
        
        return CommandResult(
            mSuccess=True,
            mCommand="任务",
            mMessage=taskText
        )

    def _HandleSoulRing(self, player) -> CommandResult:
        """处理魂环命令"""
        if not player.mSoulRings:
            ringText = "【魂环】\n" + "━━━\n" + "您还没有魂环，快去猎杀魂兽吧！\n" + "━━━"
        else:
            colorNames = {
                "WHITE": "白", "YELLOW": "黄", "PURPLE": "紫",
                "BLACK": "黑", "RED": "红", "ORANGE": "橙", "GOLD": "金"
            }
            ringText = "【魂环】\n" + "━━━\n"
            for ring in player.mSoulRings:
                colorName = colorNames.get(ring.mColor.name, "白")
                ringText += f"• {ring.mName} ({colorName} {ring.mYearLimit}年)\n"
            ringText += "━━━"
        
        return CommandResult(
            mSuccess=True,
            mCommand="魂环",
            mMessage=ringText
        )

    def _HandleSoulSkill(self, player) -> CommandResult:
        """处理魂技命令"""
        if not player.mSoulSkills:
            skillText = "【魂技】\n" + "━━━\n" + "您还没有魂技，获取魂环后会自动领悟！\n" + "━━━"
        else:
            skillText = "【魂技】\n" + "━━━\n"
            for skill in player.mSoulSkills:
                skillText += f"• {skill.mName}（{skill.mType.value}）\n"
                skillText += f"  伤害倍率：{skill.mDamageMultiplier:.1f}x  魂力消耗：{skill.mMpCost}\n"
            skillText += "━━━"
        
        return CommandResult(
            mSuccess=True,
            mCommand="魂技",
            mMessage=skillText
        )

    def _HandleAbsorbSoulRing(self, userId: str, player) -> CommandResult:
        """处理吸收魂环命令"""
        if not player.mPendingSoulRing:
            return CommandResult(
                mSuccess=False,
                mCommand="吸收魂环",
                mMessage="【吸收魂环】\n" +
                        "━━━\n" +
                        "你目前没有待吸收的魂环！\n" +
                        "先去猎杀魂兽获取魂环吧！\n" +
                        "━━━"
            )
        
        soul_ring = player.mPendingSoulRing
        
        # 检查等级是否足够
        max_soul_rings = player.mLevel // 10
        current_soul_rings = len(player.mSoulRings)
        
        if current_soul_rings >= 10:
            return CommandResult(
                mSuccess=False,
                mCommand="吸收魂环",
                mMessage="【吸收魂环】\n" +
                        "━━━\n" +
                        "你的魂环槽位已满（10/10）！\n" +
                        "无法吸收更多魂环！\n" +
                        "━━━"
            )
        
        if current_soul_rings >= max_soul_rings:
            next_ring_level = (current_soul_rings + 1) * 10
            return CommandResult(
                mSuccess=False,
                mCommand="吸收魂环",
                mMessage="【吸收魂环】\n" +
                        "━━━\n" +
                        f"等级不足！需要达到{next_ring_level}级才能吸收第{current_soul_rings + 1}个魂环！\n" +
                        f"当前魂环：{soul_ring.mName}（{soul_ring.mColor.value} {soul_ring.mYearLimit}年）\n" +
                        f"请继续修炼提升等级！\n" +
                        "━━━"
            )
        
        # 可以吸收魂环
        from douluo.core.soul_skill import SoulSkill
        from douluo.core.data_types import SkillType
        
        player.mSoulRings.append(soul_ring)
        
        # 魂环属性加成
        ring_bonus = {
            "WHITE": {"hp": 20, "mp": 10, "attack": 5, "defense": 3},
            "YELLOW": {"hp": 40, "mp": 20, "attack": 10, "defense": 6},
            "PURPLE": {"hp": 80, "mp": 40, "attack": 20, "defense": 12},
            "BLACK": {"hp": 150, "mp": 75, "attack": 40, "defense": 25},
            "RED": {"hp": 300, "mp": 150, "attack": 80, "defense": 50},
            "ORANGE": {"hp": 600, "mp": 300, "attack": 160, "defense": 100},
            "GOLD": {"hp": 1200, "mp": 600, "attack": 320, "defense": 200}
        }
        
        color_name = soul_ring.mColor.name
        bonus = ring_bonus.get(color_name, {"hp": 20, "mp": 10, "attack": 5, "defense": 3})
        
        player.mMaxHp += bonus["hp"]
        player.mHp = player.mMaxHp
        player.mMaxMp += bonus["mp"]
        player.mMp = player.mMaxMp
        player.mAttack += bonus["attack"]
        player.mDefense += bonus["defense"]
        
        # 生成魂技
        soul_skill = SoulSkill(
            mName=soul_ring.mSkillName,
            mDesc=soul_ring.mSkillDesc,
            mDamage=0,
            mMpCost=soul_ring.mMpCost,
            mType=soul_ring.mSkillType if soul_ring.mSkillType else SkillType.ATTACK,
            mDamageMultiplier=soul_ring.mDamageMultiplier
        )
        player.mSoulSkills.append(soul_skill)
        
        # 解除等级瓶颈
        player.OnAbsorbSoulRing()
        
        # 清除待吸收魂环
        player.mPendingSoulRing = None
        
        self.mPlayerManager.SavePlayer(userId)
        
        return CommandResult(
            mSuccess=True,
            mCommand="吸收魂环",
            mMessage="【吸收魂环成功】\n" +
                    "━━━\n" +
                    f"🔮 你成功吸收了{soul_ring.mName}！\n" +
                    f"   颜色：{soul_ring.mColor.value}\n" +
                    f"   年限：{soul_ring.mYearLimit}年\n" +
                    f"\n💪 属性提升：\n" +
                    f"   生命 +{bonus['hp']}, 魂力 +{bonus['mp']}\n" +
                    f"   攻击 +{bonus['attack']}, 防御 +{bonus['defense']}\n" +
                    f"\n⚔️ 领悟魂技：{soul_skill.mName}！\n" +
                    f"   伤害倍率：{soul_ring.mDamageMultiplier:.1f}x\n" +
                    f"   魂力消耗：{soul_ring.mMpCost}\n" +
                    "━━━"
        )

    def _HandleRecover(self, userId: str) -> CommandResult:
        """处理恢复命令
        
        - 已死亡：消耗 1 个复活丹
        - 未死亡：消耗 1 个治疗药水 +1 个魂力药剂，恢复 100% 生命和魂力
        """
        player = self.mPlayerManager.GetPlayer(userId)
        if not player:
            return CommandResult(
                mSuccess=False,
                mCommand="恢复",
                mMessage="请先创建角色！"
            )
        
        from douluo.data.item_manager import ItemManager
        itemManager = ItemManager()
        
        # 检查玩家是否死亡
        if player.IsAlive():
            # 未死亡，消耗治疗药水和魂力药剂
            heal_potion = None
            heal_potion_id = None
            mp_potion = None
            mp_potion_id = None
            
            for item_id, item in player.mInventory.items():
                if "治疗" in item.mName and item.mCount > 0:
                    heal_potion = item
                    heal_potion_id = item_id
                if "魂力" in item.mName and item.mCount > 0:
                    mp_potion = item
                    mp_potion_id = item_id
            
            # 检查物品是否足够
            if not heal_potion or not mp_potion:
                missing = []
                if not heal_potion:
                    missing.append("治疗药水")
                if not mp_potion:
                    missing.append("魂力药剂")
                return CommandResult(
                    mSuccess=False,
                    mCommand="恢复",
                    mMessage="【恢复】\n" +
                            "━━━\n" +
                            f"❌ 背包中缺少：{'、'.join(missing)}\n" +
                            "💊 快去商店购买或猎杀魂兽获取吧！\n" +
                            "━━━"
                )
            
            # 消耗物品
            heal_potion.mCount -= 1
            if heal_potion.mCount <= 0:
                del player.mInventory[heal_potion_id]
            
            mp_potion.mCount -= 1
            if mp_potion.mCount <= 0:
                del player.mInventory[mp_potion_id]
            
            # 恢复生命和魂力
            player.FullRecover()
            self.mPlayerManager.SavePlayer(userId)
            
            heal_remaining = heal_potion.mCount if heal_potion and heal_potion.mCount > 0 else 0
            mp_remaining = mp_potion.mCount if mp_potion and mp_potion.mCount > 0 else 0
            
            return CommandResult(
                mSuccess=True,
                mCommand="恢复",
                mMessage="【恢复】\n" +
                        "━━━\n" +
                        "✅ 生命值和魂力值已完全恢复！\n" +
                        f"💊 消耗：治疗药水 x1、魂力药剂 x1\n" +
                        f"📦 剩余：治疗药水 x{heal_remaining}、魂力药剂 x{mp_remaining}\n" +
                        "━━━"
            )
        else:
            # 已死亡，需要消耗复活丹
            # 查找背包中的复活丹
            revive_pill = None
            revive_pill_id = None
            for item_id, item in player.mInventory.items():
                if "复活" in item.mName and item.mCount > 0:
                    revive_pill = item
                    revive_pill_id = item_id
                    break
            
            if not revive_pill:
                return CommandResult(
                    mSuccess=False,
                    mCommand="恢复",
                    mMessage="【恢复】\n" +
                            "━━━\n" +
                            "❌ 你已阵亡，需要消耗复活丹才能复活！\n" +
                            "💊 背包中没有复活丹，快去商店购买或猎杀魂兽获取吧！\n" +
                            "━━━"
                )
            
            # 消耗一个复活丹
            revive_pill.mCount -= 1
            if revive_pill.mCount <= 0:
                del player.mInventory[revive_pill_id]
            
            # 复活玩家
            player.FullRecover()
            self.mPlayerManager.SavePlayer(userId)
            
            remaining = revive_pill.mCount if revive_pill and revive_pill.mCount > 0 else 0
            return CommandResult(
                mSuccess=True,
                mCommand="恢复",
                mMessage="【复活】\n" +
                        "━━━\n" +
                        "✅ 你已复活！生命值和魂力值已完全恢复！\n" +
                        f"💊 消耗：复活丹 x1\n" +
                        f"📦 剩余复活丹：{remaining}\n" +
                        "━━━"
            )

    def _HandleSpiritTower(self, userId: str, player, params: Dict[str, Any]) -> CommandResult:
        """处理传灵塔命令 - 爬塔模式"""
        from douluo.systems.spirit_tower_system import SpiritTowerSystem
        
        tower_system = SpiritTowerSystem(player)
        
        # 检查是否有参数（选择魂环和最大层数）
        ring_index = params.get("ring_index")
        max_floors = params.get("max_floors", 10)  # 默认挑战 10 层
        
        if ring_index is not None:
            # 执行挑战
            result = tower_system.Challenge(ring_index, max_floors)
            
            if not result.get("success"):
                return CommandResult(
                    mSuccess=False,
                    mCommand="传灵塔",
                    mMessage="【传灵塔】\n" +
                            "━━━\n" +
                            f"❌ {result.get('error', '挑战失败')}\n" +
                            "━━━"
                )
            
            message = "【传灵塔挑战】\n" + "━━━\n"
            message += f"🔮 魂环：{result.get('ring_name')}\n"
            message += f"📈 最高层数：{result.get('highest_floor')}层\n"
            message += f"📊 年限提升：{result.get('old_year')} → {result.get('new_year')}\n"
            message += f"✨ 总提升：+{result.get('total_increase')}年\n"
            
            # 显示魂技伤害倍率变化
            skill_before = result.get('skill_damage_before', 0)
            skill_after = result.get('skill_damage_after', 0)
            if skill_before > 0 and skill_after > 0:
                message += f"⚔️ 魂技提升：{skill_before:.1f}x → {skill_after:.1f}x\n"
            
            message += "\n"
            
            # 显示挑战日志（最多 5 条）
            log = result.get("challenge_log", [])
            if log:
                message += "📜 挑战记录：\n"
                for entry in log[:5]:
                    # 跳过类型提示
                    if entry.get("type") == "limit_notice":
                        message += f"   ⚠️ {entry.get('message', '')}\n"
                    elif entry.get("success"):
                        message += f"   ✅ 第{entry['floor']}层：+{entry['year_increase']}年\n"
                    else:
                        rate = entry.get('success_rate', 0) * 100
                        message += f"   ❌ 第{entry['floor']}层：失败（成功率{rate:.0f}%）\n"
                
                if len(log) > 5:
                    message += f"   ... 还有{len(log) - 5}条记录\n"
            
            message += "\n━━━"
            
            self.mPlayerManager.SavePlayer(userId)
            
            return CommandResult(
                mSuccess=True,
                mCommand="传灵塔",
                mMessage=message
            )
        
        # 无参数，显示状态
        status = tower_system.GetTowerStatus()
        
        message = "【传灵塔】\n" + "━━━\n"
        message += f"🎫 传灵塔令牌：{'有' if status['has_token'] else '无'}\n"
        message += f"💪 拥有魂环：{status['soul_rings_count']}个\n\n"
        
        if not status['has_token']:
            message += "❌ 缺少传灵塔令牌！\n"
            message += "💊 请前往商店购买（1000 金币/个）\n"
        else:
            message += "💡 发送\"传灵塔 N M\"开始挑战\n"
            message += "   N = 魂环编号（1-{0}）\n".format(status['soul_rings_count'])
            message += "   M = 最大挑战层数（默认 10）\n"
            message += "例如：传灵塔 1 20（用第 1 个魂环挑战 20 层）\n"
            message += "📌 挑战次数无限制，只要有令牌就可以挑战！\n"
        
        message += "━━━"
        
        return CommandResult(
            mSuccess=True,
            mCommand="传灵塔",
            mMessage=message
        )

    def _HandleRanking(self) -> CommandResult:
        """处理排行榜命令"""
        players = self.mPlayerManager.GetAllPlayers()
        
        if not players:
            rankText = "【排行榜】\n" + "━━━\n" + "暂无玩家数据\n" + "━━━"
        else:
            sortedPlayers = sorted(players, key=lambda p: p.mLevel, reverse=True)
            
            rankText = "【排行榜】\n" + "━━━\n"
            for i, p in enumerate(sortedPlayers[:10], 1):
                rankText += f"{i}. {p.mName} - {p.mLevel}级 {p.mTitle}\n"
            rankText += "━━━"
        
        return CommandResult(
            mSuccess=True,
            mCommand="排行榜",
            mMessage=rankText
        )
