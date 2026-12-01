import pygame
import sys
import math
import os
from styles import StyleManager

# --- Константы ---
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 1100
FPS = 60

# --- Игры для лаунчера ---
GAMES = [
    {
        'name': 'Пинг-Понг',
        'module': 'ping_pong',
        'desc': 'Классический пинг-понг. ↑/↓ - движение ракетки.'
    },
    {
        'name': 'Дино-раннер',
        'module': 'dino_runner',
        'desc': 'Прыгающий и бегущий человек, как в Chrome. Управление: ПРОБЕЛ - прыжок, ESC - выход.'
    },
    {
        'name': 'Сапер',
        'module': 'minesweeper',
        'desc': 'Классический сапер. ЛКМ - открыть клетку, ПКМ - поставить флаг, R - начать заново.'
    },
    {
        'name': 'Баскетбол',
        'module': 'basketball',
        'desc': 'Бросай мяч в корзину! ЛКМ - прицелиться и бросить, R - начать заново.'
    },
    {
        'name': 'Шахматы',
        'module': 'chess',
        'desc': 'Классические шахматы. ЛКМ - выбрать фигуру и сделать ход.'
    },
]

# --- Pygame init ---
pygame.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption('Game Launcher')
clock = pygame.time.Clock()

# --- Круговое меню ---
def draw_circular_menu(selected_idx):
    center_x, center_y = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
    radius = 220
    icon_radius = 70
    angle_step = 2 * math.pi / len(GAMES)
    start_angle = -math.pi / 2  # Начинаем сверху

    for i, game in enumerate(GAMES):
        angle = start_angle + i * angle_step
        x = int(center_x + radius * math.cos(angle))
        y = int(center_y + radius * math.sin(angle))
        is_selected = (i == selected_idx)

        # Круглая кнопка
        color = StyleManager.get_color('primary') if is_selected else StyleManager.get_color('gray')
        pygame.draw.circle(screen, color, (x, y), icon_radius)
        pygame.draw.circle(screen, StyleManager.get_color('light'), (x, y), icon_radius, 4)

        # Название игры
        font = StyleManager.create_font('menu')
        text = font.render(game['name'], True, StyleManager.get_color('light'))
        text_rect = text.get_rect(center=(x, y))
        screen.blit(text, text_rect)

        # Если выбрана, показываем дополнительную информацию
        if is_selected:
            # Подсветка
            pygame.draw.circle(screen, StyleManager.get_color('primary'), (x, y), icon_radius + 10, 3)
            
            # Стрелка
            arrow_points = [
                (x, y - icon_radius - 20),
                (x - 10, y - icon_radius - 10),
                (x + 10, y - icon_radius - 10)
            ]
            pygame.draw.polygon(screen, StyleManager.get_color('primary'), arrow_points)

    # Центральный круг с названием выбранной игры
    pygame.draw.circle(screen, StyleManager.get_color('secondary'), (center_x, center_y), 90)
    selected_game = GAMES[selected_idx]['name']
    title = StyleManager.render_text(selected_game, 'subtitle')
    title_rect = title.get_rect(center=(center_x, center_y))
    screen.blit(title, title_rect)

# --- Описание выбранной игры ---
def draw_game_description(selected_idx):
    game = GAMES[selected_idx]
    desc = game['desc']
    name = game['name']
    # Название
    title = StyleManager.render_text(name, 'title')
    title_rect = title.get_rect(center=(WINDOW_WIDTH//2, 120))
    screen.blit(title, title_rect)
    # Описание
    font = StyleManager.create_font('description')
    lines = []
    words = desc.split(' ')
    line = ''
    for word in words:
        if font.size(line + word)[0] > 800:
            lines.append(line)
            line = ''
        line += word + ' '
    lines.append(line)
    for i, l in enumerate(lines):
        desc_surf = font.render(l, True, StyleManager.get_color('light'))
        desc_rect = desc_surf.get_rect(center=(WINDOW_WIDTH//2, 200 + i*35))
        screen.blit(desc_surf, desc_rect)

# --- Кнопка выхода ---
def draw_exit_button(is_hovered):
    btn_rect = pygame.Rect(WINDOW_WIDTH//2 - 100, WINDOW_HEIGHT - 90, 200, 60)
    color = StyleManager.get_color('danger') if is_hovered else StyleManager.get_color('gray')
    pygame.draw.rect(screen, color, btn_rect, border_radius=20)
    pygame.draw.rect(screen, StyleManager.get_color('light'), btn_rect, 3, border_radius=20)
    font = StyleManager.create_font('menu')
    text = font.render('ВЫХОД', True, StyleManager.get_color('light'))
    text_rect = text.get_rect(center=btn_rect.center)
    screen.blit(text, text_rect)
    return btn_rect

# --- Основной цикл лаунчера ---
def main():
    selected_idx = 0
    exit_hovered = False
    running = True
    while running:
        screen.fill(StyleManager.get_color('dark'))
        draw_circular_menu(selected_idx)
        draw_game_description(selected_idx)
        exit_btn_rect = draw_exit_button(exit_hovered)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RIGHT, pygame.K_d):
                    selected_idx = (selected_idx + 1) % len(GAMES)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    selected_idx = (selected_idx - 1) % len(GAMES)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    launch_game(selected_idx)
                elif event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEMOTION:
                exit_hovered = exit_btn_rect.collidepoint(event.pos)
                # Проверка наведения на иконки игр
                center_x, center_y = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
                radius = 220
                icon_radius = 70
                angle_step = 2 * math.pi / len(GAMES)
                start_angle = -math.pi / 2
                for i in range(len(GAMES)):
                    angle = start_angle + i * angle_step
                    x = int(center_x + radius * math.cos(angle))
                    y = int(center_y + radius * math.sin(angle))
                    if (event.pos[0] - x) ** 2 + (event.pos[1] - y) ** 2 <= icon_radius ** 2:
                        selected_idx = i
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if exit_btn_rect.collidepoint(event.pos):
                    running = False
                else:
                    # Проверка клика по иконкам игр
                    center_x, center_y = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
                    radius = 220
                    icon_radius = 70
                    angle_step = 2 * math.pi / len(GAMES)
                    start_angle = -math.pi / 2
                    for i in range(len(GAMES)):
                        angle = start_angle + i * angle_step
                        x = int(center_x + radius * math.cos(angle))
                        y = int(center_y + radius * math.sin(angle))
                        if (event.pos[0] - x) ** 2 + (event.pos[1] - y) ** 2 <= icon_radius ** 2:
                            selected_idx = i
                            launch_game(i)
        clock.tick(FPS)
    pygame.quit()
    sys.exit()

# --- Запуск выбранной игры ---
def launch_game(idx):
    game = GAMES[idx]
    if game['module'] == 'ping_pong':
        import ping_pong
        ping_pong.main()
    elif game['module'] == 'dino_runner':
        import dino_runner
        dino_runner.main()
    elif game['module'] == 'minesweeper':
        import minesweeper
        minesweeper.main()
    elif game['module'] == 'basketball':
        import basketball
        basketball.main()
    elif game['module'] == 'chess':
        import chess
        chess.main()
    else:
        show_stub(game['name'])

def show_stub(name):
    stub_running = True
    while stub_running:
        screen.fill(StyleManager.get_color('dark'))
        title = StyleManager.render_text(name, 'title')
        title_rect = title.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 40))
        screen.blit(title, title_rect)
        desc = StyleManager.render_text('Игра в разработке', 'menu')
        desc_rect = desc.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 + 40))
        screen.blit(desc, desc_rect)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                stub_running = False

if __name__ == '__main__':
    main() 