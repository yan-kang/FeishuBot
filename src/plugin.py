"""插件系统核心模块"""

import logging
from typing import Optional, Dict, Any, List, Tuple
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class Plugin(ABC):
    """插件基类"""

    @property
    @abstractmethod
    def name(self) -> str:
        """插件名称"""
        pass

    @property
    @abstractmethod
    def version(self) -> str:
        """插件版本"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """插件描述"""
        pass

    @abstractmethod
    def commands(self) -> List[str]:
        """返回插件支持的指令列表"""
        pass

    @abstractmethod
    def handle(self, command: str, args: List[str], context: Dict[str, Any]) -> Optional[str]:
        """
        处理指令
        
        Args:
            command: 指令名称（不含前缀）
            args: 指令参数列表
            context: 上下文信息（发送者、聊天 ID 等）
            
        Returns:
            回复内容，如果未处理则返回 None
        """
        pass


class PluginManager:
    """插件管理器"""

    def __init__(self, command_prefix: str = "/"):
        """
        初始化插件管理器
        
        Args:
            command_prefix: 指令前缀，默认为 "/"
        """
        self._plugins: Dict[str, Plugin] = {}
        self._command_map: Dict[str, Plugin] = {}  # 指令 -> 插件映射
        self._prefix = command_prefix
        logger.info(f"PluginManager 初始化完成，指令前缀：{self._prefix}")

    def register(self, plugin: Plugin) -> None:
        """
        注册插件
        
        Args:
            plugin: 插件实例
        """
        name = plugin.name
        if name in self._plugins:
            logger.warning(f"插件已存在：{name}")
            return

        self._plugins[name] = plugin
        logger.info(f"注册插件：{name} v{plugin.version}")

        # 注册指令映射
        for cmd in plugin.commands():
            # 去除前缀
            cmd_name = cmd.lstrip(self._prefix).lower()
            self._command_map[cmd_name] = plugin
            logger.debug(f"  注册指令：{cmd}")

    def unregister(self, plugin_name: str) -> bool:
        """
        卸载插件
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            是否成功卸载
        """
        if plugin_name not in self._plugins:
            logger.warning(f"插件不存在：{plugin_name}")
            return False

        plugin = self._plugins[plugin_name]
        del self._plugins[plugin_name]

        # 移除指令映射
        for cmd in list(self._command_map.keys()):
            if self._command_map[cmd] == plugin:
                del self._command_map[cmd]

        logger.info(f"卸载插件：{plugin_name}")
        return True

    def find_command(self, text: str) -> Tuple[Optional[str], List[str]]:
        """
        从文本中识别指令
        
        Args:
            text: 消息文本
            
        Returns:
            (command, args) 或 (None, [])
        """
        if not text.startswith(self._prefix):
            return None, []

        # 分割指令和参数
        parts = text[1:].split(None, 1)  # 最多分割一次
        if not parts:
            return None, []

        command = parts[0].lower()
        args = parts[1].split() if len(parts) > 1 else []

        return command, args

    def handle_message(self, text: str, context: Dict[str, Any]) -> Optional[str]:
        """
        处理消息
        
        Args:
            text: 消息文本
            context: 上下文信息
            
        Returns:
            插件回复或 None（表示未匹配到指令）
        """
        # 识别指令
        command, args = self.find_command(text)
        
        # 如果带前缀，查找对应的插件处理
        if command:
            plugin = self._command_map.get(command)
            if not plugin:
                logger.debug(f"未找到指令：{command}")
                return None

            # 调用插件处理
            logger.info(f"调用插件处理：{plugin.name}.{command}, args={args}")
            try:
                reply = plugin.handle(command, args, context)
                if reply:
                    logger.info(f"插件回复：{reply[:50]}...")
                return reply
            except Exception as e:
                logger.error(f"插件处理失败：{plugin.name}.{command}, error={e}", exc_info=True)
                return f"❌ 指令执行失败：{e}"
        
        # 如果不带前缀，遍历所有插件的 handle_direct 方法
        text = text.strip()
        if not text:
            return None
        
        for plugin in self._plugins.values():
            if hasattr(plugin, 'handle_direct'):
                try:
                    reply = plugin.handle_direct(text, context)
                    if reply:
                        logger.info(f"插件直接处理：{plugin.name}, text={text[:50]}...")
                        return reply
                except Exception as e:
                    logger.error(f"插件直接处理失败：{plugin.name}, error={e}", exc_info=True)
        
        return None

    def list_plugins(self) -> List[Dict[str, str]]:
        """列出所有已注册的插件"""
        return [
            {
                "name": p.name,
                "version": p.version,
                "description": p.description,
                "commands": p.commands()
            }
            for p in self._plugins.values()
        ]

    def get_help_text(self) -> str:
        """获取帮助文本"""
        lines = ["📋 **可用指令**："]
        for plugin in self._plugins.values():
            cmds = ", ".join(plugin.commands())
            lines.append(f"  {cmds} - {plugin.description}")
        return "\n".join(lines)

    def reload_plugin(self, plugin_name: str) -> bool:
        """
        重新加载指定插件
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            是否成功重载
        """
        if plugin_name not in self._plugins:
            logger.warning(f"插件不存在：{plugin_name}")
            return False
        
        old_plugin = self._plugins[plugin_name]
        
        # 获取插件的模块信息
        plugin_module = None
        for name, p in self._plugins.items():
            if p == old_plugin:
                plugin_module = type(p).__module__
                break
        
        if not plugin_module:
            logger.error(f"无法获取插件模块信息：{plugin_name}")
            return False
        
        try:
            import importlib
            import sys
            
            # 清除相关模块缓存（包括子模块）
            # 例如：清除 plugins.douluo_plugin 和 plugins.douluo.*
            modules_to_clear = [k for k in sys.modules.keys() if k.startswith(plugin_module.rsplit('.', 1)[0])]
            for mod_name in modules_to_clear:
                if mod_name in sys.modules:
                    del sys.modules[mod_name]
            
            logger.info(f"清除模块缓存：{modules_to_clear}")
            
            # 卸载旧插件
            self.unregister(plugin_name)
            
            # 重新导入模块
            module = importlib.import_module(plugin_module)
            
            # 获取新插件实例
            new_plugin = getattr(module, "plugin", None)
            if not new_plugin:
                logger.error(f"插件模块未导出 plugin 实例：{plugin_module}")
                return False
            
            # 注册新插件
            self.register(new_plugin)
            
            logger.info(f"插件重载成功：{plugin_name}")
            return True
            
        except Exception as e:
            logger.error(f"插件重载失败：{plugin_name}, error={e}", exc_info=True)
            # 尝试恢复旧插件
            try:
                self.register(old_plugin)
            except:
                pass
            return False

    def list_plugins_info(self) -> List[Dict[str, str]]:
        """列出所有插件详细信息"""
        return [
            {
                "name": p.name,
                "version": p.version,
                "description": p.description,
                "module": type(p).__module__
            }
            for p in self._plugins.values()
        ]
