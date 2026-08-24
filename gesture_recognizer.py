# gesture_recognizer.py
# 手势识别模块

from config import (
    WRIST, INDEX_TIP, INDEX_MCP, MIDDLE_TIP, MIDDLE_MCP,
    RING_TIP, RING_MCP, PINKY_TIP, PINKY_MCP, THUMB_TIP, THUMB_MCP,
    FINGER_EXTEND_THRESHOLD, THUMB_EXTEND_THRESHOLD,
    DX_THRESHOLD, VISIBLE_THRESHOLD,
    THUMB_STRAIGHT_ANGLE_THRESHOLD, DEBUG_THUMB  # 新增导入
)
import math


def is_finger_visible(tip, mcp):
    """判断手指是否可见（未被遮挡）"""
    distance = ((tip.x - mcp.x)**2 + (tip.y - mcp.y)**2) ** 0.5
    return distance > VISIBLE_THRESHOLD


def is_finger_extended(tip, mcp, wrist, threshold):
    """判断手指是否伸展（通用手指）"""
    mcp_to_wrist = ((mcp.x - wrist.x)**2 + (mcp.y - wrist.y)**2) ** 0.5
    tip_to_wrist = ((tip.x - wrist.x)**2 + (tip.y - wrist.y)**2) ** 0.5
    return tip_to_wrist > mcp_to_wrist + threshold


def get_thumb_angle(landmarks):
    """
    计算大拇指的弯曲角度
    使用 MCP → IP → TIP 三点计算夹角
    返回值：角度（度），角度越小表示越直
    """
    thumb_mcp = landmarks[THUMB_MCP]  # 索引 2
    thumb_ip = landmarks[3]            # IP 关节（索引 3）
    thumb_tip = landmarks[THUMB_TIP]   # 索引 4
    
    # 向量 MCP → IP
    v1_x = thumb_ip.x - thumb_mcp.x
    v1_y = thumb_ip.y - thumb_mcp.y
    # 向量 IP → TIP
    v2_x = thumb_tip.x - thumb_ip.x
    v2_y = thumb_tip.y - thumb_ip.y
    
    dot = v1_x * v2_x + v1_y * v2_y
    len1 = math.sqrt(v1_x**2 + v1_y**2)
    len2 = math.sqrt(v2_x**2 + v2_y**2)
    
    if len1 < 0.001 or len2 < 0.001:
        return 90.0  # 无法计算时返回一个中间值
    
    cos_angle = max(-1.0, min(1.0, dot / (len1 * len2)))
    return math.degrees(math.acos(cos_angle))


def is_thumb_truly_extended(landmarks, debug=False):
    """
    专门判断大拇指是否真正伸展（竖大拇指）
    角度越小 = 越直 = 竖大拇指
    """
    wrist = landmarks[WRIST]
    thumb_tip = landmarks[THUMB_TIP]
    thumb_mcp = landmarks[THUMB_MCP]
    
    # ---- 第一步：原有的距离法（粗筛） ----
    mcp_to_wrist = ((thumb_mcp.x - wrist.x)**2 + (thumb_mcp.y - wrist.y)**2) ** 0.5
    tip_to_wrist = ((thumb_tip.x - wrist.x)**2 + (thumb_tip.y - wrist.y)**2) ** 0.5
    
    # 如果距离法都判定为不伸展，直接返回 False
    if tip_to_wrist <= mcp_to_wrist + THUMB_EXTEND_THRESHOLD:
        if debug:
            print(f"  [距离法] 不伸展: tip_to_wrist={tip_to_wrist:.4f}, mcp_to_wrist={mcp_to_wrist:.4f}")
        return False
    
    # ---- 第二步：计算弯曲角度 ----
    angle_deg = get_thumb_angle(landmarks)
    
    if debug:
        print(f"  [角度法] 大拇指角度: {angle_deg:.1f}°")
    
    # 使用 config 中的阈值（角度小于此值视为伸直）
    if angle_deg < THUMB_STRAIGHT_ANGLE_THRESHOLD:
        if debug:
            print(f"  [角度法] ✅ 判定为伸展 (角度 {angle_deg:.1f}° < {THUMB_STRAIGHT_ANGLE_THRESHOLD}°)")
        return True
    else:
        if debug:
            print(f"  [角度法] ❌ 判定为弯曲 (角度 {angle_deg:.1f}° >= {THUMB_STRAIGHT_ANGLE_THRESHOLD}°)")
        return False


def recognize_gesture(landmarks):
    """
    输入：MediaPipe 的 21 个关键点
    输出：(gesture_string, confidence)
    """
    wrist = landmarks[WRIST]
    
    index_tip = landmarks[INDEX_TIP]
    index_mcp = landmarks[INDEX_MCP]
    middle_tip = landmarks[MIDDLE_TIP]
    middle_mcp = landmarks[MIDDLE_MCP]
    ring_tip = landmarks[RING_TIP]
    ring_mcp = landmarks[RING_MCP]
    pinky_tip = landmarks[PINKY_TIP]
    pinky_mcp = landmarks[PINKY_MCP]
    thumb_tip = landmarks[THUMB_TIP]
    thumb_mcp = landmarks[THUMB_MCP]

    # 判断各手指是否伸展（四指使用原方法）
    index_extended = is_finger_extended(index_tip, index_mcp, wrist, FINGER_EXTEND_THRESHOLD)
    middle_extended = is_finger_extended(middle_tip, middle_mcp, wrist, FINGER_EXTEND_THRESHOLD)
    ring_extended = is_finger_extended(ring_tip, ring_mcp, wrist, FINGER_EXTEND_THRESHOLD)
    pinky_extended = is_finger_extended(pinky_tip, pinky_mcp, wrist, FINGER_EXTEND_THRESHOLD)
    
    # 大拇指使用新的"弯曲度"判断法
    thumb_extended = is_thumb_truly_extended(landmarks, debug=DEBUG_THUMB)

    # 可见性判断
    index_visible = is_finger_visible(index_tip, index_mcp)
    middle_visible = is_finger_visible(middle_tip, middle_mcp)
    ring_visible = is_finger_visible(ring_tip, ring_mcp)
    pinky_visible = is_finger_visible(pinky_tip, pinky_mcp)
    visible_count = sum([index_visible, middle_visible, ring_visible, pinky_visible])

    # 食指左右偏移
    dx = index_tip.x - index_mcp.x

    # ---- 竖大拇指 ----
    if thumb_extended and not index_extended and not middle_extended and not ring_extended and not pinky_extended:
        if DEBUG_THUMB:
            print("✅ 最终识别: BACKWARD (竖大拇指)")
        return ("BACKWARD", 0.92)

    # ---- 只有食指可见 ----
    if visible_count == 1 and index_visible:
        if dx > DX_THRESHOLD:
            return ("RIGHT", 0.85)
        elif dx < -DX_THRESHOLD:
            return ("LEFT", 0.85)
        return ("UNKNOWN", 0.5)

    # ---- 左右指 ----
    if index_extended and not middle_extended and not ring_extended and not pinky_extended and not thumb_extended:
        if dx > DX_THRESHOLD:
            return ("RIGHT", 0.90)
        elif dx < -DX_THRESHOLD:
            return ("LEFT", 0.90)
        return ("UNKNOWN", 0.6)

    # ---- 张开 vs 握拳 ----
    extended_count = sum([index_extended, middle_extended, ring_extended, pinky_extended])
    if extended_count >= 3:
        return ("FORWARD", 0.95)
    elif extended_count <= 1:
        return ("STOP", 0.95)
    return ("UNKNOWN", 0.5)