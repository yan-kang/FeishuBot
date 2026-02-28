"""管理插件 - 提供插件管理功能"""

from src.plugin import Plugin
from typing import Optional, Dict, Any, List


class AdminPlugin(Plugin):
    """管理插件"""

    @property
    def name(self) -> str:
        return "admin"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def description(self) -> str:
        return "插件管理功能"

    def commands(self) -> List[str]:
        return ["/reload", "/plugins", "/plugin"]

    def handle(self, command: str, args: List[str], context: Dict[str, Any]) -> Optional[str]:
        """
        处理管理指令
        
        Args:
            command: 指令名称
            args: 指令参数
            context: 上下文信息
            
        Returns:
            回复内容
        """
        plugin_manager = context.get("plugin_manager")
        if not plugin_manager:
            return "❌ 无法获取插件管理器"

        if command == "/reload":
            if not args:
                return "💡 用法：/reload <插件名称>\n\n例如：/reload douluo"
            
            plugin_name = args[0]
            success = plugin_manager.reload_plugin(plugin_name)
            
            if success:
                return f"✅ 插件 **{plugin_name}** 重载成功！"
            else:
                return f"❌ 插件 **{plugin_name}** 重载失败，请检查日志"

        elif command in ["/plugins", "/plugin"]:
            plugins = plugin_manager.list_plugins_info()
            
            lines = ["📦 **已加载插件**：\n"]
            for p in plugins:
                lines.append(f"• **{p['name']}** v{p['version']}")
                lines.append(f"  描述：{p['description']}")
                lines.append(f"  模块：`{p['module']}`\n")
            
            return "\n".join(lines)

        return None


# 导出插件实例
plugin = AdminPlugin()
