# 程序入口

import cv2
import pygame
import sys
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from config import WINDOW_WIDTH, WINDOW_HEIGHT, FRAME_INTERVAL
from gesture_recognizer import recognize_gesture
from robot_controller import RobotController

def main():
    # ---------- 初始化 Pygame ----------
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Gesture Controlled Robot")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)
    
    robot = RobotController()
    
    # ---------- 初始化 MediaPipe ----------
    base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
    options = vision.HandLandmarkerOptions(
        base_options=base_options,
        num_hands=1,
        min_hand_detection_confidence=0.7,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5
    )
    detector = vision.HandLandmarker.create_from_options(options)
    
    # ---------- 初始化摄像头 ----------
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("无法打开摄像头")
        return
    
    current_gesture = "UNKNOWN"
    frame_count = 0
    
    # ---------- 防抖动相关变量 ----------
    # 缓存上一次识别的手势
    last_detected_gesture = "UNKNOWN"
    # 连续识别为同一手势的计数器
    gesture_confirm_count = 0
    # 需要连续确认多少帧才更新（值越大越稳定，但响应延迟越大）
    CONFIRM_THRESHOLD = 2
    
    print("✅ 系统启动完成！")
    print("手势说明：手掌张开→前进 | 握拳→停止 | 竖起大拇指→后退 | 食指指向左/右→左转/右转")
    print("按 ESC 退出")
    
    # ---------- 主循环 ----------
    running = True
    while running:
        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
        
        # 读取摄像头
        ret, frame = cap.read()
        if not ret:
            break
        
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        
        # 手势识别（隔帧识别以节省性能）
        frame_count += 1
        if frame_count % FRAME_INTERVAL == 0:
            result = detector.detect(mp_image)
            if result.hand_landmarks:
                gesture, _ = recognize_gesture(result.hand_landmarks[0])
            else:
                gesture = "UNKNOWN"
            
            # ---------- 防抖动逻辑 ----------
            # 只对有效手势做防抖，UNKNOWN 可以立即响应（失去手势时应该马上停止）
            if gesture == "UNKNOWN":
                # 手消失了，立即停止
                current_gesture = "UNKNOWN"
                gesture_confirm_count = 0
                last_detected_gesture = "UNKNOWN"
            elif gesture == last_detected_gesture:
                # 连续识别为同一手势，累加计数
                gesture_confirm_count += 1
                if gesture_confirm_count >= CONFIRM_THRESHOLD:
                    current_gesture = gesture
                    # 达到阈值后重置计数，避免重复触发，但保留当前手势
                    gesture_confirm_count = CONFIRM_THRESHOLD  # 保持饱和状态
            else:
                # 识别到新手势，重置计数器，开始新的累积
                last_detected_gesture = gesture
                gesture_confirm_count = 1
                # 注意：不立即更新 current_gesture，等待连续确认
        
        # 更新机器人
        robot.move(current_gesture)
        
        # 绘制
        screen.fill((30, 30, 30))
        robot.draw(screen, font)
        pygame.display.flip()
        clock.tick(30)
        
        # 摄像头预览
        cv2.imshow('Camera', frame)
        if cv2.waitKey(1) & 0xFF == 27:
            running = False
    
    # ---------- 清理 ----------
    cap.release()
    cv2.destroyAllWindows()
    detector.close()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()