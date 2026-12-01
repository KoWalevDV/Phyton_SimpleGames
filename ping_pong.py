import pygame
import sys
import random
import math
from styles import StyleManager

# Инициализация Pygame
pygame.init()

# Константы
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600
FPS = 60

# Создание окна
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Ping Pong")
clock = pygame.time.Clock()

class Paddle:
    def __init__(self, x, y, is_player=True):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 100
        self.speed = 5
        self.is_player = is_player
        self.score = 0
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.color = StyleManager.get_color('primary')

    def move(self, up=True):
        if up and self.y > 0:
            self.y -= self.speed
        elif not up and self.y < WINDOW_HEIGHT - self.height:
            self.y += self.speed
        self.rect.y = self.y

    def ai_move(self, ball):
        if self.is_player:
            return
        
        # Простое ИИ для компьютера
        if ball.y < self.y + self.height/2:
            self.move(True)
        elif ball.y > self.y + self.height/2:
            self.move(False)

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)

class Ball:
    def __init__(self, shape="circle", color=(255, 255, 255), pattern="none"):
        self.shape = shape
        self.color = color
        self.pattern = pattern
        self.radius = 15
        self.reset()

    def reset(self):
        self.x = WINDOW_WIDTH // 2
        self.y = WINDOW_HEIGHT // 2
        self.speed = 7
        angle = random.uniform(-math.pi/4, math.pi/4)
        if random.random() > 0.5:
            angle += math.pi
        self.dx = self.speed * math.cos(angle)
        self.dy = self.speed * math.sin(angle)
        self.rect = pygame.Rect(self.x - self.radius, self.y - self.radius,
                              self.radius * 2, self.radius * 2)

    def update(self, player_paddle, ai_paddle):
        self.x += self.dx
        self.y += self.dy
        self.rect.x = self.x - self.radius
        self.rect.y = self.y - self.radius

        # Отскок от верхней и нижней стенки
        if self.y - self.radius <= 0 or self.y + self.radius >= WINDOW_HEIGHT:
            self.dy *= -1

        # Отскок от ракеток
        if self.rect.colliderect(player_paddle.rect) or self.rect.colliderect(ai_paddle.rect):
            self.dx *= -1.1  # Увеличиваем скорость при отскоке
            # Изменяем угол отскока в зависимости от места удара
            relative_intersect_y = (self.y - (player_paddle.y + player_paddle.height/2)) / (player_paddle.height/2)
            bounce_angle = relative_intersect_y * (math.pi/4)
            self.dy = self.speed * math.sin(bounce_angle)

        # Проверка на гол
        if self.x - self.radius <= 0:
            ai_paddle.score += 1
            self.reset()
        elif self.x + self.radius >= WINDOW_WIDTH:
            player_paddle.score += 1
            self.reset()

    def draw(self, surface):
        if self.shape == "circle":
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
            if self.pattern == "stripes":
                pygame.draw.line(surface, StyleManager.get_color('dark'),
                               (self.x - self.radius, self.y),
                               (self.x + self.radius, self.y), 3)
                pygame.draw.line(surface, StyleManager.get_color('dark'),
                               (self.x, self.y - self.radius),
                               (self.x, self.y + self.radius), 3)
        elif self.shape == "square":
            pygame.draw.rect(surface, self.color, self.rect)
        elif self.shape == "triangle":
            points = [
                (self.x, self.y - self.radius),
                (self.x - self.radius, self.y + self.radius),
                (self.x + self.radius, self.y + self.radius)
            ]
            pygame.draw.polygon(surface, self.color, points)

class Game:
    def __init__(self, difficulty="easy", settings=None):
        self.player = Paddle(50, WINDOW_HEIGHT//2 - 50, True)
        self.ai = Paddle(WINDOW_WIDTH - 70, WINDOW_HEIGHT//2 - 50, False)
        self.ball = Ball(settings.get("ball_shape", "circle"),
                        settings.get("ball_color", (255, 255, 255)),
                        settings.get("ball_pattern", "none"))
        self.difficulty = difficulty
        self.settings = settings
        self.game_over = False
        self.show_help = False
        self.time_left = settings.get("time_limit", 180) if settings.get("game_mode") == "time" else None
        self.score_limit = settings.get("score_limit", 5) if settings.get("game_mode") == "score" else None
        self.start_time = pygame.time.get_ticks()

    def update(self):
        if not self.game_over:
            # Управление игроком
            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP]:
                self.player.move(True)
            if keys[pygame.K_DOWN]:
                self.player.move(False)

            # ИИ противника
            if self.difficulty == "easy":
                self.ai.speed = 3
            elif self.difficulty == "medium":
                self.ai.speed = 5
            else:  # hard
                self.ai.speed = 7
            self.ai.ai_move(self.ball)

            # Обновление мяча
            self.ball.update(self.player, self.ai)

            # Проверка условий окончания игры
            if self.settings.get("game_mode") == "time":
                elapsed_time = (pygame.time.get_ticks() - self.start_time) / 1000
                self.time_left = max(0, self.settings["time_limit"] - elapsed_time)
                if self.time_left <= 0:
                    self.game_over = True
            elif self.settings.get("game_mode") == "score":
                if self.player.score >= self.score_limit or self.ai.score >= self.score_limit:
                    self.game_over = True

    def draw(self, surface):
        # Фон
        surface.fill(StyleManager.get_color('dark'))
        
        # Центральная линия
        pygame.draw.line(surface, StyleManager.get_color('light'),
                        (WINDOW_WIDTH//2, 0),
                        (WINDOW_WIDTH//2, WINDOW_HEIGHT), 2)
        
        # Ракетки
        self.player.draw(surface)
        self.ai.draw(surface)
        
        # Мяч
        self.ball.draw(surface)
        
        # Счет
        score_text = StyleManager.render_text(f"{self.player.score} - {self.ai.score}", 'title')
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH//2, 50))
        surface.blit(score_text, score_rect)

        # Время (если режим на время)
        if self.time_left is not None:
            time_text = StyleManager.render_text(f"Время: {int(self.time_left)}", 'menu')
            surface.blit(time_text, (20, 20))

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
                "↑/↓ - движение ракетки",
                "R - начать новую игру",
                "ESC - выход",
                "H - показать/скрыть помощь",
                "",
                "Правила:",
                "- Отбивайте мяч ракеткой",
                "- Набирайте очки за голы",
                "- Не пропускайте мяч!"
            ]
            
            for i, text in enumerate(instructions):
                inst_text = StyleManager.render_text(text, 'menu')
                help_window.blit(inst_text, (20, 20 + i * 30))
            
            surface.blit(help_window, (WINDOW_WIDTH//2 - 200, WINDOW_HEIGHT//2 - 150))

        # Экран окончания игры
        if self.game_over:
            game_over_text = StyleManager.render_text('ИГРА ОКОНЧЕНА', 'title')
            surface.blit(game_over_text, 
                        (WINDOW_WIDTH//2 - game_over_text.get_width()//2, 
                         WINDOW_HEIGHT//2 - 100))
            
            winner = "Игрок" if self.player.score > self.ai.score else "Компьютер"
            if self.player.score == self.ai.score:
                winner = "Ничья"
            winner_text = StyleManager.render_text(f'Победитель: {winner}', 'menu')
            surface.blit(winner_text, 
                        (WINDOW_WIDTH//2 - winner_text.get_width()//2, 
                         WINDOW_HEIGHT//2))
            
            restart_text = StyleManager.render_text('Нажмите R для новой игры', 'menu')
            surface.blit(restart_text, 
                        (WINDOW_WIDTH//2 - restart_text.get_width()//2, 
                         WINDOW_HEIGHT//2 + 50))

        return help_btn_rect

def main(difficulty="easy", settings=None):
    if settings is None:
        settings = {
            "game_mode": "infinite",
            "ball_shape": "circle",
            "ball_color": (255, 255, 255),
            "ball_pattern": "none"
        }
    
    game = Game(difficulty, settings)
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game.reset()
                elif event.key == pygame.K_ESCAPE:
                    return  # Возвращаемся в лаунчер
                elif event.key == pygame.K_h:
                    game.show_help = not game.show_help
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # ЛКМ
                    help_btn_rect = game.draw(screen)
                    if help_btn_rect.collidepoint(event.pos):
                        game.show_help = not game.show_help

        game.update()
        help_btn_rect = game.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main() 