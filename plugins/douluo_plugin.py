"""斗罗大陆游戏插件"""

import sys
import os
from typing import Optional, Dict, Any, List

# 添加 douluo 项目到路径
DOULUO_PATH = os.path.expanduser("~/Code/douluo")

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
            
            # 清除可能冲突的 src 模块
            for mod_name in list(sys.modules.keys()):
                if mod_name == 'src' or mod_name.startswith('src.'):
                    del sys.modules[mod_name]
            
            # 切换到 douluo 项目目录并添加路径
            os.chdir(DOULUO_PATH)
            sys.path.insert(0, DOULUO_PATH)
            
            # 直接导入模块
            import importlib.util
            
            # 加载 config
            config_spec = importlib.util.spec_from_file_location(
                "douluo_config", 
                os.path.join(DOULUO_PATH, "src/config/__init__.py")
            )
            config_module = importlib.util.module_from_spec(config_spec)
            config_spec.loader.exec_module(config_module)
            Config = config_module.Config
            
            # 加载 command_adapter
            adapter_spec = importlib.util.spec_from_file_location(
                "douluo_adapter",
                os.path.join(DOULUO_PATH, "src/bot/command_adapter.py")
            )
            adapter_module = importlib.util.module_from_spec(adapter_spec)
            adapter_spec.loader.exec_module(adapter_module)
            CommandAdapter = adapter_module.CommandAdapter
            
            # 加载 player_manager
            player_spec = importlib.util.spec_from_file_location(
                "douluo_player",
                os.path.join(DOULUO_PATH, "src/bot/player_manager.py")
            )
            player_module = importlib.util.module_from_spec(player_spec)
            player_spec.loader.exec_module(player_module)
            PlayerManager = player_module.PlayerManager
            
            # 加载 message_builder
            message_spec = importlib.util.spec_from_file_location(
                "douluo_message",
                os.path.join(DOULUO_PATH, "src/bot/message_builder.py")
            )
            message_module = importlib.util.module_from_spec(message_spec)
            message_spec.loader.exec_module(message_module)
            MessageBuilder = message_module.MessageBuilder

            # 初始化配置
            Config.Initialize()

            # 初始化游戏组件
            self._player_manager = PlayerManager()
            self._command_adapter = CommandAdapter(self._player_manager)
            self._message_builder = MessageBuilder()

            self._initialized = True
            print("[DouluoPlugin] 游戏初始化成功")
            
            # 恢复
            os.chdir(old_cwd)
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
        return [
            "/斗罗", "/dl", "/斗罗帮助", "/dlhelp",
            "/签到", "/修炼", "/猎魂", "/背包",
            "/商店", "/任务", "/魂环", "/魂技",
            "/状态", "/排行榜", "/恢复", "/传灵塔"
        ]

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
            full_message = " ".join(args) if args else ""

            # 如果是根指令，显示帮助
            if command in ["斗罗", "dl"]:
                if not full_message:
                    return self._get_help_message()
                # 否则继续处理后面的命令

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
