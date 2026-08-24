# config.py
# 配置参数

# Pygame 窗口
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
ROBOT_RADIUS = 20
MOVE_STEP = 5
FRAME_INTERVAL = 5  # 每5帧识别一次

# 手势识别阈值
FINGER_EXTEND_THRESHOLD = 0.05
THUMB_EXTEND_THRESHOLD = 0.08
DX_THRESHOLD = 0.05
VISIBLE_THRESHOLD = 0.01

# 大拇指专用阈值 
THUMB_STRAIGHT_ANGLE_THRESHOLD = 30  # 角度小于此值视为伸直（竖大拇指）

# 是否开启调试打印（识别时在终端输出详细信息）
DEBUG_THUMB = False  # 调试完后改为 False

# 防抖动：连续识别多少次才更新手势
CONFIRM_THRESHOLD = 2  # 值越大越稳定，但响应延迟越大

# 颜色 (RGB)
COLORS = {
    "FORWARD": (0, 255, 0),
    "BACKWARD": (255, 0, 255),
    "STOP": (255, 50, 50),
    "LEFT": (255, 200, 0),
    "RIGHT": (0, 200, 255),
    "UNKNOWN": (150, 150, 150)
}

# MediaPipe 关键点索引
WRIST = 0
INDEX_TIP = 8
INDEX_MCP = 5
MIDDLE_TIP = 12
MIDDLE_MCP = 9
RING_TIP = 16
RING_MCP = 13
PINKY_TIP = 20
PINKY_MCP = 17
THUMB_TIP = 4
THUMB_MCP = 2
# THUMB_IP = 3  # 可选：显式定义，方便阅读