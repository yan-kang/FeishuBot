# FeishuBot 插件系统设计

## 1. 插件架构

### 1.1 插件接口
```python
class Plugin:
    """插件基类"""
    
    @property
    def name(self) -> str:
        """插件名称"""
        pass
    
    @property
    def version(self) -> str:
        """插件版本"""
        pass
    
    @property
    def description(self) -> str:
        """插件描述"""
        pass
    
    def commands(self) -> list:
        """返回插件支持的指令列表"""
        pass
    
    def handle(self, command: str, args: list, context: dict) -> str:
        """处理指令
        
        Args:
            command: 指令名称
            args: 指令参数
            context: 上下文信息（发送者、聊天 ID 等）
            
        Returns:
            回复内容
        """
        pass
```

### 1.2 插件管理器
```python
class PluginManager:
    """插件管理器"""
    
    def register(self, plugin: Plugin):
        """注册插件"""
        pass
    
    def unregister(self, plugin_name: str):
        """卸载插件"""
        pass
    
    def find_command(self, text: str) -> tuple:
        """从文本中识别指令
        
        Returns:
            (command, args) 或 (None, None)
        """
        pass
    
    def handle_message(self, text: str, context: dict) -> str:
        """处理消息
        
        Returns:
            插件回复或 None（表示未匹配到指令）
        """
        pass
```

## 2. 指令格式

### 2.1 指令前缀
- 默认使用 `/` 作为指令前缀
- 例如：`/help`, `/status`

### 2.2 指令参数
- 参数使用空格分隔
- 例如：`/echo Hello World` → command=`echo`, args=`["Hello", "World"]`

## 3. 内置插件

### 3.1 HelpPlugin（帮助）
- 指令：`/help`
- 功能：显示所有可用指令

### 3.2 EchoPlugin（测试）
- 指令：`/echo`
- 功能：回显消息（用于测试）

### 3.3 StatusPlugin（状态）
- 指令：`/status`
- 功能：显示机器人状态

## 4. 插件加载

### 4.1 自动发现
- 从 `plugins/` 目录自动加载 `.py` 文件
- 每个文件导出一个 `Plugin` 实例

### 4.2 配置加载
- 在配置文件中指定要加载的插件
- 支持启用/禁用插件

## 5. 插件开发示例

```python
# plugins/help_plugin.py
from src.plugin import Plugin

class HelpPlugin(Plugin):
    @property
    def name(self):
        return "help"
    
    @property
    def version(self):
        return "1.0.0"
    
    @property
    def description(self):
        return "帮助指令"
    
    def commands(self):
        return ["/help"]
    
    def handle(self, command, args, context):
        return "可用指令：/help, /echo, /status"

# 导出插件实例
plugin = HelpPlugin()
```

## 6. 消息处理流程

```
接收消息
    ↓
解析文本
    ↓
识别指令前缀
    ↓
查找匹配插件
    ↓
调用插件 handle()
    ↓
返回回复
```

如果未匹配到指令，返回 None，由主程序处理默认回复。
