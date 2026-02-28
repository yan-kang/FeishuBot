"""状态插件 - 显示机器人状态"""

import time
from src.plugin import Plugin
from typing import Optional, Dict, Any, List


class StatusPlugin(Plugin):
    """状态插件 - 显示机器人运行状态"""

    @property
    def name(self) -> str:
        return "status"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def description(self) -> str:
        return "显示机器人状态"

    def commands(self) -> List[str]:
        return ["/status", "/ping"]

    def handle(self, command: str, args: List[str], context: Dict[str, Any]) -> Optional[str]:
        """显示状态信息"""
        # 计算运行时间
        start_time = context.get("start_time", time.time())
        uptime = time.time() - start_time
        
        # 格式化运行时间
        hours, remainder = divmod(int(uptime), 3600)
        minutes, seconds = divmod(remainder, 60)
        uptime_str = f"{hours}小时 {minutes}分钟 {seconds}秒"
        
        if command == "/ping":
            return "🏓 Pong!"
        
        elif command == "/status":
            return f"""🤖 **FeishuBot 状态**

✅ 运行状态：正常
⏱️  运行时间：{uptime_str}
📦 版本：v0.1.0
🔌 插件系统：已启用

输入 /help 查看可用指令。"""
        
        return None


# 导出插件实例
plugin = StatusPlugin()
