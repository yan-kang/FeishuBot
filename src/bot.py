"""FeishuBot 主程序 - 使用飞书官方 SDK"""

import asyncio
import json
import logging
from typing import Optional, Dict, Any

import lark_oapi as feishu

from .config import Config
from .handler import MessageHandler

# 配置日志
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class FeishuBot:
    """飞书机器人主类"""

    def __init__(self):
        self.handler = MessageHandler(self)
        self.client: Optional[feishu.Client] = None
        self.ws_client: Optional[feishu.WSClient] = None
        self._running = False

    async def start(self):
        """启动机器人"""
        logger.info("FeishuBot 启动中...")

        # 验证配置
        Config.validate()
        logger.info("配置验证通过")

        # 创建飞书客户端
        self.client = feishu.Client(
            app_id=Config.APP_ID,
            app_secret=Config.APP_SECRET,
            log_level=Config.LOG_LEVEL.lower()
        )
        logger.info("飞书客户端创建成功")

        # 创建 WebSocket 客户端
        self.ws_client = feishu.WSClient(
            app_id=Config.APP_ID,
            app_secret=Config.APP_SECRET,
            log_level=feishu.LoggerLevel.INFO
        )
        logger.info("WebSocket 客户端创建成功")

        # 注册事件处理器
        self._register_event_handlers()

        # 启动 WebSocket 连接
        await self._start_websocket()

    def _register_event_handlers(self):
        """注册事件处理器"""
        # 创建事件分发器
        dispatcher = self.ws_client.event_dispatcher

        # 注册消息事件处理器
        dispatcher.on_im_message_receive_v1(self._on_message_received)

        logger.info("事件处理器注册完成")

    async def _on_message_received(self, data: feishu.event.im.MessageReceiveEvent):
        """
        处理接收到的消息事件
        
        Args:
            data: 消息事件数据
        """
        logger.debug(f"收到消息事件：{data}")

        try:
            # 提取消息信息
            event = data.event.message
            sender = data.event.sender

            message_info = {
                "message_id": event.message_id,
                "chat_id": event.chat_id,
                "chat_type": event.chat_type,
                "message_type": event.message_type,
                "content": event.content,
                "sender_id": sender.sender_id.user_id if sender.sender_id else "",
                "sender_open_id": sender.sender_id.open_id if sender.sender_id else "",
            }

            logger.info(f"收到来自 {message_info['sender_open_id']} 的消息")

            # 处理消息
            await self.handler.handle_message(message_info)

        except Exception as e:
            logger.error(f"处理消息事件失败：{e}")

    async def _start_websocket(self):
        """启动 WebSocket 连接"""
        logger.info("开始 WebSocket 连接...")
        self._running = True

        # WebSocket 客户端会自动重连
        self.ws_client.start()

        # 保持运行
        while self._running:
            await asyncio.sleep(1)

    async def send_text_message(self, chat_id: str, content: str):
        """
        发送文本消息
        
        Args:
            chat_id: 聊天 ID
            content: 消息内容
        """
        if not self.client:
            logger.error("客户端未初始化")
            return

        try:
            # 构建请求
            request = feishu.im.v1.CreateMessageRequest.builder() \
                .request_body(
                    feishu.im.v1.CreateMessageRequestBody.builder() \
                        .receive_id(chat_id) \
                        .msg_type("text") \
                        .content(json.dumps({"text": content})) \
                        .build()
                ) \
                .query_param(
                    feishu.im.v1.CreateMessageRequestQuery.builder() \
                        .receive_id_type("chat_id") \
                        .build()
                ) \
                .build()

            # 发送消息
            response = await self.client.im.v1.message.acreate(request)

            if response.code == 0:
                logger.info(f"消息发送成功：{chat_id}")
            else:
                logger.error(f"消息发送失败：{response.code} - {response.msg}")

        except Exception as e:
            logger.error(f"发送消息异常：{e}")

    async def stop(self):
        """停止机器人"""
        logger.info("FeishuBot 停止中...")
        self._running = False

        if self.ws_client:
            self.ws_client.close()
            logger.info("WebSocket 连接已关闭")


async def main():
    """主函数"""
    bot = FeishuBot()

    try:
        await bot.start()
    except KeyboardInterrupt:
        logger.info("收到中断信号")
    finally:
        await bot.stop()


if __name__ == "__main__":
    asyncio.run(main())
