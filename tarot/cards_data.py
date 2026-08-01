"""
78张塔罗牌数据模型 — 22张大阿尔卡纳 + 56张小阿尔卡纳
使用模板生成，减少重复代码
"""

import random

# ============================================================
# 1. 大阿尔卡纳（22张）— 每张独立定义
# ============================================================

MAJOR_ARCANA = [
    {
        "id": 0, "name_en": "The Fool", "name_zh": "愚者",
        "arcana": "major", "number": 0,
        "keywords_zh": ["开始", "冒险", "天真", "无限可能", "自由", "信任"],
        "meaning_upright_zh": "新的开始，冒险精神，纯真的信念，无限的可能性。你正站在人生旅程的起点，前方是未知的旅途。保持开放的心态，相信宇宙会为你展开道路。",
        "meaning_reversed_zh": "鲁莽的决定，缺乏方向，天真导致的危险，错失机会。过于天真或逃避现实。",
        "symbols": ["悬崖", "太阳", "白玫瑰", "小狗", "行囊"],
        "colors": {"primary": "#F5E6D3", "accent": "#FFD700", "text": "#2C1810", "border": "#8B7355"},
        "geometric_pattern": "spiral",
        "associated_element": "风"
    },
    {
        "id": 1, "name_en": "The Magician", "name_zh": "魔术师",
        "arcana": "major", "number": 1,
        "keywords_zh": ["创造力", "意志力", "技能", "专注", "显化"],
        "meaning_upright_zh": "你拥有实现目标所需的所有资源和能力。通过专注的意志和熟练的技能，你可以将愿景变为现实。",
        "meaning_reversed_zh": "操纵、欺骗、能力滥用。天赋被浪费或用于不良目的。",
        "symbols": ["无限符号", "权杖", "圣杯", "宝剑", "桌子"],
        "colors": {"primary": "#FFF8F0", "accent": "#E85D04", "text": "#1A0A00", "border": "#DC2F02"},
        "geometric_pattern": "lemniscate",
        "associated_element": "风"
    },
    {
        "id": 2, "name_en": "The High Priestess", "name_zh": "女祭司",
        "arcana": "major", "number": 2,
        "keywords_zh": ["直觉", "潜意识", "神秘", "内在智慧", "静待"],
        "meaning_upright_zh": "答案已经在你内心。静下心来，倾听内在的声音。信任你的直觉。",
        "meaning_reversed_zh": "忽视内在声音，压抑直觉，被表面现象迷惑。",
        "symbols": ["月亮", "帷幕", "石榴", "棕榈树", "水"],
        "colors": {"primary": "#F0F4F8", "accent": "#C0C0C0", "text": "#1A1A1A", "border": "#8B8B7B"},
        "geometric_pattern": "crescent_moon",
        "associated_element": "水"
    },
    {
        "id": 3, "name_en": "The Empress", "name_zh": "皇后",
        "arcana": "major", "number": 3,
        "keywords_zh": ["丰饶", "滋养", "母性", "创造力", "自然"],
        "meaning_upright_zh": "丰盛与滋养环绕着你。你的创造力正在开花结果。用爱与关怀培育周围的一切。",
        "meaning_reversed_zh": "依赖他人，忽视自我照顾。创造力受阻或用于操纵。",
        "symbols": ["金星", "玫瑰花", "麦田", "森林", "果实"],
        "colors": {"primary": "#FFF5EE", "accent": "#FF69B4", "text": "#2E1A0A", "border": "#C41E3A"},
        "geometric_pattern": "five_pointed_star",
        "associated_element": "土"
    },
    {
        "id": 4, "name_en": "The Emperor", "name_zh": "皇帝",
        "arcana": "major", "number": 4,
        "keywords_zh": ["权威", "结构", "秩序", "掌控", "稳定"],
        "meaning_upright_zh": "通过建立结构和秩序，你获得稳固的掌控力。权威来自你的经验和领导能力。",
        "meaning_reversed_zh": "暴政、独裁、僵化。滥用权力，失去控制。",
        "symbols": ["王座", "皇冠", "权杖", "盾牌", "城堡"],
        "colors": {"primary": "#F4A460", "accent": "#B8860B", "text": "#1C1100", "border": "#704214"},
        "geometric_pattern": "concentric_squares",
        "associated_element": "火"
    },
    {
        "id": 5, "name_en": "The Hierophant", "name_zh": "教皇",
        "arcana": "major", "number": 5,
        "keywords_zh": ["传统", "信仰", "教育", "精神指引", "慈悲"],
        "meaning_upright_zh": "通过信仰和传统，你找到人生的意义。分享你的智慧与慈悲精神。",
        "meaning_reversed_zh": "教条、僵化、虚伪。精神控制或滥用信仰。",
        "symbols": ["钥匙", "十字架", "三重冠", "圣殿", "书"],
        "colors": {"primary": "#F5DEB3", "accent": "#DAA520", "text": "#1B1B1B", "border": "#8B6914"},
        "geometric_pattern": "intersecting_triangles",
        "associated_element": "土"
    },
    {
        "id": 6, "name_en": "The Lovers", "name_zh": "恋人",
        "arcana": "major", "number": 6,
        "keywords_zh": ["爱", "选择", "关系", "和谐", "结合"],
        "meaning_upright_zh": "爱是一种选择。在关系中寻找和谐与平衡。将对立面结合在一起。",
        "meaning_reversed_zh": "冲突、分离、不和谐。选择错误或爱被滥用。",
        "symbols": ["天使", "玫瑰", "十字路口", "花园", "两条路"],
        "colors": {"primary": "#FFB6C1", "accent": "#C71585", "text": "#2F1A0A", "border": "#800020"},
        "geometric_pattern": "overlapping_circles",
        "associated_element": "风"
    },
    {
        "id": 7, "name_en": "The Chariot", "name_zh": "战车",
        "arcana": "major", "number": 7,
        "keywords_zh": ["胜利", "意志", "控制", "决心", "方向"],
        "meaning_upright_zh": "通过决心和意志力，你可以战胜任何困难。明确你的方向并掌控全局。",
        "meaning_reversed_zh": "失控、放弃、混乱。方向错误或被胜利冲昏头脑。",
        "symbols": ["马", "轮子", "黑白", "柱子", "狮子"],
        "colors": {"primary": "#E8E8E8", "accent": "#2F2F2F", "text": "#1A1A1A", "border": "#696969"},
        "geometric_pattern": "parallel_lines_diamond",
        "associated_element": "水"
    },
    {
        "id": 8, "name_en": "Strength", "name_zh": "力量",
        "arcana": "major", "number": 8,
        "keywords_zh": ["勇气", "内心力量", "耐心", "驯服", "韧性"],
        "meaning_upright_zh": "真正的力量来自内心。用耐心和勇气驯服内在的野性。",
        "meaning_reversed_zh": "滥用力量、缺乏耐心、内心脆弱。被原始冲动支配。",
        "symbols": ["狮子", "蛇", "女人", "无限结", "花"],
        "colors": {"primary": "#FF4500", "accent": "#FF8C00", "text": "#2B0000", "border": "#8B0000"},
        "geometric_pattern": "interlocking_eight",
        "associated_element": "火"
    },
    {
        "id": 9, "name_en": "The Hermit", "name_zh": "隐者",
        "arcana": "major", "number": 9,
        "keywords_zh": ["内省", "孤独", "智慧", "引导", "真理"],
        "meaning_upright_zh": "在孤独中寻找智慧。你内心的光芒将照亮前方的道路。",
        "meaning_reversed_zh": "孤立、逃避、反智。被误导或隐藏真相。",
        "symbols": ["灯", "拐杖", "星星", "老人", "斗篷"],
        "colors": {"primary": "#708090", "accent": "#BDB76B", "text": "#2F1F1F", "border": "#4B3621"},
        "geometric_pattern": "single_circle_rays",
        "associated_element": "土"
    },
    {
        "id": 10, "name_en": "Wheel of Fortune", "name_zh": "命运之轮",
        "arcana": "major", "number": 10,
        "keywords_zh": ["变化", "循环", "命运", "转折点", "机遇"],
        "meaning_upright_zh": "命运是一个循环。变化是唯一不变的。抓住机遇，顺应转折。",
        "meaning_reversed_zh": "厄运、宿命、停滞。机会被错过或命运多舛。",
        "symbols": ["轮子", "星星", "十字", "蛇", "三个圆"],
        "colors": {"primary": "#D2B48C", "accent": "#8FBC8F", "text": "#2E2E2E", "border": "#556B2F"},
        "geometric_pattern": "concentric_circles_spokes",
        "associated_element": "火"
    },
    {
        "id": 11, "name_en": "Justice", "name_zh": "正义",
        "arcana": "major", "number": 11,
        "keywords_zh": ["公平", "因果", "真理", "平衡", "裁决"],
        "meaning_upright_zh": "正义终将得到伸张。因果报应是宇宙的真理。保持平衡和公正的裁决。",
        "meaning_reversed_zh": "不公、偏见、枉法。裁决不公或因果被滥用。",
        "symbols": ["天平", "剑", "王座", "书", "皇冠"],
        "colors": {"primary": "#C0C0C0", "accent": "#808080", "text": "#0A0A0A", "border": "#4A4A4A"},
        "geometric_pattern": "balanced_scales",
        "associated_element": "风"
    },
    {
        "id": 12, "name_en": "The Hanged Man", "name_zh": "倒吊人",
        "arcana": "major", "number": 12,
        "keywords_zh": ["牺牲", "新视角", "放手", "倒转", "暂停"],
        "meaning_upright_zh": "换个角度看世界。通过牺牲和放手，你获得全新的洞见。",
        "meaning_reversed_zh": "逃避现实，拒绝牺牲。固守旧视角或被倒转。",
        "symbols": ["十字", "倒吊", "树", "水", "蝙蝠"],
        "colors": {"primary": "#F5F5DC", "accent": "#D2691E", "text": "#2C2C2C", "border": "#6B6B6B"},
        "geometric_pattern": "inverted_triangle",
        "associated_element": "水"
    },
    {
        "id": 13, "name_en": "Death", "name_zh": "死神",
        "arcana": "major", "number": 13,
        "keywords_zh": ["结束", "转变", "重生", "放下", "净化"],
        "meaning_upright_zh": "每个结束都是新的开始。通过放下过去，你获得转变与重生。",
        "meaning_reversed_zh": "停滞、腐烂、抗拒转变。被过去缠绕或重生失败。",
        "symbols": ["骷髅", "镰刀", "玫瑰", "盔甲", "骨头"],
        "colors": {"primary": "#808080", "accent": "#A9A9A9", "text": "#0B0B0B", "border": "#3B3B3B"},
        "geometric_pattern": "equal_armed_cross",
        "associated_element": "水"
    },
    {
        "id": 14, "name_en": "Temperance", "name_zh": "节制",
        "arcana": "major", "number": 14,
        "keywords_zh": ["平衡", "融合", "调和", "适度", "耐心"],
        "meaning_upright_zh": "在平衡中找到和谐。通过适度的融合与调和，你达到内心的平静。",
        "meaning_reversed_zh": "极端、过度、放纵。失衡或走火入魔。",
        "symbols": ["天使", "杯", "水", "火", "两个杯"],
        "colors": {"primary": "#ADD8E6", "accent": "#F5F5DC", "text": "#1C1C1C", "border": "#4B4B4B"},
        "geometric_pattern": "two_triangles_tip_to_tip",
        "associated_element": "火"
    },
    {
        "id": 15, "name_en": "The Devil", "name_zh": "恶魔",
        "arcana": "major", "number": 15,
        "keywords_zh": ["欲望", "束缚", "阴影", "诱惑", "物质主义"],
        "meaning_upright_zh": "面对你的欲望和阴影。挣脱物质的束缚，找到真正的自由。",
        "meaning_reversed_zh": "成瘾、压抑、否认阴影。被欲望吞噬或束缚。",
        "symbols": ["五角星", "山羊", "锁链", "蝙蝠", "倒十字"],
        "colors": {"primary": "#4A0000", "accent": "#8B0000", "text": "#1A1A1A", "border": "#3B1A1A"},
        "geometric_pattern": "inverted_pentagram",
        "associated_element": "土"
    },
    {
        "id": 16, "name_en": "The Tower", "name_zh": "高塔",
        "arcana": "major", "number": 16,
        "keywords_zh": ["突变", "崩溃", "启示", "震撼", "释放"],
        "meaning_upright_zh": "旧的体系正在崩塌。通过突然的震撼与启示，你获得解放。",
        "meaning_reversed_zh": "固守废墟、拒绝改变。灾难被回避或旧体系复辟。",
        "symbols": ["闪电", "塔", "皇冠", "山", "悬崖"],
        "colors": {"primary": "#708090", "accent": "#2F4F4F", "text": "#0A0A0A", "border": "#2E2E2E"},
        "geometric_pattern": "vertical_rectangle_lightning",
        "associated_element": "火"
    },
    {
        "id": 17, "name_en": "The Star", "name_zh": "星星",
        "arcana": "major", "number": 17,
        "keywords_zh": ["希望", "灵感", "指引", "信仰", "宁静"],
        "meaning_upright_zh": "在黑暗中寻找星光。希望指引你前行，灵感照亮前路。",
        "meaning_reversed_zh": "绝望、迷失、怀疑。希望被扑灭或灵感枯竭。",
        "symbols": ["星星", "水", "裸体女人", "鸟", "花"],
        "colors": {"primary": "#191970", "accent": "#FFDF00", "text": "#0C0C0C", "border": "#3D3D3D"},
        "geometric_pattern": "seven_pointed_star",
        "associated_element": "水"
    },
    {
        "id": 18, "name_en": "The Moon", "name_zh": "月亮",
        "arcana": "major", "number": 18,
        "keywords_zh": ["潜意识", "幻想", "恐惧", "直觉", "神秘"],
        "meaning_upright_zh": "潜意识深处隐藏着真相。通过幻想和直觉，你触及神秘领域。",
        "meaning_reversed_zh": "迷惑、混乱、逃避现实。被幻觉误导或压抑恐惧。",
        "symbols": ["月亮", "两只狗", "龙虾", "池塘", "塔"],
        "colors": {"primary": "#C0C0C0", "accent": "#808080", "text": "#0F0F0F", "border": "#3A3A3A"},
        "geometric_pattern": "crescent_three_circles",
        "associated_element": "水"
    },
    {
        "id": 19, "name_en": "The Sun", "name_zh": "太阳",
        "arcana": "major", "number": 19,
        "keywords_zh": ["生命力", "快乐", "成功", "活力", "自我"],
        "meaning_upright_zh": "你的光芒照耀万物。在快乐与成功中绽放活力。",
        "meaning_reversed_zh": "燃烧、自大、暗淡。活力被压抑或成功让人膨胀。",
        "symbols": ["太阳", "向日葵", "小孩", "马", "脸"],
        "colors": {"primary": "#FFD700", "accent": "#FFA500", "text": "#0B0B0B", "border": "#3C3C3C"},
        "geometric_pattern": "central_circle_12_rays",
        "associated_element": "火"
    },
    {
        "id": 20, "name_en": "Judgment", "name_zh": "审判",
        "arcana": "major", "number": 20,
        "keywords_zh": ["觉醒", "召唤", "重生", "评估", "赦免"],
        "meaning_upright_zh": "觉醒的时刻到了。倾听召唤，接受最终的评估与赦免。",
        "meaning_reversed_zh": "逃避召唤、拖延审判。无法面对重生或自我批判。",
        "symbols": ["天使", "号角", "棺材", "十字架", "书"],
        "colors": {"primary": "#CD853F", "accent": "#F5DEB3", "text": "#1B1B1B", "border": "#4B3621"},
        "geometric_pattern": "three_horizontal_lines_arcs",
        "associated_element": "火"
    },
    {
        "id": 21, "name_en": "The World", "name_zh": "世界",
        "arcana": "major", "number": 21,
        "keywords_zh": ["完成", "整合", "实现", "圆满", "宇宙"],
        "meaning_upright_zh": "你已经完成了旅程。在世界中实现整合与圆满。宇宙与你合为一体。",
        "meaning_reversed_zh": "未完成、拖延、不完整。整合失败或被世界排斥。",
        "symbols": ["花环", "蛇", "四个动物", "圆圈", "女人"],
        "colors": {"primary": "#9370DB", "accent": "#8B008B", "text": "#1C1C1C", "border": "#3D2B1E"},
        "geometric_pattern": "circle_square_circle",
        "associated_element": "土"
    },
]

# ============================================================
# 2. 小阿尔卡纳（56张）— 模板生成
# ============================================================

SUITS = {
    "wands": {
        "name_zh": "权杖", "name_en": "Wands",
        "element": "火",
        "colors": {"primary": "#FFF8F0", "accent": "#E85D04", "text": "#1A0A00", "border": "#DC2F02"},
        "geometric_pattern": "triangle_up",
        "keyword_themes": ["创造力", "行动", "激情", "事业", "野心"]
    },
    "cups": {
        "name_zh": "圣杯", "name_en": "Cups",
        "element": "水",
        "colors": {"primary": "#F0F8FF", "accent": "#4682B4", "text": "#0A0A2A", "border": "#5F9EA0"},
        "geometric_pattern": "overlapping_circles",
        "keyword_themes": ["情感", "关系", "直觉", "爱", "内心"]
    },
    "swords": {
        "name_zh": "宝剑", "name_en": "Swords",
        "element": "风",
        "colors": {"primary": "#F5F5DC", "accent": "#DAA520", "text": "#1B1B1B", "border": "#8B6914"},
        "geometric_pattern": "crossed_lines_diamond",
        "keyword_themes": ["思想", "真理", "冲突", "分析", "决定"]
    },
    "pentacles": {
        "name_zh": "星币", "name_en": "Pentacles",
        "element": "土",
        "colors": {"primary": "#F5DEB3", "accent": "#6B8E23", "text": "#1C1C1C", "border": "#3B2F1A"},
        "geometric_pattern": "nested_squares",
        "keyword_themes": ["物质", "健康", "工作", "财务", "实际"]
    },
}

RANK_NAME_EN = {
    "ace": "Ace", "2": "Two", "3": "Three", "4": "Four", "5": "Five",
    "6": "Six", "7": "Seven", "8": "Eight", "9": "Nine", "10": "Ten",
    "page": "Page", "knight": "Knight", "queen": "Queen", "king": "King",
}

RANK_NUMBER = {
    "ace": 1, "2": 2, "3": 3, "4": 4, "5": 5,
    "6": 6, "7": 7, "8": 8, "9": 9, "10": 10,
    "page": None, "knight": None, "queen": None, "king": None,
}

RANK_MEANING_TEMPLATES = {
    "ace":   {"upright": "新的开始，纯粹的潜力，一份礼物降临。抓住这个契机，踏上全新的旅程。",
              "reversed": "错失良机，潜力被浪费，计划延迟。新开始受阻。"},
    "2":     {"upright": "面临选择与平衡。在对立中寻找和谐，做出关键决定。",
              "reversed": "犹豫不决，失衡，内在冲突。选择困难。"},
    "3":     {"upright": "成长与扩展的阶段。创造力涌动，合作与沟通带来成果。",
              "reversed": "成长受阻，沟通不畅，合作失败。计划偏离轨道。"},
    "4":     {"upright": "建立稳固的基础。结构与秩序带来安全感，休整后再出发。",
              "reversed": "根基不稳，过度保守，固步自封。需要打破常规。"},
    "5":     {"upright": "冲突与挑战来临。在竞争中成长，危机中蕴藏转变的契机。",
              "reversed": "冲突升级，内耗严重。需要放下争斗，寻求和解。"},
    "6":     {"upright": "和谐与恢复。关系平衡，美好时光，付出得到回报。",
              "reversed": "失衡，关系紧张，回报被延迟。美好转瞬即逝。"},
    "7":     {"upright": "坚持与反思。在挑战中坚守信念，探索更深层的意义。",
              "reversed": "放弃得太早，缺乏坚持，迷失方向。信心动摇。"},
    "8":     {"upright": "力量与行动。勇敢前行，克服障碍，积极推动变革。",
              "reversed": "力量分散，行动受阻，勇气不足。需要调整方向。"},
    "9":     {"upright": "接近完成。智慧与内省带来洞见，独处中收获真理。",
              "reversed": "功亏一篑，智慧被蒙蔽，孤立无援。过于焦虑。"},
    "10":    {"upright": "圆满与完成。一个周期的终结，收获命运的馈赠。",
              "reversed": "功败垂成，负担过重，结局不如预期。需要放下执念。"},
    "page":  {"upright": "新的讯息与学习机会。保持好奇心，探索未知领域。",
              "reversed": "消息延迟，学习受阻，缺乏专注。过于幼稚。"},
    "knight":{"upright": "行动的时刻到了。带着勇气追求目标，忠诚于自己的使命。",
              "reversed": "冲动鲁莽，行动失控，目标模糊。过度激进。"},
    "queen": {"upright": "内在成熟与滋养。用智慧与爱创造价值，接纳当下的自己。",
              "reversed": "情绪失控，过度依赖，内在空虚。失去自我。"},
    "king":  {"upright": "掌控全局。以成熟的领导力和责任感管理一切。",
              "reversed": "权力滥用，独断专行，失去尊重。权威动摇。"},
}

RANKS = {
    rank: {
        "name_zh": name_zh,
        "keywords_zh": keywords_zh,
        "meaning_upright_zh": RANK_MEANING_TEMPLATES[rank]["upright"],
        "meaning_reversed_zh": RANK_MEANING_TEMPLATES[rank]["reversed"],
    }
    for rank, (name_zh, keywords_zh) in {
        "ace":    ("王牌", ["开始", "潜力", "纯粹", "礼物", "种子"]),
        "2":      ("二",   ["平衡", "选择", "决定", "二元性", "对立"]),
        "3":      ("三",   ["创造", "沟通", "表达", "扩展", "成长"]),
        "4":      ("四",   ["结构", "稳定", "基础", "秩序", "规则"]),
        "5":      ("五",   ["冲突", "挑战", "竞争", "危机", "转变"]),
        "6":      ("六",   ["和谐", "合作", "关系", "美丽", "平衡"]),
        "7":      ("七",   ["胜利", "坚持", "克服", "神秘", "探索"]),
        "8":      ("八",   ["力量", "勇气", "行动", "运动", "进步"]),
        "9":      ("九",   ["智慧", "内省", "独处", "寻找", "真理"]),
        "10":     ("十",   ["完成", "圆满", "结束", "周期", "命运"]),
        "page":   ("侍从", ["学习", "消息", "探索", "冒险", "服务"]),
        "knight": ("骑士", ["行动", "勇气", "追求", "忠诚", "防御"]),
        "queen":  ("皇后", ["养育", "接纳", "创造", "价值", "内在"]),
        "king":   ("国王", ["领导", "掌控", "权威", "管理", "责任"]),
    }.items()
}

SUIT_MEANING_CONTEXT = {
    "wands": {
        "domain": "事业与创造力领域",
        "upright_boost": "火焰般的激情推动着",
        "reversed_boost": "热情消退或方向偏离让",
    },
    "cups": {
        "domain": "情感与人际关系领域",
        "upright_boost": "如水的柔情滋养着",
        "reversed_boost": "情绪波动或关系失衡让",
    },
    "swords": {
        "domain": "思想与决策领域",
        "upright_boost": "清晰的思维引导着",
        "reversed_boost": "思绪混乱或沟通障碍让",
    },
    "pentacles": {
        "domain": "物质与现实生活领域",
        "upright_boost": "踏实的耕耘成就着",
        "reversed_boost": "物质困扰或根基不稳让",
    },
}

def _build_minor_card(suit_key, rank_key, card_id):
    """构建小阿尔卡纳牌的工厂函数"""
    suit = SUITS[suit_key]
    rank = RANKS[rank_key]
    suit_ctx = SUIT_MEANING_CONTEXT[suit_key]

    name_en = f"{RANK_NAME_EN[rank_key]} of {suit['name_en']}"
    name_zh = f"{suit['name_zh']}{rank['name_zh']}"

    # 组合关键词：花色主题 + 数字关键词
    keywords = suit["keyword_themes"][:2] + rank["keywords_zh"][:3]

    # 组合牌义：花色领域 + 数字含义
    upright = f"【{suit_ctx['domain']}】{suit_ctx['upright_boost']}{rank['meaning_upright_zh']}"
    reversed_ = f"【{suit_ctx['domain']}】{suit_ctx['reversed_boost']}{rank['meaning_reversed_zh']}"

    return {
        "id": card_id,
        "name_en": name_en,
        "name_zh": name_zh,
        "arcana": "minor",
        "suit": suit_key,
        "rank": rank_key,
        "number": RANK_NUMBER[rank_key],
        "keywords_zh": keywords,
        "meaning_upright_zh": upright,
        "meaning_reversed_zh": reversed_,
        "symbols": [suit["name_zh"]] + rank["keywords_zh"][:2],
        "colors": suit["colors"],
        "geometric_pattern": suit["geometric_pattern"],
        "associated_element": suit["element"]
    }

def get_full_deck():
    """生成完整的78张塔罗牌"""
    deck = []

    # --- 大阿尔卡纳 (id: 0-21) ---
    for major in MAJOR_ARCANA:
        deck.append(major)

    # --- 小阿尔卡纳 (id: 22-77) ---
    card_id = 21  # 最后一个major的id是21
    for suit_name in SUITS:
        for rank_name in RANKS:
            card_id += 1
            deck.append(_build_minor_card(suit_name, rank_name, card_id))

    return deck

def shuffle_deck(deck=None):
    """洗牌"""
    if deck is None:
        deck = get_full_deck()
    shuffled = deck.copy()
    random.shuffle(shuffled)
    return shuffled

def get_card(card_id, deck=None):
    """根据ID获取单张牌"""
    if deck is None:
        deck = get_full_deck()
    for card in deck:
        if card["id"] == card_id:
            return card
    return None