from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional

class MartialSoulType(Enum):
    """武魂类型枚举"""
    WEAPON = "器武魂"
    BEAST = "兽武魂"
    PLANT = "植物武魂"
    BODY = "本体武魂"

class MartialSoulQuality(Enum):
    """武魂品质枚举"""
    COMMON = "普通"
    EXCELLENT = "优秀"
    RARE = "稀有"
    EPIC = "史诗"
    LEGENDARY = "传说"
    DIVINE = "神级"

class SoulRingColor(Enum):
    """魂环颜色枚举"""
    WHITE = "白色"      # 十年（1-100年）
    YELLOW = "黄色"     # 百年（101-1000年）
    PURPLE = "紫色"     # 千年（1001-10000年）
    BLACK = "黑色"      # 万年（10001-100000年）
    RED = "红色"        # 十万年（100001-200000年）
    ORANGE = "橙色"     # 凶兽级（200001-1000000年）
    GOLD = "金色"       # 百万年（1000001年以上）

class ItemType(Enum):
    """物品类型枚举"""
    CONSUMABLE = "消耗品"
    MATERIAL = "材料"
    EQUIPMENT = "装备"
    SPECIAL = "特殊物品"

class SkillType(Enum):
    """魂技类型枚举"""
    ATTACK = "攻击型"
    DEFENSE = "防御型"
    CONTROL = "控制型"
    ASSIST = "辅助型"

class PlayerLevelTitle(Enum):
    """玩家等级称号枚举"""
    SOUL_WARRIOR = "魂士"          # 1-10级
    SOUL_MASTER = "魂师"           # 11-20级
    GREAT_SOUL_MASTER = "大魂师"   # 21-30级
    SOUL_ELDER = "魂尊"            # 31-40级
    SOUL_ANCESTOR = "魂宗"         # 41-50级
    SOUL_KING = "魂王"             # 51-60级
    SOUL_EMPEROR = "魂帝"          # 61-70级
    SOUL_SAINT = "魂圣"            # 71-80级
    SOUL_DOULUO = "魂斗罗"         # 81-90级
    TITLE_DOULUO = "封号斗罗"      # 91-99级
    GOD = "神"                     # 100级

class CultivationPlace(Enum):
    """修炼地点枚举"""
    NEWBIE_VILLAGE = "新手村"
    SOUL_HUNTING_FOREST = "猎魂森林"
    STAR_DOU_FOREST = "星斗大森林"
    SUNSET_FOREST = "落日森林"
    SEA_GOD_ISLAND = "海神岛"
