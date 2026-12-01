import pygame
import random
import sys
from styles import StyleManager

# Инициализация Pygame
pygame.init()

# Константы
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60
CELL_SIZE = 40
GRID_WIDTH = 10
GRID_HEIGHT = 10
MINES_COUNT = 10

# Создание окна
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Minesweeper")
clock = pygame.time.Clock()

class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.is_mine = False
        self.is_revealed = False
        self.is_flagged = False
        self.neighbor_mines = 0
        self.rect = pygame.Rect(x * CELL_SIZE + 100, y * CELL_SIZE + 100, 
                              CELL_SIZE - 2, CELL_SIZE - 2)

    def draw(self, surface):
        if not self.is_revealed:
            color = StyleManager.get_color('gray')
            if self.is_flagged:
                # Флаг
                pygame.draw.rect(surface, color, self.rect)
                pygame.draw.rect(surface, StyleManager.get_color('danger'), 
                               (self.rect.x + 5, self.rect.y + 5, 
                                CELL_SIZE - 12, CELL_SIZE - 12))
            else:
                pygame.draw.rect(surface, color, self.rect)
        else:
            if self.is_mine:
                # Мина
                pygame.draw.rect(surface, StyleManager.get_color('danger'), self.rect)
            else:
                # Открытая клетка
                pygame.draw.rect(surface, StyleManager.get_color('light'), self.rect)
                if self.neighbor_mines > 0:
                    font = StyleManager.create_font('menu')
                    text = font.render(str(self.neighbor_mines), True, 
                                     StyleManager.get_color('dark'))
                    text_rect = text.get_rect(center=self.rect.center)
                    surface.blit(text, text_rect)

class Game:
    def __init__(self):
        self.grid = [[Cell(x, y) for x in range(GRID_WIDTH)] 
                    for y in range(GRID_HEIGHT)]
        self.game_over = False
        self.win = False
        self.place_mines()
        self.calculate_neighbors()
        self.revealed_count = 0
        self.show_help = False

    def place_mines(self):
        mines_placed = 0
        while mines_placed < MINES_COUNT:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            if not self.grid[y][x].is_mine:
                self.grid[y][x].is_mine = True
                mines_placed += 1

    def calculate_neighbors(self):
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if not self.grid[y][x].is_mine:
                    count = 0
                    for dy in [-1, 0, 1]:
                        for dx in [-1, 0, 1]:
                            if (0 <= y + dy < GRID_HEIGHT and 
                                0 <= x + dx < GRID_WIDTH and 
                                self.grid[y + dy][x + dx].is_mine):
                                count += 1
                    self.grid[y][x].neighbor_mines = count

    def reveal_cell(self, x, y):
        if (0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT and 
            not self.grid[y][x].is_revealed and 
            not self.grid[y][x].is_flagged):
            
            self.grid[y][x].is_revealed = True
            self.revealed_count += 1

            if self.grid[y][x].is_mine:
                self.game_over = True
                self.reveal_all()
            elif self.grid[y][x].neighbor_mines == 0:
                # Автоматическое открытие соседних клеток
                for dy in [-1, 0, 1]:
                    for dx in [-1, 0, 1]:
                        self.reveal_cell(x + dx, y + dy)

            # Проверка победы
            if (self.revealed_count == GRID_WIDTH * GRID_HEIGHT - MINES_COUNT and 
                not self.game_over):
                self.win = True

    def toggle_flag(self, x, y):
        if (0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT and 
            not self.grid[y][x].is_revealed):
            self.grid[y][x].is_flagged = not self.grid[y][x].is_flagged

    def reveal_all(self):
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                self.grid[y][x].is_revealed = True

    def draw(self, surface):
        # Фон
        surface.fill(StyleManager.get_color('dark'))
        
        # Сетка
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                self.grid[y][x].draw(surface)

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
                "ЛКМ - открыть клетку",
                "ПКМ - поставить/убрать флаг",
                "R - начать новую игру",
                "ESC - выход",
                "H - показать/скрыть помощь",
                "",
                "Правила:",
                "- Найдите все мины",
                "- Числа показывают количество мин вокруг",
                "- Флаги отмечают предполагаемые мины",
                "- Не наступайте на мину!"
            ]
            
            for i, text in enumerate(instructions):
                inst_text = StyleManager.render_text(text, 'menu')
                help_window.blit(inst_text, (20, 20 + i * 30))
            
            surface.blit(help_window, (WINDOW_WIDTH//2 - 200, WINDOW_HEIGHT//2 - 150))

        # Статус игры
        if self.game_over:
            game_over_text = StyleManager.render_text('GAME OVER', 'title')
            screen.blit(game_over_text, 
                       (WINDOW_WIDTH//2 - game_over_text.get_width()//2, 50))
        elif self.win:
            win_text = StyleManager.render_text('YOU WIN!', 'title')
            screen.blit(win_text, 
                       (WINDOW_WIDTH//2 - win_text.get_width()//2, 50))

        # Инструкции
        instructions = [
            "ЛКМ - открыть клетку",
            "ПКМ - поставить/убрать флаг",
            "R - начать заново",
            "ESC - выход"
        ]
        for i, text in enumerate(instructions):
            inst_text = StyleManager.render_text(text, 'menu')
            screen.blit(inst_text, (20, 20 + i * 30))

        return help_btn_rect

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
                if event.key == pygame.K_r:
                    game.reset()
                elif event.key == pygame.K_ESCAPE:
                    return  # Возвращаемся в лаунчер
                elif event.key == pygame.K_h:
                    show_help = not show_help
            elif event.type == pygame.MOUSEBUTTONDOWN:
                help_btn_rect = game.draw(screen)
                if help_btn_rect.collidepoint(event.pos):
                    show_help = not show_help
                elif not game.game_over and not game.win:
                    x = (event.pos[0] - 100) // CELL_SIZE
                    y = (event.pos[1] - 100) // CELL_SIZE
                    if event.button == 1:  # ЛКМ
                        game.reveal_cell(x, y)
                    elif event.button == 3:  # ПКМ
                        game.toggle_flag(x, y)

        help_btn_rect = game.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main() 