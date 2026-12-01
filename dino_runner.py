import pygame
import random
import sys
from styles import StyleManager

# Инициализация Pygame
pygame.init()

# Константы
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600
FPS = 60
GROUND_Y = WINDOW_HEIGHT - 50

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Создание окна
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Dino Runner")
clock = pygame.time.Clock()

class Dino:
    def __init__(self):
        self.x = 100
        self.y = WINDOW_HEIGHT - 100
        self.width = 50
        self.height = 50
        self.jump_power = -20
        self.gravity = 1
        self.velocity = 0
        self.is_jumping = False
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def jump(self):
        if not self.is_jumping:
            self.velocity = self.jump_power
            self.is_jumping = True

    def update(self):
        # Гравитация
        self.velocity += self.gravity
        self.y += self.velocity

        # Проверка приземления
        if self.y > WINDOW_HEIGHT - 100:
            self.y = WINDOW_HEIGHT - 100
            self.velocity = 0
            self.is_jumping = False

        self.rect.y = self.y

    def draw(self, surface):
        pygame.draw.rect(surface, StyleManager.get_color('primary'), self.rect)

class Obstacle:
    def __init__(self):
        self.width = 30
        self.height = 50
        self.x = WINDOW_WIDTH
        self.y = WINDOW_HEIGHT - 100
        self.speed = 10
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self):
        self.x -= self.speed
        self.rect.x = self.x

    def draw(self, surface):
        pygame.draw.rect(surface, StyleManager.get_color('danger'), self.rect)

class Cloud:
    def __init__(self):
        self.width = random.randint(60, 100)
        self.height = random.randint(30, 50)
        self.x = WINDOW_WIDTH
        self.y = random.randint(50, 200)
        self.speed = random.randint(2, 5)
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self):
        self.x -= self.speed
        self.rect.x = self.x

    def draw(self, surface):
        pygame.draw.rect(surface, StyleManager.get_color('light'), self.rect)

class Game:
    def __init__(self):
        self.dino = Dino()
        self.obstacles = []
        self.clouds = []
        self.score = 0
        self.game_speed = 1
        self.spawn_timer = 0
        self.cloud_timer = 0
        self.game_over = False
        self.high_score = self.load_high_score()
        self.show_help = False
        self.last_obstacle_time = 0
        self.last_cloud_time = 0

    def load_high_score(self):
        try:
            with open('dino_high_score.txt', 'r') as f:
                return int(f.read())
        except:
            return 0

    def save_high_score(self):
        with open('dino_high_score.txt', 'w') as f:
            f.write(str(max(self.score, self.high_score)))

    def spawn_obstacle(self):
        if len(self.obstacles) == 0 or self.obstacles[-1].x < WINDOW_WIDTH - 300:
            self.obstacles.append(Obstacle())

    def spawn_cloud(self):
        if len(self.clouds) == 0 or self.clouds[-1].x < WINDOW_WIDTH - 200:
            self.clouds.append(Cloud())

    def update(self):
        if not self.game_over:
            self.dino.update()
            
            # Обновление препятствий
            for obstacle in self.obstacles[:]:
                obstacle.update()
                if obstacle.x < -obstacle.width:
                    self.obstacles.remove(obstacle)
                elif self.dino.rect.colliderect(obstacle.rect):
                    self.game_over = True

            # Обновление облаков
            for cloud in self.clouds[:]:
                cloud.update()
                if cloud.x < -cloud.width:
                    self.clouds.remove(cloud)

            # Спавн препятствий и облаков
            self.spawn_timer += 1
            self.cloud_timer += 1
            if self.spawn_timer >= 60:
                self.spawn_obstacle()
                self.spawn_timer = 0
            if self.cloud_timer >= 120:
                self.spawn_cloud()
                self.cloud_timer = 0

            # Увеличение счета
            self.score += 1
            if self.score % 500 == 0:
                self.game_speed += 0.5

    def draw(self, surface):
        # Фон
        surface.fill(StyleManager.get_color('dark'))
        
        # Земля
        pygame.draw.line(surface, StyleManager.get_color('light'),
                        (0, GROUND_Y), (WINDOW_WIDTH, GROUND_Y), 2)
        
        # Облака
        for cloud in self.clouds:
            cloud.draw(surface)
        
        # Препятствия
        for obstacle in self.obstacles:
            obstacle.draw(surface)
        
        # Динозавр
        self.dino.draw(surface)
        
        # Счет
        score_text = StyleManager.render_text(f'Счет: {self.score}', 'menu')
        surface.blit(score_text, (20, 20))
        
        # Рекорд
        high_score_text = StyleManager.render_text(f'Рекорд: {self.high_score}', 'menu')
        surface.blit(high_score_text, (20, 60))

        # Кнопка помощи
        help_btn_rect = pygame.Rect(WINDOW_WIDTH - 100, 20, 80, 40)
        pygame.draw.rect(surface, StyleManager.get_color('primary'), help_btn_rect, border_radius=10)
        help_text = StyleManager.render_text('?', 'menu')
        help_rect = help_text.get_rect(center=help_btn_rect.center)
        surface.blit(help_text, help_rect)

        # Окно помощи
        if self.show_help:
            help_window = pygame.Surface((400, 300))
            help_window.fill(StyleManager.get_color('dark'))
            pygame.draw.rect(help_window, StyleManager.get_color('light'), help_window.get_rect(), 2)
            
            instructions = [
                "Управление:",
                "ПРОБЕЛ - прыжок",
                "R - начать новую игру",
                "ESC - выход",
                "H - показать/скрыть помощь",
                "",
                "Правила:",
                "- Прыгайте через кактусы",
                "- Набирайте очки за выживание",
                "- Попробуйте побить рекорд!"
            ]
            
            for i, text in enumerate(instructions):
                inst_text = StyleManager.render_text(text, 'menu')
                help_window.blit(inst_text, (20, 20 + i * 30))
            
            surface.blit(help_window, (WINDOW_WIDTH//2 - 200, WINDOW_HEIGHT//2 - 150))

        return help_btn_rect

    def reset(self):
        self.__init__()

def main():
    # Инициализация
    game = Game()
    show_help = False

    # Основной игровой цикл
    running = True
    while running:
        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    game.jump()
                elif event.key == pygame.K_r:
                    game.reset()
                elif event.key == pygame.K_ESCAPE:
                    return  # Возвращаемся в лаунчер
                elif event.key == pygame.K_h:
                    show_help = not show_help
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # ЛКМ
                    help_btn_rect = game.draw(screen)
                    if help_btn_rect.collidepoint(event.pos):
                        show_help = not show_help

        game.update()
        help_btn_rect = game.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main() 