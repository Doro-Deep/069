import pygame
import random
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    TREE_WIDTH, TREE_HEIGHT, ROCK_WIDTH, ROCK_HEIGHT,
    SNOWMAN_WIDTH, SNOWMAN_HEIGHT, WHITE, GREEN, BROWN,
    DARK_GRAY, LIGHT_GRAY, RED, BLACK
)

try:
    from config import BROWN
except ImportError:
    BROWN = (139, 69, 19)


class Obstacle:
    def __init__(self, obstacle_type):
        self.type = obstacle_type
        self.set_dimensions()
        self.x = random.randint(50, SCREEN_WIDTH - self.width - 50)
        self.y = -self.height
        self.passed = False
    
    def set_dimensions(self):
        if self.type == "tree":
            self.width = TREE_WIDTH
            self.height = TREE_HEIGHT
        elif self.type == "rock":
            self.width = ROCK_WIDTH
            self.height = ROCK_HEIGHT
        elif self.type == "snowman":
            self.width = SNOWMAN_WIDTH
            self.height = SNOWMAN_HEIGHT
        else:
            self.width = 50
            self.height = 50
    
    def update(self, speed):
        self.y += speed
    
    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        if self.type == "tree":
            self.draw_tree(screen)
        elif self.type == "rock":
            self.draw_rock(screen)
        elif self.type == "snowman":
            self.draw_snowman(screen)
    
    def draw_tree(self, screen):
        trunk_rect = pygame.Rect(
            self.x + self.width // 2 - 8,
            self.y + self.height - 25,
            16, 25
        )
        pygame.draw.rect(screen, BROWN, trunk_rect)
        
        for i in range(3):
            layer_width = self.width - i * 10
            layer_height = 20
            layer_x = self.x + (self.width - layer_width) // 2
            layer_y = self.y + i * 15
            pygame.draw.polygon(screen, GREEN, [
                (layer_x + layer_width // 2, layer_y),
                (layer_x, layer_y + layer_height),
                (layer_x + layer_width, layer_y + layer_height)
            ])
    
    def draw_rock(self, screen):
        points = [
            (self.x + 10, self.y + self.height),
            (self.x, self.y + self.height // 2),
            (self.x + 15, self.y + 5),
            (self.x + self.width // 2, self.y),
            (self.x + self.width - 10, self.y + 5),
            (self.x + self.width, self.y + self.height // 2 + 5),
            (self.x + self.width - 5, self.y + self.height)
        ]
        pygame.draw.polygon(screen, DARK_GRAY, points)
        pygame.draw.polygon(screen, LIGHT_GRAY, [
            (self.x + 15, self.y + self.height - 5),
            (self.x + 8, self.y + self.height // 2 + 5),
            (self.x + 20, self.y + 10),
            (self.x + self.width // 2, self.y + 8),
            (self.x + self.width - 15, self.y + 12),
            (self.x + self.width - 8, self.y + self.height // 2 + 10),
            (self.x + self.width - 12, self.y + self.height - 5)
        ])
    
    def draw_snowman(self, screen):
        bottom_radius = 25
        middle_radius = 18
        top_radius = 12
        
        bottom_y = self.y + self.height - bottom_radius
        middle_y = bottom_y - bottom_radius - middle_radius + 5
        top_y = middle_y - middle_radius - top_radius + 5
        
        pygame.draw.circle(screen, WHITE, 
                          (self.x + self.width // 2, int(bottom_y)), bottom_radius)
        pygame.draw.circle(screen, LIGHT_GRAY, 
                          (self.x + self.width // 2, int(bottom_y)), bottom_radius, 2)
        
        pygame.draw.circle(screen, WHITE, 
                          (self.x + self.width // 2, int(middle_y)), middle_radius)
        pygame.draw.circle(screen, LIGHT_GRAY, 
                          (self.x + self.width // 2, int(middle_y)), middle_radius, 2)
        
        pygame.draw.circle(screen, WHITE, 
                          (self.x + self.width // 2, int(top_y)), top_radius)
        pygame.draw.circle(screen, LIGHT_GRAY, 
                          (self.x + self.width // 2, int(top_y)), top_radius, 2)
        
        pygame.draw.circle(screen, BLACK, 
                          (self.x + self.width // 2 - 4, int(top_y) - 2), 2)
        pygame.draw.circle(screen, BLACK, 
                          (self.x + self.width // 2 + 4, int(top_y) - 2), 2)
        
        pygame.draw.circle(screen, (255, 150, 150), 
                          (self.x + self.width // 2, int(top_y) + 3), 3)
        
        pygame.draw.polygon(screen, RED, [
            (self.x + self.width // 2, int(top_y) - top_radius - 8),
            (self.x + self.width // 2 - 12, int(top_y) - top_radius + 5),
            (self.x + self.width // 2 + 12, int(top_y) - top_radius + 5)
        ])
