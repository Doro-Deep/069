import pygame
import random
import os
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY,
    LIGHT_GRAY, DARK_GRAY, GOLD, RED, GREEN, BLUE,
    PURPLE, ORANGE, GAME_DURATION, FONT_PATHS
)


def get_chinese_font(size):
    for font_path in FONT_PATHS:
        if os.path.exists(font_path):
            try:
                return pygame.font.Font(font_path, size)
            except:
                continue
    
    try:
        return pygame.font.SysFont("microsoftyahei", size)
    except:
        pass
    
    try:
        return pygame.font.SysFont("simhei", size)
    except:
        pass
    
    return pygame.font.Font(None, size)


class SnowBackground:
    def __init__(self):
        self.snowflakes = []
        for _ in range(100):
            self.snowflakes.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, SCREEN_HEIGHT),
                'size': random.randint(1, 4),
                'speed': random.uniform(1, 4),
                'drift': random.uniform(-0.5, 0.5)
            })
        
        self.mountain_y = 0
        self.mountain_speed = 2
    
    def update(self, game_speed=1):
        for flake in self.snowflakes:
            flake['y'] += flake['speed'] * game_speed
            flake['x'] += flake['drift']
            
            if flake['y'] > SCREEN_HEIGHT:
                flake['y'] = -5
                flake['x'] = random.randint(0, SCREEN_WIDTH)
            if flake['x'] < 0:
                flake['x'] = SCREEN_WIDTH
            if flake['x'] > SCREEN_WIDTH:
                flake['x'] = 0
        
        self.mountain_y = (self.mountain_y + self.mountain_speed * game_speed) % SCREEN_HEIGHT
    
    def draw(self, screen):
        self.draw_mountains(screen)
        self.draw_slope(screen)
        
        for flake in self.snowflakes:
            pygame.draw.circle(screen, WHITE, 
                              (int(flake['x']), int(flake['y'])), 
                              flake['size'])
    
    def draw_mountains(self, screen):
        mountain_points = [
            (0, 200),
            (100, 100),
            (200, 150),
            (300, 80),
            (400, 120),
            (500, 60),
            (600, 110),
            (700, 70),
            (800, 130),
            (800, 300),
            (0, 300)
        ]
        
        offset_y = (self.mountain_y * 0.3) % 300 - 100
        offset_points = [(x, y + offset_y) for x, y in mountain_points]
        
        pygame.draw.polygon(screen, (180, 180, 200), offset_points)
        pygame.draw.polygon(screen, (200, 200, 220), 
                           [(x, y - 10) for x, y in offset_points[:-2]] + 
                           [(800, 150 + offset_y), (0, 150 + offset_y)])
    
    def draw_slope(self, screen):
        pygame.draw.rect(screen, WHITE, (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        
        pygame.draw.rect(screen, (230, 230, 250), (50, 0, 3, SCREEN_HEIGHT))
        pygame.draw.rect(screen, (230, 230, 250), (SCREEN_WIDTH - 53, 0, 3, SCREEN_HEIGHT))
        
        stripe_y = self.mountain_y % 100
        for y in range(int(stripe_y) - 100, SCREEN_HEIGHT + 100, 100):
            pygame.draw.rect(screen, (240, 240, 255), 
                           (60, y, SCREEN_WIDTH - 120, 2))


class HUD:
    def __init__(self):
        self.font_large = None
        self.font_medium = None
        self.font_small = None
    
    def init_fonts(self):
        self.font_large = get_chinese_font(48)
        self.font_medium = get_chinese_font(36)
        self.font_small = get_chinese_font(24)
    
    def draw(self, screen, player, time_left, current_speed):
        self.draw_time(screen, time_left)
        self.draw_score(screen, player.score)
        self.draw_coins(screen, player.coins)
        self.draw_lives(screen, player.lives)
        self.draw_speed(screen, current_speed)
        self.draw_power_up_status(screen, player)
    
    def draw_time(self, screen, time_left):
        minutes = int(time_left) // 60
        seconds = int(time_left) % 60
        time_str = f"{minutes:02d}:{seconds:02d}"
        
        if time_left <= 10:
            color = RED
        else:
            color = BLACK
        
        text = self.font_large.render(time_str, True, color)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 40))
        
        bg_rect = pygame.Rect(text_rect.x - 10, text_rect.y - 5,
                              text_rect.width + 20, text_rect.height + 10)
        pygame.draw.rect(screen, WHITE, bg_rect)
        pygame.draw.rect(screen, GRAY, bg_rect, 2)
        
        screen.blit(text, text_rect)
    
    def draw_score(self, screen, score):
        text = self.font_medium.render(f"分数: {score}", True, BLACK)
        text_rect = text.get_rect(topleft=(20, 20))
        screen.blit(text, text_rect)
    
    def draw_coins(self, screen, coins):
        text = self.font_medium.render(f"金币: {coins}", True, GOLD)
        text_rect = text.get_rect(topleft=(20, 60))
        screen.blit(text, text_rect)
    
    def draw_lives(self, screen, lives):
        x = SCREEN_WIDTH - 140
        y = 20
        
        for i in range(3):
            if i < lives:
                color = RED
            else:
                color = GRAY
            
            pygame.draw.polygon(screen, color, [
                (x + 20 + i * 35, y + 5),
                (x + 5 + i * 35, y + 15),
                (x + 5 + i * 35, y + 25),
                (x + 20 + i * 35, y + 35),
                (x + 35 + i * 35, y + 25),
                (x + 35 + i * 35, y + 15)
            ])
    
    def draw_speed(self, screen, speed):
        text = self.font_small.render(f"速度: {speed:.1f}", True, BLACK)
        text_rect = text.get_rect(topright=(SCREEN_WIDTH - 20, 70))
        screen.blit(text, text_rect)
    
    def draw_power_up_status(self, screen, player):
        current_time = pygame.time.get_ticks()
        y_pos = 100
        
        if player.has_shield:
            remaining = max(0, player.shield_timer - current_time) / 1000
            text = self.font_small.render(f"护盾: {remaining:.1f}秒", True, BLUE)
            screen.blit(text, (20, y_pos))
            y_pos += 25
        
        if player.has_magnet:
            remaining = max(0, player.magnet_timer - current_time) / 1000
            text = self.font_small.render(f"磁铁: {remaining:.1f}秒", True, PURPLE)
            screen.blit(text, (20, y_pos))
            y_pos += 25
        
        if player.has_speed_boost:
            remaining = max(0, player.speed_boost_timer - current_time) / 1000
            text = self.font_small.render(f"加速: {remaining:.1f}秒", True, ORANGE)
            screen.blit(text, (20, y_pos))


class StartScreen:
    def __init__(self):
        self.title_font = None
        self.menu_font = None
        self.instruction_font = None
    
    def init_fonts(self):
        self.title_font = get_chinese_font(72)
        self.menu_font = get_chinese_font(48)
        self.instruction_font = get_chinese_font(28)
    
    def draw(self, screen, high_score=0):
        title = self.title_font.render("雪山滑板冲刺", True, BLUE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        screen.blit(title, title_rect)
        
        subtitle = self.instruction_font.render("Snowboard Rush", True, GRAY)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 200))
        screen.blit(subtitle, subtitle_rect)
        
        if high_score > 0:
            high_score_text = self.menu_font.render(f"最高分: {high_score}", True, GOLD)
            high_score_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
            screen.blit(high_score_text, high_score_rect)
        
        start_text = self.menu_font.render("按 空格键 开始游戏", True, GREEN)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, 380))
        screen.blit(start_text, start_rect)
        
        instructions = [
            "← → 或 A D: 左右移动",
            "P 或 ESC: 暂停游戏",
            "躲避障碍物，收集金币和道具！"
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.instruction_font.render(instruction, True, BLACK)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 450 + i * 35))
            screen.blit(text, text_rect)


class PauseScreen:
    def __init__(self):
        self.font_large = None
        self.font_medium = None
    
    def init_fonts(self):
        self.font_large = get_chinese_font(64)
        self.font_medium = get_chinese_font(36)
    
    def draw(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        screen.blit(overlay, (0, 0))
        
        pause_text = self.font_large.render("游戏暂停", True, WHITE)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        screen.blit(pause_text, pause_rect)
        
        resume_text = self.font_medium.render("按 P 或 ESC 继续", True, LIGHT_GRAY)
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        screen.blit(resume_text, resume_rect)


class GameOverScreen:
    def __init__(self):
        self.font_large = None
        self.font_medium = None
        self.font_small = None
    
    def init_fonts(self):
        self.font_large = get_chinese_font(64)
        self.font_medium = get_chinese_font(42)
        self.font_small = get_chinese_font(28)
    
    def draw(self, screen, player, is_new_high_score=False, reason=""):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        if player.lives <= 0:
            title = self.font_large.render("游戏结束", True, RED)
        else:
            title = self.font_large.render("时间到！", True, GOLD)
        
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 120))
        screen.blit(title, title_rect)
        
        if reason:
            reason_text = self.font_small.render(reason, True, LIGHT_GRAY)
            reason_rect = reason_text.get_rect(center=(SCREEN_WIDTH // 2, 180))
            screen.blit(reason_text, reason_rect)
        
        if is_new_high_score:
            new_record = self.font_medium.render("新纪录！", True, GOLD)
            record_rect = new_record.get_rect(center=(SCREEN_WIDTH // 2, 240))
            screen.blit(new_record, record_rect)
        
        y_pos = 300
        stats = [
            ("最终分数", str(player.score), WHITE),
            ("收集金币", str(player.coins), GOLD),
        ]
        
        for label, value, color in stats:
            label_text = self.font_medium.render(f"{label}:", True, LIGHT_GRAY)
            value_text = self.font_medium.render(value, True, color)
            
            label_rect = label_text.get_rect(right=(SCREEN_WIDTH // 2) - 20, centery=y_pos)
            value_rect = value_text.get_rect(left=(SCREEN_WIDTH // 2) + 20, centery=y_pos)
            
            screen.blit(label_text, label_rect)
            screen.blit(value_text, value_rect)
            
            y_pos += 50
        
        restart_text = self.font_medium.render("按 空格键 重新开始", True, GREEN)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120))
        screen.blit(restart_text, restart_rect)
        
        quit_text = self.font_small.render("按 Q 退出游戏", True, GRAY)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 70))
        screen.blit(quit_text, quit_rect)
