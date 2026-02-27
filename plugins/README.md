# FeishuBot 插件目录

## 目录结构

```
plugins/
├── __init__.py          # 插件包导出
├── README.md            # 本文件
├── douluo/              # 斗罗大陆游戏插件源码
│   ├── __init__.py
│   ├── config/          # 游戏配置
│   ├── bot/             # 机器人相关（命令解析、消息构建等）
│   ├── core/            # 游戏核心逻辑
│   ├── systems/         # 游戏系统
│   ├── data/            # 游戏数据
│   └── utils/           # 工具函数
├── douluo_plugin.py     # 斗罗插件入口
├── help_plugin.py       # 帮助插件
├── echo_plugin.py       # 回显插件
└── status_plugin.py     # 状态插件
```

## 插件开发指南

### 1. 创建插件

在 `plugins/` 目录下创建 `<plugin_name>_plugin.py` 文件：

```python
from src.plugin import Plugin
from typing import Optional, Dict, Any, List

class MyPlugin(Plugin):
    @property
    def name(self) -> str:
        return "myplugin"
    
    @property
    def version(self) -> str:
        return "1.0.0"
    
    @property
    def description(self) -> str:
        return "我的插件"
    
    def commands(self) -> List[str]:
        return ["/mycmd"]
    
    def handle(self, command: str, args: List[str], context: Dict[str, Any]) -> Optional[str]:
        return "回复内容"

# 导出插件实例
plugin = MyPlugin()
```

### 2. 注册插件

在 `plugins/__init__.py` 中导出插件：

```python
from .my_plugin import plugin as my_plugin
__all__ = ["my_plugin"]
```

### 3. 复杂插件结构

如果插件需要多个模块，可以创建子目录：

```
plugins/
└── myplugin/
    ├── __init__.py
    ├── handler.py
    ├── utils.py
    └── data/
```

然后在 `myplugin_plugin.py` 中导入：

```python
PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
MYPLUGIN_DIR = os.path.join(PLUGIN_DIR, "myplugin")
sys.path.insert(0, MYPLUGIN_DIR)

from myplugin.handler import Handler
```

### 4. 依赖管理

如果插件需要额外的 Python 依赖，在 `requirements.txt` 中添加：

```
# 主依赖
lark-oapi>=2.0.0
python-dotenv>=1.0.0

# 插件依赖
# 例如：requests>=2.28.0
```

## 内置插件

### 基础插件
- **help_plugin** - 帮助指令
- **echo_plugin** - 回显测试
- **status_plugin** - 状态查询

### 游戏插件
- **douluo_plugin** - 斗罗大陆文字游戏

## 注意事项

1. 插件文件命名规范：`<name>_plugin.py`
2. 必须导出 `plugin` 实例
3. 复杂插件使用子目录组织代码
4. 避免硬编码外部路径，使用相对路径
5. 插件数据应保存在插件目录内或用户指定位置
