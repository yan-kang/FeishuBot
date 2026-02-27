"""FeishuBot 主程序 - WebSocket 长连接"""

import asyncio
import json
import logging
import websockets
import httpx
from typing import Optional, Dict

from .config import Config
from .auth import AuthManager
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
        self.auth_manager = AuthManager()
        self.handler = MessageHandler(self)
        self.websocket: Optional[websockets.WebSocketClientProtocol] = None
        self._running = False

    async def start(self):
        """启动机器人"""
        logger.info("FeishuBot 启动中...")

        # 验证配置
        Config.validate()
        logger.info("配置验证通过")

        # 获取 token
        await self.auth_manager.get_tenant_access_token()
        logger.info("鉴权完成")

        # 连接 WebSocket
        await self._connect_websocket()

    async def _connect_websocket(self):
        """建立 WebSocket 连接"""
        # 飞书 WebSocket 地址（需要根据飞书文档确认）
        # 注意：飞书实际可能使用不同的 WebSocket 协议
        ws_url = "wss://open.feishu.cn/ws"  # 示例地址，需根据实际文档调整

        token = await self.auth_manager.get_tenant_access_token()

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:
            self.websocket = await websockets.connect(ws_url, extra_headers=headers)
            logger.info(f"WebSocket 连接成功：{ws_url}")
            self._running = True
            await self._listen()
        except Exception as e:
            logger.error(f"WebSocket 连接失败：{e}")
            raise

    async def _listen(self):
        """监听 WebSocket 消息"""
        logger.info("开始监听消息...")

        while self._running:
            try:
                message = await self.websocket.recv()
                event = json.loads(message)
                
                # 处理事件
                await self._handle_event(event)

            except websockets.exceptions.ConnectionClosed:
                logger.warning("WebSocket 连接关闭，尝试重连...")
                await self._reconnect()
            except json.JSONDecodeError as e:
                logger.error(f"JSON 解析失败：{e}")
            except Exception as e:
                logger.error(f"监听消息时出错：{e}")

    async def _handle_event(self, event: Dict):
        """
        处理事件
        
        Args:
            event: 事件数据
        """
        event_type = event.get("type", "unknown")
        logger.debug(f"收到事件类型：{event_type}")

        # 根据事件类型处理
        if event_type == "message":
            await self.handler.handle_message(event)
        elif event_type == "ping":
            # 响应心跳
            await self._send_pong()
        else:
            logger.debug(f"未处理的事件类型：{event_type}")

    async def _send_pong(self):
        """响应心跳"""
        if self.websocket:
            await self.websocket.send(json.dumps({"type": "pong"}))
            logger.debug("已发送心跳响应")

    async def _reconnect(self):
        """重连逻辑"""
        if not self._running:
            return

        # 清除 token，重新获取
        self.auth_manager.clear_tokens()

        # 等待一段时间后重连
        await asyncio.sleep(5)

        try:
            await self._connect_websocket()
        except Exception as e:
            logger.error(f"重连失败：{e}")
            # 可以继续尝试重连或退出

    async def send_text_message(self, chat_id: str, content: str):
        """
        发送文本消息
        
        Args:
            chat_id: 聊天 ID
            content: 消息内容
        """
        token = await self.auth_manager.get_tenant_access_token()

        url = f"{Config.FEISHU_API_BASE}/im/v1/messages"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        payload = {
            "receive_id": chat_id,
            "msg_type": "text",
            "content": json.dumps({"text": content})
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=payload)
            result = response.json()

        if result.get("code") != 0:
            logger.error(f"发送消息失败：{result}")
        else:
            logger.info(f"消息发送成功：{chat_id}")

    async def stop(self):
        """停止机器人"""
        logger.info("FeishuBot 停止中...")
        self._running = False

        if self.websocket:
            await self.websocket.close()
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
