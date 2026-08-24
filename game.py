# 手势控制小游戏

import pygame
import sys
import random
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import time

from config import WINDOW_WIDTH, WINDOW_HEIGHT, FRAME_INTERVAL
from gesture_recognizer import recognize_gesture

# -------------------- 游戏配置 --------------------
PLAYER_RADIUS = 18
ITEM_RADIUS = 14
OBSTACLE_RADIUS = 16
MOVE_STEP = 6
INITIAL_LIVES = 3
ITEM_LIFETIME = 300      # 帧数 (约10秒, 30fps)
SPAWN_INTERVAL = 45      # 帧数 (约1.5秒)
GAME_DURATION = 60       # 秒

# 游戏颜色
COLORS = {
    "BG": (20, 20, 30),
    "PLAYER": (0, 200, 255),
    "ITEM": (0, 255, 100),
    "OBSTACLE": (255, 40, 40),
    "SPECIAL": (255, 200, 0),
    "TEXT": (255, 255, 255),
    "UI": (180, 180, 200)
}

# -------------------- 游戏状态 --------------------
class GameState:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.score = 0
        self.lives = INITIAL_LIVES
        self.level = 0
        self.items = []
        self.obstacles = []
        self.specials = []
        self.frame_count = 0
        self.spawn_timer = 0
        self.game_over = False
        self.win = False
        self.start_time = time.time()
        self.elapsed_time = 0
        
        self.double_score = False
        self.invincible = False
        self.speed_up = False
        self.status_timer = 0
    
    @property
    def time_left(self):
        elapsed = time.time() - self.start_time
        return max(0, GAME_DURATION - int(elapsed))
    
    @property
    def time_elapsed(self):
        return int(time.time() - self.start_time)

# -------------------- 生成函数 --------------------
def spawn_item(game, player_x, player_y):
    x = random.randint(50, WINDOW_WIDTH - 50)
    y = random.randint(50, WINDOW_HEIGHT - 50)
    while abs(x - player_x) < 120 and abs(y - player_y) < 120:
        x = random.randint(50, WINDOW_WIDTH - 50)
        y = random.randint(50, WINDOW_HEIGHT - 50)
    
    game.items.append({
        "pos": (x, y),
        "lifetime": ITEM_LIFETIME,
        "type": "normal"
    })

def spawn_obstacle(game, player_x, player_y):
    x = random.randint(50, WINDOW_WIDTH - 50)
    y = random.randint(50, WINDOW_HEIGHT - 50)
    while abs(x - player_x) < 150 and abs(y - player_y) < 150:
        x = random.randint(50, WINDOW_WIDTH - 50)
        y = random.randint(50, WINDOW_HEIGHT - 50)
    
    game.obstacles.append({
        "pos": (x, y),
        "lifetime": ITEM_LIFETIME
    })

def spawn_special(game, player_x, player_y):
    effects = ["double_score", "invincible", "speed_up"]
    effect = random.choice(effects)
    
    x = random.randint(50, WINDOW_WIDTH - 50)
    y = random.randint(50, WINDOW_HEIGHT - 50)
    while abs(x - player_x) < 150 and abs(y - player_y) < 150:
        x = random.randint(50, WINDOW_WIDTH - 50)
        y = random.randint(50, WINDOW_HEIGHT - 50)
    
    game.specials.append({
        "pos": (x, y),
        "lifetime": ITEM_LIFETIME // 2,
        "effect": effect
    })

# -------------------- 碰撞检测 --------------------
def distance(p1, p2):
    return ((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2) ** 0.5

def check_collisions(game, player_x, player_y):
    for item in game.items[:]:
        if distance((player_x, player_y), item["pos"]) < PLAYER_RADIUS + ITEM_RADIUS:
            points = 2 if game.double_score else 1
            game.score += points
            game.items.remove(item)
    
    for special in game.specials[:]:
        if distance((player_x, player_y), special["pos"]) < PLAYER_RADIUS + ITEM_RADIUS:
            effect = special["effect"]
            if effect == "double_score":
                game.double_score = True
                game.status_timer = 300
            elif effect == "invincible":
                game.invincible = True
                game.status_timer = 180
            elif effect == "speed_up":
                game.speed_up = True
                game.status_timer = 300
            game.specials.remove(special)
            game.score += 5
    
    if not game.invincible:
        for obstacle in game.obstacles[:]:
            if distance((player_x, player_y), obstacle["pos"]) < PLAYER_RADIUS + OBSTACLE_RADIUS:
                game.lives -= 1
                game.obstacles.remove(obstacle)
                if game.lives <= 0:
                    game.game_over = True
                    return

# -------------------- 主游戏函数 --------------------
def run_game():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Gesture Control Challenge")
    clock = pygame.time.Clock()
    font_large = pygame.font.Font(None, 48)
    font_medium = pygame.font.Font(None, 32)
    font_small = pygame.font.Font(None, 24)
    
    base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
    options = vision.HandLandmarkerOptions(
        base_options=base_options,
        num_hands=1,
        min_hand_detection_confidence=0.7,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5
    )
    detector = vision.HandLandmarker.create_from_options(options)
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Cannot open camera")
        return
    
    game = GameState()
    player_x, player_y = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
    current_gesture = "UNKNOWN"
    frame_count = 0
    
    print("=" * 50)
    print("Gesture Control Challenge - Start!")
    print("Controls:")
    print("  - Point LEFT  -> Move Left")
    print("  - Point RIGHT -> Move Right")
    print("  - Open Palm   -> Move Up")
    print("  - Thumbs Up   -> Move Down")
    print("  - Fist        -> Stop")
    print("=" * 50)
    print("Collect GREEN items to score!")
    print("Avoid RED obstacles! You have 3 lives.")
    print("GOLD items give special effects!")
    print("=" * 50)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_r and game.game_over:
                    game = GameState()
                    player_x, player_y = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        
        if not game.game_over:
            game.elapsed_time = int(time.time() - game.start_time)
            if game.time_left <= 0:
                game.game_over = True
                game.win = True
        
        ret, frame = cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            
            frame_count += 1
            if frame_count % FRAME_INTERVAL == 0:
                result = detector.detect(mp_image)
                if result.hand_landmarks:
                    gesture, _ = recognize_gesture(result.hand_landmarks[0])
                    current_gesture = gesture
                else:
                    current_gesture = "UNKNOWN"
            
            cv2.imshow('Camera', frame)
            if cv2.waitKey(1) & 0xFF == 27:
                running = False
        
        if not game.game_over:
            step = MOVE_STEP * (1.5 if game.speed_up else 1.0)
            if current_gesture == "FORWARD":
                player_y -= step
            elif current_gesture == "BACKWARD":
                player_y += step
            elif current_gesture == "LEFT":
                player_x -= step
            elif current_gesture == "RIGHT":
                player_x += step
            
            player_x = max(PLAYER_RADIUS, min(WINDOW_WIDTH - PLAYER_RADIUS, player_x))
            player_y = max(PLAYER_RADIUS, min(WINDOW_HEIGHT - PLAYER_RADIUS, player_y))
            
            game.frame_count += 1
            game.spawn_timer += 1
            
            if game.spawn_timer >= SPAWN_INTERVAL:
                game.spawn_timer = 0
                spawn_item(game, player_x, player_y)
                if random.random() < 0.3:
                    spawn_obstacle(game, player_x, player_y)
                if random.random() < 0.1:
                    spawn_special(game, player_x, player_y)
            
            game.items = [item for item in game.items if item["lifetime"] > 0]
            for item in game.items:
                item["lifetime"] -= 1
            
            game.obstacles = [obs for obs in game.obstacles if obs["lifetime"] > 0]
            for obs in game.obstacles:
                obs["lifetime"] -= 1
            
            game.specials = [sp for sp in game.specials if sp["lifetime"] > 0]
            for sp in game.specials:
                sp["lifetime"] -= 1
            
            check_collisions(game, player_x, player_y)
            
            if game.status_timer > 0:
                game.status_timer -= 1
            else:
                game.double_score = False
                game.invincible = False
                game.speed_up = False
    
        # -------------------- 绘制 --------------------
        screen.fill(COLORS["BG"])
        
        for item in game.items:
            pygame.draw.circle(screen, COLORS["ITEM"], item["pos"], ITEM_RADIUS)
            pygame.draw.circle(screen, (0, 180, 70), item["pos"], ITEM_RADIUS, 2)
        
        for obs in game.obstacles:
            x, y = obs["pos"]
            pygame.draw.circle(screen, COLORS["OBSTACLE"], (x, y), OBSTACLE_RADIUS)
            pygame.draw.circle(screen, (180, 20, 20), (x, y), OBSTACLE_RADIUS, 2)
            pygame.draw.line(screen, (255, 255, 255), (x-8, y-8), (x+8, y+8), 2)
            pygame.draw.line(screen, (255, 255, 255), (x+8, y-8), (x-8, y+8), 2)
        
        for sp in game.specials:
            x, y = sp["pos"]
            pygame.draw.circle(screen, COLORS["SPECIAL"], (x, y), ITEM_RADIUS + 4)
            pygame.draw.circle(screen, (255, 220, 50), (x, y), ITEM_RADIUS)
            effect_symbols = {
                "double_score": "2X",
                "invincible": "SH",
                "speed_up": "SP"
            }
            symbol = effect_symbols.get(sp["effect"], "?")
            text = font_small.render(symbol, True, (0, 0, 0))
            text_rect = text.get_rect(center=(x, y))
            screen.blit(text, text_rect)
        
        player_color = (0, 255, 255) if not game.invincible else (255, 215, 0)
        if game.invincible and (game.frame_count // 5) % 2 == 0:
            player_color = (255, 255, 255)
        pygame.draw.circle(screen, player_color, (int(player_x), int(player_y)), PLAYER_RADIUS)
        pygame.draw.circle(screen, (255, 255, 255), (int(player_x), int(player_y)), PLAYER_RADIUS, 3)
        
        # UI - 全部用文字显示，不用 emoji
        score_text = font_medium.render(f"Score: {game.score}", True, COLORS["TEXT"])
        screen.blit(score_text, (20, 20))
        
        lives_text = font_medium.render(f"Lives: {game.lives}", True, (255, 50, 50))
        screen.blit(lives_text, (20, 55))
        
        if not game.game_over:
            time_text = font_medium.render(f"Time: {game.time_left}s", True, COLORS["UI"])
        else:
            time_text = font_medium.render("Time: 0s", True, COLORS["UI"])
        screen.blit(time_text, (WINDOW_WIDTH - 140, 20))
        
        gesture_text = font_small.render(f"Gesture: {current_gesture}", True, COLORS["UI"])
        screen.blit(gesture_text, (WINDOW_WIDTH - 160, 55))
        
        status_y = 90
        status_x = 20
        if game.double_score:
            status = font_small.render("2X SCORE", True, COLORS["SPECIAL"])
            screen.blit(status, (status_x, status_y))
            status_y += 25
        if game.invincible:
            status = font_small.render("INVINCIBLE", True, (255, 215, 0))
            screen.blit(status, (status_x, status_y))
            status_y += 25
        if game.speed_up:
            status = font_small.render("SPEED UP", True, (0, 255, 200))
            screen.blit(status, (status_x, status_y))
        
        # 游戏结束界面
        if game.game_over:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
            
            if game.win:
                title = font_large.render("TIME'S UP!", True, (0, 255, 100))
            else:
                title = font_large.render("GAME OVER", True, (255, 50, 50))
            title_rect = title.get_rect(center=(WINDOW_WIDTH//2, 180))
            screen.blit(title, title_rect)
            
            final_score = font_large.render(f"Final Score: {game.score}", True, COLORS["TEXT"])
            final_rect = final_score.get_rect(center=(WINDOW_WIDTH//2, 250))
            screen.blit(final_score, final_rect)
            
            # 等级评定
            if game.score >= 40:
                grade = "S"
                grade_color = (255, 215, 0)
            elif game.score >= 30:
                grade = "A"
                grade_color = (0, 255, 100)
            elif game.score >= 20:
                grade = "B"
                grade_color = (100, 200, 255)
            elif game.score >= 10:
                grade = "C"
                grade_color = (255, 200, 50)
            else:
                grade = "D"
                grade_color = (200, 200, 200)
            
            grade_text = font_medium.render(f"Grade: {grade}", True, grade_color)
            grade_rect = grade_text.get_rect(center=(WINDOW_WIDTH//2, 310))
            screen.blit(grade_text, grade_rect)
            
            survival_bonus = 10 if game.lives == INITIAL_LIVES else 0
            if survival_bonus > 0:
                bonus_text = font_small.render(f"Survival Bonus: +{survival_bonus}", True, (255, 215, 0))
                bonus_rect = bonus_text.get_rect(center=(WINDOW_WIDTH//2, 360))
                screen.blit(bonus_text, bonus_rect)
            
            restart_text = font_small.render("Press 'R' to restart, 'ESC' to quit", True, COLORS["UI"])
            restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH//2, 460))
            screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
        clock.tick(30)
    
    cap.release()
    cv2.destroyAllWindows()
    detector.close()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    run_game()