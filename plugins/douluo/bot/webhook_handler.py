from typing import Dict, Any, Optional
import json
import time
import hashlib
import base64
import hmac

from douluo.config import Config
from douluo.bot.feishu_client import FeishuClient
from douluo.bot.player_manager import PlayerManager
from douluo.bot.command_adapter import CommandAdapter
from douluo.bot.message_builder import MessageBuilder

class MessageEvent:
    """消息事件"""
    
    def __init__(self):
        self.mMsgType: str = ""
        self.mChatType: str = ""
        self.mMessageId: str = ""
        self.mConversationId: str = ""
        self.mSenderId: str = ""
        self.mContent: str = ""
        self.mUserName: str = ""


class WebhookHandler:
    """Webhook消息处理器
    
    接收飞书群聊/私聊消息，解析并调用游戏逻辑
    """
    
    def __init__(self):
        """初始化Webhook处理器"""
        config = Config.GetBotConfig()
        
        self.mFeishuClient = FeishuClient()
        self.mPlayerManager = PlayerManager()
        self.mCommandAdapter = CommandAdapter(self.mPlayerManager)
        self.mMessageBuilder = MessageBuilder()
        
        self.mVerificationToken = config.mVerificationToken
        self.mEncryptKey = config.mEncryptKey
    
    def HandleCallback(self, requestData: Dict[str, Any]) -> Dict[str, Any]:
        """处理飞书回调请求
        
        Args:
            requestData: 请求数据
            
        Returns:
            响应数据
        """
        challenge = requestData.get("challenge")
        if challenge:
            return {"challenge": challenge}
        
        header = requestData.get("header", {})
        eventType = header.get("event_type", "")
        
        if eventType == "im.message.receive_v1" or eventType == "im.message.message_received_v1":
            self._HandleMessage(requestData)
        
        # 飞书要求回调响应必须是空字符串或简单 JSON
        return {}
    
    def _HandleMessage(self, requestData: Dict[str, Any]) -> None:
        """处理消息事件
        
        Args:
            requestData: 请求数据
        """
        messageEvent = requestData.get("event", {})
        
        message = messageEvent.get("message", {})
        msgType = message.get("message_type", "")
        
        if msgType != "text":
            return
        
        messageId = message.get("message_id", "")
        conversationId = message.get("chat_id", "")
        chatType = message.get("chat_type", "")
        
        content = message.get("content", "")
        
        try:
            contentJson = json.loads(content)
            text = contentJson.get("text", "")
        except:
            text = content
        
        sender = messageEvent.get("sender", {})
        senderIdObj = sender.get("sender_id", {})
        senderId = senderIdObj.get("open_id") or senderIdObj.get("user_id") or ""
        
        if not senderId:
            return
        
        text = self._CleanMessage(text, messageId)
        
        if not text.strip():
            return
        
        result = self.mCommandAdapter.Execute(text, senderId)
        
        replyContent = self.mMessageBuilder.Build(result)
        
        if messageId:
            self.mFeishuClient.ReplyMessage(messageId, "text", replyContent)
        else:
            receiveIdType = "open_id"
            if chatType == "group":
                receiveIdType = "chat_id"
                self.mFeishuClient.SendMessage(receiveIdType, conversationId, "text", replyContent)
            else:
                self.mFeishuClient.SendMessage(receiveIdType, senderId, "text", replyContent)
        
        self.mPlayerManager.SaveAllPlayers()
    
    def _CleanMessage(self, text: str, messageId: str) -> str:
        """清理消息内容
        
        移除@机器人的前缀等
        
        Args:
            text: 原始消息
            messageId: 消息ID
            
        Returns:
            清理后的消息
        """
        text = text.strip()
        
        import re
        text = re.sub(r'@.+?\s+', '', text)
        
        return text.strip()
    
    def VerifyRequest(self, timestamp: str, sign: str) -> bool:
        """验证请求签名
        
        Args:
            timestamp: 时间戳
            sign: 签名
            
        Returns:
            签名是否有效
        """
        if not self.mEncryptKey:
            return True
        
        if not timestamp:
            return False
        
        key = self.mEncryptKey.encode('utf-8')
        message = f"{timestamp}{self.mVerificationToken}".encode('utf-8')
        
        h = hmac.new(key, message, hashlib.sha256)
        calculatedSign = base64.b64encode(h.digest()).decode('utf-8')
        
        return sign == calculatedSign
    
    def HandleVerification(self, challenge: str, timestamp: str, sign: str) -> Dict[str, Any]:
        """处理验证请求
        
        Args:
            challenge: 验证挑战
            timestamp: 时间戳
            sign: 签名
            
        Returns:
            响应数据
        """
        if self.VerifyRequest(timestamp, sign):
            return {"challenge": challenge}
        else:
            return {"code": 1, "message": "Verification failed"}
