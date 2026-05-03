import pygame
import random
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, PLAYER_WIDTH, PLAYER_HEIGHT,
    PLAYER_SPEED, WHITE, BLUE, ORANGE, RED, GREEN, DARK_GRAY,
    SHIELD_DURATION, MAGNET_DURATION, SPEED_BOOST_DURATION
)


class Player:
    def __init__(self):
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - self.height - 50
        self.speed = PLAYER_SPEED
        self.base_speed = PLAYER_SPEED
        self.lives = 3
        self.score = 0
        self.coins = 0
        self.is_invincible = False
        self.invincible_timer = 0
        
        self.has_shield = False
        self.shield_timer = 0
        self.has_magnet = False
        self.magnet_timer = 0
        self.has_speed_boost = False
        self.speed_boost_timer = 0
        
        self.animation_frame = 0
        self.animation_timer = 0
        self.direction = 0
    
    def move_left(self):
        self.x -= self.speed
        self.direction = -1
        if self.x < 50:
            self.x = 50
    
    def move_right(self):
        self.x += self.speed
        self.direction = 1
        if self.x > SCREEN_WIDTH - self.width - 50:
            self.x = SCREEN_WIDTH - self.width - 50
    
    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.move_left()
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.move_right()
        else:
            self.direction = 0
        
        current_time = pygame.time.get_ticks()
        
        if self.is_invincible and current_time > self.invincible_timer:
            self.is_invincible = False
        
        if self.has_shield and current_time > self.shield_timer:
            self.has_shield = False
        
        if self.has_magnet and current_time > self.magnet_timer:
            self.has_magnet = False
        
        if self.has_speed_boost and current_time > self.speed_boost_timer:
            self.has_speed_boost = False
            self.speed = self.base_speed
        
        self.animation_timer += 1
        if self.animation_timer >= 10:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 4
    
    def activate_invincibility(self, duration=2000):
        self.is_invincible = True
        self.invincible_timer = pygame.time.get_ticks() + duration
    
    def activate_shield(self):
        self.has_shield = True
        self.shield_timer = pygame.time.get_ticks() + SHIELD_DURATION
    
    def activate_magnet(self):
        self.has_magnet = True
        self.magnet_timer = pygame.time.get_ticks() + MAGNET_DURATION
    
    def activate_speed_boost(self):
        self.has_speed_boost = True
        self.speed_boost_timer = pygame.time.get_ticks() + SPEED_BOOST_DURATION
        self.speed = self.base_speed * 1.5
    
    def take_damage(self):
        if self.is_invincible:
            return False
        
        if self.has_shield:
            self.has_shield = False
            self.activate_invincibility(1000)
            return False
        
        self.lives -= 1
        self.activate_invincibility(2000)
        return True
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        current_time = pygame.time.get_ticks()
        
        if self.is_invincible and (current_time // 100) % 2 == 0:
            alpha = 128
        else:
            alpha = 255
        
        player_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        pygame.draw.rect(player_surface, BLUE, (10, 15, 20, 25))
        pygame.draw.circle(player_surface, (255, 220, 180), (20, 10), 10)
        
        goggle_offset = self.direction * 2
        pygame.draw.rect(player_surface, RED, (12 + goggle_offset, 7, 16, 6))
        
        pygame.draw.rect(player_surface, ORANGE, (5, 38, 30, 8))
        
        foot_offset = self.animation_frame % 2 * 3
        pygame.draw.rect(player_surface, DARK_GRAY, (2 - foot_offset, 48, 15, 5))
        pygame.draw.rect(player_surface, DARK_GRAY, (23 + foot_offset, 48, 15, 5))
        
        pygame.draw.polygon(player_surface, RED, [(20, 0), (10, 10), (30, 10)])
        
        if self.has_shield:
            shield_color = (0, 200, 255, 100)
            pygame.draw.circle(player_surface, shield_color, (20, 30), 35, 3)
        
        if self.has_magnet:
            magnet_color = (255, 0, 255, 100)
            pygame.draw.circle(player_surface, magnet_color, (20, 30), 40, 2)
        
        if self.has_speed_boost:
            speed_color = (255, 200, 0, 150)
            for i in range(3):
                pygame.draw.line(player_surface, speed_color, 
                               (10, 55 + i * 3), (25, 55 + i * 3), 2)
        
        player_surface.set_alpha(alpha)
        screen.blit(player_surface, (self.x, self.y))
