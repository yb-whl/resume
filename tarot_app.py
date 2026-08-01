"""
🔮 手势交互式塔罗牌占卜系统
技术栈：Streamlit + MediaPipe Hands + streamlit-webrtc + DeepSeek AI
全屏沉浸式 · 隐藏摄像头 · 仅手势感知
"""
import streamlit as st
from openai import OpenAI
import os
import time
import queue
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# 页面配置 — 全屏，隐藏侧边栏
# ============================================================
st.set_page_config(
    page_title="🔮 手势塔罗牌占卜",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================
# 全局暗黑主题 CSS
# ============================================================
DARK_THEME_CSS = """
<style>
/* 全局背景与字体 */
.stApp {
    background: linear-gradient(180deg, #0a0a12 0%, #111122 40%, #0d0d1a 100%);
}
.stApp header {
    background: transparent !important;
}
.main .block-container {
    padding-top: 1rem;
    max-width: 100% !important;
}

/* 隐藏Streamlit默认元素 */
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}
.stDeployButton, footer, #MainMenu {
    display: none !important;
}

/* 隐藏摄像头 iframe — 只感知识别，不显示画面 */
iframe[title="streamlit_webrtc_streamer"] {
    width: 1px !important;
    height: 1px !important;
    opacity: 0 !important;
    position: absolute !important;
    pointer-events: none !important;
    border: none !important;
}

/* 标题样式 */
.tarot-title {
    text-align: center;
    font-size: 2.8rem;
    font-family: 'Georgia', 'Noto Serif SC', serif;
    background: linear-gradient(135deg, #c9a84c, #f0d78c, #c9a84c);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0;
    letter-spacing: 4px;
}
.tarot-subtitle {
    text-align: center;
    color: #8888aa;
    font-size: 0.9rem;
    margin-bottom: 1.5rem;
    letter-spacing: 2px;
}

/* 卡片容器 */
.card-stage {
    background: radial-gradient(ellipse at center, #1a1a2e 0%, #0a0a12 70%);
    border-radius: 20px;
    padding: 30px 20px;
    margin: 10px 0;
    min-height: 400px;
    position: relative;
    overflow: visible;
}

/* 状态指示器 */
.state-badge {
    display: inline-block;
    padding: 6px 20px;
    border-radius: 20px;
    font-size: 0.85rem;
    letter-spacing: 2px;
    background: rgba(201, 168, 76, 0.15);
    border: 1px solid rgba(201, 168, 76, 0.3);
    color: #c9a84c;
}

/* 按钮样式覆写 */
.stButton > button {
    font-family: 'Georgia', 'Noto Serif SC', serif;
    letter-spacing: 1px;
    border-radius: 12px;
    transition: all 0.3s ease;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 15px rgba(201, 168, 76, 0.3);
}

/* 文字输入样式 */
.stTextArea textarea {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(201, 168, 76, 0.3) !important;
    border-radius: 12px !important;
    color: #ddd !important;
    font-family: 'Georgia', 'Noto Serif SC', serif !important;
}

/* 选择框样式 */
.stSelectbox > div > div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(201, 168, 76, 0.3) !important;
    border-radius: 12px !important;
}

/* 手势提示浮动条 */
.gesture-hint {
    text-align: center;
    padding: 12px;
    color: #8888aa;
    font-size: 0.9rem;
    letter-spacing: 1px;
}

/* 解释区域 */
.interpretation-box {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(201, 168, 76, 0.2);
    border-radius: 16px;
    padding: 30px;
    color: #d0d0d0;
    font-family: 'Georgia', 'Noto Serif SC', serif;
    line-height: 1.8;
    max-width: 900px;
    margin: 0 auto;
}
.interpretation-box h2, .interpretation-box h3 {
    color: #c9a84c;
}
.interpretation-box strong {
    color: #f0d78c;
}
</style>
"""

# ---- 注入全局 CSS ----
st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)

# ============================================================
# 初始化
# ============================================================
from tarot.cards_data import get_full_deck, shuffle_deck
from tarot.card_renderer import (
    render_card, render_spread_html, render_shuffle_animation
)
from tarot.spreads import SPREADS, get_spread_list
from tarot.state_machine import State, TarotStateMachine
from tarot.gesture_processor import (
    GestureEvent, WebRTCGestureProcessor, WEBCAM_AVAILABLE
)
from tarot.ai_interpreter import stream_interpretation

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

# ============================================================
# Session State 初始化
# ============================================================
if "tarot" not in st.session_state:
    st.session_state.tarot = {
        "state": State.IDLE.value,
        "spread_type": "three_card",
        "user_question": "",
        "deck": [],
        "drawn_cards": [],
        "draw_index": 0,
        "focus_index": 0,
        "interpretation": "",
        "total_cards": 0,
    }

if "tarot_sm" not in st.session_state:
    st.session_state.tarot_sm = TarotStateMachine()

if "gesture_queue" not in st.session_state:
    st.session_state.gesture_queue = queue.Queue()

# 摄像头设置持久化
if "mirror_cam" not in st.session_state:
    st.session_state.mirror_cam = True
if "use_webcam" not in st.session_state:
    st.session_state.use_webcam = True

T = st.session_state.tarot
SM = st.session_state.tarot_sm
GQ = st.session_state.gesture_queue


# ============================================================
# 辅助函数
# ============================================================
def process_gestures():
    """从队列中取出并处理手势"""
    events = []
    try:
        while True:
            gesture = GQ.get_nowait()
            events.append(gesture)
    except queue.Empty:
        pass
    return events


def handle_gesture_event(gesture: GestureEvent):
    """将手势事件映射为状态机事件"""
    current = SM.current_state

    event_map = {
        GestureEvent.OPEN_PALM: None,
        GestureEvent.FIST: "fist",
        GestureEvent.POINT: "point",
        GestureEvent.SWIPE_LEFT: "swipe_left",
        GestureEvent.SWIPE_RIGHT: "swipe_right",
    }

    event = event_map.get(gesture)
    if event is None:
        return False

    if event == "fist" and current == State.DRAWING:
        total = T.get("total_cards", 0)
        drawn = len(T.get("drawn_cards", []))
        if drawn >= total:
            event = "fist_complete"
        else:
            return False

    result = SM.transition(event, T)
    if result is not None:
        T["state"] = result.value
        return True
    return False


def get_current_state() -> State:
    state_str = T.get("state", State.IDLE.value)
    try:
        return State(state_str)
    except ValueError:
        return State.IDLE


def reset_all():
    """完全重置"""
    SM.state = State.IDLE
    T.update({
        "state": State.IDLE.value,
        "deck": [], "drawn_cards": [], "draw_index": 0,
        "focus_index": 0, "interpretation": "", "user_question": "",
        "total_cards": 0,
    })
    while True:
        try:
            GQ.get_nowait()
        except queue.Empty:
            break


# ============================================================
# 隐藏摄像头组件（仅手势感知，不显示画面）
# ============================================================
def inject_hidden_camera(key_suffix: str):
    """注入隐藏的摄像头处理器 — 安全包裹，失败不崩溃"""
    if not (st.session_state.use_webcam and WEBCAM_AVAILABLE):
        return False

    try:
        from streamlit_webrtc import webrtc_streamer, RTCConfiguration

        # 本地连接不需要 STUN，传空配置避免访问被墙服务器
        rtc_config = RTCConfiguration({"iceServers": []})

        webrtc_streamer(
            key=f"tarot-cam-{key_suffix}",
            video_processor_factory=lambda: WebRTCGestureProcessor(
                GQ, st.session_state.mirror_cam
            ),
            rtc_configuration=rtc_config,
            media_stream_constraints={"video": True, "audio": False},
            async_processing=True,
        )
        return True
    except Exception as e:
        st.warning(f"📷 摄像头启动失败：{e}")
        st.session_state.use_webcam = False
        return False


# ============================================================
# 页面标题
# ============================================================
st.markdown('<div class="tarot-title">🔮 塔 罗 牌 占 卜</div>', unsafe_allow_html=True)
st.markdown('<div class="tarot-subtitle">手势交互 · AI 深度解读</div>', unsafe_allow_html=True)

current_state = get_current_state()
spread_def = SPREADS[T["spread_type"]]

# ---- 牌阵选择器（紧凑顶栏） ----
if current_state == State.IDLE:
    spread_list = get_spread_list()
    spread_options = {s["name"]: s["key"] for s in spread_list}
    spread_names = list(spread_options.keys())

    c_spread, c_setting, c_empty = st.columns([1, 0.6, 3])
    with c_spread:
        selected_name = st.selectbox(
            "🎴 牌阵",
            options=spread_names,
            index=spread_names.index(
                [k for k, v in spread_options.items() if v == T.get("spread_type", "three_card")][0]
            ) if T.get("spread_type") in spread_options.values() else 1,
            key="spread_selector_top",
            label_visibility="collapsed"
        )
        T["spread_type"] = spread_options[selected_name]
    with c_setting:
        st.checkbox("📷 手势", value=st.session_state.use_webcam, key="use_webcam")
else:
    # 非IDLE状态显示当前牌阵+状态
    state_labels = {
        State.IDLE: "等待开始",
        State.QUESTION: "输入问题",
        State.SHUFFLING: "洗牌中",
        State.DRAWING: "抽牌中",
        State.REVEALING: "翻牌展示",
        State.INTERPRETING: "AI解读中",
    }
    c1, c2, c3 = st.columns([1, 1, 3])
    with c1:
        st.markdown(f'<span class="state-badge">{state_labels.get(current_state, "")}</span>',
                    unsafe_allow_html=True)
    with c2:
        st.caption(f"🎴 {spread_def['name_zh']} · {spread_def['card_count']}张牌")

# ============================================================
# 状态：IDLE — 欢迎页
# ============================================================
if current_state == State.IDLE:
    # 牌阵预览
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown(f"""
        <div style="text-align:center; color:#8888aa; margin: 20px 0;">
            <p style="font-size:1.2rem;">{spread_def['name_zh']}</p>
            <p style="font-size:0.9rem;">{spread_def['description']} · {spread_def['card_count']}张牌</p>
        </div>
        """, unsafe_allow_html=True)

        # 空牌阵预览
        empty_positions = []
        for pos in spread_def["positions"]:
            if pos.get("overlay"):
                continue
            empty_positions.append(f"""
            <div style="position:absolute; left:{pos['x']*100}%; top:{pos['y']*100}%;
                        transform:translate(-50%,-50%); width:100px; height:150px;
                        border:1.5px dashed rgba(201,168,76,0.3); border-radius:8px;
                        display:flex; align-items:center; justify-content:center;
                        color:rgba(201,168,76,0.5); font-size:11px;">
                {pos['name_zh']}
            </div>
            """)

        preview_html = f"""
        <div style="position:relative; width:100%; height:380px;
                    background:radial-gradient(ellipse at center, #1a1a2e40, #0a0a1220);
                    border-radius:20px;">
            {''.join(empty_positions)}
        </div>
        """
        st.components.v1.html(preview_html, height=390)

        # 快速开始
        if st.button("✨ 开始占卜", type="primary", use_container_width=True):
            SM.transition("start", T)
            T["state"] = State.QUESTION.value
            st.rerun()

    # 手势说明
    st.markdown("""
    <div class="gesture-hint">
        ✋ <b>张手</b>洗牌 &nbsp;·&nbsp;
        ☝️ <b>食指</b>抽牌 &nbsp;·&nbsp;
        ✊ <b>握拳</b>确认 &nbsp;·&nbsp;
        👈👉 <b>滑动</b>浏览
    </div>
    """, unsafe_allow_html=True)

# ============================================================
# 状态：QUESTION — 输入问题
# ============================================================
elif current_state == State.QUESTION:
    col1, col2, col3 = st.columns([0.8, 1.4, 0.8])
    with col2:
        st.markdown("""
        <div style="text-align:center; margin-bottom:15px;">
            <p style="color:#c9a84c; font-size:1.3rem; letter-spacing:2px;">💭 你想探索什么？</p>
            <p style="color:#8888aa; font-size:0.85rem;">静心片刻，将问题写在下方</p>
        </div>
        """, unsafe_allow_html=True)

        question = st.text_area(
            "问题",
            value=T.get("user_question", ""),
            placeholder="例如：我的职业方向在哪里？这段关系会如何发展？当下的我应该如何选择？...",
            height=120,
            label_visibility="collapsed"
        )

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("← 返回", use_container_width=True):
                SM.transition("back", T)
                T["state"] = State.IDLE.value
                st.rerun()
        with col_b:
            if st.button("确认，开始洗牌 →", type="primary", use_container_width=True):
                if question.strip():
                    T["user_question"] = question
                    SM.transition("confirm", T)
                    T["state"] = State.SHUFFLING.value
                    st.rerun()
                else:
                    st.warning("请输入你的问题")

# ============================================================
# 状态：SHUFFLING — 洗牌
# ============================================================
elif current_state == State.SHUFFLING:
    # 隐藏摄像头
    inject_hidden_camera("shuffle")

    st.markdown(f"""
    <div style="text-align:center; margin:10px 0;">
        <p style="color:#c9a84c; font-size:1.1rem;">🔄 宇宙正在洗牌...</p>
        <p style="color:#8888aa; font-size:0.85rem;">「{T.get('user_question', '')}」 — {spread_def['name_zh']}</p>
    </div>
    """, unsafe_allow_html=True)

    # 洗牌动画
    st.components.v1.html(render_shuffle_animation(10), height=280)

    # 手势提示
    st.markdown("""
    <div class="gesture-hint">
        ✋ <b>张开手掌</b> — 继续洗牌 &nbsp;&nbsp;&nbsp;
        ✊ <b>握拳</b> — 停止洗牌，开始抽牌
    </div>
    """, unsafe_allow_html=True)

    # 降级按钮
    if not st.session_state.use_webcam:
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("✊ 停止洗牌，开始抽牌", use_container_width=True, type="primary"):
                SM.transition("fist", T)
                T["state"] = State.DRAWING.value
                st.rerun()

    # 手势处理
    gestures = process_gestures()
    for g in gestures:
        if handle_gesture_event(g):
            st.rerun()

    # 轮询手势（仅在摄像头启用时）
    if st.session_state.use_webcam:
        time.sleep(0.8)
        st.rerun()

# ============================================================
# 状态：DRAWING — 抽牌
# ============================================================
elif current_state == State.DRAWING:
    inject_hidden_camera("draw")

    drawn_count = len(T.get("drawn_cards", []))
    total_count = T.get("total_cards", 0)

    st.markdown(f"""
    <div style="text-align:center; margin:10px 0;">
        <p style="color:#c9a84c; font-size:1.1rem;">🎴 抽牌中 · {drawn_count}/{total_count}</p>
        <p style="color:#8888aa; font-size:0.85rem;">「{T.get('user_question', '')}」</p>
    </div>
    """, unsafe_allow_html=True)

    # 已抽牌 + 空位展示
    positions = spread_def["positions"]
    cards_elements = ""

    for i, pos in enumerate(positions):
        left_pct = pos["x"] * 100
        top_pct = pos["y"] * 100
        rotation = pos.get("rotation", 0)

        if pos.get("overlay"):
            continue  # 凯尔特十字的横交牌叠在位置1上

        if i < drawn_count:
            # 已抽牌 — 面朝下
            dc = T["drawn_cards"][i]
            card_html = render_card(dc["card"], face_up=False)
            pos_label = f'<div style="font-size:10px;color:#888;margin-top:4px;">{pos["name_zh"]}</div>'
        else:
            # 空位
            is_next = (i == drawn_count)
            border_style = "border:2px dashed rgba(201,168,76,0.6); box-shadow: 0 0 20px rgba(201,168,76,0.2);" if is_next else "border:1.5px dashed rgba(255,255,255,0.15);"
            card_html = f"""
            <div style="width:120px; height:190px; {border_style} border-radius:10px;
                        display:flex; align-items:center; justify-content:center;
                        color:{'rgba(201,168,76,0.7)' if is_next else 'rgba(255,255,255,0.25)'};
                        font-size:{'14px' if is_next else '11px'};
                        background:{'rgba(201,168,76,0.05)' if is_next else 'transparent'};">
                {pos["name_zh"]}
            </div>
            """
            pos_label = ""

        cards_elements += f"""
        <div style="position:absolute; left:{left_pct}%; top:{top_pct}%;
                    transform:translate(-50%,-50%) rotate({rotation}deg);
                    text-align:center;">
            {card_html}
            {pos_label}
        </div>
        """

    draw_stage_html = f"""
    <div style="position:relative; width:100%; min-height:380px;
                background:radial-gradient(ellipse at center, #1a1a2e40, #0a0a1220);
                border-radius:20px;">
        {cards_elements}
    </div>
    """
    st.components.v1.html(draw_stage_html, height=420)

    # 手势提示
    remaining = total_count - drawn_count
    if remaining > 0:
        st.markdown(f"""
        <div class="gesture-hint">
            ☝️ <b>伸出食指</b> — 抽第 {drawn_count+1} 张牌（{positions[drawn_count]['name_zh']}）&nbsp;&nbsp;
            <span style="color:#666;">还剩 {remaining} 张</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="gesture-hint">
            ✅ 全部抽完！✊ <b>握拳</b> — 翻开所有牌
        </div>
        """, unsafe_allow_html=True)

    # 降级按钮
    if not st.session_state.use_webcam:
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("☝️ 抽一张牌", use_container_width=True, disabled=(remaining == 0)):
                handle_gesture_event(GestureEvent.POINT)
                st.rerun()
        with col3:
            if st.button("✊ 翻牌", use_container_width=True, type="primary", disabled=(remaining > 0)):
                handle_gesture_event(GestureEvent.FIST)
                st.rerun()

    # 自动检查是否全部抽完
    if remaining == 0:
        # 自动跳转到翻牌
        SM.transition("fist", T)
        T["state"] = State.REVEALING.value
        st.rerun()

    gestures = process_gestures()
    for g in gestures:
        if handle_gesture_event(g):
            st.rerun()

    # 轮询手势
    if st.session_state.use_webcam:
        time.sleep(0.8)
        st.rerun()

# ============================================================
# 状态：REVEALING — 翻牌展示
# ============================================================
elif current_state == State.REVEALING:
    drawn_cards = T.get("drawn_cards", [])
    focus_idx = T.get("focus_index", 0)

    # 全宽牌阵展示
    spread_html = render_spread_html(drawn_cards, spread_def, focus_idx)
    st.components.v1.html(spread_html, height=520)

    # 聚焦牌详情
    if 0 <= focus_idx < len(drawn_cards):
        dc = drawn_cards[focus_idx]
        card = dc["card"]
        orientation = "正位 ↑" if dc.get("upright", True) else "逆位 ↓"

        col_info, col_actions = st.columns([2.5, 1])

        with col_info:
            st.markdown(f"""
            <div style="color:#d0d0d0; padding:15px;">
                <h3 style="color:#c9a84c; margin-bottom:5px;">
                    {dc['position_name']}：{card['name_zh']}
                    <span style="font-size:0.8rem; color:#8888aa;">{orientation}</span>
                </h3>
                <p style="color:#8888aa; margin:8px 0;">
                    {' · '.join(card['keywords_zh'])}
                </p>
                <p style="line-height:1.7;">
                    {card['meaning_upright_zh'] if dc.get('upright', True) else card['meaning_reversed_zh']}
                </p>
            </div>
            """, unsafe_allow_html=True)

        with col_actions:
            st.markdown('<p style="color:#8888aa; text-align:center;">👈👉 滑动浏览</p>',
                        unsafe_allow_html=True)

            col_prev, col_next = st.columns(2)
            with col_prev:
                st.button("👈", key="btn_prev", use_container_width=True,
                          on_click=lambda: T.update({"focus_index": max(0, T.get("focus_index", 0) - 1)}))
            with col_next:
                st.button("👉", key="btn_next", use_container_width=True,
                          on_click=lambda: T.update({"focus_index": min(len(drawn_cards) - 1, T.get("focus_index", 0) + 1)}))

            st.markdown('<br>', unsafe_allow_html=True)
            if st.button("🔮 开始 AI 解读", type="primary", use_container_width=True, key="btn_interpret"):
                SM.transition("fist", T)
                T["state"] = State.INTERPRETING.value
                st.rerun()

    # 手势处理
    gestures = process_gestures()
    for g in gestures:
        if handle_gesture_event(g):
            st.rerun()

    # REVEALING 状态轮询滑动手势+握拳
    if st.session_state.use_webcam:
        time.sleep(0.8)
        st.rerun()

# ============================================================
# 状态：INTERPRETING — AI流式解读
# ============================================================
elif current_state == State.INTERPRETING:
    drawn_cards = T.get("drawn_cards", [])

    st.markdown("""
    <div style="text-align:center; margin:10px 0;">
        <p style="color:#c9a84c; font-size:1.2rem;">🔮 AI 深度解读中...</p>
    </div>
    """, unsafe_allow_html=True)

    # 牌阵缩略
    with st.expander("📜 查看牌阵", expanded=False):
        spread_html = render_spread_html(drawn_cards, spread_def)
        st.components.v1.html(spread_html, height=420)

    # 流式AI解读
    if not T.get("interpretation"):
        placeholder = st.empty()
        full_response = ""

        try:
            stream = stream_interpretation(
                spread_name=spread_def["name_zh"],
                spread_description=spread_def["description"],
                user_question=T.get("user_question", "未提出具体问题"),
                drawn_cards=drawn_cards,
            )

            for chunk in stream:
                full_response += chunk
                placeholder.markdown(
                    f'<div class="interpretation-box">{full_response}</div>',
                    unsafe_allow_html=True
                )

            T["interpretation"] = full_response

        except Exception as e:
            placeholder.error(f"解读请求失败：{str(e)}\n请检查网络连接和API Key配置。")
            T["interpretation"] = f"[错误] {str(e)}"
    else:
        st.markdown(
            f'<div class="interpretation-box">{T["interpretation"]}</div>',
            unsafe_allow_html=True
        )

    # 底部操作
    st.divider()
    col1, col2, col3, col4 = st.columns([1, 1, 1, 2])
    with col1:
        if st.button("🔄 再来一次", use_container_width=True, type="primary"):
            reset_all()
            st.rerun()
    with col2:
        if T.get("interpretation") and not T["interpretation"].startswith("[错误]"):
            content = f"# 塔罗牌占卜解读\n\n**牌阵：** {spread_def['name_zh']}\n**问题：** {T.get('user_question', '')}\n\n## 抽牌结果\n\n"
            for dc in drawn_cards:
                card = dc["card"]
                ori = "正位" if dc.get("upright", True) else "逆位"
                content += f"**{dc['position_name']}：** {card['name_zh']}（{ori}）\n"
                content += f"> {card['meaning_upright_zh'] if dc.get('upright', True) else card['meaning_reversed_zh']}\n\n"
            content += f"\n## AI解读\n\n{T['interpretation']}\n\n---\n🤖 手势塔罗牌占卜系统 · DeepSeek AI"

            st.download_button(
                "💾 下载", content,
                file_name=f"tarot_{time.strftime('%Y%m%d_%H%M%S')}.md",
                mime="text/markdown", use_container_width=True
            )
    with col3:
        if st.button("⚙️ 设置", use_container_width=True):
            st.session_state.show_settings = not st.session_state.get("show_settings", False)

    # 隐藏的设置面板
    if st.session_state.get("show_settings", False):
        with st.expander("", expanded=True):
            st.checkbox("镜像摄像头", value=st.session_state.mirror_cam, key="mirror_cam")
            if st.button("关闭设置"):
                st.session_state.show_settings = False
                st.rerun()

# ============================================================
# 页脚
# ============================================================
st.markdown("""
<div style="text-align:center; color:#444466; font-size:0.75rem; margin-top:30px; padding:10px;">
    🔮 手势塔罗牌占卜系统 &nbsp;|&nbsp; MediaPipe + Streamlit + DeepSeek AI &nbsp;|&nbsp; 自由意志至上
</div>
""", unsafe_allow_html=True)
