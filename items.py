import pygame
import random
import math
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COIN_SIZE, COIN_VALUE,
    GOLD, WHITE, BLUE, PURPLE, ORANGE, PLAYER_WIDTH
)


class Coin:
    def __init__(self):
        self.size = COIN_SIZE
        self.x = random.randint(50, SCREEN_WIDTH - self.size - 50)
        self.y = -self.size
        self.collected = False
        self.animation_angle = 0
        self.value = COIN_VALUE
    
    def update(self, speed, player=None):
        self.y += speed
        self.animation_angle += 0.1
        
        if player and player.has_magnet:
            dx = player.x + PLAYER_WIDTH // 2 - self.x - self.size // 2
            dy = player.y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance < 200:
                magnet_speed = 8
                if distance > 0:
                    self.x += (dx / distance) * magnet_speed
                    self.y += (dy / distance) * magnet_speed
    
    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)
    
    def draw(self, screen):
        if self.collected:
            return
        
        stretch = abs(math.cos(self.animation_angle))
        
        center_x = self.x + self.size // 2
        center_y = self.y + self.size // 2
        width = int(self.size * stretch)
        
        if width > 2:
            coin_color = GOLD
            highlight_color = (255, 255, 200)
            
            pygame.draw.ellipse(screen, coin_color, 
                               (center_x - width // 2, self.y, width, self.size))
            pygame.draw.ellipse(screen, highlight_color,
                               (center_x - width // 3, self.y + self.size // 4, 
                                width // 2, self.size // 3))
            
            if width > self.size * 0.3:
                inner_radius = max(2, width // 4)
                pygame.draw.circle(screen, (200, 150, 0), 
                                  (int(center_x), int(center_y)), inner_radius)


class PowerUp:
    def __init__(self, power_up_type):
        self.type = power_up_type
        self.size = 35
        self.x = random.randint(50, SCREEN_WIDTH - self.size - 50)
        self.y = -self.size
        self.collected = False
        self.animation_timer = 0
        self.glow_intensity = 0
    
    def update(self, speed):
        self.y += speed
        self.animation_timer += 0.1
        self.glow_intensity = (math.sin(self.animation_timer) + 1) / 2
    
    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)
    
    def draw(self, screen):
        if self.collected:
            return
        
        center_x = self.x + self.size // 2
        center_y = self.y + self.size // 2
        
        glow_size = int(self.size * (1.2 + self.glow_intensity * 0.2))
        
        if self.type == "shield":
            glow_color = (0, 150, 255, int(50 + self.glow_intensity * 50))
            main_color = BLUE
        elif self.type == "magnet":
            glow_color = (255, 0, 255, int(50 + self.glow_intensity * 50))
            main_color = PURPLE
        elif self.type == "speed":
            glow_color = (255, 200, 0, int(50 + self.glow_intensity * 50))
            main_color = ORANGE
        else:
            glow_color = (255, 255, 255, int(50 + self.glow_intensity * 50))
            main_color = WHITE
        
        glow_surface = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
        pygame.draw.circle(glow_surface, glow_color, 
                          (glow_size // 2, glow_size // 2), glow_size // 2)
        screen.blit(glow_surface, 
                   (center_x - glow_size // 2, center_y - glow_size // 2))
        
        if self.type == "shield":
            pygame.draw.polygon(screen, main_color, [
                (center_x, center_y - 12),
                (center_x - 12, center_y),
                (center_x, center_y + 12),
                (center_x + 12, center_y)
            ])
            pygame.draw.polygon(screen, WHITE, [
                (center_x, center_y - 8),
                (center_x - 8, center_y),
                (center_x, center_y + 8),
                (center_x + 8, center_y)
            ], 2)
            pygame.draw.circle(screen, WHITE, (center_x, center_y), 3)
        
        elif self.type == "magnet":
            pygame.draw.rect(screen, main_color,
                           (center_x - 10, center_y - 12, 20, 24),
                           border_radius=4)
            pygame.draw.rect(screen, WHITE,
                           (center_x - 7, center_y - 9, 14, 18),
                           border_radius=2)
            pygame.draw.line(screen, main_color,
                           (center_x - 4, center_y - 5),
                           (center_x - 4, center_y + 5), 2)
            pygame.draw.line(screen, main_color,
                           (center_x + 4, center_y - 5),
                           (center_x + 4, center_y + 5), 2)
        
        elif self.type == "speed":
            pygame.draw.polygon(screen, main_color, [
                (center_x, center_y - 12),
                (center_x + 10, center_y),
                (center_x, center_y + 12),
                (center_x - 10, center_y)
            ])
            pygame.draw.polygon(screen, WHITE, [
                (center_x, center_y - 8),
                (center_x + 6, center_y),
                (center_x, center_y + 8),
                (center_x - 6, center_y)
            ], 2)
            pygame.draw.polygon(screen, WHITE, [
                (center_x, center_y - 4),
                (center_x + 3, center_y),
                (center_x, center_y + 4),
                (center_x - 3, center_y)
            ])
