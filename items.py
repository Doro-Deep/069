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
                symbol_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
                font = pygame.font.Font(None, 24)
                text = font.render("$", True, (200, 150, 0))
                text_rect = text.get_rect(center=(self.size // 2, self.size // 2))
                symbol_surface.blit(text, text_rect)
                scaled_symbol = pygame.transform.scale(symbol_surface, (width, self.size))
                screen.blit(scaled_symbol, (center_x - width // 2, self.y))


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
        
        glow_size = int(self.size * (1.2 + self.glow_intensity * 0.2))
        glow_surface = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
        
        if self.type == "shield":
            glow_color = (0, 150, 255, int(50 + self.glow_intensity * 50))
        elif self.type == "magnet":
            glow_color = (255, 0, 255, int(50 + self.glow_intensity * 50))
        elif self.type == "speed":
            glow_color = (255, 200, 0, int(50 + self.glow_intensity * 50))
        else:
            glow_color = (255, 255, 255, int(50 + self.glow_intensity * 50))
        
        pygame.draw.circle(glow_surface, glow_color, 
                          (glow_size // 2, glow_size // 2), glow_size // 2)
        screen.blit(glow_surface, 
                   (self.x + self.size // 2 - glow_size // 2, 
                    self.y + self.size // 2 - glow_size // 2))
        
        power_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        center_x = self.size // 2
        center_y = self.size // 2
        
        if self.type == "shield":
            pygame.draw.polygon(power_surface, BLUE, [
                (center_x, 5),
                (5, center_y),
                (center_x, self.size - 5),
                (self.size - 5, center_y)
            ])
            pygame.draw.polygon(power_surface, WHITE, [
                (center_x, 10),
                (10, center_y),
                (center_x, self.size - 10),
                (self.size - 10, center_y)
            ], 2)
            
            mini_font = pygame.font.Font(None, 20)
            text = mini_font.render("S", True, BLUE)
            text_rect = text.get_rect(center=(center_x, center_y))
            power_surface.blit(text, text_rect)
        
        elif self.type == "magnet":
            pygame.draw.rect(power_surface, PURPLE, 
                           (8, 5, self.size - 16, self.size - 10), 
                           border_radius=5)
            pygame.draw.rect(power_surface, WHITE,
                           (12, 10, self.size - 24, self.size - 20),
                           border_radius=3)
            
            mini_font = pygame.font.Font(None, 20)
            text = mini_font.render("M", True, PURPLE)
            text_rect = text.get_rect(center=(center_x, center_y))
            power_surface.blit(text, text_rect)
        
        elif self.type == "speed":
            pygame.draw.polygon(power_surface, ORANGE, [
                (center_x, 5),
                (self.size - 10, center_y),
                (center_x, self.size - 5),
                (10, center_y)
            ])
            pygame.draw.polygon(power_surface, WHITE, [
                (center_x, 10),
                (self.size - 15, center_y),
                (center_x, self.size - 10),
                (15, center_y)
            ], 2)
            
            mini_font = pygame.font.Font(None, 20)
            text = mini_font.render(">", True, WHITE)
            text_rect = text.get_rect(center=(center_x, center_y))
            power_surface.blit(text, text_rect)
        
        screen.blit(power_surface, (self.x, self.y))
