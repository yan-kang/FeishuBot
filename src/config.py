"""配置管理模块"""

import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()


class Config:
    """配置类"""

    # 必需配置
    APP_ID = os.getenv("FEISHU_APP_ID")
    APP_SECRET = os.getenv("FEISHU_APP_SECRET")

    # 可选配置
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    PLUGIN_DIR = os.getenv("PLUGIN_DIR", "./plugins")

    @classmethod
    def validate(cls):
        """验证配置是否完整"""
        if not cls.APP_ID or not cls.APP_SECRET:
            raise ValueError("缺少必需配置：FEISHU_APP_ID 和 FEISHU_APP_SECRET")
        return True
