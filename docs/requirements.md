# FeishuBot 需求设计文档

## 1. 项目概述

### 1.1 项目定位
飞书聊天机器人，基于 WebSocket 长连接方式接收和回复消息，支持插件化扩展。

### 1.2 核心特性
- **WebSocket 长连接**：无需在飞书开发平台配置回调地址
- **插件化架构**：预留插件接口，支持扩展特殊指令处理
- **轻量级**：基础功能仅回复用户消息，保持简洁

## 2. 功能需求

### 2.1 基础功能
| 功能 | 描述 | 优先级 |
|------|------|--------|
| 消息接收 | 通过 WebSocket 接收飞书消息事件 | P0 |
| 消息回复 | 支持回复文本消息 | P0 |
| 心跳维持 | 自动维持 WebSocket 连接 | P0 |
| 鉴权验证 | 使用 appid 和 secret 进行鉴权 | P0 |

### 2.2 插件功能（预留）
| 功能 | 描述 | 优先级 |
|------|------|--------|
| 插件注册 | 支持动态注册插件 | P1 |
| 指令识别 | 识别特殊指令并路由到插件 | P1 |
| 插件生命周期 | 支持插件加载/卸载 | P2 |

## 3. 技术架构

### 3.1 连接方式
```
Feishu Server ←→ WebSocket ←→ FeishuBot
                        ↓
                   消息路由器
                        ↓
                   插件管理器 (预留)
```

### 3.2 技术栈
- **语言**: Python 3.9+
- **SDK**: lark-oapi (飞书官方 Python SDK)
- **配置管理**: python-dotenv

### 3.3 消息处理流程
```
接收消息 → 解析事件 → 路由处理 → 生成回复 → 发送消息
```

## 4. 配置项

### 4.1 必需配置
- `FEISHU_APP_ID`: 飞书应用 App ID
- `FEISHU_APP_SECRET`: 飞书应用 App Secret

### 4.2 可选配置
- `LOG_LEVEL`: 日志级别 (默认 INFO)
- `PLUGIN_DIR`: 插件目录路径 (默认 ./plugins)

## 5. 接口设计

### 5.1 核心类
- `FeishuBot`: 主机器人类，管理 WebSocket 连接
- `MessageHandler`: 消息处理器，解析和回复消息
- `PluginManager`: 插件管理器（预留）

### 5.2 插件接口（预留）
```python
class Plugin:
    def name(self) -> str: ...
    def commands(self) -> list: ...
    def handle(self, command: str, args: list, context: dict) -> str: ...
```

## 6. 安全考虑

- App Secret 不提交至版本控制
- Token 定期刷新
- 消息签名验证
