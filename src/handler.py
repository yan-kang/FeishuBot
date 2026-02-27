"""消息处理器 - 解析和回复消息"""

import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class MessageHandler:
    """消息处理器"""

    def __init__(self, bot):
        self.bot = bot

    async def handle_message(self, event: Dict[str, Any]):
        """
        处理接收到的消息
        
        Args:
            event: 飞书消息事件
        """
        logger.debug(f"收到消息事件：{event}")

        # 解析消息内容
        message = self._parse_message(event)
        if not message:
            logger.warning("无法解析消息")
            return

        logger.info(f"收到来自 {message.get('sender')} 的消息：{message.get('content')}")

        # 生成回复
        reply = await self._generate_reply(message)
        if reply:
            # 发送回复
            await self._send_reply(message, reply)

    def _parse_message(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        解析消息事件
        
        Returns:
            包含 sender、content、chat_id 等信息的字典
        """
        try:
            # 从 event 中提取消息信息
            # 具体结构取决于飞书 WebSocket 消息格式
            message_data = event.get("message", {})
            
            sender = message_data.get("sender_id", "unknown")
            content = message_data.get("content", "")
            chat_id = message_data.get("chat_id", "")
            message_id = message_data.get("message_id", "")

            return {
                "sender": sender,
                "content": content,
                "chat_id": chat_id,
                "message_id": message_id
            }
        except Exception as e:
            logger.error(f"解析消息失败：{e}")
            return None

    async def _generate_reply(self, message: Dict[str, Any]) -> Optional[str]:
        """
        生成回复内容
        
        Args:
            message: 解析后的消息
            
        Returns:
            回复内容字符串
        """
        content = message.get("content", "").strip()

        # TODO: 这里可以接入插件系统处理特殊指令
        # 目前只是简单回复
        
        if content:
            return f"主公，亮已收到：{content}"
        else:
            return None

    async def _send_reply(self, message: Dict[str, Any], reply: str):
        """
        发送回复
        
        Args:
            message: 原消息
            reply: 回复内容
        """
        chat_id = message.get("chat_id")
        if not chat_id:
            logger.error("无法获取 chat_id，无法回复")
            return

        await self.bot.send_text_message(chat_id, reply)
        logger.info(f"已回复消息：{reply}")
