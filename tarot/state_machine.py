"""
塔罗占卜状态机 — 管理占卜流程的状态转换和动作
"""

from enum import Enum
import random
from tarot.cards_data import get_full_deck, shuffle_deck
from tarot.spreads import get_spread


class State(Enum):
    IDLE = "idle"                   # 初始：选择牌阵
    QUESTION = "question"           # 输入问题
    SHUFFLING = "shuffling"         # 洗牌中（手势控制）
    DRAWING = "drawing"             # 抽牌中（手势控制）
    REVEALING = "revealing"         # 翻牌展示
    INTERPRETING = "interpreting"   # AI解读中


# ============================================================
# 状态转移表
# ============================================================

TRANSITIONS = {
    State.IDLE: {
        "start": State.QUESTION,
    },
    State.QUESTION: {
        "confirm": State.SHUFFLING,
        "back": State.IDLE,
    },
    State.SHUFFLING: {
        "fist": State.DRAWING,
    },
    State.DRAWING: {
        "point": State.DRAWING,         # 自循环：抽一张牌
        "fist_complete": State.REVEALING,  # 所有牌抽完
    },
    State.REVEALING: {
        "swipe_left": State.REVEALING,  # 自循环：切换焦点
        "swipe_right": State.REVEALING,
        "fist": State.INTERPRETING,
    },
    State.INTERPRETING: {
        "fist": State.IDLE,             # 结束，返回初始
    },
}

REVERSAL_PROBABILITY = 0.30  # 逆位概率30%


class TarotStateMachine:
    """
    塔罗占卜状态机

    每个状态转换可携带副作用（动作函数），修改 session_state
    """

    def __init__(self):
        self.state: State = State.IDLE

    @property
    def current_state(self) -> State:
        return self.state

    def transition(self, event: str, context: dict) -> State | None:
        """
        尝试执行状态转移

        Args:
            event: 事件名称 (start, confirm, back, fist, point, swipe_left, swipe_right, fist_complete)
            context: 状态上下文 (st.session_state.tarot 字典)

        Returns:
            新状态，如果转移无效则返回 None
        """
        valid_events = TRANSITIONS.get(self.state, {})

        if event not in valid_events:
            return None

        new_state = valid_events[event]

        # 对自循环（DRAWING→DRAWING, REVEALING→REVEALING），执行动作但不改状态
        if new_state == self.state:
            self._execute_action(event, context)
            return self.state

        # 状态转换
        old_state = self.state
        self.state = new_state

        # 执行进入新状态的动作
        self._execute_entry(old_state, new_state, event, context)

        return self.state

    def _execute_entry(self, old: State, new: State, event: str, context: dict):
        """执行进入新状态的入口动作"""
        if new == State.SHUFFLING:
            self._action_start_shuffle(context)
        elif new == State.DRAWING:
            self._action_start_draw(context)
        elif new == State.REVEALING:
            self._action_reveal(context)
        elif new == State.INTERPRETING:
            pass  # AI解读由主线程的stream_interpretation处理
        elif new == State.IDLE:
            self._action_reset(context)

    def _execute_action(self, event: str, context: dict):
        """执行状态自循环动作"""
        if event == "point" and self.state == State.DRAWING:
            self._action_draw_card(context)
        elif event == "swipe_left" and self.state == State.REVEALING:
            context["focus_index"] = max(0, context.get("focus_index", 0) - 1)
        elif event == "swipe_right" and self.state == State.REVEALING:
            max_idx = len(context.get("drawn_cards", [])) - 1
            context["focus_index"] = min(max_idx, context.get("focus_index", 0) + 1)

    # ============================================================
    # 动作函数
    # ============================================================

    def _action_start_shuffle(self, context: dict):
        """开始洗牌"""
        deck = get_full_deck()
        shuffled = shuffle_deck(deck)
        context["deck"] = shuffled
        context["drawn_cards"] = []
        context["draw_index"] = 0
        context["focus_index"] = 0
        context["interpretation"] = ""

    def _action_start_draw(self, context: dict):
        """开始抽牌"""
        context["draw_index"] = 0
        spread_def = get_spread(context.get("spread_type", "single"))
        context["total_cards"] = spread_def["card_count"]

    def _action_draw_card(self, context: dict):
        """抽一张牌"""
        deck = context.get("deck", [])
        draw_index = context.get("draw_index", 0)
        spread_type = context.get("spread_type", "single")
        spread_def = get_spread(spread_type)
        positions = spread_def["positions"]

        if draw_index >= len(positions):
            return

        # 从牌堆顶部抽一张（deck里存的是完整卡牌字典）
        if deck:
            card = deck.pop(0)
        else:
            return  # 牌堆已空

        # 30%概率逆位
        is_upright = random.random() > REVERSAL_PROBABILITY

        drawn = {
            "card": card,
            "position_id": positions[draw_index]["id"],
            "position_name": positions[draw_index]["name_zh"],
            "upright": is_upright,
            "revealed": False,  # 抽牌时面朝下
        }

        context["drawn_cards"].append(drawn)
        context["draw_index"] = draw_index + 1
        context["deck"] = deck

    def _action_reveal(self, context: dict):
        """翻牌 — 将所有牌设为面朝上"""
        for dc in context.get("drawn_cards", []):
            dc["revealed"] = True

    def _action_reset(self, context: dict):
        """重置所有状态"""
        context["state"] = State.IDLE.value
        context["deck"] = []
        context["drawn_cards"] = []
        context["draw_index"] = 0
        context["focus_index"] = 0
        context["interpretation"] = ""
        context["user_question"] = ""
