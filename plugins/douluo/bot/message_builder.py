from typing import Dict, Any, List, Optional
from douluo.bot.command_adapter import CommandResult

class MessageBuilder:
    """消息构建器
    
    构建飞书消息格式，支持：
    - 纯文本消息
    - 富文本消息
    - 卡片消息
    """
    
    def __init__(self):
        """初始化消息构建器"""
        self.mSeparator: str = "━━━"
    
    def Build(self, commandResult: CommandResult) -> str:
        """构建消息
        
        Args:
            commandResult: 命令执行结果
            
        Returns:
            消息文本
        """
        if commandResult.mSuccess:
            return commandResult.mMessage
        else:
            return f"【提示】\n{self.mSeparator}\n{commandResult.mMessage}\n{self.mSeparator}"
    
    def BuildText(self, text: str) -> str:
        """构建纯文本消息
        
        Args:
            text: 文本内容
            
        Returns:
            消息文本
        """
        return text
    
    def BuildSuccess(self, title: str, content: str) -> str:
        """构建成功消息
        
        Args:
            title: 标题
            content: 内容
            
        Returns:
            消息文本
        """
        return f"【{title}】✅\n{self.mSeparator}\n{content}\n{self.mSeparator}"
    
    def BuildError(self, message: str) -> str:
        """构建错误消息
        
        Args:
            message: 错误信息
            
        Returns:
            消息文本
        """
        return f"【提示】\n{self.mSeparator}\n{message}\n{self.mSeparator}"
    
    def BuildWelcome(self, userName: str = None) -> str:
        """构建欢迎消息
        
        Args:
            userName: 用户名
            
        Returns:
            消息文本
        """
        namePart = f" {userName}" if userName else ""
        return (
            f"欢迎{namePart}来到斗罗大陆！\n"
            f"{self.mSeparator}\n"
            f"发送\"创建角色\"开始您的斗罗之旅！\n"
            f"发送\"帮助\"查看所有命令"
        )
    
    def BuildHelp(self) -> str:
        """构建帮助消息"""
        return (
            "【斗罗大陆】命令帮助\n"
            f"{self.mSeparator}\n"
            "📋 基础命令：\n"
            "  • 创建角色 - 开始新游戏\n"
            "  • 签到 - 每日签到奖励\n"
            "  • 状态 - 查看角色状态\n"
            "  • 帮助 - 查看命令列表\n"
            "\n⚔️ 玩法命令：\n"
            "  • 修炼 - 获取经验\n"
            "  • 猎魂 - 猎杀魂兽\n"
            "  • 背包 - 查看物品\n"
            "  • 商店 - 购买道具\n"
            "  • 任务 - 日常任务\n"
            "\n🔮 角色命令：\n"
            "  • 魂环 - 查看魂环\n"
            "  • 魂技 - 查看魂技\n"
            "  • 恢复 - 恢复生命/魂力\n"
            "  • 排行榜 - 查看排行榜\n"
            f"{self.mSeparator}\n"
            "使用方式：直接发送命令"
        )
    
    def BuildRichText(self, title: str, items: List[Dict[str, str]]) -> Dict[str, Any]:
        """构建富文本消息
        
        Args:
            title: 标题
            items: 内容项列表 [{"tag": "text", "content": "..."}]
            
        Returns:
            富文本消息字典
        """
        content = []
        
        content.append({
            "tag": "text",
            "content": f"【{title}】\n"
        })
        
        content.append({
            "tag": "text",
            "content": f"{self.mSeparator}\n"
        })
        
        for item in items:
            content.append(item)
        
        content.append({
            "tag": "text",
            "content": f"\n{self.mSeparator}"
        })
        
        return {
            "zh_cn": {
                "title": title,
                "content": [content]
            }
        }
    
    def BuildCard(self, title: str, content: str, buttons: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """构建卡片消息
        
        Args:
            title: 标题
            content: 内容
            buttons: 按钮列表 [{"tag": "button", "text": "...", "url": "...", "type": "primary"}]
            
        Returns:
            卡片消息字典
        """
        card = {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": title
                },
                "template": "blue"
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "plain_text",
                        "content": content
                    }
                }
            ]
        }
        
        if buttons:
            buttonElements = []
            for btn in buttons:
                buttonElements.append({
                    "tag": "button",
                    "text": {
                        "tag": "plain_text",
                        "content": btn.get("text", "")
                    },
                    "url": btn.get("url", ""),
                    "type": btn.get("type", "default")
                })
            
            card["elements"].append({
                "tag": "action",
                "actions": buttonElements
            })
        
        return card
    
    def FormatStatus(self, status: Dict[str, Any]) -> str:
        """格式化状态信息
        
        Args:
            status: 状态字典
            
        Returns:
            格式化的状态文本
        """
        return (
            f"【角色状态】\n"
            f"{self.mSeparator}\n"
            f"🧑 名称：{status.get('名称', '')}\n"
            f"📊 等级：{status.get('等级', 1)}（{status.get('称号', '')}）\n"
            f"⚡ 经验：{status.get('经验', '0/0')}\n"
            f"❤️ 生命：{status.get('生命值', '0/0')}\n"
            f"💧 魂力：{status.get('魂力值', '0/0')}\n"
            f"⚔️ 攻击：{status.get('攻击力', '0').split('（')[0]}\n"
            f"🛡️ 防御：{status.get('防御力', '0').split('（')[0]}\n"
            f"🏃 速度：{status.get('速度', '0').split('（')[0]}\n"
            f"💰 金币：{status.get('金币', 0)}\n"
            f"💎 魂石：{status.get('魂石', 0)}\n"
            f"📛 称号：{status.get('称号', '')}\n"
            f"{self.mSeparator}\n"
            f"🌿 武魂：{status.get('武魂', '无')}\n"
            f"🔮 魂环：{status.get('魂环', '无')}\n"
            f"⚔️ 魂技：{status.get('魂技数量', 0)}个\n"
            f"{self.mSeparator}"
        )
    
    def FormatList(self, title: str, items: List[str], emptyText: str = "暂无数据") -> str:
        """格式化列表消息
        
        Args:
            title: 标题
            items: 列表项
            emptyText: 空数据提示
            
        Returns:
            格式化的列表文本
        """
        if not items:
            return f"【{title}】\n{self.mSeparator}\n{emptyText}\n{self.mSeparator}"
        
        content = f"【{title}】\n{self.mSeparator}\n"
        for item in items:
            content += f"{item}\n"
        content += self.mSeparator
        
        return content
