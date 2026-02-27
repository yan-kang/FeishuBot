# FeishuBot

飞书聊天机器人 - 基于 WebSocket 长连接，支持插件化扩展

## 特性

- 🚀 **WebSocket 长连接** - 无需配置回调地址
- 🔌 **插件化架构** - 轻松扩展特殊指令处理
- 📦 **轻量级** - 简洁的核心功能
- 🔒 **安全鉴权** - 使用飞书官方 SDK 自动管理 token

## 快速开始

### 1. 安装依赖

```bash
cd FeishuBot
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. 配置应用

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
FEISHU_APP_ID=***REMOVED***
FEISHU_APP_SECRET=***REMOVED***
```

### 3. 运行机器人

```bash
# 方式一：直接运行
python src/bot.py

# 方式二：使用启动脚本
python run.py
```

**注意**：首次运行前，需要在飞书开发平台启用 WebSocket 订阅。

### 2. 配置应用

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
FEISHU_APP_ID=***REMOVED***
FEISHU_APP_SECRET=***REMOVED***
```

### 3. 运行机器人

```bash
# 方式一：直接运行
python src/bot.py

# 方式二：使用启动脚本
python run.py
```

## 项目结构

```
FeishuBot/
├── src/              # 源代码
├── plugins/          # 插件目录
├── tests/            # 测试文件
├── docs/             # 文档
│   ├── requirements.md  # 需求设计
│   └── plan.md          # 开发计划
└── README.md
```

## 开发状态

📋 **当前阶段**：需求设计完成

- ✅ 需求设计文档
- ✅ 开发计划
- ⏳ 基础框架开发中

详细设计文档见 `docs/` 目录。

## 插件开发（预留）

插件接口规范请参考 `docs/requirements.md` 第 5.2 节。

## License

MIT
