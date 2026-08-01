"""
塔罗牌阵布局定义 — 5种经典牌阵
每个牌阵定义牌的数量、位置名称、坐标
"""

# ============================================================
# 牌阵定义
# x, y 使用比例 (0~1)，表示在容器中的相对位置
# ============================================================

SPREADS = {
    "single": {
        "name_zh": "单张牌阵",
        "name_en": "Single Card",
        "description": "每日启示 · 简单直接的指引",
        "card_count": 1,
        "positions": [
            {"id": 1, "name_zh": "今日启示", "x": 0.50, "y": 0.50},
        ]
    },
    "three_card": {
        "name_zh": "三张牌阵",
        "name_en": "Three Card Spread",
        "description": "过去 · 现在 · 未来",
        "card_count": 3,
        "positions": [
            {"id": 1, "name_zh": "过去", "x": 0.17, "y": 0.50},
            {"id": 2, "name_zh": "现在", "x": 0.50, "y": 0.50},
            {"id": 3, "name_zh": "未来", "x": 0.83, "y": 0.50},
        ]
    },
    "celtic_cross": {
        "name_zh": "凯尔特十字牌阵",
        "name_en": "Celtic Cross",
        "description": "最经典的深度占卜牌阵 · 10张牌全景解读",
        "card_count": 10,
        "positions": [
            {"id": 1,  "name_zh": "现状",       "x": 0.42, "y": 0.48},
            {"id": 2,  "name_zh": "横交",       "x": 0.42, "y": 0.48, "overlay": True, "rotation": 90},
            {"id": 3,  "name_zh": "根基",       "x": 0.42, "y": 0.67},
            {"id": 4,  "name_zh": "过去",       "x": 0.20, "y": 0.48},
            {"id": 5,  "name_zh": "目标",       "x": 0.42, "y": 0.27},
            {"id": 6,  "name_zh": "近期未来",   "x": 0.68, "y": 0.27},
            {"id": 7,  "name_zh": "自我",       "x": 0.68, "y": 0.42},
            {"id": 8,  "name_zh": "环境",       "x": 0.68, "y": 0.57},
            {"id": 9,  "name_zh": "希望/恐惧",  "x": 0.68, "y": 0.72},
            {"id": 10, "name_zh": "最终结果",   "x": 0.42, "y": 0.87},
        ]
    },
    "relationship": {
        "name_zh": "关系牌阵",
        "name_en": "Relationship Spread",
        "description": "解读两人关系 · 7张牌",
        "card_count": 7,
        "positions": [
            {"id": 1, "name_zh": "你",       "x": 0.15, "y": 0.25},
            {"id": 2, "name_zh": "对方",     "x": 0.50, "y": 0.25},
            {"id": 3, "name_zh": "关系现状", "x": 0.85, "y": 0.25},
            {"id": 4, "name_zh": "过去",     "x": 0.15, "y": 0.60},
            {"id": 5, "name_zh": "现在",     "x": 0.50, "y": 0.60},
            {"id": 6, "name_zh": "未来",     "x": 0.85, "y": 0.60},
            {"id": 7, "name_zh": "建议",     "x": 0.50, "y": 0.88},
        ]
    },
    "horseshoe": {
        "name_zh": "马蹄牌阵",
        "name_en": "Horseshoe Spread",
        "description": "弧形成长之路 · 7张牌",
        "card_count": 7,
        "positions": [
            {"id": 1, "name_zh": "过去",      "x": 0.12, "y": 0.70},
            {"id": 2, "name_zh": "现在",      "x": 0.25, "y": 0.35},
            {"id": 3, "name_zh": "隐藏影响",  "x": 0.42, "y": 0.18},
            {"id": 4, "name_zh": "挑战",      "x": 0.58, "y": 0.18},
            {"id": 5, "name_zh": "周围环境",  "x": 0.75, "y": 0.35},
            {"id": 6, "name_zh": "建议",      "x": 0.88, "y": 0.70},
            {"id": 7, "name_zh": "可能结果",  "x": 0.50, "y": 0.88},
        ]
    },
}


def get_spread(spread_type: str) -> dict:
    """获取牌阵定义，如果类型无效则返回单张牌阵"""
    return SPREADS.get(spread_type, SPREADS["single"])


def get_spread_list() -> list:
    """获取所有可用牌阵的列表（用于下拉菜单）"""
    return [
        {"key": key, "name": val["name_zh"], "desc": val["description"],
         "cards": val["card_count"]}
        for key, val in SPREADS.items()
    ]
