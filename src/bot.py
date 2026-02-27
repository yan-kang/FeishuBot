"""FeishuBot 主程序 - 使用飞书官方 SDK"""

import logging
import os
import time
import threading
from datetime import datetime, timedelta
import lark_oapi as lark
from lark_oapi.api.im.v1 import *

from .config import Config
from .handler import MessageHandler
from .plugin import PluginManager


def SetupLogging():
    """配置日志输出到文件和控制台"""
    logDir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    os.makedirs(logDir, exist_ok=True)
    
    logFile = os.path.join(logDir, f"bot_{datetime.now().strftime('%Y%m%d')}.log")
    
    handlers = [
        logging.FileHandler(logFile, encoding="utf-8"),
        logging.StreamHandler()
    ]
    
    logging.basicConfig(
        level=getattr(logging, Config.LOG_LEVEL),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=handlers
    )
    
    return logging.getLogger(__name__)


logger = SetupLogging()


class FeishuBot:
    """飞书机器人主类"""

    def __init__(self):
        self.handler = MessageHandler(self)
        self.client = None
        self.ws_client = None
        self.plugin_manager = PluginManager(command_prefix="/")
        self.start_time = time.time()
        self._load_plugins()

    def _load_plugins(self):
        """加载内置插件"""
        logger.info("加载插件...")
        
        # 导入内置插件
        import plugins
        
        # 注册插件
        for plugin in plugins.__all__:
            plugin_instance = getattr(plugins, plugin)
            self.plugin_manager.register(plugin_instance)
        
        logger.info(f"已加载 {len(self.plugin_manager.list_plugins())} 个插件")

    def start(self):
        """启动机器人"""
        logger.info("FeishuBot 启动中...")

        # 验证配置
        Config.validate()
        logger.info("配置验证通过")

        # 创建飞书客户端（用于发送消息）
        self.client = lark.Client.builder() \
            .app_id(Config.APP_ID) \
            .app_secret(Config.APP_SECRET) \
            .log_level(lark.LogLevel.INFO) \
            .build()
        logger.info("飞书客户端创建成功")

        # 创建事件处理器
        event_handler = lark.EventDispatcherHandler.builder("", "", lark.LogLevel.DEBUG) \
            .register_p2_im_message_receive_v1(self._on_message_received) \
            .build()
        logger.info("事件处理器创建成功")

        # 创建 WebSocket 客户端
        self.ws_client = lark.ws.Client(
            app_id=Config.APP_ID,
            app_secret=Config.APP_SECRET,
            log_level=lark.LogLevel.INFO,
            event_handler=event_handler,
            domain=lark.FEISHU_DOMAIN,
            auto_reconnect=True
        )
        logger.info("WebSocket 客户端创建成功")

        # 启动 WebSocket 连接（阻塞调用）
        logger.info("开始 WebSocket 连接...")
        
        # 启动定时任务
        self._StartScheduledTasks()
        
        self.ws_client.start()

    def _on_message_received(self, data: lark.P2ImMessageReceiveV1) -> None:
        """
        处理接收到的消息事件
        
        Args:
            data: 消息事件数据
        """
        try:
            if data.event:
                sender_id = data.event.sender.sender_id.open_id if data.event.sender.sender_id else "unknown"
                message_content = data.event.message.content
                message_type = data.event.message.message_type
                chat_id = data.event.message.chat_id
                
                logger.debug(f"消息事件: sender={sender_id}, type={message_type}, chat={chat_id}")
                reaction_id = self.add_emoji_reaction(data.event.message.message_id)

                # 处理消息（同步调用）
                self.handler.handle_message_sync({
                    "message_id": data.event.message.message_id,
                    "chat_id": chat_id,
                    "chat_type": data.event.message.chat_type,
                    "message_type": message_type,
                    "content": message_content,
                    "sender_id": sender_id,
                    "sender_open_id": sender_id,
                    "plugin_manager": self.plugin_manager,
                    "start_time": self.start_time,
                })
                
                if reaction_id:
                    self.delete_emoji_reaction(reaction_id, data.event.message.message_id)

        except Exception as e:
            logger.error(f"处理消息事件失败：{e}", exc_info=True)

    def add_emoji_reaction(self, msg_id: str):
        """回复表情"""
        # 构造请求对象
        request: CreateMessageReactionRequest = CreateMessageReactionRequest.builder() \
            .message_id(msg_id) \
            .request_body(CreateMessageReactionRequestBody.builder()
                .reaction_type(Emoji.builder()
                    .emoji_type("Typing")
                    .build())
                .build()) \
            .build()

        # 发起请求
        response: CreateMessageReactionResponse = self.client.im.v1.message_reaction.create(request)
        reaction_id = None
        if response.code == 0:
            reaction_id = response.data.reaction_id
        return reaction_id

    def delete_emoji_reaction(self, reaction_id: str, message_id: str):
        """删除表情"""
        # 构造请求对象
        request: DeleteMessageReactionRequest = DeleteMessageReactionRequest.builder() \
            .message_id(message_id) \
            .reaction_id(reaction_id) \
            .build()

        # 发起请求
        response: DeleteMessageReactionResponse = self.client.im.v1.message_reaction.delete(request)

    def send_text_message_by_user(self, user_id: str, content: str):
        """
        发送文本消息
        
        Args:
            user_id: 用户 open_id
            content: 消息内容
        """
        if not self.client:
            logger.error("客户端未初始化")
            return
        try:
            import json
            # 正确构建 JSON 内容
            content_json = json.dumps({"text": content}, ensure_ascii=False)
            
            # 构建请求（参考官方 demo）
            request: CreateMessageRequest = CreateMessageRequest.builder() \
            .receive_id_type("open_id") \
            .request_body(CreateMessageRequestBody.builder()
                .receive_id(user_id)
                .msg_type("text")
                .content(content_json)
                .build()) \
            .build()

            # 发起请求
            response: CreateMessageResponse = self.client.im.v1.message.create(request)

            if response.code == 0:
                logger.info(f"消息发送成功：{user_id}")
            else:
                logger.error(f"消息发送失败：{response.code} - {response.msg}")

        except Exception as e:
            logger.error(f"发送消息异常：{e}", exc_info=True)

    def send_text_message(self, chat_id: str, content: str):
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
            import json
            # 正确构建 JSON 内容
            content_json = json.dumps({"text": content}, ensure_ascii=False)
            
            # 构建请求（参考官方 demo）
            request = lark.im.v1.CreateMessageRequest.builder() \
                .receive_id_type("chat_id") \
                .request_body(
                    lark.im.v1.CreateMessageRequestBody.builder() \
                        .receive_id(chat_id) \
                        .msg_type("text") \
                        .content(content_json) \
                        .build()
                ) \
                .build()

            # 发送消息
            response = self.client.im.v1.message.create(request)

            if response.code == 0:
                logger.info(f"消息发送成功：{chat_id}")
            else:
                logger.error(f"消息发送失败：{response.code} - {response.msg}")

        except Exception as e:
            logger.error(f"发送消息异常：{e}", exc_info=True)

    def _StartScheduledTasks(self):
        """启动定时任务"""
        userId = "ou_4218c39a484732c607d9df552e94397c"

        def SendMessage():
            """发送定时消息"""
            messageContent = f"🎉【系统消息】小罗提醒你：该斗罗啦！\n{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            self.send_text_message_by_user(userId, messageContent)
            logger.info("定时消息已发送")

        def RunTimer():
            """定时器循环"""
            SendMessage()
            
            while True:
                now = datetime.now()
                nextHour = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
                waitSeconds = (nextHour - now).total_seconds()
                time.sleep(waitSeconds)
                SendMessage()

        timerThread = threading.Thread(target=RunTimer, daemon=True)
        timerThread.start()
        logger.info("定时任务已启动（30秒后首发，后续整点发送）")


def main():
    """主函数"""
    bot = FeishuBot()

    try:
        bot.start()
    except KeyboardInterrupt:
        logger.info("收到中断信号")
    except Exception as e:
        logger.error(f"机器人运行异常：{e}", exc_info=True)


if __name__ == "__main__":
    main()
