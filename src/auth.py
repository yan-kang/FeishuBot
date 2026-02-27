"""鉴权模块 - 负责获取和管理 access_token"""

import httpx
import logging
from typing import Optional
from .config import Config

logger = logging.getLogger(__name__)


class AuthManager:
    """鉴权管理器"""

    def __init__(self):
        self._tenant_access_token: Optional[str] = None
        self._app_access_token: Optional[str] = None

    async def get_tenant_access_token(self) -> str:
        """获取 tenant_access_token"""
        if self._tenant_access_token:
            return self._tenant_access_token

        url = Config.get_token_url()
        payload = {
            "app_id": Config.APP_ID,
            "app_secret": Config.APP_SECRET
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload)
            result = response.json()

        if result.get("code") != 0:
            raise Exception(f"获取 tenant_access_token 失败：{result}")

        self._tenant_access_token = result.get("tenant_access_token")
        logger.info("成功获取 tenant_access_token")
        return self._tenant_access_token

    async def get_app_access_token(self) -> str:
        """获取 app_access_token（用于部分 API）"""
        if self._app_access_token:
            return self._app_access_token

        url = f"{Config.FEISHU_API_BASE}/auth/v3/app_access_token/internal"
        payload = {
            "app_id": Config.APP_ID,
            "app_secret": Config.APP_SECRET
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload)
            result = response.json()

        if result.get("code") != 0:
            raise Exception(f"获取 app_access_token 失败：{result}")

        self._app_access_token = result.get("app_access_token")
        logger.info("成功获取 app_access_token")
        return self._app_access_token

    def clear_tokens(self):
        """清除 token（用于重新获取）"""
        self._tenant_access_token = None
        self._app_access_token = None
