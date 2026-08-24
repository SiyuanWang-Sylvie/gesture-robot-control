# 机器人控制模块

import pygame
from config import WINDOW_WIDTH, WINDOW_HEIGHT, ROBOT_RADIUS, MOVE_STEP, COLORS

class RobotController:
    def __init__(self):
        self.x = WINDOW_WIDTH // 2
        self.y = WINDOW_HEIGHT // 2
        self.radius = ROBOT_RADIUS
        self.step = MOVE_STEP
        self.gesture = "UNKNOWN"
    
    def move(self, gesture):
        """根据手势更新位置"""
        self.gesture = gesture
        if gesture == "FORWARD":
            self.y -= self.step
        elif gesture == "BACKWARD":
            self.y += self.step
        elif gesture == "LEFT":
            self.x -= self.step
        elif gesture == "RIGHT":
            self.x += self.step
        # STOP: 不移动
        
        # 边界限制
        self.x = max(self.radius, min(WINDOW_WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(WINDOW_HEIGHT - self.radius, self.y))
    
    def draw(self, screen, font):
        """绘制机器人及信息"""
        # 画机器人
        color = COLORS.get(self.gesture, (150, 150, 150))
        pygame.draw.circle(screen, color, (self.x, self.y), self.radius)
        pygame.draw.circle(screen, (255, 255, 255), (self.x, self.y), self.radius, 2)
        
        # 显示手势
        text = font.render(f"Gesture: {self.gesture}", True, (255, 255, 255))
        screen.blit(text, (20, 20))
        
        # 显示坐标
        coord = font.render(f"Position: ({self.x}, {self.y})", True, (200, 200, 200))
        screen.blit(coord, (20, 60))
    
    def reset(self):
        """重置到中心"""
        self.x = WINDOW_WIDTH // 2
        self.y = WINDOW_HEIGHT // 2