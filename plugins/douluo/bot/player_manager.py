from typing import Dict, Optional, Any, List
import os
import json
from dataclasses import asdict

from douluo.config import Config
from douluo.core.player import Player

class UserMapping:
    """用户映射表"""
    
    def __init__(self):
        self.mMappings: Dict[str, Dict[str, Any]] = {}
    
    def Load(self, filePath: str) -> bool:
        """加载用户映射表
        
        Args:
            filePath: 映射表文件路径
            
        Returns:
            加载是否成功
        """
        if not os.path.exists(filePath):
            return False
        
        try:
            with open(filePath, 'r', encoding='utf-8') as f:
                self.mMappings = json.load(f)
            return True
        except Exception:
            return False
    
    def Save(self, filePath: str) -> bool:
        """保存用户映射表
        
        Args:
            filePath: 映射表文件路径
            
        Returns:
            保存是否成功
        """
        try:
            os.makedirs(os.path.dirname(filePath), exist_ok=True)
            with open(filePath, 'w', encoding='utf-8') as f:
                json.dump(self.mMappings, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False
    
    def AddMapping(self, feishuUserId: str, feishuUserName: str, playerName: str = None) -> None:
        """添加用户映射
        
        Args:
            feishuUserId: 飞书用户ID
            feishuUserName: 飞书用户名
            playerName: 玩家名称
        """
        if feishuUserId not in self.mMappings:
            self.mMappings[feishuUserId] = {}
        
        self.mMappings[feishuUserId]['feishu_user_id'] = feishuUserId
        self.mMappings[feishuUserId]['feishu_user_name'] = feishuUserName
        if playerName:
            self.mMappings[feishuUserId]['player_name'] = playerName
        self.mMappings[feishuUserId]['register_time'] = self.mMappings[feishuUserId].get('register_time', '')
        self.mMappings[feishuUserId]['last_active_time'] = ''
    
    def GetMapping(self, feishuUserId: str) -> Optional[Dict[str, Any]]:
        """获取用户映射
        
        Args:
            feishuUserId: 飞书用户ID
            
        Returns:
            用户映射信息
        """
        return self.mMappings.get(feishuUserId)
    
    def UpdateLastActiveTime(self, feishuUserId: str) -> None:
        """更新最后活跃时间
        
        Args:
            feishuUserId: 飞书用户ID
        """
        if feishuUserId in self.mMappings:
            from douluo.utils.time_helper import TimeHelper
            self.mMappings[feishuUserId]['last_active_time'] = TimeHelper.GetCurrentTimeString()
    
    def GetPlayerName(self, feishuUserId: str) -> Optional[str]:
        """获取玩家名称
        
        Args:
            feishuUserId: 飞书用户ID
            
        Returns:
            玩家名称
        """
        mapping = self.mMappings.get(feishuUserId)
        if mapping:
            return mapping.get('player_name')
        return None
    
    def SetPlayerName(self, feishuUserId: str, playerName: str) -> None:
        """设置玩家名称
        
        Args:
            feishuUserId: 飞书用户ID
            playerName: 玩家名称
        """
        if feishuUserId in self.mMappings:
            self.mMappings[feishuUserId]['player_name'] = playerName


class PlayerManager:
    """多玩家管理器
    
    负责管理群聊中的所有玩家实例，支持：
    - 玩家注册（首次参与游戏）
    - 玩家查找（通过user_id）
    - 玩家数据保存
    - 玩家状态管理
    """
    
    def __init__(self):
        """初始化玩家管理器"""
        config = Config.GetBotConfig()
        self.mDataDir: str = config.mDataDir
        self.mUserMappingsFile: str = config.mUserMappingsFile
        
        self.mPlayers: Dict[str, Player] = {}
        self.mUserMapping: UserMapping = UserMapping()
        self.mBattles: Dict[str, Dict[str, Any]] = {}
        
        self._EnsureDataDir()
        self._LoadUserMappings()
    
    def _EnsureDataDir(self) -> None:
        """确保数据目录存在"""
        os.makedirs(self.mDataDir, exist_ok=True)
    
    def _LoadUserMappings(self) -> None:
        """加载用户映射表"""
        self.mUserMapping.Load(self.mUserMappingsFile)
    
    def _SaveUserMappings(self) -> None:
        """保存用户映射表"""
        self.mUserMapping.Save(self.mUserMappingsFile)
    
    def _GetPlayerFilePath(self, userId: str) -> str:
        """获取玩家存档文件路径
        
        Args:
            userId: 用户ID
            
        Returns:
            存档文件路径
        """
        return os.path.join(self.mDataDir, f"{userId}.json")
    
    def RegisterPlayer(self, userId: str, userName: str = None, playerName: str = None) -> Player:
        """注册新玩家
        
        Args:
            userId: 飞书用户ID
            userName: 飞书用户名
            playerName: 玩家名称（如果为None，则需要引导用户设置）
            
        Returns:
            新创建的Player对象
        """
        if playerName is None:
            playerName = userName or f"玩家{userId[-4:]}"
        
        newPlayer = Player(mName=playerName)
        
        self.mPlayers[userId] = newPlayer
        
        self.mUserMapping.AddMapping(userId, userName or "", playerName)
        self.mUserMapping.SetPlayerName(userId, playerName)
        self._SaveUserMappings()
        
        self.SavePlayer(userId)
        
        return newPlayer
    
    def GetOrCreatePlayer(self, userId: str, userName: str = None) -> Player:
        """获取或创建玩家
        
        如果玩家不存在，则创建新玩家
        
        Args:
            userId: 飞书用户ID
            userName: 飞书用户名
            
        Returns:
            Player对象
        """
        player = self.GetPlayer(userId)
        if player:
            self.mUserMapping.UpdateLastActiveTime(userId)
            self._SaveUserMappings()
            return player
        
        return self.RegisterPlayer(userId, userName)
    
    def GetPlayer(self, userId: str) -> Optional[Player]:
        """获取玩家
        
        Args:
            userId: 飞书用户ID
            
        Returns:
            Player对象，如果不存在则返回None
        """
        if userId in self.mPlayers:
            return self.mPlayers[userId]
        
        playerFile = self._GetPlayerFilePath(userId)
        if not os.path.exists(playerFile):
            return None
        
        try:
            with open(playerFile, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            player = Player.FromDict(data)
            self.mPlayers[userId] = player
            return player
        except Exception:
            return None
    
    def HasPlayer(self, userId: str) -> bool:
        """检查玩家是否存在
        
        Args:
            userId: 飞书用户ID
            
        Returns:
            玩家是否存在
        """
        return self.GetPlayer(userId) is not None
    
    def SavePlayer(self, userId: str) -> bool:
        """保存玩家数据
        
        Args:
            userId: 飞书用户ID
            
        Returns:
            保存是否成功
        """
        player = self.GetPlayer(userId)
        if not player:
            return False
        
        try:
            playerFile = self._GetPlayerFilePath(userId)
            os.makedirs(os.path.dirname(playerFile), exist_ok=True)
            
            with open(playerFile, 'w', encoding='utf-8') as f:
                json.dump(player.ToDict(), f, ensure_ascii=False, indent=2)
            
            return True
        except Exception:
            return False
    
    def SaveAllPlayers(self) -> None:
        """保存所有玩家数据"""
        for userId in self.mPlayers:
            self.SavePlayer(userId)
        self._SaveUserMappings()
    
    def GetUserMapping(self, userId: str) -> Optional[Dict[str, Any]]:
        """获取用户映射信息
        
        Args:
            userId: 飞书用户ID
            
        Returns:
            用户映射信息
        """
        return self.mUserMapping.GetMapping(userId)
    
    def SetPlayerName(self, userId: str, playerName: str) -> bool:
        """设置玩家名称
        
        Args:
            userId: 飞书用户ID
            playerName: 新的玩家名称
            
        Returns:
            设置是否成功
        """
        player = self.GetPlayer(userId)
        if not player:
            return False
        
        player.mName = playerName
        self.mUserMapping.SetPlayerName(userId, playerName)
        
        self.SavePlayer(userId)
        self._SaveUserMappings()
        
        return True
    
    def GetAllPlayers(self) -> List[Player]:
        """获取所有玩家
        
        Returns:
            玩家列表
        """
        players = []
        for userId in self.mPlayers:
            player = self.GetPlayer(userId)
            if player:
                players.append(player)
        return players
    
    def GetPlayerCount(self) -> int:
        """获取玩家数量
        
        Returns:
            玩家数量
        """
        return len(self.mPlayers)
    
    def StartBattle(self, userId: str, soulBeast, battleSystem) -> bool:
        """开始战斗
        
        Args:
            userId: 用户ID
            soulBeast: 魂兽对象
            battleSystem: 战斗系统实例
            
        Returns:
            是否成功开始战斗
        """
        self.mBattles[userId] = {
            "soul_beast": soulBeast,
            "battle_system": battleSystem,
            "round": 1,
            "turn": "player"
        }
        return True
    
    def GetBattleState(self, userId: str) -> Optional[Dict[str, Any]]:
        """获取战斗状态
        
        Args:
            userId: 用户ID
            
        Returns:
            战斗状态字典，如果不在战斗中返回None
        """
        return self.mBattles.get(userId)
    
    def IsInBattle(self, userId: str) -> bool:
        """检查是否在战斗中
        
        Args:
            userId: 用户ID
            
        Returns:
            是否在战斗中
        """
        return userId in self.mBattles
    
    def EndBattle(self, userId: str) -> None:
        """结束战斗
        
        Args:
            userId: 用户ID
        """
        if userId in self.mBattles:
            del self.mBattles[userId]
    
    def UpdateBattleState(self, userId: str, state: Dict[str, Any]) -> None:
        """更新战斗状态
        
        Args:
            userId: 用户ID
            state: 新的战斗状态
        """
        if userId in self.mBattles:
            self.mBattles[userId].update(state)
