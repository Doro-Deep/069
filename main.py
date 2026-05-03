import pygame
import random
import sys
import os
import traceback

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
        
        try:
            self.hud.init_fonts()
            self.start_screen.init_fonts()
            self.pause_screen.init_fonts()
            self.game_over_screen.init_fonts()
        except Exception as e:
            print(f"字体初始化警告: {e}")
        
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
        
        self.max_objects = 50
        
        self.pause_start_time = 0
        self.total_paused_time = 0
    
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
        
        self.pause_start_time = 0
        self.total_paused_time = 0
        
        self.state = GameState.PLAYING
    
    def spawn_obstacle(self):
        if len(self.obstacles) >= self.max_objects:
            return False
        
        obstacle_types = ["tree", "rock", "snowman"]
        obstacle_type = random.choice(obstacle_types)
        
        for _ in range(5):
            obstacle = Obstacle(obstacle_type)
            
            overlap = False
            for existing in self.obstacles:
                if abs(obstacle.x - existing.x) < obstacle.width + existing.width + 20:
                    overlap = True
                    break
            
            if not overlap:
                self.obstacles.append(obstacle)
                return True
        
        return False
    
    def spawn_coin(self):
        if len(self.coins) >= self.max_objects:
            return
        
        coin = Coin()
        self.coins.append(coin)
    
    def spawn_power_up(self):
        if len(self.power_ups) >= 10:
            return
        
        power_up_types = ["shield", "magnet", "speed"]
        power_up_type = random.choice(power_up_types)
        power_up = PowerUp(power_up_type)
        self.power_ups.append(power_up)
    
    def check_collision(self, rect1, rect2):
        if rect1 is None or rect2 is None:
            return False
        
        if rect1.width <= 0 or rect1.height <= 0:
            return False
        if rect2.width <= 0 or rect2.height <= 0:
            return False
        
        margin_x = max(1, min(5, rect1.width // 4, rect2.width // 4))
        margin_y = max(1, min(5, rect1.height // 4, rect2.height // 4))
        
        try:
            collision_rect1 = pygame.Rect(
                rect1.x + margin_x, rect1.y + margin_y,
                max(1, rect1.width - margin_x * 2), max(1, rect1.height - margin_y * 2)
            )
            collision_rect2 = pygame.Rect(
                rect2.x + margin_x, rect2.y + margin_y,
                max(1, rect2.width - margin_x * 2), max(1, rect2.height - margin_y * 2)
            )
            return collision_rect1.colliderect(collision_rect2)
        except:
            return rect1.colliderect(rect2)
    
    def handle_events(self):
        try:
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
                            self.pause_start_time = pygame.time.get_ticks()
                    
                    elif self.state == GameState.PAUSED:
                        if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                            self.state = GameState.PLAYING
                            paused_duration = pygame.time.get_ticks() - self.pause_start_time
                            self.total_paused_time += paused_duration
                            self.last_frame_time = pygame.time.get_ticks()
                    
                    elif self.state == GameState.GAME_OVER:
                        if event.key == pygame.K_SPACE:
                            self.state = GameState.START
                        elif event.key == pygame.K_q:
                            return False
        except Exception as e:
            print(f"事件处理错误: {e}")
        
        return True
    
    def update(self):
        if self.state != GameState.PLAYING:
            return
        
        try:
            current_time = pygame.time.get_ticks()
            delta_time = (current_time - self.last_frame_time) / 1000.0
            self.last_frame_time = current_time
            
            delta_time = min(delta_time, 0.1)
            
            elapsed_time = (current_time - self.start_time - self.total_paused_time) / 1000.0
            self.time_left = max(0, GAME_DURATION - elapsed_time)
            
            keys = pygame.key.get_pressed()
            if self.player:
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
                if self.spawn_obstacle():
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
            
            if self.player:
                player_rect = self.player.get_rect()
                
                for obstacle in self.obstacles[:]:
                    obstacle.update(self.game_speed)
                    
                    if obstacle.is_off_screen():
                        if not obstacle.passed:
                            self.player.score += 5
                        if obstacle in self.obstacles:
                            self.obstacles.remove(obstacle)
                        continue
                    
                    if self.check_collision(player_rect, obstacle.get_rect()):
                        self.player.take_damage()
                
                for coin in self.coins[:]:
                    coin.update(self.game_speed, self.player)
                    
                    if coin.is_off_screen():
                        if coin in self.coins:
                            self.coins.remove(coin)
                        continue
                    
                    if not coin.collected and self.check_collision(
                        player_rect, coin.get_rect()
                    ):
                        coin.collected = True
                        self.player.coins += 1
                        self.player.score += COIN_VALUE
                        if coin in self.coins:
                            self.coins.remove(coin)
                
                for power_up in self.power_ups[:]:
                    power_up.update(self.game_speed)
                    
                    if power_up.is_off_screen():
                        if power_up in self.power_ups:
                            self.power_ups.remove(power_up)
                        continue
                    
                    if not power_up.collected and self.check_collision(
                        player_rect, power_up.get_rect()
                    ):
                        power_up.collected = True
                        
                        if power_up.type == "shield":
                            self.player.activate_shield()
                        elif power_up.type == "magnet":
                            self.player.activate_magnet()
                        elif power_up.type == "speed":
                            self.player.activate_speed_boost()
                        
                        self.player.score += 25
                        if power_up in self.power_ups:
                            self.power_ups.remove(power_up)
                
                if self.player.lives <= 0:
                    self.game_over_reason = "生命值耗尽"
                    self.end_game()
                    return
                
                if self.time_left <= 0:
                    self.game_over_reason = "时间到"
                    self.end_game()
                    return
        
        except Exception as e:
            print(f"游戏更新错误: {e}")
            traceback.print_exc()
    
    def end_game(self):
        self.state = GameState.GAME_OVER
        
        try:
            if self.player and self.player.score > self.high_score:
                self.high_score = self.player.score
                self.is_new_high_score = True
                self.save_high_score(self.high_score)
        except Exception as e:
            print(f"保存分数错误: {e}")
    
    def draw(self):
        try:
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
                
                if self.player:
                    self.player.draw(self.screen)
                    self.hud.draw(self.screen, self.player, self.time_left, self.game_speed)
                
                if self.state == GameState.PAUSED:
                    self.pause_screen.draw(self.screen)
            
            elif self.state == GameState.GAME_OVER:
                for obstacle in self.obstacles:
                    obstacle.draw(self.screen)
                for coin in self.coins:
                    coin.draw(self.screen)
                if self.player:
                    self.player.draw(self.screen)
                
                self.game_over_screen.draw(
                    self.screen, 
                    self.player if self.player else Player(), 
                    self.is_new_high_score,
                    self.game_over_reason
                )
            
            pygame.display.flip()
        
        except Exception as e:
            print(f"绘制错误: {e}")
            traceback.print_exc()
    
    def run(self):
        running = True
        
        print("=" * 50)
        print("雪山滑板冲刺 - 游戏已启动")
        print("=" * 50)
        print("操作说明:")
        print("  ← → 或 A D: 左右移动")
        print("  P 或 ESC: 暂停游戏")
        print("  空格键: 开始/重新开始")
        print("=" * 50)
        
        try:
            while running:
                running = self.handle_events()
                self.update()
                self.draw()
                self.clock.tick(FPS)
        except Exception as e:
            print(f"游戏运行错误: {e}")
            traceback.print_exc()
        finally:
            print("游戏正在退出...")
            pygame.quit()
            sys.exit()


if __name__ == "__main__":
    game = SnowboardRush()
    game.run()
