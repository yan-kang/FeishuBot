"""FeishuBot 主程序 - 使用飞书官方 SDK"""

import asyncio
import json
import logging
import threading
from typing import Optional, Dict, Any

import lark_oapi as feishu
from lark_oapi.event.dispatcher_handler import EventDispatcherHandler
from lark_oapi.api.im.v1.model.p2_im_message_receive_v1 import P2ImMessageReceiveV1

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
        self.ws_client: Optional[feishu.ws.Client] = None
        self._running = False
        self._loop: Optional[asyncio.AbstractEventLoop] = None

    async def start(self):
        """启动机器人"""
        logger.info("FeishuBot 启动中...")

        # 验证配置
        Config.validate()
        logger.info("配置验证通过")

        # 创建飞书客户端（用于发送消息）
        self.client = feishu.Client.builder() \
            .app_id(Config.APP_ID) \
            .app_secret(Config.APP_SECRET) \
            .log_level(feishu.LogLevel.INFO) \
            .build()
        logger.info("飞书客户端创建成功")

        # 创建事件处理器
        event_handler = self._create_event_handler()
        logger.info("事件处理器创建成功")

        # 创建 WebSocket 客户端
        self.ws_client = feishu.ws.Client(
            app_id=Config.APP_ID,
            app_secret=Config.APP_SECRET,
            log_level=feishu.LogLevel.INFO,
            event_handler=event_handler,
            domain=feishu.FEISHU_DOMAIN,
            auto_reconnect=True
        )
        logger.info("WebSocket 客户端创建成功")

        # 启动 WebSocket 连接（在后台线程中运行）
        self._start_websocket_thread()

        # 保持运行
        self._running = True
        while self._running:
            await asyncio.sleep(1)

    def _create_event_handler(self) -> EventDispatcherHandler:
        """创建事件处理器"""
        # 注意：WebSocket 模式不需要 encrypt_key 和 verification_token
        # 但 SDK 的 builder 需要这些参数，传入空字符串即可
        builder = EventDispatcherHandler.builder(
            encrypt_key="",
            verification_token=""
        )

        # 注册消息接收事件
        builder.register_p2_im_message_receive_v1(self._on_message_received)

        return builder.build()

    def _on_message_received(self, data: P2ImMessageReceiveV1):
        """
        处理接收到的消息事件
        
        Args:
            data: 消息事件数据
        """
        logger.debug(f"收到消息事件：{data}")

        try:
            # 在事件循环中处理消息
            if self._loop:
                future = asyncio.run_coroutine_threadsafe(
                    self._handle_message_async(data),
                    self._loop
                )
            else:
                # 同步处理
                asyncio.run(self._handle_message_async(data))

        except Exception as e:
            logger.error(f"处理消息事件失败：{e}")

    async def _handle_message_async(self, data: P2ImMessageReceiveV1):
        """异步处理消息"""
        event = data.event
        message = event.message
        sender = event.sender

        message_info = {
            "message_id": message.message_id,
            "chat_id": message.chat_id,
            "chat_type": message.chat_type,
            "message_type": message.message_type,
            "content": message.content,
            "sender_id": sender.sender_id.user_id if sender.sender_id else "",
            "sender_open_id": sender.sender_id.open_id if sender.sender_id else "",
        }

        logger.info(f"收到来自 {message_info['sender_open_id']} 的消息")

        # 处理消息
        await self.handler.handle_message(message_info)

    def _start_websocket_thread(self):
        """在后台线程中启动 WebSocket 连接"""
        def run_ws():
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
            self.ws_client.start()

        thread = threading.Thread(target=run_ws, daemon=True)
        thread.start()
        logger.info("WebSocket 线程已启动")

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

        # WebSocket 客户端会自动关闭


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
