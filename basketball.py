import pygame
import random
import math
import sys
from styles import StyleManager

# Инициализация Pygame
pygame.init()

# Константы
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60

# Создание окна
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Basketball")
clock = pygame.time.Clock()

class Ball:
    def __init__(self):
        self.reset()
        self.aiming = False
        self.aim_start = None
        self.aim_end = None
        self.trajectory_points = []
        self.is_held = True
        self.bounce = 0.7
        self.friction = 0.98

    def reset(self):
        self.x = WINDOW_WIDTH // 2
        self.y = WINDOW_HEIGHT - 100
        self.radius = 20
        self.speed_x = 0
        self.speed_y = 0
        self.gravity = 0.3
        self.is_held = True
        self.rect = pygame.Rect(self.x - self.radius, self.y - self.radius,
                              self.radius * 2, self.radius * 2)

    def check_hoop_collision(self, hoop):
        # Проверяем, прошел ли мяч через кольцо
        if (self.y + self.radius > hoop.y - hoop.rim_width//2 and
            self.y - self.radius < hoop.y + hoop.rim_width//2 and
            self.x > hoop.x - hoop.width//2 and
            self.x < hoop.x + hoop.width//2 and
            self.speed_y > 0):  # Мяч движется вниз
            return True
        return False

    def start_aiming(self, pos):
        self.aiming = True
        self.aim_start = pos
        self.aim_end = pos

    def update_aim(self, pos):
        if self.aiming:
            self.aim_end = pos
            self.calculate_trajectory()

    def calculate_trajectory(self):
        if not self.aiming or not self.aim_start or not self.aim_end:
            return

        # Рассчитываем начальную скорость в обоих направлениях
        dx = self.aim_start[0] - self.aim_end[0]
        dy = self.aim_start[1] - self.aim_end[1]
        
        # Нормализуем и масштабируем скорость
        length = math.sqrt(dx * dx + dy * dy)
        if length > 0:
            dx = (dx / length) * 15
            dy = (dy / length) * 15

        # Рассчитываем точки траектории
        self.trajectory_points = []
        x, y = self.x, self.y
        vx, vy = dx, dy
        gravity = self.gravity

        for _ in range(100):
            self.trajectory_points.append((int(x), int(y)))
            x += vx
            y += vy
            vy += gravity

            if y > WINDOW_HEIGHT:
                break

    def shoot(self):
        if self.aiming and self.aim_start and self.aim_end:
            dx = self.aim_start[0] - self.aim_end[0]
            dy = self.aim_start[1] - self.aim_end[1]
            
            # Нормализуем и масштабируем скорость
            length = math.sqrt(dx * dx + dy * dy)
            if length > 0:
                self.speed_x = (dx / length) * 15
                self.speed_y = (dy / length) * 15
            
            self.aiming = False
            self.aim_start = None
            self.aim_end = None
            self.trajectory_points = []
            self.is_held = False

    def update(self):
        if not self.aiming and not self.is_held:
            self.x += self.speed_x
            self.y += self.speed_y
            self.speed_y += self.gravity
            self.speed_x *= self.friction

            # Отскок от стен
            if self.x - self.radius < 0:
                self.x = self.radius
                self.speed_x *= -self.bounce
            elif self.x + self.radius > WINDOW_WIDTH:
                self.x = WINDOW_WIDTH - self.radius
                self.speed_x *= -self.bounce

            # Отскок от пола
            if self.y + self.radius > WINDOW_HEIGHT:
                self.y = WINDOW_HEIGHT - self.radius
                self.speed_y *= -self.bounce
                # Если скорость стала слишком маленькой, останавливаем мяч
                if abs(self.speed_y) < 1:
                    self.speed_y = 0
                    self.speed_x = 0

            self.rect.x = self.x - self.radius
            self.rect.y = self.y - self.radius

    def draw(self, surface):
        # Рисуем траекторию прицеливания
        if self.aiming and len(self.trajectory_points) > 1:
            pygame.draw.lines(surface, StyleManager.get_color('light'), False, self.trajectory_points, 2)
            # Рисуем точки на траектории
            for point in self.trajectory_points[::5]:  # Каждая 5-я точка
                pygame.draw.circle(surface, StyleManager.get_color('primary'), point, 3)

        # Рисуем линию прицеливания
        if self.aiming and self.aim_start and self.aim_end:
            pygame.draw.line(surface, StyleManager.get_color('primary'), 
                           self.aim_start, self.aim_end, 2)

        # Рисуем мяч
        pygame.draw.circle(surface, StyleManager.get_color('primary'), 
                         (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, StyleManager.get_color('light'), 
                         (int(self.x), int(self.y)), self.radius, 2)

class Hoop:
    def __init__(self):
        self.reset()
        self.width = 60
        self.height = 60
        self.color = StyleManager.get_color('danger')

    def reset(self):
        self.is_left = random.choice([True, False])
        # Изменили диапазон высоты, чтобы корзина появлялась ниже
        self.y = random.randint(WINDOW_HEIGHT - 400, WINDOW_HEIGHT - 200)
        self.x = 50 if self.is_left else WINDOW_WIDTH - 50

    def draw(self, surface):
        # Рисуем красный квадрат
        pygame.draw.rect(surface, self.color,
                        (self.x - self.width//2,
                         self.y - self.height//2,
                         self.width,
                         self.height))

    def check_score(self, ball):
        # Увеличили область попадания
        if (ball.y + ball.radius > self.y - self.height//2 - 10 and
            ball.y - ball.radius < self.y + self.height//2 + 10 and
            ball.x > self.x - self.width//2 - 10 and
            ball.x < self.x + self.width//2 + 10 and
            ball.speed_y > 0):
            return True
        return False

class Game:
    def __init__(self):
        self.ball = Ball()
        self.hoop = Hoop()
        self.score = 0
        self.shots_left = 10
        self.game_over = False
        self.show_help = False
        self.load_high_score()

    def load_high_score(self):
        try:
            with open('basketball_high_score.txt', 'r') as f:
                self.high_score = int(f.read())
        except:
            self.high_score = 0

    def save_high_score(self):
        with open('basketball_high_score.txt', 'w') as f:
            f.write(str(max(self.score, self.high_score)))

    def shoot(self, power, angle):
        self.ball.is_held = False
        self.ball.velocity_x = power * math.cos(angle)
        self.ball.velocity_y = -power * math.sin(angle)
        self.shots_left -= 1

    def reset_ball(self):
        self.ball = Ball()

    def update(self):
        if not self.game_over:
            self.ball.update()
            
            # Проверка попадания
            if self.hoop.check_score(self.ball):
                self.score += 1
                self.reset_ball()
                self.hoop.reset()

            # Проверка окончания игры
            if self.shots_left == 0 and not self.ball.is_held and self.ball.velocity_y == 0:
                self.game_over = True
                self.save_high_score()

    def draw(self, surface):
        # Фон
        surface.fill(StyleManager.get_color('dark'))
        
        # Кольцо
        self.hoop.draw(surface)
        
        # Мяч
        self.ball.draw(surface)
        
        # Счет
        score_text = StyleManager.render_text(f'Счет: {self.score}', 'menu')
        surface.blit(score_text, (20, 20))
        
        # Осталось бросков
        shots_text = StyleManager.render_text(f'Бросков осталось: {self.shots_left}', 'menu')
        surface.blit(shots_text, (20, 60))
        
        # Рекорд
        high_score_text = StyleManager.render_text(f'Рекорд: {self.high_score}', 'menu')
        surface.blit(high_score_text, (20, 100))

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
                "ЛКМ - прицелиться и бросить мяч",
                "R - начать новую игру",
                "ESC - выход",
                "H - показать/скрыть помощь",
                "",
                "Правила:",
                "- У вас есть 10 бросков",
                "- За каждый мяч в кольцо +1 очко",
                "- Попробуйте побить рекорд!"
            ]
            
            for i, text in enumerate(instructions):
                inst_text = StyleManager.render_text(text, 'menu')
                help_window.blit(inst_text, (20, 20 + i * 30))
            
            surface.blit(help_window, (WINDOW_WIDTH//2 - 200, WINDOW_HEIGHT//2 - 150))

        return help_btn_rect

    def reset(self):
        self.__init__()

def load_high_score():
    try:
        with open('basketball_high_score.txt', 'r') as f:
            return int(f.read())
    except:
        return 0

def save_high_score(score):
    with open('basketball_high_score.txt', 'w') as f:
        f.write(str(score))

def draw_background(surface):
    # Рисуем фон (можно добавить какие-то декоративные элементы)
    pass

def main():
    # Инициализация
    ball = Ball()
    hoop = Hoop()
    score = 0
    high_score = load_high_score()
    game_over = False
    show_help = False

    # Основной игровой цикл
    running = True
    while running:
        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    # Сброс игры
                    ball.reset()
                    score = 0
                    game_over = False
                elif event.key == pygame.K_ESCAPE:
                    return  # Возвращаемся в лаунчер
                elif event.key == pygame.K_h:
                    show_help = not show_help
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not game_over and ball.is_held:
                    ball.start_aiming(event.pos)
            elif event.type == pygame.MOUSEMOTION:
                if ball.aiming:
                    ball.update_aim(event.pos)
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and ball.aiming:
                    ball.shoot()

        # Обновление
        if not game_over:
            ball.update()
            if not ball.is_held:
                if hoop.check_score(ball):
                    score += 1
                    if score > high_score:
                        high_score = score
                        save_high_score(high_score)
                    ball.reset()
                    hoop.reset()  # Перемещаем кольцо после попадания
                elif ball.y > WINDOW_HEIGHT and ball.speed_y == 0:  # Мяч остановился на полу
                    game_over = True

        # Отрисовка
        screen.fill(StyleManager.get_color('dark'))
        
        # Рисуем фон
        draw_background(screen)
        
        # Рисуем кольцо
        hoop.draw(screen)
        
        # Рисуем мяч
        ball.draw(screen)
        
        # Рисуем счет
        score_text = StyleManager.render_text(f'Счет: {score}', 'title')
        screen.blit(score_text, (20, 20))
        
        # Рисуем рекорд
        high_score_text = StyleManager.render_text(f'Рекорд: {high_score}', 'menu')
        screen.blit(high_score_text, (20, 70))

        # Кнопка помощи
        help_btn_rect = pygame.Rect(WINDOW_WIDTH - 100, 20, 80, 40)
        pygame.draw.rect(screen, StyleManager.get_color('primary'), help_btn_rect, border_radius=10)
        help_text = StyleManager.render_text('?', 'menu')
        help_rect = help_text.get_rect(center=help_btn_rect.center)
        screen.blit(help_text, help_rect)

        # Окно помощи
        if show_help:
            help_window = pygame.Surface((400, 300))
            help_window.fill(StyleManager.get_color('dark'))
            pygame.draw.rect(help_window, StyleManager.get_color('light'), help_window.get_rect(), 2)
            
            instructions = [
                "Управление:",
                "ЛКМ - прицелиться и бросить",
                "R - начать новую игру",
                "ESC - выход",
                "H - показать/скрыть помощь",
                "",
                "Правила:",
                "- Забросьте мяч в красный квадрат",
                "- После попадания квадрат меняет позицию",
                "- Игра заканчивается при промахе"
            ]
            
            for i, text in enumerate(instructions):
                inst_text = StyleManager.render_text(text, 'menu')
                help_window.blit(inst_text, (20, 20 + i * 30))
            
            screen.blit(help_window, (WINDOW_WIDTH//2 - 200, WINDOW_HEIGHT//2 - 150))

        # Экран окончания игры
        if game_over:
            game_over_text = StyleManager.render_text('ИГРА ОКОНЧЕНА', 'title')
            screen.blit(game_over_text, 
                       (WINDOW_WIDTH//2 - game_over_text.get_width()//2, 
                        WINDOW_HEIGHT//2 - 100))
            
            final_score_text = StyleManager.render_text(f'Счет: {score}', 'menu')
            screen.blit(final_score_text, 
                       (WINDOW_WIDTH//2 - final_score_text.get_width()//2, 
                        WINDOW_HEIGHT//2))
            
            restart_text = StyleManager.render_text('Нажмите R для новой игры', 'menu')
            screen.blit(restart_text, 
                       (WINDOW_WIDTH//2 - restart_text.get_width()//2, 
                        WINDOW_HEIGHT//2 + 50))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main() 