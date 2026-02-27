from typing import Dict, Any, Optional, Tuple
import time
import sys
from douluo.core.player import Player
from douluo.core.soul_beast import SoulBeast
from douluo.core.data_types import SkillType
from douluo.ui.ui_helper import UIHelper
from douluo.utils.random_helper import RandomHelper

class BattleSystem:
    """战斗系统类"""
    
    def __init__(self, player: Player):
        """初始化战斗系统
        
        Args:
            player: 玩家对象
        """
        self.mPlayer = player
        self.mSoulBeast: Optional[SoulBeast] = None
        self.mBattleLog: list = []
    
    def StartBattle(self, soul_beast: SoulBeast) -> Dict[str, Any]:
        """开始战斗
        
        Args:
            soul_beast: 魂兽对象
            
        Returns:
            战斗结果字典
        """
        self.mSoulBeast = soul_beast
        self.mBattleLog = []
        
        print(f"战斗开始！你遭遇了{soul_beast.mName}（{soul_beast.GetYearLimitDesc()}）！")
        
        # 战斗主循环
        battle_result = self.BattleLoop()
        
        return battle_result
    
    def BattleLoop(self) -> Dict[str, Any]:
        """战斗主循环
        
        Returns:
            战斗结果字典
        """
        round_num = 1
        
        while True:
            print(f"\n===== 第{round_num}回合 =====")
            
            # 显示战斗状态
            self.ShowBattleStatus()
            
            # 检查双方是否存活
            if not self.mPlayer.IsAlive():
                print("你失败了！")
                self.mPlayer.OnBattleEnd(False)
                return {"result": "fail", "log": self.mBattleLog}
            
            if not self.mSoulBeast.IsAlive():
                print("你胜利了！")
                self.mPlayer.OnBattleEnd(True)
                return self.CalculateBattleReward()
            
            # 确定行动顺序（根据速度）
            if self.mPlayer.mSpeed >= self.mSoulBeast.mSpeed:
                # 玩家先行动
                self.PlayerTurn()
                if self.mSoulBeast.IsAlive():
                    self.SoulBeastTurn()
            else:
                # 魂兽先行动
                self.SoulBeastTurn()
                if self.mPlayer.IsAlive():
                    self.PlayerTurn()
            
            round_num += 1
            time.sleep(0.5)  # 模拟战斗间隔
        
    def ShowBattleStatus(self) -> None:
        """显示战斗状态
        
        显示玩家和魂兽的当前状态
        """
        if not self.mSoulBeast:
            return
        
        # 显示魂兽状态
        print(f"[{self.mSoulBeast.mName}]  年限：{self.mSoulBeast.GetYearLimitDesc()}")
        hp_percent = (self.mSoulBeast.mHp / self.mSoulBeast.mMaxHp) * 100 if self.mSoulBeast.mMaxHp > 0 else 0
        print(f"HP：[{"█" * int(hp_percent // 10)}{"░" * (10 - int(hp_percent // 10))}] {int(hp_percent)}%")
        
        # 显示玩家状态（使用包含武魂加成的总属性）
        print("玩家状态")
        total_max_hp = self.mPlayer.GetTotalMaxHp()
        total_max_mp = self.mPlayer.GetTotalMaxMp()
        player_hp_percent = (self.mPlayer.mHp / total_max_hp) * 100 if total_max_hp > 0 else 0
        player_mp_percent = (self.mPlayer.mMp / total_max_mp) * 100 if total_max_mp > 0 else 0
        print(f"HP：[{"█" * int(player_hp_percent // 10)}{"░" * (10 - int(player_hp_percent // 10))}] {int(player_hp_percent)}%")
        print(f"MP：[{"█" * int(player_mp_percent // 10)}{"░" * (10 - int(player_mp_percent // 10))}] {int(player_mp_percent)}%")
    
    def PlayerTurn(self) -> None:
        """玩家回合
        
        玩家选择行动方式并执行
        """
        print("\n你的回合，请选择行动：")
        print("1. 普通攻击")
        
        # 显示可用的魂技
        skill_count = len(self.mPlayer.mSoulSkills)
        if skill_count > 0:
            print("2. 使用魂技")
        
        print("3. 逃跑")
        
        # 获取玩家选择
        choice = UIHelper.GetIntegerInput("请选择行动", 1, 3)
        if choice is None:
            return
        
        if choice == 1:
            # 普通攻击
            self.PlayerAttack()
        elif choice == 2 and skill_count > 0:
            # 使用魂技
            self.PlayerUseSkill()
        elif choice == 3:
            # 逃跑
            if self.AttemptEscape():
                print("你成功逃跑了！")
                return {"result": "escape", "log": self.mBattleLog}
            else:
                print("逃跑失败！")
        
    def PlayerAttack(self) -> None:
        """玩家普通攻击
        """
        # 使用包含武魂加成的总攻击力
        total_attack = self.mPlayer.GetTotalAttack()
        
        # 计算伤害（考虑攻击力和防御力）
        damage = max(1, total_attack - self.mSoulBeast.mDefense // 2)
        
        # 检查是否暴击（使用武魂暴击率）
        crit_rate = self.mPlayer.GetCritRate()
        is_crit = RandomHelper.RandomPercent(crit_rate)
        
        if is_crit:
            # 暴击伤害 = 基础伤害 × (100% + 暴击伤害加成%)
            crit_damage_bonus = self.mPlayer.GetCritDamage()
            damage = int(damage * (100 + crit_damage_bonus) / 100)
            print(f"你触发了暴击！暴击伤害{100 + crit_damage_bonus}%！")
        
        # 魂兽受到伤害
        actual_damage = self.mSoulBeast.TakeDamage(damage)
        print(f"你对{self.mSoulBeast.mName}造成了{actual_damage}点伤害！")
        
        # 添加到战斗日志
        crit_text = "（暴击）" if is_crit else ""
        self.mBattleLog.append(f"玩家普通攻击，对{self.mSoulBeast.mName}造成{actual_damage}点伤害{crit_text}")
    
    def PlayerUseSkill(self) -> None:
        """玩家使用魂技
        """
        # 显示可用的魂技
        print("可用魂技：")
        for i, skill in enumerate(self.mPlayer.mSoulSkills, 1):
            status_icon = "✓" if skill.IsAvailable() else "⏳"
            print(f"{i}. {skill.mName}（消耗{skill.mMpCost}魂力，倍率{skill.mDamageMultiplier:.1f}x）{status_icon}")
        
        # 获取玩家选择
        choice = UIHelper.GetIntegerInput("请选择魂技", 1, len(self.mPlayer.mSoulSkills))
        if choice is None:
            return
        
        selected_skill = self.mPlayer.mSoulSkills[choice - 1]
        
        # 检查魂技是否可用（冷却时间）
        if not selected_skill.IsAvailable():
            print(f"魂技 {selected_skill.mName} 正在冷却中！")
            return
        
        # 检查魂力是否足够
        if self.mPlayer.mMp < selected_skill.mMpCost:
            print("魂力不足！")
            return
        
        # 消耗魂力
        self.mPlayer.mMp -= selected_skill.mMpCost
        
        # 使用魂技并计算伤害（基于包含武魂加成的总攻击力）
        total_attack = self.mPlayer.GetTotalAttack()
        damage = selected_skill.Use(total_attack)
        
        # 检查是否暴击（魂技也可以暴击）
        crit_rate = self.mPlayer.GetCritRate()
        is_crit = RandomHelper.RandomPercent(crit_rate)
        
        if is_crit:
            crit_damage_bonus = self.mPlayer.GetCritDamage()
            damage = int(damage * (100 + crit_damage_bonus) / 100)
            print(f"魂技暴击！暴击伤害{100 + crit_damage_bonus}%！")
        
        # 魂兽受到伤害
        actual_damage = self.mSoulBeast.TakeDamage(damage)
        print(f"你使用了{selected_skill.mName}，对{self.mSoulBeast.mName}造成了{actual_damage}点伤害！")
        
        # 添加到战斗日志
        crit_text = "（暴击）" if is_crit else ""
        self.mBattleLog.append(f"玩家使用魂技{selected_skill.mName}，对{self.mSoulBeast.mName}造成{actual_damage}点伤害{crit_text}")
    
    def SoulBeastTurn(self) -> None:
        """魂兽回合
        
        魂兽攻击玩家
        """
        # 魂兽攻击
        attack_damage = self.mSoulBeast.Attack()
        
        # 玩家受到伤害（考虑防御力）
        actual_damage = self.mPlayer.TakeDamage(attack_damage)
        print(f"{self.mSoulBeast.mName}对你造成了{actual_damage}点伤害！")
        
        # 添加到战斗日志
        self.mBattleLog.append(f"{self.mSoulBeast.mName}攻击，对玩家造成{actual_damage}点伤害")
    
    def AttemptEscape(self) -> bool:
        """尝试逃跑
        
        Returns:
            如果成功逃跑则返回 True，否则返回 False
        """
        # 逃跑成功率为 50%
        return RandomHelper.RandomPercent(50)
    
    def CalculateBattleReward(self, bot_mode: bool = False) -> Dict[str, Any]:
        """计算战斗奖励
        
        Args:
            bot_mode: 是否为 Bot 模式（Bot 模式下魂环需要手动吸收）
            
        Returns:
            战斗奖励字典
        """
        if not self.mSoulBeast:
            return {"result": "error", "log": self.mBattleLog}
        
        # 发放经验和金币奖励
        exp_reward = self.mSoulBeast.mExpReward
        gold_reward = self.mSoulBeast.mGoldReward
        
        level_result = self.mPlayer.AddExp(exp_reward)
        self.mPlayer.AddGold(gold_reward)
        
        # 计算玩家当前可拥有的魂环数量（每 10 级可获取一个魂环）
        max_soul_rings = self.mPlayer.mLevel // 10
        current_soul_rings = len(self.mPlayer.mSoulRings)
        
        # 检查是否可以获取新魂环
        soul_ring_obtained = False
        soul_ring_name = "无"
        soul_ring_info = None  # 存储魂环信息供后续吸收
        can_absorb = False
        absorb_hint = ""
        
        # 总是生成魂环（魂兽掉落）
        from douluo.core.soul_ring import SoulRing
        from douluo.core.soul_skill import SoulSkill
        
        soul_ring = SoulRing.FromSoulBeast(self.mSoulBeast)
        
        # 总是设置魂环信息
        soul_ring_info = {
            "name": soul_ring.mName,
            "color": soul_ring.mColor.name,
            "year": soul_ring.mYearLimit,
            "skill_name": soul_ring.mSkillName,
            "damage_mult": soul_ring.mDamageMultiplier,
            "mp_cost": soul_ring.mMpCost
        }
        
        
        # 检查是否有魂环槽位
        if current_soul_rings >= 10:
            absorb_hint = "你的魂环槽位已满（10/10），无法吸收更多魂环！"
        elif current_soul_rings < max_soul_rings:
            # 等级足够，可以吸收
            can_absorb = True
            absorb_hint = f"你可以吸收此魂环！发送\"吸收魂环\"来获取 {soul_ring.mName}"
            # 临时存储待吸收的魂环
            self.mPlayer.mPendingSoulRing = soul_ring
        else:
            # 等级不够，需要升级到下一个 10 级
            next_ring_level = (current_soul_rings + 1) * 10
            absorb_hint = f"等级不足！需要达到{next_ring_level}级才能吸收第{current_soul_rings + 1}个魂环。\n当前魂环已掉落，达到等级后发送\"吸收魂环\"即可吸收！"
            soul_ring_info["required_level"] = next_ring_level
            # 临时存储待吸收的魂环（即使等级不够也保存）
            self.mPlayer.mPendingSoulRing = soul_ring
        
        
        soul_ring_name = soul_ring.mName
        
        if bot_mode:
            # Bot 模式：不自动吸收，提示玩家手动吸收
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
            colorCn = colorMap.get(soul_ring.mColor.name, soul_ring.mColor.name)
            self.mBattleLog.append(f"🔮 魂环掉落：{soul_ring.mName}（{colorCn} {soul_ring.mYearLimit}年）")
            if can_absorb:
                self.mBattleLog.append(f"✅ 发送\"吸收魂环\"来吸收此魂环")
            else:
                self.mBattleLog.append(f"⚠️ {absorb_hint}")
        else:
            # CLI 模式：显示魂环信息，让玩家选择是否吸收
            UIHelper.PrintTitle("发现魂环")
            print(f"魂环名称：{soul_ring.mName}")
            print(f"魂环颜色：{soul_ring.mColor.value}")
            print(f"魂环年限：{soul_ring.GetYearLimitDesc()}")
            print(f"魂技名称：{soul_ring.mSkillName}")
            print(f"魂技描述：{soul_ring.mSkillDesc}")
            print(f"伤害倍率：{soul_ring.mDamageMultiplier:.1f}x")
            print(f"魂力消耗：{soul_ring.mMpCost}")
            print(f"魂技类型：{soul_ring.mSkillType.value if soul_ring.mSkillType else '未知'}")
            UIHelper.PrintSeparator()
            
            print("是否吸收此魂环？")
            print("1. 吸收魂环")
            print("2. 放弃魂环")
            
            choice = UIHelper.GetInput("请选择")
            
            if choice == "1":
                # 玩家选择吸收魂环
                self.mPlayer.mSoulRings.append(soul_ring)
                print(f"你成功吸收了{soul_ring.mName}！")
                soul_ring_obtained = True
                soul_ring_name = soul_ring.mName
                
                # 魂环属性加成（根据魂环颜色）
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
                
                # 应用魂环加成
                self.mPlayer.mMaxHp += bonus["hp"]
                self.mPlayer.mHp = self.mPlayer.mMaxHp
                self.mPlayer.mMaxMp += bonus["mp"]
                self.mPlayer.mMp = self.mPlayer.mMaxMp
                self.mPlayer.mAttack += bonus["attack"]
                self.mPlayer.mDefense += bonus["defense"]
                
                print(f"魂环加成：生命 +{bonus['hp']}, 魂力 +{bonus['mp']}, 攻击 +{bonus['attack']}, 防御 +{bonus['defense']}")
                
                # 根据魂环生成对应的魂技（使用伤害倍率）
                soul_skill = SoulSkill(
                    mName=soul_ring.mSkillName,
                    mDesc=soul_ring.mSkillDesc,
                    mDamage=0,
                    mMpCost=soul_ring.mMpCost,
                    mType=soul_ring.mSkillType if soul_ring.mSkillType else SkillType.ATTACK,
                    mDamageMultiplier=soul_ring.mDamageMultiplier
                )
                self.mPlayer.mSoulSkills.append(soul_skill)
                print(f"领悟魂技：{soul_skill.mName}！伤害倍率：{soul_ring.mDamageMultiplier:.1f}x")
                
                # 解除等级瓶颈，处理溢出经验
                self.mPlayer.OnAbsorbSoulRing()
                
                # 添加到战斗日志
                self.mBattleLog.append(f"获得魂环：{soul_ring.mName}")
                self.mBattleLog.append(f"领悟魂技：{soul_ring.mSkillName}")
            else:
                print("你放弃了这个魂环。")
                self.mBattleLog.append("放弃了魂环")
        
        # 添加到战斗日志
        self.mBattleLog.append(f"战斗胜利，获得{exp_reward}经验，{gold_reward}金币")
        
        sys.stdout.flush()
        
        return {
            "result": "win",
            "exp_reward": exp_reward,
            "gold_reward": gold_reward,
            "soul_ring": soul_ring_name,
            "soul_ring_info": soul_ring_info,
            "can_absorb": can_absorb,
            "absorb_hint": absorb_hint,
            "level_result": level_result,
            "log": self.mBattleLog
        }
    
    def GetBattleLog(self) -> list:
        """获取战斗日志
        
        Returns:
            战斗日志列表
        """
        return self.mBattleLog
    
    def StartBattleBot(self, soul_beast: SoulBeast) -> Dict[str, Any]:
        """开始战斗（Bot 模式）
        
        Args:
            soul_beast: 魂兽对象
            
        Returns:
            战斗状态字典
        """
        self.mSoulBeast = soul_beast
        self.mBattleLog = []
        self.mRound = 1
        
        self.mBattleLog.append(f"战斗开始！你遭遇了{soul_beast.mName}（{soul_beast.GetYearLimitDesc()}）！")
        
        return self.GetBattleInfo()
    
    def GetBattleInfo(self) -> Dict[str, Any]:
        """获取战斗信息（Bot 模式）
        
        Returns:
            战斗信息字典
        """
        if not self.mSoulBeast:
            return {}
        
        beast_hp_percent = int((self.mSoulBeast.mHp / self.mSoulBeast.mMaxHp) * 100) if self.mSoulBeast.mMaxHp > 0 else 0
        total_max_hp = self.mPlayer.GetTotalMaxHp()
        player_hp_percent = int((self.mPlayer.mHp / total_max_hp) * 100) if total_max_hp > 0 else 0
        
        return {
            "round": getattr(self, 'mRound', 1),
            "player_hp": self.mPlayer.mHp,
            "player_max_hp": total_max_hp,
            "player_hp_percent": player_hp_percent,
            "player_mp": self.mPlayer.mMp,
            "player_max_mp": self.mPlayer.GetTotalMaxMp(),
            "beast_name": self.mSoulBeast.mName,
            "beast_hp": self.mSoulBeast.mHp,
            "beast_max_hp": self.mSoulBeast.mMaxHp,
            "beast_hp_percent": beast_hp_percent,
            "beast_year": self.mSoulBeast.GetYearLimitDesc(),
            "skills": [
                {
                    "index": i,
                    "name": skill.mName,
                    "mp_cost": skill.mMpCost,
                    "damage_mult": skill.mDamageMultiplier,
                    "available": skill.IsAvailable()
                }
                for i, skill in enumerate(self.mPlayer.mSoulSkills)
            ],
            "battle_log": self.mBattleLog[-5:] if self.mBattleLog else []
        }
    
    def ExecutePlayerAction(self, action: str, skillIndex: int = None) -> Dict[str, Any]:
        """执行玩家行动（Bot 模式）
        
        Args:
            action: 行动类型 ("attack", "skill", "escape")
            skillIndex: 技能索引（仅当 action 为 skill 时有效）
            
        Returns:
            行动结果字典
        """
        result = {
            "action": action,
            "success": True,
            "message": "",
            "battle_info": None
        }
        
        if action == "attack":
            total_attack = self.mPlayer.GetTotalAttack()
            damage = max(1, total_attack - self.mSoulBeast.mDefense // 2)
            
            crit_rate = self.mPlayer.GetCritRate()
            is_crit = RandomHelper.RandomPercent(crit_rate)
            
            if is_crit:
                crit_damage_bonus = self.mPlayer.GetCritDamage()
                damage = int(damage * (100 + crit_damage_bonus) / 100)
                result["message"] = f"你触发了暴击！"
            
            actual_damage = self.mSoulBeast.TakeDamage(damage)
            result["message"] += f"你对{self.mSoulBeast.mName}造成了{actual_damage}点伤害！"
            self.mBattleLog.append(f"玩家普通攻击，对{self.mSoulBeast.mName}造成{actual_damage}点伤害")
            
        elif action == "skill":
            if skillIndex is None or skillIndex < 0 or skillIndex >= len(self.mPlayer.mSoulSkills):
                result["success"] = False
                result["message"] = "无效的技能编号！"
                return result
            
            skill = self.mPlayer.mSoulSkills[skillIndex]
            
            if not skill.IsAvailable():
                result["success"] = False
                result["message"] = f"{skill.mName}尚未冷却！"
                return result
            
            if self.mPlayer.mMp < skill.mMpCost:
                result["success"] = False
                result["message"] = f"魂力不足！需要{skill.mMpCost}魂力，当前{self.mPlayer.mMp}魂力"
                return result
            
            self.mPlayer.mMp -= skill.mMpCost
            
            total_attack = self.mPlayer.GetTotalAttack()
            damage = int(total_attack * skill.mDamageMultiplier)
            actual_damage = self.mSoulBeast.TakeDamage(damage)
            
            result["message"] = f"你使用了{skill.mName}！对{self.mSoulBeast.mName}造成了{actual_damage}点伤害！"
            self.mBattleLog.append(f"玩家使用{skill.mName}，对{self.mSoulBeast.mName}造成{actual_damage}点伤害")
            
            skill.Use()
            
        elif action == "escape":
            if RandomHelper.RandomPercent(50):
                result["message"] = "你成功逃跑了！"
                self.mBattleLog.append("玩家逃跑成功")
                return result
            else:
                result["message"] = "逃跑失败！"
                self.mBattleLog.append("玩家逃跑失败")
        
        if not self.mSoulBeast.IsAlive():
            sys.stdout.flush()
            self.mPlayer.OnBattleEnd(True)
            # 战斗胜利：增加下次猎杀的魂兽年限
            # 基础增长：+20% 当前魂兽年限
            # 连胜加成：每连续胜利 1 次额外 +5%（最多 +50%）
            base_bonus = int(self.mSoulBeast.mYearLimit * 0.2)
            streak_bonus = int(self.mSoulBeast.mYearLimit * 0.05 * min(10, abs(self.mPlayer.mHuntYearAdjustment) // 100))
            year_bonus = max(200, base_bonus + streak_bonus)
            self.mPlayer.mHuntYearAdjustment += year_bonus
            sys.stdout.flush()
            print(f"猎魂加成：+{year_bonus}年（当前累计：{self.mPlayer.mHuntYearAdjustment}年）")
            
            reward_result = self.CalculateBattleReward(bot_mode=True)
            result["battle_result"] = "victory"
            result["message"] += "\n战斗胜利！"
            result["exp_reward"] = reward_result.get("exp_reward", 0)
            result["gold_reward"] = reward_result.get("gold_reward", 0)
            result["soul_ring"] = reward_result.get("soul_ring", "无")
            result["soul_ring_info"] = reward_result.get("soul_ring_info")
            result["can_absorb"] = reward_result.get("can_absorb", False)
            result["absorb_hint"] = reward_result.get("absorb_hint", "")
            result["level_result"] = reward_result.get("level_result", {})
            sys.stdout.flush()
            return result
        
        enemy_result = self.ProcessEnemyTurnBot()
        result["message"] += "\n" + enemy_result["message"]
        
        if not self.mPlayer.IsAlive():
            self.mPlayer.OnBattleEnd(False)
            # 战斗失败：减少下次猎杀的魂兽年限（-30% 当前调整值，最少 -200 年）
            year_penalty = max(200, int(abs(self.mPlayer.mHuntYearAdjustment) * 0.3))
            self.mPlayer.mHuntYearAdjustment -= year_penalty
            # 确保调整值不低于 -50% 基础年限
            min_adjustment = -int(self.mPlayer.mLevel * 100 * 0.5)
            if self.mPlayer.mHuntYearAdjustment < min_adjustment:
                self.mPlayer.mHuntYearAdjustment = min_adjustment
            sys.stdout.flush()
            print(f"猎魂加成：-{year_penalty}年（当前累计：{self.mPlayer.mHuntYearAdjustment}年）")
            
            result["battle_result"] = "defeat"
            result["message"] += "\n你已阵亡！发送\"恢复\"复活"
        
        result["battle_info"] = self.GetBattleInfo()
        
        if hasattr(self, 'mRound'):
            self.mRound += 1
        
        return result
    
    def ProcessEnemyTurnBot(self) -> Dict[str, Any]:
        """处理敌人回合（Bot 模式）
        
        Returns:
            敌人行动结果
        """
        result = {"message": ""}
        
        total_defense = self.mPlayer.GetTotalDefense()
        damage = max(1, self.mSoulBeast.mAttack - total_defense // 2)
        
        actual_damage = self.mPlayer.TakeDamage(damage)
        result["message"] = f"\n{self.mSoulBeast.mName}对你造成了{actual_damage}点伤害！"
        self.mBattleLog.append(f"{self.mSoulBeast.mName}攻击玩家，造成{actual_damage}点伤害")
        
        return result
    
    def FinishBattle(self, victory: bool) -> Dict[str, Any]:
        """完成战斗（Bot 模式）
        
        Args:
            victory: 是否胜利
            
        Returns:
            战斗结果
        """
        self.mPlayer.OnBattleEnd(victory)
        
        if victory:
            return self.CalculateBattleReward()
        else:
            return {"result": "defeat", "log": self.mBattleLog}
