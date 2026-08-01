"""
手势识别处理器 — MediaPipe Hands + 手势分类 + 去抖动
通过 streamlit-webrtc 的 VideoProcessorBase 处理实时视频帧
"""

import queue
import time
import threading
from collections import deque
from enum import Enum

import numpy as np

# ============================================================
# 手势事件定义
# ============================================================

class GestureEvent(Enum):
    OPEN_PALM = "open_palm"       # 张手 — 洗牌
    POINT = "point"               # 食指伸出 — 抽牌
    FIST = "fist"                 # 握拳 — 确认
    SWIPE_LEFT = "swipe_left"     # 左滑 — 上张牌
    SWIPE_RIGHT = "swipe_right"   # 右滑 — 下张牌
    NONE = "none"                 # 无手势

# ============================================================
# 去抖动/手势稳定配置
# ============================================================

DEBOUNCE_FRAMES = {
    GestureEvent.OPEN_PALM: 10,    # ~0.3s @30fps
    GestureEvent.POINT: 15,        # ~0.5s
    GestureEvent.FIST: 15,         # ~0.5s
}

SWIPE_VELOCITY_THRESHOLD = 0.12   # 手腕x坐标在500ms内变化的阈值
SWIPE_TIME_WINDOW = 0.5            # 秒

# ============================================================
# 手势分类器
# ============================================================

class GestureClassifier:
    """
    基于 MediaPipe Hand Landmarks 的手势分类器

    MediaPipe Hand Landmarks 索引:
        WRIST=0
        THUMB_CMC=1, THUMB_MCP=2, THUMB_IP=3, THUMB_TIP=4
        INDEX_MCP=5, INDEX_PIP=6, INDEX_TIP=8
        MIDDLE_MCP=9, MIDDLE_PIP=10, MIDDLE_TIP=12
        RING_MCP=13, RING_PIP=14, RING_TIP=16
        PINKY_MCP=17, PINKY_PIP=18, PINKY_TIP=20
    """

    # 指尖与对应PIP关节的索引
    FINGER_TIPS = {
        "thumb":  (4, 3),    # (TIP, IP) — 拇指用IP而非PIP
        "index":  (8, 6),    # (TIP, PIP)
        "middle": (12, 10),
        "ring":   (16, 14),
        "pinky":  (20, 18),
    }

    # 指尖与对应MCP关节的索引（用于握拳检测）
    FINGER_MCP = {
        "thumb":  (4, 2),
        "index":  (8, 5),
        "middle": (12, 9),
        "ring":   (16, 13),
        "pinky":  (20, 17),
    }

    def __init__(self, mirror_camera: bool = True):
        """
        Args:
            mirror_camera: 是否镜像摄像头（前置摄像头通常镜像）
        """
        self.mirror_camera = mirror_camera

    def classify(self, hand_landmarks) -> GestureEvent:
        """
        根据手部关键点分类手势

        Args:
            hand_landmarks: MediaPipe NormalizedLandmarkList

        Returns:
            识别到的手势事件
        """
        if hand_landmarks is None:
            return GestureEvent.NONE

        lm = hand_landmarks.landmark

        # 检查每根手指是否伸展（指尖y小于PIP关节y = 指尖在上方 = 手指伸直）
        extended = {}
        for name, (tip_idx, pip_idx) in self.FINGER_TIPS.items():
            tip = lm[tip_idx]
            pip = lm[pip_idx]
            # 指尖y坐标小于PIP关节y坐标 = 手指伸直（在图像中y向下）
            extended[name] = tip.y < pip.y

        # 检查每根手指是否明显弯曲（指尖低于MCP关节）
        curled = {}
        for name, (tip_idx, mcp_idx) in self.FINGER_MCP.items():
            tip = lm[tip_idx]
            mcp = lm[mcp_idx]
            curled[name] = tip.y > mcp.y

        extended_count = sum(1 for v in extended.values() if v)
        curled_count = sum(1 for v in curled.values() if v)

        # --- 手势判断 ---

        # 握拳：所有5指指尖低于MCP
        if curled_count >= 5:
            return GestureEvent.FIST

        # 张手：>=4指伸展
        if extended_count >= 4:
            return GestureEvent.OPEN_PALM

        # 食指伸出：只有食指伸展，其他不伸展
        if extended["index"] and not extended["middle"] and not extended["ring"] and not extended["pinky"]:
            return GestureEvent.POINT

        return GestureEvent.NONE


class SwipeDetector:
    """检测滑动手势（基于手腕横向速度）"""

    def __init__(self, threshold: float = SWIPE_VELOCITY_THRESHOLD,
                 time_window: float = SWIPE_TIME_WINDOW):
        self.threshold = threshold
        self.time_window = time_window
        self.wrist_history = deque()  # (timestamp, x_position)

    def update(self, wrist_x: float) -> GestureEvent:
        """
        根据手腕x坐标更新并检测滑动

        Args:
            wrist_x: 当前手腕x坐标 (0~1, MediaPipe归一化坐标)

        Returns:
            SWIPE_LEFT, SWIPE_RIGHT, 或 NONE
        """
        now = time.time()
        self.wrist_history.append((now, wrist_x))

        # 清理过期数据
        while self.wrist_history and now - self.wrist_history[0][0] > self.time_window:
            self.wrist_history.popleft()

        if len(self.wrist_history) < 2:
            return GestureEvent.NONE

        # 计算x坐标变化
        first_x = self.wrist_history[0][1]
        last_x = self.wrist_history[-1][1]
        delta = last_x - first_x

        if abs(delta) > self.threshold:
            # 清空历史，防止连续触发
            self.wrist_history.clear()
            if delta > 0:
                return GestureEvent.SWIPE_RIGHT
            else:
                return GestureEvent.SWIPE_LEFT

        return GestureEvent.NONE


class GestureStabilizer:
    """
    手势稳定器 — 去抖动 + 状态保持
    同一手势需连续稳定N帧才输出
    """

    def __init__(self):
        self.current_gesture: GestureEvent = GestureEvent.NONE
        self.stable_count: int = 0
        self.last_emitted: GestureEvent = GestureEvent.NONE

    def update(self, raw_gesture: GestureEvent) -> GestureEvent | None:
        """
        输入原始手势，返回稳定后的手势（仅在首次稳定时返回一次）

        Returns:
            稳定手势事件，或 None（不够稳定 / 已触发过）
        """
        if raw_gesture == self.current_gesture:
            self.stable_count += 1
        else:
            self.current_gesture = raw_gesture
            self.stable_count = 1

        # 获取该手势的去抖动帧数
        required = DEBOUNCE_FRAMES.get(raw_gesture, 0)

        if raw_gesture == GestureEvent.NONE:
            # 无手势时重置已发射状态，允许下个手势触发
            self.last_emitted = GestureEvent.NONE
            return None

        if self.stable_count >= required and self.last_emitted != raw_gesture:
            self.last_emitted = raw_gesture
            return raw_gesture

        return None

    def reset(self):
        """重置状态"""
        self.current_gesture = GestureEvent.NONE
        self.stable_count = 0
        self.last_emitted = GestureEvent.NONE


# ============================================================
# 视频处理器（streamlit-webrtc 集成）
# ============================================================

class GestureVideoProcessor:
    """
    视频帧处理器 — 与 streamlit-webrtc 的 VideoProcessorBase 接口兼容

    使用方法:
        webrtc_streamer(
            key="tarot-camera",
            video_processor_factory=lambda: processor,
            ...
        )
    """

    def __init__(self, gesture_queue: queue.Queue, mirror_camera: bool = True):
        self.gesture_queue = gesture_queue
        self.classifier = GestureClassifier(mirror_camera=mirror_camera)
        self.swipe_detector = SwipeDetector()
        self.stabilizer = GestureStabilizer()
        self.mirror_camera = mirror_camera

        # MediaPipe Hands — 延迟导入避免启动时的加载延迟
        self.hands = None
        self.mp_hands = None
        self.mp_drawing = None

    def _ensure_mediapipe(self):
        """延迟初始化 MediaPipe"""
        if self.hands is None:
            import mediapipe as mp
            self.mp_hands = mp.solutions.hands
            self.mp_drawing = mp.solutions.drawing_utils
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,           # 只检测一只手
                min_detection_confidence=0.7,
                min_tracking_confidence=0.6,
            )

    def process_frame(self, frame: np.ndarray) -> tuple[np.ndarray, GestureEvent | None]:
        """
        处理单帧图像

        Args:
            frame: BGR格式的numpy图像数组

        Returns:
            (annotated_frame, stable_gesture_or_None)
        """
        self._ensure_mediapipe()

        # 转为RGB
        rgb = frame[:, :, ::-1]  # BGR → RGB
        h, w = rgb.shape[:2]

        # MediaPipe处理
        results = self.hands.process(rgb)

        raw_gesture = GestureEvent.NONE
        wrist_x = None

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # 在手势帧上画关键点（可选，调试用）
                if self.mp_drawing:
                    self.mp_drawing.draw_landmarks(
                        frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS,
                        self.mp_drawing.DrawingSpec(color=(200, 180, 50), thickness=2, circle_radius=2),
                        self.mp_drawing.DrawingSpec(color=(150, 120, 200), thickness=2)
                    )

                # 手势分类
                raw_gesture = self.classifier.classify(hand_landmarks)

                # 获取手腕坐标（用于滑动检测）
                wrist = hand_landmarks.landmark[0]
                wrist_x = wrist.x

                # 在帧上绘制当前手势文字
                gesture_text = {
                    GestureEvent.OPEN_PALM: "OPEN PALM - Shuffle",
                    GestureEvent.POINT: "POINT - Draw Card",
                    GestureEvent.FIST: "FIST - Confirm",
                    GestureEvent.NONE: "",
                }.get(raw_gesture, "")
                if gesture_text:
                    cv2 = __import__('cv2')
                    cv2.putText(frame, gesture_text, (30, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                break  # 只处理第一只手

        # 滑动检测（仅在非其他手势时检测）
        swipe_event = GestureEvent.NONE
        if raw_gesture == GestureEvent.NONE and wrist_x is not None:
            swipe_event = self.swipe_detector.update(wrist_x)

        # 合并手势：滑动优先于NONE
        final_raw = raw_gesture if raw_gesture != GestureEvent.NONE else swipe_event

        # 去抖动
        stable = self.stabilizer.update(final_raw)

        return frame, stable

    def reset(self):
        """重置手势状态"""
        self.stabilizer.reset()
        self.swipe_detector.wrist_history.clear()


# ============================================================
# 流式WebRTC视频处理器包装
# ============================================================

try:
    from streamlit_webrtc import VideoProcessorBase

    class WebRTCGestureProcessor(VideoProcessorBase):
        """
        适配 streamlit-webrtc 的 VideoProcessorBase 接口
        在单独的线程中运行，通过队列将手势传给主线程
        """

        def __init__(self, gesture_queue: queue.Queue, mirror_camera: bool = True):
            super().__init__()
            self.processor = GestureVideoProcessor(gesture_queue, mirror_camera)
            self.frame_count = 0

        def recv(self, frame):
            """处理每一帧视频"""
            import av
            img = frame.to_ndarray(format="bgr24")

            annotated, gesture = self.processor.process_frame(img)

            if gesture is not None:
                # 将稳定手势放入队列
                try:
                    self.processor.gesture_queue.put_nowait(gesture)
                except queue.Full:
                    pass

            # 返回带标注的帧
            return av.VideoFrame.from_ndarray(annotated, format="bgr24")

    WEBCAM_AVAILABLE = True

except ImportError:
    WEBCAM_AVAILABLE = False
    WebRTCGestureProcessor = None
    print("⚠️ streamlit-webrtc 未安装。手势交互功能将不可用。")


# ============================================================
# 模拟手势处理器（无摄像头时的降级方案）
# ============================================================

class MockGestureProcessor:
    """
    模拟手势处理器 — 通过按钮点击模拟手势
    用于没有摄像头的环境
    """

    def __init__(self):
        self.gesture_queue = queue.Queue()

    def simulate(self, gesture: GestureEvent):
        """手动触发一个手势"""
        try:
            self.gesture_queue.put_nowait(gesture)
        except queue.Full:
            pass

    def reset(self):
        """清空队列"""
        while not self.gesture_queue.empty():
            try:
                self.gesture_queue.get_nowait()
            except queue.Empty:
                break
