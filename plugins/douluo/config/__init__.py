from typing import Dict, Any
import os
import json

class BotConfig:
    """飞书机器人配置"""
    
    def __init__(self):
        # 从环境变量读取敏感配置（避免硬编码在代码中）
        self.mAppId: str = os.getenv("FEISHU_APP_ID", "")
        self.mAppSecret: str = os.getenv("FEISHU_APP_SECRET", "")
        self.mVerificationToken: str = os.getenv("FEISHU_VERIFICATION_TOKEN", "")
        self.mEncryptKey: str = os.getenv("FEISHU_ENCRYPT_KEY", "")
        
        # 调试日志：验证配置加载
        print(f"[配置加载] FEISHU_APP_ID: {self.mAppId[:20] if self.mAppId else '未设置'}...")
        print(f"[配置加载] FEISHU_APP_SECRET: {'已设置' if self.mAppSecret else '未设置'}")
        
        self.mHost: str = "0.0.0.0"
        self.mPort: int = 5000
        self.mDebug: bool = True
        
        # 数据目录路径（相对于 douluo 插件目录）
        self.mDataDir: str = "data/players"
        self.mUserMappingsFile: str = "data/players/user_mappings.json"
        
        # 游戏数据文件路径
        self.mItemsFile: str = "data/items.json"
        self.mMartialSoulsFile: str = "data/martial_souls.json"
        self.mSoulBeastsFile: str = "data/soul_beasts.json"
        self.mTasksFile: str = "data/tasks.json"
        self.mSpiritTowerFile: str = "data/spirit_tower.json"
    
    def LoadFromFile(self, configPath: str) -> None:
        """从配置文件加载
        
        Args:
            configPath: 配置文件路径
        """
        if os.path.exists(configPath):
            with open(configPath, 'r', encoding='utf-8') as f:
                config: Dict[str, Any] = json.load(f)
                self._LoadFromDict(config)
    
    def _LoadFromDict(self, config: Dict[str, Any]) -> None:
        """从字典加载配置
        
        Args:
            config: 配置字典
        """
        if 'app_id' in config:
            self.mAppId = config['app_id']
        if 'app_secret' in config:
            self.mAppSecret = config['app_secret']
        if 'verification_token' in config:
            self.mVerificationToken = config['verification_token']
        if 'encrypt_key' in config:
            self.mEncryptKey = config['encrypt_key']
        
        if 'server' in config:
            serverConfig = config['server']
            self.mHost = serverConfig.get('host', '0.0.0.0')
            self.mPort = serverConfig.get('port', 5000)
            self.mDebug = serverConfig.get('debug', True)
        
        if 'game' in config:
            gameConfig = config['game']
            self.mDataDir = gameConfig.get('data_dir', 'data/players')
            self.mUserMappingsFile = gameConfig.get('user_mappings_file', 'data/players/user_mappings.json')
    
    def ToDict(self) -> Dict[str, Any]:
        """转换为字典
        
        Returns:
            配置字典
        """
        return {
            'app_id': self.mAppId,
            'app_secret': self.mAppSecret,
            'verification_token': self.mVerificationToken,
            'encrypt_key': self.mEncryptKey,
            'server': {
                'host': self.mHost,
                'port': self.mPort,
                'debug': self.mDebug
            },
            'game': {
                'data_dir': self.mDataDir,
                'user_mappings_file': self.mUserMappingsFile
            }
        }


class Config:
    """全局配置单例"""
    
    sInstance: "Config" = None
    sConfig: BotConfig = None
    
    @classmethod
    def Initialize(cls, configPath: str = None) -> BotConfig:
        """初始化配置
        
        Args:
            configPath: 配置文件路径
            
        Returns:
            机器人配置
        """
        cls.sConfig = BotConfig()
        
        if configPath and os.path.exists(configPath):
            cls.sConfig.LoadFromFile(configPath)
        
        os.makedirs(cls.sConfig.mDataDir, exist_ok=True)
        
        cls.sInstance = cls()
        return cls.sConfig
    
    @classmethod
    def GetInstance(cls) -> "Config":
        """获取配置实例
        
        Returns:
            配置实例
        """
        if cls.sInstance is None:
            cls.Initialize()
        return cls.sInstance
    
    @classmethod
    def GetBotConfig(cls) -> BotConfig:
        """获取机器人配置
        
        Returns:
            机器人配置
        """
        if cls.sConfig is None:
            cls.Initialize()
        return cls.sConfig
