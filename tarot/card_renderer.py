"""
塔罗牌卡面渲染 — 纯CSS几何图案，无外部图片依赖
支持22张大阿尔卡纳独特图案 + 56张小阿尔卡纳花色模板
"""

# ============================================================
# 卡牌尺寸常量
# ============================================================
CARD_WIDTH = 140
CARD_HEIGHT = 230
CARD_RADIUS = 10

# ============================================================
# 共享 CSS 样式
# ============================================================
BASE_CARD_CSS = f"""
.tarot-card {{
    width: {CARD_WIDTH}px;
    height: {CARD_HEIGHT}px;
    border-radius: {CARD_RADIUS}px;
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-family: 'Georgia', 'Noto Serif SC', serif;
    box-shadow: 2px 3px 10px rgba(0,0,0,0.3);
    overflow: hidden;
    transition: transform 0.6s ease, box-shadow 0.3s ease;
    cursor: pointer;
    box-sizing: border-box;
}}
.tarot-card:hover {{
    box-shadow: 3px 5px 20px rgba(0,0,0,0.45);
}}
.tarot-card.reversed {{
    transform: rotate(180deg);
}}
.tarot-card .card-border {{
    position: absolute;
    top: 6px; left: 6px; right: 6px; bottom: 6px;
    border: 2px solid currentColor;
    border-radius: 6px;
    pointer-events: none;
}}
.tarot-card .card-name {{
    position: absolute;
    bottom: 16px;
    left: 10px;
    right: 10px;
    text-align: center;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 1px;
    z-index: 2;
}}
.tarot-card .card-number {{
    position: absolute;
    top: 14px;
    left: 14px;
    font-size: 14px;
    font-weight: bold;
    z-index: 2;
}}
.tarot-card .card-suit-symbol {{
    position: absolute;
    top: 14px;
    right: 14px;
    font-size: 14px;
    z-index: 2;
}}
.tarot-card .pattern-layer {{
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    z-index: 1;
}}
"""

# ============================================================
# 卡背 HTML/CSS
# ============================================================
CARD_BACK_CSS = """
.tarot-card-back {
    width: 140px; height: 230px;
    border-radius: 10px;
    background: linear-gradient(135deg, #1a0a2e, #2d1b4e, #1a0a2e);
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 2px 3px 10px rgba(0,0,0,0.3);
    box-sizing: border-box;
    border: 3px double #c9a84c;
    overflow: hidden;
}
.tarot-card-back .mandala {
    width: 80px; height: 80px;
    border: 2px solid #c9a84c;
    border-radius: 50%;
    position: relative;
    opacity: 0.8;
}
.tarot-card-back .mandala::before {
    content: '';
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%) rotate(45deg);
    width: 50px; height: 50px;
    border: 1.5px solid #c9a84c;
}
.tarot-card-back .mandala::after {
    content: '';
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    width: 20px; height: 20px;
    background: radial-gradient(circle, #c9a84c 30%, transparent 70%);
    border-radius: 50%;
}
.tarot-card-back .star-points {
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    width: 5px; height: 5px;
    background: #c9a84c;
    border-radius: 50%;
    box-shadow:
        30px 0 0 #c9a84c, -30px 0 0 #c9a84c,
        0 30px 0 #c9a84c, 0 -30px 0 #c9a84c,
        21px 21px 0 #c9a84c, -21px 21px 0 #c9a84c,
        21px -21px 0 #c9a84c, -21px -21px 0 #c9a84c;
}
.tarot-card-back .corner-dot {
    position: absolute;
    width: 6px; height: 6px;
    background: #c9a84c;
    border-radius: 50%;
}
"""

CARD_BACK_HTML = """
<div class="tarot-card-back">
    <div class="corner-dot" style="top:10px;left:10px;"></div>
    <div class="corner-dot" style="top:10px;right:10px;"></div>
    <div class="corner-dot" style="bottom:10px;left:10px;"></div>
    <div class="corner-dot" style="bottom:10px;right:10px;"></div>
    <div class="mandala">
        <div class="star-points"></div>
    </div>
</div>
"""

# ============================================================
# 大阿尔卡纳几何图案生成器
# ============================================================

def _pattern_spiral(accent):
    """愚者 — 螺旋"""
    return f"""
    <svg width="80" height="80" viewBox="0 0 100 100">
        <path d="M50,50 Q60,20 80,30 Q95,50 70,70 Q40,90 30,60 Q20,30 50,30 Q70,30 75,50"
              fill="none" stroke="{accent}" stroke-width="2.5" stroke-linecap="round"/>
        <circle cx="50" cy="50" r="3" fill="{accent}"/>
    </svg>
    """

def _pattern_lemniscate(accent):
    """魔术师 — 无限符号"""
    return f"""
    <svg width="80" height="40" viewBox="0 0 100 50">
        <path d="M50,25 C30,-5 -10,55 30,25 C70,-5 30,55 50,25"
              fill="none" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>
    </svg>
    """

def _pattern_crescent_moon(accent):
    """女祭司 — 新月"""
    return f"""
    <div style="width:60px;height:60px;border-radius:50%;
        background:radial-gradient(circle at 65% 35%, transparent 50%, {accent} 52%);
        box-shadow: 0 0 15px rgba({','.join(str(int(accent[i:i+2],16)) for i in (1,3,5))},0.3);">
    </div>
    """

def _pattern_five_pointed_star(accent):
    """皇后 — 五角星"""
    return f"""
    <svg width="70" height="70" viewBox="0 0 100 100">
        <polygon points="50,5 61,38 97,38 68,60 79,95 50,73 21,95 32,60 3,38 39,38"
                 fill="none" stroke="{accent}" stroke-width="2.5"/>
    </svg>
    """

def _pattern_concentric_squares(accent):
    """皇帝 — 同心方形"""
    sizes = [70, 50, 30]
    squares = ""
    for s in sizes:
        offset = (100 - s) // 2
        squares += f'<rect x="{offset}" y="{offset}" width="{s}" height="{s}" fill="none" stroke="{accent}" stroke-width="2" transform="rotate(45 50 50)"/>'
    return f'<svg width="80" height="80" viewBox="0 0 100 100">{squares}</svg>'

def _pattern_intersecting_triangles(accent):
    """教皇 — 六芒星（两个交叠三角形）"""
    return f"""
    <svg width="70" height="70" viewBox="0 0 100 100">
        <polygon points="50,10 90,80 10,80" fill="none" stroke="{accent}" stroke-width="2"/>
        <polygon points="50,90 90,20 10,20" fill="none" stroke="{accent}" stroke-width="2"/>
    </svg>
    """

def _pattern_overlapping_circles(accent):
    """恋人 — 重叠圆（Venn图）"""
    return f"""
    <svg width="90" height="60" viewBox="0 0 120 80">
        <circle cx="40" cy="40" r="28" fill="none" stroke="{accent}" stroke-width="2"/>
        <circle cx="80" cy="40" r="28" fill="none" stroke="{accent}" stroke-width="2"/>
        <circle cx="60" cy="50" r="5" fill="{accent}" opacity="0.6"/>
    </svg>
    """

def _pattern_parallel_lines_diamond(accent):
    """战车 — 平行线+菱形"""
    return f"""
    <svg width="70" height="70" viewBox="0 0 100 100">
        <line x1="20" y1="30" x2="80" y2="30" stroke="{accent}" stroke-width="2"/>
        <line x1="20" y1="70" x2="80" y2="70" stroke="{accent}" stroke-width="2"/>
        <polygon points="50,10 80,50 50,90 20,50" fill="none" stroke="{accent}" stroke-width="2.5"/>
    </svg>
    """

def _pattern_interlocking_eight(accent):
    """力量 — 连环8字"""
    return f"""
    <svg width="60" height="80" viewBox="0 0 80 100">
        <circle cx="40" cy="28" r="20" fill="none" stroke="{accent}" stroke-width="2.5"/>
        <circle cx="40" cy="72" r="20" fill="none" stroke="{accent}" stroke-width="2.5"/>
        <circle cx="40" cy="50" r="8" fill="{accent}" opacity="0.5"/>
    </svg>
    """

def _pattern_single_circle_rays(accent):
    """隐者 — 单圆+放射线"""
    import math
    rays = ""
    for angle in range(0, 360, 30):
        rad = math.radians(angle)
        x = 50 + 35 * math.cos(rad)
        y = 50 + 35 * math.sin(rad)
        rays += f'<line x1="50" y1="50" x2="{x}" y2="{y}" stroke="{accent}" stroke-width="1.5" opacity="0.5"/>'
    return f"""
    <svg width="80" height="80" viewBox="0 0 100 100">
        {rays}
        <circle cx="50" cy="50" r="15" fill="{accent}" opacity="0.3"/>
        <circle cx="50" cy="50" r="15" fill="none" stroke="{accent}" stroke-width="2"/>
        <circle cx="50" cy="50" r="5" fill="{accent}"/>
    </svg>
    """

def _pattern_concentric_circles_spokes(accent):
    """命运之轮 — 同心圆+辐条"""
    import math
    spokes = ""
    for angle in [0, 90, 180, 270]:
        rad = math.radians(angle)
        x = 50 + 28 * math.cos(rad)
        y = 50 + 28 * math.sin(rad)
        spokes += f'<line x1="50" y1="50" x2="{x}" y2="{y}" stroke="{accent}" stroke-width="2"/>'
    return f"""
    <svg width="80" height="80" viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="32" fill="none" stroke="{accent}" stroke-width="2.5"/>
        <circle cx="50" cy="50" r="18" fill="none" stroke="{accent}" stroke-width="1.5"/>
        <circle cx="50" cy="50" r="8" fill="{accent}" opacity="0.4"/>
        {spokes}
    </svg>
    """

def _pattern_balanced_scales(accent):
    """正义 — 天平"""
    return f"""
    <svg width="80" height="70" viewBox="0 0 100 90">
        <line x1="50" y1="10" x2="50" y2="80" stroke="{accent}" stroke-width="2.5"/>
        <line x1="20" y1="30" x2="80" y2="30" stroke="{accent}" stroke-width="2"/>
        <circle cx="20" cy="45" r="12" fill="none" stroke="{accent}" stroke-width="2"/>
        <circle cx="80" cy="45" r="12" fill="none" stroke="{accent}" stroke-width="2"/>
        <line x1="50" y1="30" x2="20" y2="45" stroke="{accent}" stroke-width="1.5"/>
        <line x1="50" y1="30" x2="80" y2="45" stroke="{accent}" stroke-width="1.5"/>
    </svg>
    """

def _pattern_inverted_triangle(accent):
    """倒吊人 — 倒三角"""
    return f"""
    <svg width="60" height="70" viewBox="0 0 100 110">
        <polygon points="50,10 90,100 10,100" fill="none" stroke="{accent}" stroke-width="2.5"/>
        <line x1="50" y1="10" x2="50" y2="100" stroke="{accent}" stroke-width="1" opacity="0.5"/>
        <line x1="10" y1="55" x2="90" y2="55" stroke="{accent}" stroke-width="1" opacity="0.5"/>
    </svg>
    """

def _pattern_equal_armed_cross(accent):
    """死神 — 等臂十字"""
    return f"""
    <svg width="60" height="60" viewBox="0 0 100 100">
        <rect x="35" y="5" width="30" height="90" fill="{accent}" opacity="0.15" rx="5"/>
        <rect x="5" y="35" width="90" height="30" fill="{accent}" opacity="0.25" rx="5"/>
        <circle cx="50" cy="50" r="10" fill="none" stroke="{accent}" stroke-width="2"/>
        <circle cx="50" cy="50" r="4" fill="{accent}"/>
    </svg>
    """

def _pattern_two_triangles_tip_to_tip(accent):
    """节制 — 两三角尖对尖"""
    return f"""
    <svg width="70" height="80" viewBox="0 0 100 110">
        <polygon points="50,5 85,55 15,55" fill="none" stroke="{accent}" stroke-width="2.5"/>
        <polygon points="50,105 85,55 15,55" fill="none" stroke="{accent}" stroke-width="2.5"/>
        <circle cx="50" cy="55" r="5" fill="{accent}"/>
    </svg>
    """

def _pattern_inverted_pentagram(accent):
    """恶魔 — 倒五角星"""
    return f"""
    <svg width="70" height="70" viewBox="0 0 100 100">
        <polygon points="50,95 61,62 97,62 68,40 79,5 50,27 21,5 32,40 3,62 39,62"
                 fill="none" stroke="{accent}" stroke-width="2.5"/>
        <circle cx="50" cy="55" r="4" fill="{accent}"/>
    </svg>
    """

def _pattern_vertical_rectangle_lightning(accent):
    """高塔 — 竖矩形+闪电"""
    return f"""
    <svg width="50" height="80" viewBox="0 0 60 110">
        <rect x="10" y="10" width="40" height="90" fill="none" stroke="{accent}" stroke-width="2.5"/>
        <polyline points="35,20 20,55 32,55 22,95"
                  fill="none" stroke="{accent}" stroke-width="2" stroke-linejoin="round"/>
    </svg>
    """

def _pattern_seven_pointed_star(accent):
    """星星 — 七角星"""
    import math
    pts = []
    for i in range(7):
        angle = -90 + i * 360/7
        r = 32
        pts.append(f"{50 + r * math.cos(math.radians(angle)):.1f},{50 + r * math.sin(math.radians(angle)):.1f}")
    return f"""
    <svg width="80" height="80" viewBox="0 0 100 100">
        <polygon points="{' '.join(pts)}" fill="none" stroke="{accent}" stroke-width="2"/>
        <circle cx="50" cy="50" r="6" fill="{accent}" opacity="0.6"/>
    </svg>
    """

def _pattern_crescent_three_circles(accent):
    """月亮 — 新月+三同心弧"""
    return f"""
    <svg width="80" height="80" viewBox="0 0 100 100">
        <path d="M40,10 A35,35 0 1,1 40,90 A30,30 0 1,0 40,10"
              fill="{accent}" opacity="0.3"/>
        <circle cx="55" cy="50" r="38" fill="none" stroke="{accent}" stroke-width="1" opacity="0.4"/>
        <circle cx="55" cy="50" r="28" fill="none" stroke="{accent}" stroke-width="1" opacity="0.6"/>
        <circle cx="55" cy="50" r="18" fill="none" stroke="{accent}" stroke-width="1.5" opacity="0.8"/>
    </svg>
    """

def _pattern_central_circle_12_rays(accent):
    """太阳 — 中心圆+12射线"""
    import math
    rays = ""
    for i in range(12):
        angle = i * 30
        r1, r2 = 18, 35
        x1 = 50 + r1 * math.cos(math.radians(angle))
        y1 = 50 + r1 * math.sin(math.radians(angle))
        x2 = 50 + r2 * math.cos(math.radians(angle))
        y2 = 50 + r2 * math.sin(math.radians(angle))
        rays += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{accent}" stroke-width="2.5" stroke-linecap="round"/>'
    return f"""
    <svg width="80" height="80" viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="40" fill="{accent}" opacity="0.08"/>
        {rays}
        <circle cx="50" cy="50" r="16" fill="{accent}" opacity="0.2"/>
        <circle cx="50" cy="50" r="16" fill="none" stroke="{accent}" stroke-width="2"/>
        <circle cx="50" cy="50" r="6" fill="{accent}"/>
    </svg>
    """

def _pattern_three_horizontal_lines_arcs(accent):
    """审判 — 三横线+弧线"""
    return f"""
    <svg width="70" height="80" viewBox="0 0 90 110">
        <line x1="15" y1="40" x2="75" y2="40" stroke="{accent}" stroke-width="2"/>
        <line x1="15" y1="55" x2="75" y2="55" stroke="{accent}" stroke-width="2"/>
        <line x1="15" y1="70" x2="75" y2="70" stroke="{accent}" stroke-width="2"/>
        <path d="M20,40 Q45,10 70,40" fill="none" stroke="{accent}" stroke-width="2"/>
        <path d="M20,40 Q45,15 70,40" fill="none" stroke="{accent}" stroke-width="1" opacity="0.5"/>
    </svg>
    """

def _pattern_circle_square_circle(accent):
    """世界 — 方套圆套方"""
    return f"""
    <svg width="80" height="80" viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="38" fill="none" stroke="{accent}" stroke-width="2"/>
        <rect x="18" y="18" width="64" height="64" fill="none" stroke="{accent}" stroke-width="2"/>
        <circle cx="50" cy="50" r="15" fill="none" stroke="{accent}" stroke-width="2.5"/>
        <circle cx="50" cy="50" r="4" fill="{accent}"/>
    </svg>
    """

# 大阿尔卡纳图案映射表
MAJOR_PATTERN_FUNCTIONS = {
    "spiral": _pattern_spiral,
    "lemniscate": _pattern_lemniscate,
    "crescent_moon": _pattern_crescent_moon,
    "five_pointed_star": _pattern_five_pointed_star,
    "concentric_squares": _pattern_concentric_squares,
    "intersecting_triangles": _pattern_intersecting_triangles,
    "overlapping_circles": _pattern_overlapping_circles,
    "parallel_lines_diamond": _pattern_parallel_lines_diamond,
    "interlocking_eight": _pattern_interlocking_eight,
    "single_circle_rays": _pattern_single_circle_rays,
    "concentric_circles_spokes": _pattern_concentric_circles_spokes,
    "balanced_scales": _pattern_balanced_scales,
    "inverted_triangle": _pattern_inverted_triangle,
    "equal_armed_cross": _pattern_equal_armed_cross,
    "two_triangles_tip_to_tip": _pattern_two_triangles_tip_to_tip,
    "inverted_pentagram": _pattern_inverted_pentagram,
    "vertical_rectangle_lightning": _pattern_vertical_rectangle_lightning,
    "seven_pointed_star": _pattern_seven_pointed_star,
    "crescent_three_circles": _pattern_crescent_three_circles,
    "central_circle_12_rays": _pattern_central_circle_12_rays,
    "three_horizontal_lines_arcs": _pattern_three_horizontal_lines_arcs,
    "circle_square_circle": _pattern_circle_square_circle,
}

# ============================================================
# 小阿尔卡纳花色图案（数量图案）
# ============================================================

SUIT_SYMBOLS_SVG = {
    "triangle_up": lambda accent, size=10: f'<polygon points="0,-{size} {size},{size*0.7} -{size},{size*0.7}" fill="none" stroke="{accent}" stroke-width="1.5"/>',
    "overlapping_circles": lambda accent, size=10: f'<circle cx="0" cy="0" r="{size*0.7}" fill="none" stroke="{accent}" stroke-width="1.5"/>',
    "crossed_lines_diamond": lambda accent, size=10: f'<polygon points="0,-{size} {size},0 0,{size} -{size},0" fill="none" stroke="{accent}" stroke-width="1.5"/>',
    "nested_squares": lambda accent, size=10: f'<rect x="-{size*0.7}" y="-{size*0.7}" width="{size*1.4}" height="{size*1.4}" fill="none" stroke="{accent}" stroke-width="1.5" transform="rotate(45)"/>',
}

def _render_suit_symbols(geometric_pattern, accent, count=1):
    """渲染小阿尔卡纳花色符号"""
    sym_fn = SUIT_SYMBOLS_SVG.get(geometric_pattern)
    if not sym_fn:
        sym_fn = SUIT_SYMBOLS_SVG["triangle_up"]

    # 根据数量排列符号
    if count == 1:
        positions = [(0, 0)]
    elif count == 2:
        positions = [(0, -20), (0, 20)]
    elif count == 3:
        positions = [(0, -25), (0, 0), (0, 25)]
    elif count == 4:
        positions = [(-18, -18), (18, -18), (-18, 18), (18, 18)]
    elif count == 5:
        positions = [(0, -30), (-22, -8), (22, -8), (-15, 22), (15, 22)]
    elif count == 6:
        positions = [(-15, -30), (15, -30), (-15, 0), (15, 0), (-15, 30), (15, 30)]
    elif count == 7:
        positions = [(0, -33), (-20, -15), (20, -15), (-25, 8), (25, 8), (-15, 30), (15, 30)]
    elif count == 8:
        positions = [(-18, -33), (18, -33), (-18, -11), (18, -11), (-18, 11), (18, 11), (-18, 33), (18, 33)]
    elif count == 9:
        positions = [(0, -35), (-22, -18), (22, -18), (0, -5), (-22, 10), (22, 10), (-18, 28), (0, 15), (18, 28)]
    elif count == 10:
        positions = [(-15, -35), (15, -35), (-22, -15), (0, -20), (22, -15),
                     (-22, 5), (0, 0), (22, 5), (-15, 28), (15, 28)]
    else:
        positions = [(0, 0)]

    symbols_svg = ""
    for x, y in positions:
        symbols_svg += f'<g transform="translate({x+50},{y+50})">{sym_fn(accent, 9)}</g>'

    return f'<svg width="100" height="100" viewBox="0 0 100 100">{symbols_svg}</svg>'

# ============================================================
# 渲染函数
# ============================================================

def render_card(card: dict, upright: bool = True, face_up: bool = True) -> str:
    """
    渲染单张塔罗牌为HTML

    Args:
        card: 卡牌数据字典
        upright: True=正位, False=逆位
        face_up: True=正面朝上, False=卡背

    Returns:
        HTML字符串
    """
    if not face_up:
        return CARD_BACK_HTML

    colors = card["colors"]
    accent = colors["accent"]
    primary = colors["primary"]
    text_color = colors["text"]

    # 中心图案
    if card["arcana"] == "major":
        pattern_fn = MAJOR_PATTERN_FUNCTIONS.get(card["geometric_pattern"])
        if pattern_fn:
            pattern_html = pattern_fn(accent)
        else:
            pattern_html = _pattern_spiral(accent)  # fallback
    else:
        # 小阿尔卡纳：根据数字渲染对应数量的花色符号
        number = card.get("number")
        if number is None:
            # 宫廷牌：单个大符号
            pattern_html = _render_suit_symbols(card["geometric_pattern"], accent, count=1)
        else:
            pattern_html = _render_suit_symbols(card["geometric_pattern"], accent, count=number)

    # 牌面名称
    name = card["name_zh"]

    # 数字标识（大阿尔卡纳用罗马数字风格，小阿尔卡纳用数字）
    if card["arcana"] == "major":
        roman = ["0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
                 "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI"]
        num_label = roman[card["number"]] if card["number"] < len(roman) else str(card["number"])
    else:
        rank = card.get("rank", "")
        if rank == "ace":
            num_label = "A"
        elif rank == "page":
            num_label = "P"
        elif rank == "knight":
            num_label = "N"
        elif rank == "queen":
            num_label = "Q"
        elif rank == "king":
            num_label = "K"
        elif card.get("number"):
            num_label = str(card["number"])
        else:
            num_label = ""

    # 花色符号
    suit_icons = {"wands": "🪄", "cups": "🏆", "swords": "⚔", "pentacles": "🪙"}
    suit_icon = suit_icons.get(card.get("suit", ""), "")

    reversed_class = "" if upright else " reversed"

    return f"""
    <div class="tarot-card{reversed_class}" style="background:{primary}; color:{text_color}; border: 2px solid {colors['border']};">
        <div class="card-border" style="border-color:{accent};"></div>
        <span class="card-number" style="color:{accent};">{num_label}</span>
        {f'<span class="card-suit-symbol">{suit_icon}</span>' if suit_icon else ''}
        <div class="pattern-layer">{pattern_html}</div>
        <span class="card-name" style="color:{text_color};">{name}</span>
    </div>
    """


def get_card_style_tag() -> str:
    """返回完整的 <style> 标签，包含所有卡牌CSS"""
    return f"<style>{BASE_CARD_CSS}\n{CARD_BACK_CSS}</style>"


def render_spread_html(drawn_cards: list, spread_def: dict, focus_index: int = 0) -> str:
    """
    渲染整个牌阵的HTML

    Args:
        drawn_cards: [{card, position_id, position_name, upright, revealed}, ...]
        spread_def: SPREADS字典中的牌阵定义
        focus_index: 当前聚焦的牌索引（用于高亮）

    Returns:
        完整的牌阵HTML字符串
    """
    style = get_card_style_tag()

    cards_html = ""
    for i, dc in enumerate(drawn_cards):
        pos = spread_def["positions"][i]
        card = dc["card"]
        upright = dc.get("upright", True)
        revealed = dc.get("revealed", False)

        # 位置样式
        left_pct = pos["x"] * 100
        top_pct = pos["y"] * 100
        rotation = pos.get("rotation", 0)
        overlay = pos.get("overlay", False)

        z_index = 10 if overlay else 1
        highlight = "box-shadow: 0 0 20px rgba(255,215,0,0.8);" if i == focus_index else ""
        rot_style = f"transform: rotate({rotation}deg);" if rotation else ""

        card_html = render_card(card, upright=upright, face_up=revealed)

        cards_html += f"""
        <div style="position:absolute; left:{left_pct}%; top:{top_pct}%;
                    transform:translate(-50%,-50%) {'' if not rotation else f'rotate({rotation}deg)'};
                    z-index:{z_index}; {highlight} {rot_style}">
            {card_html}
        </div>
        """

    # 位置标签
    labels_html = ""
    for i, pos in enumerate(spread_def["positions"]):
        if pos.get("overlay"):
            continue
        label_top = pos["y"] * 100 + 16
        labels_html += f"""
        <div style="position:absolute; left:{pos['x']*100}%; top:{label_top}%;
                    transform:translate(-50%,0); text-align:center; font-size:11px;
                    color:#888; font-family:'Noto Serif SC',serif;">
            {pos['name_zh']}
        </div>
        """

    return f"""
    {style}
    <div style="position:relative; width:100%; min-height:500px;
                background:linear-gradient(180deg, #0a0a0f, #1a1a2e);
                border-radius:16px; padding:20px; overflow:visible;">
        {cards_html}
        {labels_html}
    </div>
    """


def render_shuffle_animation(cards_count: int = 10) -> str:
    """洗牌动画HTML"""
    style = get_card_style_tag()
    anim_cards = ""
    for i in range(cards_count):
        delay = i * 0.1
        offset_x = (i - cards_count / 2) * 15
        anim_cards += f"""
        <div class="shuffle-card" style="animation-delay:{delay}s; left:{50+offset_x}%;">
            {CARD_BACK_HTML}
        </div>
        """

    return f"""
    {style}
    <style>
    .shuffle-container {{
        position: relative; width: 100%; height: 300px;
        display: flex; align-items: center; justify-content: center;
    }}
    .shuffle-card {{
        position: absolute;
        animation: shuffleFly 1.2s ease-in-out infinite;
    }}
    @keyframes shuffleFly {{
        0%   {{ transform: translate(-50%, -50%) translateX(-80px) rotate(-10deg); opacity: 0.3; }}
        25%  {{ transform: translate(-50%, -50%) translateX(0px) rotate(0deg); opacity: 1; }}
        50%  {{ transform: translate(-50%, -50%) translateX(80px) rotate(10deg); opacity: 0.3; }}
        75%  {{ transform: translate(-50%, -50%) translateX(0px) rotate(0deg); opacity: 1; }}
        100% {{ transform: translate(-50%, -50%) translateX(-80px) rotate(-10deg); opacity: 0.3; }}
    }}
    </style>
    <div class="shuffle-container">
        {anim_cards}
    </div>
    <div style="text-align:center;color:#c9a84c;font-family:'Noto Serif SC',serif;margin-top:10px;">
        ✋ 张开手掌继续洗牌 · ✊ 握拳停止
    </div>
    """
