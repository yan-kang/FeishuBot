"""鉴权模块 - 使用飞书官方 SDK 自动管理 token"""

import logging
from .config import Config

logger = logging.getLogger(__name__)


class AuthManager:
    """
    鉴权管理器
    
    注意：使用 lark-oapi SDK 时，token 管理由 SDK 自动处理，
    无需手动获取和刷新 tenant_access_token
    """

    def __init__(self):
        logger.info("AuthManager 初始化完成（SDK 自动管理 token）")

    def get_client(self):
        """获取飞书客户端"""
        import lark_oapi as feishu

        return feishu.Client(
            app_id=Config.APP_ID,
            app_secret=Config.APP_SECRET,
            log_level=Config.LOG_LEVEL.lower()
        )

    def get_ws_client(self):
        """获取 WebSocket 客户端"""
        import lark_oapi as feishu

        return feishu.WSClient(
            app_id=Config.APP_ID,
            app_secret=Config.APP_SECRET,
            log_level=feishu.LoggerLevel.INFO
        )
