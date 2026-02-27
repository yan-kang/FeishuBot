"""消息处理器 - 解析和回复消息"""

import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class MessageHandler:
    """消息处理器"""

    def __init__(self, bot):
        self.bot = bot

    def handle_message_sync(self, message_info: Dict[str, Any]):
        """同步方式处理消息"""
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"=== 开始处理消息 ===")
        logger.info(f"消息信息：{message_info}")

        # 解析消息内容
        content = self._parse_content(message_info)
        logger.info(f"解析后的内容：{content}")
        
        if not content:
            logger.warning("消息内容为空")
            return

        sender = message_info.get("sender_open_id", "unknown")
        logger.info(f"收到来自 {sender} 的消息：{content}")

        # 先尝试插件处理
        reply = None
        plugin_manager = message_info.get("plugin_manager")
        if plugin_manager:
            logger.info("尝试插件处理...")
            reply = plugin_manager.handle_message(content, message_info)
            
            # 如果插件未处理且消息不带前缀，尝试让 douluo 插件直接处理
            if not reply and not content.startswith("/"):
                logger.info("尝试 douluo 直接处理...")
                douluo_plugin = plugin_manager._plugins.get("douluo")
                if douluo_plugin and hasattr(douluo_plugin, 'handle_direct'):
                    reply = douluo_plugin.handle_direct(content, message_info)
                    if reply:
                        logger.info(f"douluo 直接处理回复")
            
            if reply:
                logger.info(f"插件已处理回复")

        # 如果插件未处理，使用默认回复
        if not reply:
            logger.info("使用默认回复...")
            reply = self._generate_reply_sync(content, message_info)
        
        logger.info(f"生成的回复：{reply}")
        
        if reply:
            # 发送回复
            chat_id = message_info.get("chat_id")
            logger.info(f"准备发送到 chat_id: {chat_id}")
            if chat_id:
                self.bot.send_text_message(chat_id, reply)
                logger.info(f"已回复消息：{reply}")

    async def handle_message(self, message_info: Dict[str, Any]):
        """
        处理接收到的消息
        
        Args:
            message_info: 消息信息字典
        """
        logger.info(f"=== 开始处理消息 ===")
        logger.info(f"消息信息：{message_info}")

        # 解析消息内容
        content = self._parse_content(message_info)
        logger.info(f"解析后的内容：{content}")
        
        if not content:
            logger.warning("消息内容为空")
            return

        sender = message_info.get("sender_open_id", "unknown")
        logger.info(f"收到来自 {sender} 的消息：{content}")

        # 生成回复
        reply = await self._generate_reply(content, message_info)
        logger.info(f"生成的回复：{reply}")
        
        if reply:
            # 发送回复
            chat_id = message_info.get("chat_id")
            logger.info(f"准备发送到 chat_id: {chat_id}")
            if chat_id:
                await self.bot.send_text_message(chat_id, reply)
                logger.info(f"已回复消息：{reply}")

    def _parse_content(self, message_info: Dict[str, Any]) -> Optional[str]:
        """
        解析消息内容
        
        Returns:
            纯文本内容
        """
        try:
            content_str = message_info.get("content", "{}")
            message_type = message_info.get("message_type", "text")

            import json
            content = json.loads(content_str)

            if message_type == "text":
                text = content.get("text", "")
                logger.info(f"解析到文本消息：{text}")
                return text
            elif message_type == "post":
                # 富文本消息，提取文本内容
                return self._parse_post_content(content)
            else:
                logger.info(f"不支持的消息类型：{message_type}")
                return None

        except Exception as e:
            logger.error(f"解析消息内容失败：{e}")
            return None

    def _parse_post_content(self, content: Dict) -> str:
        """解析富文本消息内容"""
        try:
            text_parts = []
            content_list = content.get("content", [])

            for paragraph in content_list:
                if isinstance(paragraph, list):
                    for element in paragraph:
                        if element.get("tag") == "text":
                            text_parts.append(element.get("text", ""))

            return "\n".join(text_parts)
        except Exception as e:
            logger.error(f"解析富文本失败：{e}")
            return "[富文本消息]"

    def _generate_reply_sync(self, content: str, message_info: Dict[str, Any]) -> Optional[str]:
        """同步方式生成回复"""
        content = content.strip()

        # TODO: 这里可以接入插件系统处理特殊指令
        # 目前只是简单回复

        if content:
            return f"主公，亮已收到：{content}"
        else:
            return None

    async def _generate_reply(self, content: str, message_info: Dict[str, Any]) -> Optional[str]:
        """
        生成回复内容
        
        Args:
            content: 消息内容
            message_info: 消息信息
            
        Returns:
            回复内容字符串
        """
        return self._generate_reply_sync(content, message_info)
