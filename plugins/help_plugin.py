"""帮助插件"""

from src.plugin import Plugin
from typing import Optional, Dict, Any, List


class HelpPlugin(Plugin):
    """帮助插件 - 显示可用指令"""

    @property
    def name(self) -> str:
        return "help"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def description(self) -> str:
        return "显示帮助信息"

    def commands(self) -> List[str]:
        return ["/help", "/h", "/？"]

    def handle(self, command: str, args: List[str], context: Dict[str, Any]) -> Optional[str]:
        """显示帮助信息"""
        if command in ["/help", "/h", "/？"]:
            # 获取插件管理器（从上下文或 bot 实例）
            plugin_manager = context.get("plugin_manager")
            
            if plugin_manager:
                return plugin_manager.get_help_text()
            else:
                return """📋 **可用指令**：

/help - 显示帮助信息
/echo <消息> - 回显消息
/status - 显示机器人状态

使用 /help 查看更多指令。"""
        
        return None


# 导出插件实例
plugin = HelpPlugin()
