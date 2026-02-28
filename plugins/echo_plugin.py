"""回显插件 - 用于测试"""

from src.plugin import Plugin
from typing import Optional, Dict, Any, List


class EchoPlugin(Plugin):
    """回显插件 - 重复用户消息"""

    @property
    def name(self) -> str:
        return "echo"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def description(self) -> str:
        return "回显消息（测试用）"

    def commands(self) -> List[str]:
        return ["/echo", "/repeat"]

    def handle(self, command: str, args: List[str], context: Dict[str, Any]) -> Optional[str]:
        """回显消息"""
        if command == "/echo":
            if not args:
                return "💬 用法：/echo <消息内容>\n\n例如：/echo 你好世界"
            
            # 回显消息
            message = " ".join(args)
            return f"💬 主公说：{message}"
        
        elif command == "/repeat":
            if not args:
                return "💬 用法：/repeat <消息内容>\n\n例如：/repeat 你好世界"
            
            # 回显消息
            message = " ".join(args)
            return f"🔁 重复：{message}"
        
        return None


# 导出插件实例
plugin = EchoPlugin()
