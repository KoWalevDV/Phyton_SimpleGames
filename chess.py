import pygame
import sys
from styles import StyleManager

# Инициализация Pygame
pygame.init()

# Константы
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 800
FPS = 60
BOARD_SIZE = 8
CELL_SIZE = WINDOW_WIDTH // BOARD_SIZE

# Создание окна
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Chess")
clock = pygame.time.Clock()

class Piece:
    def __init__(self, color, piece_type, x, y):
        self.color = color
        self.piece_type = piece_type
        self.x = x
        self.y = y
        self.has_moved = False
        self.rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        # Добавляем русские названия фигур
        self.names = {
            'p': 'Пешка',
            'r': 'Ладья',
            'n': 'Конь',
            'b': 'Слон',
            'q': 'Ферзь',
            'k': 'Король'
        }

    def draw(self, surface):
        # Фигура
        color = StyleManager.get_color('light') if self.color == 'white' else StyleManager.get_color('dark')
        pygame.draw.circle(surface, color, 
                         (self.x * CELL_SIZE + CELL_SIZE//2, 
                          self.y * CELL_SIZE + CELL_SIZE//2), 
                         CELL_SIZE // 3)
        
        # Обводка
        pygame.draw.circle(surface, StyleManager.get_color('gray'), 
                         (self.x * CELL_SIZE + CELL_SIZE//2, 
                          self.y * CELL_SIZE + CELL_SIZE//2), 
                         CELL_SIZE // 3, 2)

        # Буква фигуры
        font = StyleManager.create_font('menu')
        text = font.render(self.piece_type.upper(), True, 
                         StyleManager.get_color('dark') if self.color == 'white' 
                         else StyleManager.get_color('light'))
        text_rect = text.get_rect(center=(self.x * CELL_SIZE + CELL_SIZE//2, 
                                        self.y * CELL_SIZE + CELL_SIZE//2))
        surface.blit(text, text_rect)

    def get_valid_moves(self, board):
        moves = []
        if self.piece_type == 'p':  # Пешка
            direction = -1 if self.color == 'white' else 1
            # Ход вперед
            if 0 <= self.y + direction < BOARD_SIZE and not board[self.y + direction][self.x]:
                moves.append((self.x, self.y + direction))
                # Первый ход на две клетки
                if not self.has_moved and 0 <= self.y + 2*direction < BOARD_SIZE and not board[self.y + 2*direction][self.x]:
                    moves.append((self.x, self.y + 2*direction))
            # Взятие по диагонали
            for dx in [-1, 1]:
                if (0 <= self.x + dx < BOARD_SIZE and 
                    0 <= self.y + direction < BOARD_SIZE and 
                    board[self.y + direction][self.x + dx] and 
                    board[self.y + direction][self.x + dx].color != self.color):
                    moves.append((self.x + dx, self.y + direction))
        elif self.piece_type == 'r':  # Ладья
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                x, y = self.x + dx, self.y + dy
                while 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE:
                    if not board[y][x]:
                        moves.append((x, y))
                    elif board[y][x].color != self.color:
                        moves.append((x, y))
                        break
                    else:
                        break
                    x += dx
                    y += dy
        elif self.piece_type == 'n':  # Конь
            for dx, dy in [(1, 2), (2, 1), (2, -1), (1, -2),
                          (-1, -2), (-2, -1), (-2, 1), (-1, 2)]:
                x, y = self.x + dx, self.y + dy
                if (0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE and
                    (not board[y][x] or board[y][x].color != self.color)):
                    moves.append((x, y))
        elif self.piece_type == 'b':  # Слон
            for dx, dy in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                x, y = self.x + dx, self.y + dy
                while 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE:
                    if not board[y][x]:
                        moves.append((x, y))
                    elif board[y][x].color != self.color:
                        moves.append((x, y))
                        break
                    else:
                        break
                    x += dx
                    y += dy
        elif self.piece_type == 'q':  # Ферзь
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0),
                          (1, 1), (1, -1), (-1, 1), (-1, -1)]:
                x, y = self.x + dx, self.y + dy
                while 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE:
                    if not board[y][x]:
                        moves.append((x, y))
                    elif board[y][x].color != self.color:
                        moves.append((x, y))
                        break
                    else:
                        break
                    x += dx
                    y += dy
        elif self.piece_type == 'k':  # Король
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    if dx == 0 and dy == 0:
                        continue
                    x, y = self.x + dx, self.y + dy
                    if (0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE and
                        (not board[y][x] or board[y][x].color != self.color)):
                        moves.append((x, y))
        return moves

class Board:
    def __init__(self):
        self.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.setup_pieces()
        self.selected_piece = None
        self.current_player = 'white'
        self.valid_moves = []
        self.last_move = None
        self.check = False
        self.checkmate = False
        self.show_help = False

    def setup_pieces(self):
        # Пешки
        for x in range(BOARD_SIZE):
            self.board[1][x] = Piece('black', 'p', x, 1)
            self.board[6][x] = Piece('white', 'p', x, 6)

        # Остальные фигуры
        pieces = ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r']
        for x, piece in enumerate(pieces):
            self.board[0][x] = Piece('black', piece, x, 0)
            self.board[7][x] = Piece('white', piece, x, 7)

    def draw(self, surface):
        # Доска
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                color = StyleManager.get_color('light') if (x + y) % 2 == 0 else StyleManager.get_color('gray')
                pygame.draw.rect(surface, color,
                               (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

        # Подсветка последнего хода
        if self.last_move:
            start_x, start_y, end_x, end_y = self.last_move
            pygame.draw.rect(surface, StyleManager.get_color('info'),
                           (start_x * CELL_SIZE, start_y * CELL_SIZE,
                            CELL_SIZE, CELL_SIZE), 3)
            pygame.draw.rect(surface, StyleManager.get_color('info'),
                           (end_x * CELL_SIZE, end_y * CELL_SIZE,
                            CELL_SIZE, CELL_SIZE), 3)

        # Подсветка выбранной фигуры и возможных ходов
        if self.selected_piece:
            pygame.draw.rect(surface, StyleManager.get_color('primary'),
                           (self.selected_piece.x * CELL_SIZE,
                            self.selected_piece.y * CELL_SIZE,
                            CELL_SIZE, CELL_SIZE), 3)
            for x, y in self.valid_moves:
                pygame.draw.rect(surface, StyleManager.get_color('primary'),
                               (x * CELL_SIZE, y * CELL_SIZE,
                                CELL_SIZE, CELL_SIZE), 2)

        # Фигуры
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                piece = self.board[y][x]
                if piece:
                    piece.draw(surface)

        # Информация о текущем состоянии
        info_y = WINDOW_HEIGHT - 120
        # Текущий игрок
        player_text = StyleManager.render_text(f'Ход: {"Белые" if self.current_player == "white" else "Черные"}', 'menu')
        screen.blit(player_text, (20, info_y))

        # Информация о выбранной фигуре
        if self.selected_piece:
            piece_info = StyleManager.render_text(
                f'Выбрана: {self.selected_piece.names[self.selected_piece.piece_type]}', 'menu')
            screen.blit(piece_info, (20, info_y + 30))

        # Состояние игры
        if self.check:
            check_text = StyleManager.render_text('ШАХ!', 'title')
            screen.blit(check_text, (WINDOW_WIDTH - 150, info_y))
        elif self.checkmate:
            checkmate_text = StyleManager.render_text('ШАХ И МАТ!', 'title')
            screen.blit(checkmate_text, (WINDOW_WIDTH - 200, info_y))

        # Кнопка помощи
        help_btn_rect = pygame.Rect(WINDOW_WIDTH - 100, 20, 80, 40)
        pygame.draw.rect(screen, StyleManager.get_color('primary'), help_btn_rect, border_radius=10)
        help_text = StyleManager.render_text('?', 'menu')
        help_rect = help_text.get_rect(center=help_btn_rect.center)
        screen.blit(help_text, help_rect)

        # Окно помощи
        if self.show_help:
            help_window = pygame.Surface((400, 300))
            help_window.fill(StyleManager.get_color('dark'))
            pygame.draw.rect(help_window, StyleManager.get_color('light'), help_window.get_rect(), 2)
            
            instructions = [
                "Управление:",
                "ЛКМ - выбрать фигуру и сделать ход",
                "R - начать новую игру",
                "ESC - выход",
                "H - показать/скрыть помощь",
                "",
                "Правила:",
                "- Белые ходят первыми",
                "- Захватите короля противника",
                "- Шах - король под атакой",
                "- Шах и мат - конец игры"
            ]
            
            for i, text in enumerate(instructions):
                inst_text = StyleManager.render_text(text, 'menu')
                help_window.blit(inst_text, (20, 20 + i * 30))
            
            screen.blit(help_window, (WINDOW_WIDTH//2 - 200, WINDOW_HEIGHT//2 - 150))

        return help_btn_rect

    def handle_click(self, pos):
        x, y = pos[0] // CELL_SIZE, pos[1] // CELL_SIZE
        if 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE:
            if self.selected_piece:
                if (x, y) in self.valid_moves:
                    # Сохраняем последний ход
                    self.last_move = (self.selected_piece.x, self.selected_piece.y, x, y)
                    # Ход
                    self.board[y][x] = self.selected_piece
                    self.board[self.selected_piece.y][self.selected_piece.x] = None
                    self.selected_piece.x = x
                    self.selected_piece.y = y
                    self.selected_piece.has_moved = True
                    self.selected_piece = None
                    self.valid_moves = []
                    self.current_player = 'black' if self.current_player == 'white' else 'white'
                    # Проверка на шах
                    self.check = self.is_check()
                    # Проверка на мат
                    self.checkmate = self.is_checkmate()
                else:
                    # Отмена выбора
                    self.selected_piece = None
                    self.valid_moves = []
            elif self.board[y][x] and self.board[y][x].color == self.current_player:
                # Выбор фигуры
                self.selected_piece = self.board[y][x]
                self.valid_moves = self.selected_piece.get_valid_moves(self.board)

    def is_check(self):
        # Находим короля текущего игрока
        king_pos = None
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                if (self.board[y][x] and 
                    self.board[y][x].piece_type == 'k' and 
                    self.board[y][x].color == self.current_player):
                    king_pos = (x, y)
                    break
            if king_pos:
                break

        # Проверяем, может ли какая-либо фигура противника атаковать короля
        opponent_color = 'black' if self.current_player == 'white' else 'white'
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                if (self.board[y][x] and 
                    self.board[y][x].color == opponent_color):
                    moves = self.board[y][x].get_valid_moves(self.board)
                    if king_pos in moves:
                        return True
        return False

    def is_checkmate(self):
        if not self.check:
            return False
        
        # Проверяем все возможные ходы текущего игрока
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                if (self.board[y][x] and 
                    self.board[y][x].color == self.current_player):
                    moves = self.board[y][x].get_valid_moves(self.board)
                    for move_x, move_y in moves:
                        # Пробуем сделать ход
                        piece = self.board[y][x]
                        target = self.board[move_y][move_x]
                        self.board[move_y][move_x] = piece
                        self.board[y][x] = None
                        piece.x, piece.y = move_x, move_y
                        
                        # Проверяем, остается ли шах
                        still_check = self.is_check()
                        
                        # Отменяем ход
                        self.board[y][x] = piece
                        self.board[move_y][move_x] = target
                        piece.x, piece.y = x, y
                        
                        if not still_check:
                            return False
        return True

def main():
    board = Board()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    board = Board()
                elif event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_h:
                    board.show_help = not board.show_help
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # ЛКМ
                    help_btn_rect = board.draw(screen)
                    if help_btn_rect.collidepoint(event.pos):
                        board.show_help = not board.show_help
                    else:
                        board.handle_click(event.pos)

        screen.fill(StyleManager.get_color('dark'))
        board.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main() 