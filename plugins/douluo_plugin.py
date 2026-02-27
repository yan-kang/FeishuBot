"""斗罗大陆游戏插件"""

import sys
import os
from typing import Optional, Dict, Any, List

# 获取插件目录路径
PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
DOULUO_DIR = os.path.join(PLUGIN_DIR, "douluo")

from src.plugin import Plugin


class DouluoPlugin(Plugin):
    """斗罗大陆游戏插件"""

    def __init__(self):
        """初始化插件"""
        self._game = None
        self._initialized = False
        self._init_game()

    def _init_game(self):
        """初始化游戏"""
        try:
            # 保存当前路径和 sys.path
            old_cwd = os.getcwd()
            old_path = sys.path.copy()
            
            # 清除可能冲突的模块
            for mod_name in list(sys.modules.keys()):
                if mod_name == 'src' or mod_name.startswith('douluo'):
                    if mod_name in sys.modules:
                        del sys.modules[mod_name]
            
            # 添加 douluo 目录到路径
            sys.path.insert(0, PLUGIN_DIR)
            
            # 导入游戏核心模块（从 plugins/douluo 目录）
            from douluo.config import Config
            from douluo.bot.command_adapter import CommandAdapter
            from douluo.bot.player_manager import PlayerManager
            from douluo.bot.message_builder import MessageBuilder

            # 初始化配置
            Config.Initialize()

            # 初始化游戏组件
            self._player_manager = PlayerManager()
            self._command_adapter = CommandAdapter(self._player_manager)
            self._message_builder = MessageBuilder()

            self._initialized = True
            print("[DouluoPlugin] 游戏初始化成功")
            
            # 恢复
            sys.path = old_path
            
        except Exception as e:
            print(f"[DouluoPlugin] 初始化失败：{e}")
            import traceback
            traceback.print_exc()
            self._initialized = False

    @property
    def name(self) -> str:
        return "douluo"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def description(self) -> str:
        return "斗罗大陆文字游戏"

    def commands(self) -> List[str]:
        # 同时注册带前缀和不带前缀的指令
        unprefixed = [
            "签到", "修炼", "猎魂", "背包",
            "商店", "任务", "魂环", "魂技",
            "状态", "排行榜", "恢复", "传灵塔",
            "创建角色", "注册", "开始游戏", "新游戏", "创角",
            "帮助", "命令列表", "说明", "菜单",
            "攻击", "技能", "逃跑", "使用", "吸收魂环", "吸收", "融合魂环"
        ]
        # 同时注册带前缀的版本
        prefixed = ["/" + cmd for cmd in unprefixed]
        # 添加根指令
        prefixed.extend(["/斗罗", "/dl"])
        return unprefixed + prefixed

    def handle(self, command: str, args: List[str], context: Dict[str, Any]) -> Optional[str]:
        """
        处理斗罗指令
        
        Args:
            command: 指令名称（不含前缀）
            args: 指令参数
            context: 上下文信息
            
        Returns:
            回复内容
        """
        if not self._initialized:
            return "❌ 斗罗游戏插件未初始化，请联系管理员"

        try:
            # 获取发送者 ID
            sender_id = context.get("sender_open_id", "")
            if not sender_id:
                return "❌ 无法获取玩家 ID"

            # 构建完整消息
            # 如果是带前缀的单条指令（如 /背包），command 就是指令名
            # 如果是 /斗罗 背包 格式，command 是"斗罗"，args 是 ["背包"]
            if command in ["斗罗", "dl"]:
                full_message = " ".join(args) if args else ""
                if not full_message:
                    return self._get_help_message()
            else:
                # 直接执行命令（如 /背包、/签到 等）
                full_message = command + (" " + " ".join(args) if args else "")

            # 执行命令
            result = self._command_adapter.Execute(full_message, sender_id)

            # 构建回复
            reply = self._message_builder.Build(result)

            # 保存玩家数据
            self._player_manager.SaveAllPlayers()

            return reply

        except Exception as e:
            print(f"[DouluoPlugin] 处理命令失败：{e}")
            import traceback
            traceback.print_exc()
            return f"❌ 命令执行失败：{e}"

    def handle_direct(self, text: str, context: Dict[str, Any]) -> Optional[str]:
        """
        直接处理消息（无前缀）
        
        Args:
            text: 完整消息文本
            context: 上下文信息
            
        Returns:
            回复内容或 None（表示不处理）
        """
        if not self._initialized:
            return None

        try:
            # 获取发送者 ID
            sender_id = context.get("sender_open_id", "")
            if not sender_id:
                return None

            text = text.strip()
            if not text:
                return None

            # 过滤系统命令（以 / 开头的命令）
            # 这些命令应该由专门的系统插件处理（如 /help, /h, /?, /status 等）
            if text.startswith("/"):
                return None

            # 检查是否是斗罗相关的指令
            # 先尝试解析，如果返回"帮助"说明不是斗罗指令
            command, params = self._command_adapter.Parse(text)
            
            # 如果是"帮助"命令且原始消息不包含帮助相关关键字，说明不是斗罗指令
            if command == "帮助" and text not in ["帮助", "help", "命令列表", "说明", "菜单"]:
                return None
            
            # 执行命令
            result = self._command_adapter.Execute(text, sender_id)

            # 构建回复
            reply = self._message_builder.Build(result)

            # 保存玩家数据
            self._player_manager.SaveAllPlayers()

            return reply

        except Exception as e:
            print(f"[DouluoPlugin] 直接处理失败：{e}")
            return None

    def _get_help_message(self) -> str:
        """获取帮助信息"""
        return """📚 **斗罗大陆 - 指令列表**

**基础指令**：
  签到 - 每日签到
  状态 - 查看角色状态
  修炼 - 开始修炼
  恢复 - 复活/治疗

**战斗相关**：
  猎魂 - 猎杀魂兽
  攻击 - 普通攻击
  技能 - 使用技能
  逃跑 - 逃跑

**物品相关**：
  背包 - 查看背包
  使用 <物品> - 使用物品
  商店 - 进入商店

**其他**：
  任务 - 查看任务
  魂环 - 查看魂环
  魂技 - 查看魂技
  传灵塔 - 挑战传灵塔
  排行榜 - 查看排行

**示例**：
  /斗罗 签到
  /斗罗 猎魂
  /斗罗 使用 1

输入 /斗罗 帮助 查看更多说明"""


# 导出插件实例
plugin = DouluoPlugin()
