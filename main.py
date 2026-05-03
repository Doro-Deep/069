import pygame
import random
import sys
import os

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WHITE, BLACK,
    OBSTACLE_SPEED_BASE, OBSTACLE_SPEED_MAX, SPEED_INCREMENT,
    GAME_DURATION, COIN_VALUE
)
from player import Player
from obstacles import Obstacle
from items import Coin, PowerUp
from ui import SnowBackground, HUD, StartScreen, PauseScreen, GameOverScreen


class GameState:
    START = "start"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"


class SnowboardRush:
    def __init__(self):
        pygame.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("雪山滑板冲刺 - Snowboard Rush")
        self.clock = pygame.time.Clock()
        
        self.background = SnowBackground()
        self.hud = HUD()
        self.start_screen = StartScreen()
        self.pause_screen = PauseScreen()
        self.game_over_screen = GameOverScreen()
        
        self.hud.init_fonts()
        self.start_screen.init_fonts()
        self.pause_screen.init_fonts()
        self.game_over_screen.init_fonts()
        
        self.state = GameState.START
        self.high_score = self.load_high_score()
        
        self.player = None
        self.obstacles = []
        self.coins = []
        self.power_ups = []
        
        self.game_speed = OBSTACLE_SPEED_BASE
        self.time_left = GAME_DURATION
        self.start_time = 0
        self.last_frame_time = 0
        
        self.obstacle_spawn_timer = 0
        self.coin_spawn_timer = 0
        self.power_up_spawn_timer = 0
        
        self.game_over_reason = ""
        self.is_new_high_score = False
    
    def load_high_score(self):
        score_file = "high_score.txt"
        if os.path.exists(score_file):
            try:
                with open(score_file, "r") as f:
                    return int(f.read())
            except:
                return 0
        return 0
    
    def save_high_score(self, score):
        score_file = "high_score.txt"
        try:
            with open(score_file, "w") as f:
                f.write(str(score))
        except:
            pass
    
    def reset_game(self):
        self.player = Player()
        self.obstacles = []
        self.coins = []
        self.power_ups = []
        
        self.game_speed = OBSTACLE_SPEED_BASE
        self.time_left = GAME_DURATION
        self.start_time = pygame.time.get_ticks()
        self.last_frame_time = self.start_time
        
        self.obstacle_spawn_timer = 0
        self.coin_spawn_timer = 0
        self.power_up_spawn_timer = 0
        
        self.game_over_reason = ""
        self.is_new_high_score = False
        
        self.state = GameState.PLAYING
    
    def spawn_obstacle(self):
        obstacle_types = ["tree", "rock", "snowman"]
        obstacle_type = random.choice(obstacle_types)
        obstacle = Obstacle(obstacle_type)
        
        for existing in self.obstacles:
            if abs(obstacle.x - existing.x) < obstacle.width + existing.width:
                return
        
        self.obstacles.append(obstacle)
    
    def spawn_coin(self):
        coin = Coin()
        self.coins.append(coin)
    
    def spawn_power_up(self):
        power_up_types = ["shield", "magnet", "speed"]
        power_up_type = random.choice(power_up_types)
        power_up = PowerUp(power_up_type)
        self.power_ups.append(power_up)
    
    def check_collision(self, rect1, rect2):
        collision_rect1 = pygame.Rect(
            rect1.x + 5, rect1.y + 5,
            rect1.width - 10, rect1.height - 10
        )
        collision_rect2 = pygame.Rect(
            rect2.x + 5, rect2.y + 5,
            rect2.width - 10, rect2.height - 10
        )
        return collision_rect1.colliderect(collision_rect2)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.START:
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = GameState.PLAYING
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.START
                    elif event.key == pygame.K_q:
                        return False
        
        return True
    
    def update(self):
        if self.state != GameState.PLAYING:
            return
        
        current_time = pygame.time.get_ticks()
        delta_time = (current_time - self.last_frame_time) / 1000.0
        self.last_frame_time = current_time
        
        elapsed_time = (current_time - self.start_time) / 1000.0
        self.time_left = max(0, GAME_DURATION - elapsed_time)
        
        keys = pygame.key.get_pressed()
        self.player.update(keys)
        
        self.game_speed = min(
            OBSTACLE_SPEED_MAX,
            OBSTACLE_SPEED_BASE + elapsed_time * SPEED_INCREMENT
        )
        
        speed_factor = self.game_speed / OBSTACLE_SPEED_BASE
        self.background.update(speed_factor)
        
        self.obstacle_spawn_timer += delta_time
        spawn_interval = max(0.8, 2.0 - elapsed_time * 0.01)
        if self.obstacle_spawn_timer >= spawn_interval:
            self.spawn_obstacle()
            self.obstacle_spawn_timer = 0
        
        self.coin_spawn_timer += delta_time
        if self.coin_spawn_timer >= 1.0:
            if random.random() < 0.7:
                self.spawn_coin()
            self.coin_spawn_timer = 0
        
        self.power_up_spawn_timer += delta_time
        if self.power_up_spawn_timer >= 8.0:
            if random.random() < 0.5:
                self.spawn_power_up()
            self.power_up_spawn_timer = 0
        
        for obstacle in self.obstacles[:]:
            obstacle.update(self.game_speed)
            
            if obstacle.is_off_screen():
                if not obstacle.passed:
                    self.player.score += 5
                self.obstacles.remove(obstacle)
                continue
            
            if self.check_collision(self.player.get_rect(), obstacle.get_rect()):
                if self.player.take_damage():
                    pass
                
                if self.player.lives <= 0:
                    self.game_over_reason = "生命值耗尽"
                    self.end_game()
        
        for coin in self.coins[:]:
            coin.update(self.game_speed, self.player)
            
            if coin.is_off_screen():
                self.coins.remove(coin)
                continue
            
            if not coin.collected and self.check_collision(
                self.player.get_rect(), coin.get_rect()
            ):
                coin.collected = True
                self.player.coins += 1
                self.player.score += COIN_VALUE
                self.coins.remove(coin)
        
        for power_up in self.power_ups[:]:
            power_up.update(self.game_speed)
            
            if power_up.is_off_screen():
                self.power_ups.remove(power_up)
                continue
            
            if not power_up.collected and self.check_collision(
                self.player.get_rect(), power_up.get_rect()
            ):
                power_up.collected = True
                
                if power_up.type == "shield":
                    self.player.activate_shield()
                elif power_up.type == "magnet":
                    self.player.activate_magnet()
                elif power_up.type == "speed":
                    self.player.activate_speed_boost()
                
                self.player.score += 25
                self.power_ups.remove(power_up)
        
        if self.time_left <= 0:
            self.game_over_reason = "时间到"
            self.end_game()
    
    def end_game(self):
        self.state = GameState.GAME_OVER
        
        if self.player.score > self.high_score:
            self.high_score = self.player.score
            self.is_new_high_score = True
            self.save_high_score(self.high_score)
    
    def draw(self):
        self.background.draw(self.screen)
        
        if self.state == GameState.START:
            self.start_screen.draw(self.screen, self.high_score)
        
        elif self.state == GameState.PLAYING or self.state == GameState.PAUSED:
            for obstacle in self.obstacles:
                obstacle.draw(self.screen)
            
            for coin in self.coins:
                coin.draw(self.screen)
            
            for power_up in self.power_ups:
                power_up.draw(self.screen)
            
            self.player.draw(self.screen)
            self.hud.draw(self.screen, self.player, self.time_left, self.game_speed)
            
            if self.state == GameState.PAUSED:
                self.pause_screen.draw(self.screen)
        
        elif self.state == GameState.GAME_OVER:
            for obstacle in self.obstacles:
                obstacle.draw(self.screen)
            for coin in self.coins:
                coin.draw(self.screen)
            self.player.draw(self.screen)
            
            self.game_over_screen.draw(
                self.screen, 
                self.player, 
                self.is_new_high_score,
                self.game_over_reason
            )
        
        pygame.display.flip()
    
    def run(self):
        running = True
        
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = SnowboardRush()
    game.run()
