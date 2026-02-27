from typing import Optional, Dict, Any, List
import requests
import time
import hashlib
import base64
import hmac
import json
from douluo.config import Config

class FeishuClient:
    """飞书API客户端
    
    封装飞书开放平台API调用，支持：
    - 获取access_token
    - 发送消息（群聊/私聊）
    - 获取用户信息
    - 消息签名验证
    """
    
    def __init__(self, appId: str = None, appSecret: str = None):
        """初始化飞书客户端
        
        Args:
            appId: 应用ID
            appSecret: 应用密钥
        """
        config = Config.GetBotConfig()
        self.mAppId: str = appId or config.mAppId
        self.mAppSecret: str = appSecret or config.mAppSecret
        self.mAccessToken: str = ""
        self.mTokenExpireTime: float = 0.0
        
        self.mApiBaseUrl: str = "https://open.feishu.cn/open-apis"
        self.mSession: requests.Session = requests.Session()
    
    def GetAccessToken(self) -> str:
        """获取应用访问令牌
        
        Returns:
            access_token
        
        Raises:
            Exception: 获取失败时抛出异常
        """
        if self.mAccessToken and time.time() < self.mTokenExpireTime - 300:
            return self.mAccessToken
        
        url = f"{self.mApiBaseUrl}/auth/v3/tenant_access_token/internal"
        headers = {"Content-Type": "application/json; charset=utf-8"}
        payload = {
            "app_id": self.mAppId,
            "app_secret": self.mAppSecret
        }
        
        response = self.mSession.post(url, headers=headers, json=payload)
        result = response.json()
        
        if result.get("code") == 0:
            self.mAccessToken = result.get("tenant_access_token", "")
            self.mTokenExpireTime = time.time() + result.get("expire", 7200)
            return self.mAccessToken
        else:
            raise Exception(f"获取access_token失败: {result.get('msg')}")
    
    def GetAppAccessToken(self) -> str:
        """获取应用访问令牌（用于应用本身）
        
        Returns:
            app_access_token
        """
        url = f"{self.mApiBaseUrl}/auth/v3/app_access_token/internal"
        headers = {"Content-Type": "application/json; charset=utf-8"}
        payload = {
            "app_id": self.mAppId,
            "app_secret": self.mAppSecret
        }
        
        response = self.mSession.post(url, headers=headers, json=payload)
        result = response.json()
        
        if result.get("code") == 0:
            return result.get("app_access_token", "")
        else:
            raise Exception(f"获取app_access_token失败: {result.get('msg')}")
    
    def GetUserAccessToken(self, code: str) -> str:
        """通过授权码获取用户访问令牌
        
        Args:
            code: 授权码
            
        Returns:
            user_access_token
        """
        url = f"{self.mApiBaseUrl}/authen/v1/access_token"
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "Authorization": f"Bearer {self.GetAccessToken()}"
        }
        payload = {"grant_type": "authorization_code", "code": code}
        
        response = self.mSession.post(url, headers=headers, json=payload)
        result = response.json()
        
        if result.get("code") == 0:
            return result.get("data", {}).get("access_token", "")
        else:
            raise Exception(f"获取user_access_token失败: {result.get('msg')}")
    
    def SendMessage(self, receiveIdType: str, receiveId: str, msgType: str = "text", 
                    content: str = None, msgId: str = None) -> bool:
        """发送消息
        
        Args:
            receiveIdType: 接收者类型 (open_id/user_id/union_id/chat_id)
            receiveId: 接收者ID
            msgType: 消息类型 (text/post/image/interactive)
            content: 消息内容
            msgId: 消息ID（用于回复）
            
        Returns:
            发送是否成功
        """
        if not content:
            return False
        
        if msgId:
            return self.ReplyMessage(msgId, msgType, content)
        
        url = f"{self.mApiBaseUrl}/im/v1/messages"
        params = {
            "receive_id_type": receiveIdType
        }
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "Authorization": f"Bearer {self.GetAccessToken()}"
        }
        
        payload = {
            "receive_id": receiveId,
            "msg_type": msgType,
            "content": json.dumps({"text": content}) if msgType == "text" else content
        }
        
        response = self.mSession.post(url, headers=headers, params=params, json=payload)
        result = response.json()
        
        return result.get("code") == 0
    
    def ReplyMessage(self, messageId: str, msgType: str = "text", content: str = None) -> bool:
        """回复消息
        
        Args:
            messageId: 消息ID
            msgType: 消息类型
            content: 消息内容
            
        Returns:
            回复是否成功
        """
        if not content or not messageId:
            return False
        
        url = f"{self.mApiBaseUrl}/im/v1/messages/{messageId}/reply"
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "Authorization": f"Bearer {self.GetAccessToken()}"
        }
        
        payload = {
            "msg_type": msgType,
            "content": json.dumps({"text": content}) if msgType == "text" else content
        }
        
        response = self.mSession.post(url, headers=headers, json=payload)
        result = response.json()
        
        return result.get("code") == 0
    
    def SendTextMessage(self, receiveIdType: str, receiveId: str, text: str, 
                        msgId: str = None) -> bool:
        """发送文本消息
        
        Args:
            receiveIdType: 接收者类型
            receiveId: 接收者ID
            text: 文本内容
            msgId: 消息ID（用于回复）
            
        Returns:
            发送是否成功
        """
        return self.SendMessage(receiveIdType, receiveId, "text", text, msgId)
    
    def SendRichTextMessage(self, receiveIdType: str, receiveId: str, 
                           title: str, content: List[List[Dict[str, str]]]) -> bool:
        """发送富文本消息
        
        Args:
            receiveIdType: 接收者类型
            receiveId: 接收者ID
            title: 标题
            content: 内容（飞书富文本格式）
            
        Returns:
            发送是否成功
        """
        postContent = {
            "title": title,
            "content": content
        }
        
        url = f"{self.mApiBaseUrl}/im/v1/messages"
        params = {"receive_id_type": receiveIdType}
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "Authorization": f"Bearer {self.GetAccessToken()}"
        }
        
        payload = {
            "receive_id": receiveId,
            "msg_type": "post",
            "content": json.dumps({"zh_cn": postContent})
        }
        
        response = self.mSession.post(url, headers=headers, params=params, json=payload)
        result = response.json()
        
        return result.get("code") == 0
    
    def SendInteractiveMessage(self, receiveIdType: str, receiveId: str, 
                              cardJson: Dict[str, Any]) -> bool:
        """发送卡片消息
        
        Args:
            receiveIdType: 接收者类型
            receiveId: 接收者ID
            cardJson: 卡片JSON
            
        Returns:
            发送是否成功
        """
        url = f"{self.mApiBaseUrl}/im/v1/messages"
        params = {"receive_id_type": receiveIdType}
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "Authorization": f"Bearer {self.GetAccessToken()}"
        }
        
        payload = {
            "receive_id": receiveId,
            "msg_type": "interactive",
            "content": json.dumps(cardJson)
        }
        
        response = self.mSession.post(url, headers=headers, params=params, json=payload)
        result = response.json()
        
        return result.get("code") == 0
    
    def GetUserInfo(self, userId: str) -> Optional[Dict[str, Any]]:
        """获取用户信息
        
        Args:
            userId: 用户ID
            
        Returns:
            用户信息字典
        """
        url = f"{self.mApiBaseUrl}/authen/v1/user_info"
        headers = {
            "Authorization": f"Bearer {self.GetAccessToken()}"
        }
        
        response = self.mSession.get(url, headers=headers)
        result = response.json()
        
        if result.get("code") == 0:
            return result.get("data", {})
        return None
    
    def GetUserInfoById(self, userId: str) -> Optional[Dict[str, Any]]:
        """通过用户ID获取用户信息
        
        Args:
            userId: 用户ID (open_id/user_id/union_id)
            
        Returns:
            用户信息字典
        """
        url = f"{self.mApiBaseUrl}/contact/v3/users/{userId}"
        headers = {
            "Authorization": f"Bearer {self.GetAccessToken()}"
        }
        
        response = self.mSession.get(url, headers=headers)
        result = response.json()
        
        if result.get("code") == 0:
            return result.get("data", {})
        return None
    
    def GetGroupInfo(self, chatId: str) -> Optional[Dict[str, Any]]:
        """获取群聊信息
        
        Args:
            chatId: 群聊ID
            
        Returns:
            群聊信息字典
        """
        url = f"{self.mApiBaseUrl}/im/v1/chats/{chatId}"
        headers = {
            "Authorization": f"Bearer {self.GetAccessToken()}"
        }
        
        response = self.mSession.get(url, headers=headers)
        result = response.json()
        
        if result.get("code") == 0:
            return result.get("data", {})
        return None
    
    def UploadImage(self, imagePath: str) -> Optional[str]:
        """上传图片
        
        Args:
            imagePath: 图片路径
            
        Returns:
            image_key
        """
        url = f"{self.mApiBaseUrl}/im/v1/images"
        headers = {
            "Authorization": f"Bearer {self.GetAccessToken()}"
        }
        
        with open(imagePath, 'rb') as f:
            files = {'image': f}
            data = {'image_type': 'message'}
            response = self.mSession.post(url, headers=headers, files=files, data=data)
            result = response.json()
            
            if result.get("code") == 0:
                return result.get("data", {}).get("image_key")
        return None
    
    def VerifySignature(self, timestamp: str, sign: str) -> bool:
        """验证签名
        
        Args:
            timestamp: 时间戳
            sign: 签名
            
        Returns:
            签名是否有效
        """
        if not sign:
            return True
        
        config = Config.GetBotConfig()
        if not config.mEncryptKey:
            return True
        
        key = config.mEncryptKey.encode('utf-8')
        message = f"{timestamp}{config.mVerificationToken}".encode('utf-8')
        
        h = hmac.new(key, message, hashlib.sha256)
        calculatedSign = base64.b64encode(h.digest()).decode('utf-8')
        
        return sign == calculatedSign
    
    @staticmethod
    def GenerateSignature(encryptKey: str, timestamp: str) -> str:
        """生成签名（用于调试）
        
        Args:
            encryptKey: 加密密钥
            timestamp: 时间戳
            
        Returns:
            签名字符串
        """
        key = encryptKey.encode('utf-8')
        message = timestamp.encode('utf-8')
        
        h = hmac.new(key, message, hashlib.sha256)
        return base64.b64encode(h.digest()).decode('utf-8')
