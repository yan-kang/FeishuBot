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

编辑 `.env` 文件，填写你的飞书应用凭证：

```
FEISHU_APP_ID=your_app_id_here
FEISHU_APP_SECRET=your_app_secret_here
```

⚠️ **安全提示**：
- 不要将 `.env` 文件提交到 Git
- 不要将 App ID 和 Secret 提交到仓库
- 使用 `.env.example` 作为配置模板

### 3. 运行机器人

```bash
# 方式一：直接运行
python src/bot.py

# 方式二：使用启动脚本
python run.py
```

**注意**：首次运行前，需要在飞书开发平台启用 WebSocket 订阅。

## 项目结构

```
FeishuBot/
├── src/              # 源代码
├── plugins/          # 插件目录
│   ├── douluo/       # 斗罗大陆游戏插件
│   ├── douluo_plugin.py
│   ├── help_plugin.py
│   ├── echo_plugin.py
│   └── status_plugin.py
├── data/             # 运行时数据（不提交到 Git）
├── docs/             # 文档
├── .env.example      # 配置模板
├── .gitignore
├── requirements.txt
└── README.md
```

## 内置插件

- **help** - 帮助指令 (`/help`)
- **echo** - 回显测试 (`/echo`)
- **status** - 状态查询 (`/status`)
- **douluo** - 斗罗大陆文字游戏 (`/斗罗`)

## 安全规范

🔒 **敏感信息保护**：

以下内容**严禁**提交到 Git 仓库：

- ❌ App ID / App Secret
- ❌ API Token / Access Token
- ❌ 加密密钥 (Encrypt Key)
- ❌ 验证 Token (Verification Token)
- ❌ 数据库密码
- ❌ 任何第三方服务的凭证

**正确做法**：
- ✅ 使用 `.env` 文件存储敏感配置
- ✅ 将 `.env` 添加到 `.gitignore`
- ✅ 使用 `.env.example` 作为配置模板
- ✅ 在文档中使用占位符（如 `your_app_id_here`）

## License

MIT
