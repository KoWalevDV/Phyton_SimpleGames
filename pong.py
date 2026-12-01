import pygame
import sys
import random
import time
from menu import show_menu
from customization import show_customization_menu

# Инициализация Pygame
pygame.init()

# Константы
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 90
BALL_SIZE = 15
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 100, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
YELLOW = (255, 255, 0)

# Настройки сложности
DIFFICULTY_SETTINGS = {
    "easy": {
        "paddle_speed": 5,
        "ball_speed": 5,
        "ai_reaction": 0.7,
        "speed_increase": 1.05
    },
    "medium": {
        "paddle_speed": 7,
        "ball_speed": 7,
        "ai_reaction": 0.85,
        "speed_increase": 1.1
    },
    "hard": {
        "paddle_speed": 9,
        "ball_speed": 9,
        "ai_reaction": 1.0,
        "speed_increase": 1.15
    }
}

# Создание окна
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Modern Pong")
clock = pygame.time.Clock()

# Шрифты
score_font = pygame.font.Font(None, 74)
message_font = pygame.font.Font(None, 36)
timer_font = pygame.font.Font(None, 50)

class Paddle:
    def __init__(self, x, y, speed):
        self.rect = pygame.Rect(x, y, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.score = 0
        self.speed = speed
        self.color = WHITE

    def move(self, direction):
        if direction == "up" and self.rect.top > 0:
            self.rect.y -= self.speed
        if direction == "down" and self.rect.bottom < WINDOW_HEIGHT:
            self.rect.y += self.speed

    def draw(self):
        # Рисуем свечение
        glow_surface = pygame.Surface((PADDLE_WIDTH + 20, PADDLE_HEIGHT + 20), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*self.color, 50), (10, 10, PADDLE_WIDTH, PADDLE_HEIGHT), border_radius=10)
        screen.blit(glow_surface, (self.rect.x - 10, self.rect.y - 10))
        
        # Рисуем ракетку
        pygame.draw.rect(screen, self.color, self.rect, border_radius=10)

class Ball:
    def __init__(self, speed, color=WHITE, shape="circle", pattern="none"):
        self.speed = speed
        self.color = color
        self.shape = shape
        self.pattern = pattern
        self.reset()

    def reset(self):
        self.rect = pygame.Rect(WINDOW_WIDTH//2 - BALL_SIZE//2,
                              WINDOW_HEIGHT//2 - BALL_SIZE//2,
                              BALL_SIZE, BALL_SIZE)
        self.speed_x = self.speed * random.choice((1, -1))
        self.speed_y = self.speed * random.choice((1, -1))

    def move(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y

        if self.rect.top <= 0 or self.rect.bottom >= WINDOW_HEIGHT:
            self.speed_y *= -1

    def draw(self):
        # Рисуем свечение
        glow_surface = pygame.Surface((BALL_SIZE + 20, BALL_SIZE + 20), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*self.color, 50), (10, 10, BALL_SIZE, BALL_SIZE), border_radius=10)
        screen.blit(glow_surface, (self.rect.x - 10, self.rect.y - 10))
        
        # Рисуем мяч
        if self.shape == "circle":
            pygame.draw.rect(screen, self.color, self.rect, border_radius=10)
        elif self.shape == "square":
            pygame.draw.rect(screen, self.color, self.rect)
        elif self.shape == "triangle":
            points = [
                (self.rect.centerx, self.rect.top),
                (self.rect.right, self.rect.bottom),
                (self.rect.left, self.rect.bottom)
            ]
            pygame.draw.polygon(screen, self.color, points)

        # Рисуем паттерн
        if self.pattern == "stripes":
            for i in range(0, BALL_SIZE, 4):
                pygame.draw.line(screen, BLACK, 
                               (self.rect.left, self.rect.top + i),
                               (self.rect.right, self.rect.top + i))
        elif self.pattern == "checker":
            for i in range(0, BALL_SIZE, 8):
                for j in range(0, BALL_SIZE, 8):
                    if (i + j) % 16 == 0:
                        pygame.draw.rect(screen, BLACK,
                                       (self.rect.left + i, self.rect.top + j, 8, 8))

def show_game_over(winner):
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 128))
    screen.blit(overlay, (0, 0))
    
    text = message_font.render(f"Победитель: {winner}!", True, WHITE)
    text_rect = text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2))
    screen.blit(text, text_rect)
    
    pygame.display.flip()
    pygame.time.wait(2000)

def main():
    # Показываем меню и получаем настройки
    difficulty, settings = show_menu()
    game_settings = DIFFICULTY_SETTINGS[difficulty]
    
    # Создание объектов с учетом сложности
    player = Paddle(50, WINDOW_HEIGHT//2 - PADDLE_HEIGHT//2, game_settings["paddle_speed"])
    opponent = Paddle(WINDOW_WIDTH - 50 - PADDLE_WIDTH, WINDOW_HEIGHT//2 - PADDLE_HEIGHT//2, game_settings["paddle_speed"])
    ball = Ball(game_settings["ball_speed"], 
                settings["ball_color"],
                settings["ball_shape"],
                settings["ball_pattern"])
    
    # Цвета для разных уровней сложности
    if difficulty == "easy":
        player.color = GREEN
        opponent.color = GREEN
    elif difficulty == "medium":
        player.color = YELLOW
        opponent.color = YELLOW
    else:
        player.color = RED
        opponent.color = RED

    # Инициализация таймера
    start_time = time.time()
    game_time = settings["time_limit"]
    score_limit = settings["score_limit"]

    running = True
    while running:
        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        # Обработка ввода
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            player.move("up")
        if keys[pygame.K_s]:
            player.move("down")

        # Улучшенный ИИ для противника
        if random.random() < game_settings["ai_reaction"]:
            if opponent.rect.centery < ball.rect.centery:
                opponent.move("down")
            elif opponent.rect.centery > ball.rect.centery:
                opponent.move("up")

        # Движение мяча
        ball.move()

        # Проверка столкновений с ракетками
        if ball.rect.colliderect(player.rect) or ball.rect.colliderect(opponent.rect):
            ball.speed_x *= -game_settings["speed_increase"]
            ball.speed_y += random.uniform(-1, 1)

        # Проверка забитого гола
        if ball.rect.left <= 0:
            opponent.score += 1
            ball.reset()
        if ball.rect.right >= WINDOW_WIDTH:
            player.score += 1
            ball.reset()

        # Проверка условий окончания игры
        if settings["game_mode"] == "time":
            elapsed_time = time.time() - start_time
            if elapsed_time >= game_time:
                winner = "Игрок" if player.score > opponent.score else "Компьютер"
                show_game_over(winner)
                running = False
        elif settings["game_mode"] == "score":
            if player.score >= score_limit or opponent.score >= score_limit:
                winner = "Игрок" if player.score > opponent.score else "Компьютер"
                show_game_over(winner)
                running = False

        # Отрисовка
        screen.fill(BLACK)
        
        # Рисуем центральную линию с эффектом свечения
        for i in range(5):
            alpha = 100 - i * 20
            line_surface = pygame.Surface((2, WINDOW_HEIGHT), pygame.SRCALPHA)
            pygame.draw.line(line_surface, (*WHITE, alpha), (0, 0), (0, WINDOW_HEIGHT))
            screen.blit(line_surface, (WINDOW_WIDTH//2 - 2 + i, 0))
        
        # Отрисовка счета
        player_text = score_font.render(str(player.score), False, player.color)
        opponent_text = score_font.render(str(opponent.score), False, opponent.color)
        screen.blit(player_text, (WINDOW_WIDTH//4, 20))
        screen.blit(opponent_text, (3*WINDOW_WIDTH//4, 20))

        # Отрисовка таймера
        if settings["game_mode"] == "time":
            remaining_time = max(0, game_time - (time.time() - start_time))
            timer_text = timer_font.render(f"Время: {int(remaining_time)}", True, WHITE)
            screen.blit(timer_text, (WINDOW_WIDTH//2 - 100, 20))

        # Отрисовка объектов
        player.draw()
        opponent.draw()
        ball.draw()

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main() 