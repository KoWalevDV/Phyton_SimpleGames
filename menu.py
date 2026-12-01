import pygame
import sys
import json
import os
from styles import StyleManager

# Инициализация Pygame
pygame.init()

# Константы
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 100, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
YELLOW = (255, 255, 0)
GRAY = (100, 100, 100)
DARK_GRAY = (50, 50, 50)
LIGHT_BLUE = (100, 150, 255)

# Создание окна
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Modern Pong - Menu")
clock = pygame.time.Clock()

# Шрифты
title_font = pygame.font.Font(None, 100)
menu_font = pygame.font.Font(None, 60)
settings_font = pygame.font.Font(None, 40)
description_font = pygame.font.Font(None, 30)

# Стандартные настройки
DEFAULT_SETTINGS = {
    "game_mode": "infinite",  # infinite, time, score
    "time_limit": 180,  # в секундах
    "score_limit": 5,
    "ball_shape": "circle",
    "ball_color": (255, 255, 255),
    "ball_pattern": "none"
}

# Загрузка сохраненных настроек
def load_settings():
    if os.path.exists('settings.json'):
        with open('settings.json', 'r') as f:
            return json.load(f)
    return DEFAULT_SETTINGS.copy()

# Сохранение настроек
def save_settings(settings):
    with open('settings.json', 'w') as f:
        json.dump(settings, f)

class Frame:
    def __init__(self, x, y, width, height, title="", style='default'):
        self.rect = pygame.Rect(x, y, width, height)
        self.title = title
        self.style = StyleManager.get_frame_style(style)
        self.title_surface = StyleManager.render_text(title, 'settings')
        self.title_rect = self.title_surface.get_rect(centerx=self.rect.centerx, y=self.rect.y + 10)

    def draw(self, surface):
        # Рисуем фон фрейма
        pygame.draw.rect(surface, self.style['background_color'], self.rect, border_radius=self.style['border_radius'])
        pygame.draw.rect(surface, self.style['border_color'], self.rect, self.style['border_width'], border_radius=self.style['border_radius'])
        
        # Рисуем заголовок
        if self.title:
            surface.blit(self.title_surface, self.title_rect)

class Button:
    def __init__(self, x, y, width, height, text, style='default'):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.style = StyleManager.get_button_style(style)
        self.is_hovered = False

    def draw(self, surface):
        color = self.style['hover_color'] if self.is_hovered else self.style['background_color']
        pygame.draw.rect(surface, color, self.rect, border_radius=self.style['border_radius'])
        pygame.draw.rect(surface, self.style['border_color'], self.rect, self.style['border_width'], border_radius=self.style['border_radius'])
        
        text_surface = StyleManager.render_text(self.text, 'menu')
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_hovered:
                return True
        return False

class SettingsButton(Button):
    def __init__(self, x, y, width, height, text, value, style='default'):
        super().__init__(x, y, width, height, text, style)
        self.value = value

    def draw(self, surface):
        color = self.style['hover_color'] if self.is_hovered else self.style['background_color']
        pygame.draw.rect(surface, color, self.rect, border_radius=self.style['border_radius'])
        pygame.draw.rect(surface, self.style['border_color'], self.rect, self.style['border_width'], border_radius=self.style['border_radius'])
        
        text_surface = StyleManager.render_text(f"{self.text}: {self.value}", 'settings')
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

def show_settings_menu():
    settings = load_settings()
    
    # Создание фреймов
    difficulty_frame = Frame(50, 200, 300, 300, "Уровень сложности")
    settings_frame = Frame(400, 200, 500, 300, "Настройки игры")
    
    # Кнопки режима игры
    mode_buttons = [
        SettingsButton(settings_frame.rect.x + 50, settings_frame.rect.y + 60, 400, 40, "Режим", settings["game_mode"]),
        SettingsButton(settings_frame.rect.x + 50, settings_frame.rect.y + 110, 400, 40, "Время (сек)", settings["time_limit"]),
        SettingsButton(settings_frame.rect.x + 50, settings_frame.rect.y + 160, 400, 40, "Очки", settings["score_limit"]),
        SettingsButton(settings_frame.rect.x + 50, settings_frame.rect.y + 210, 400, 40, "Форма мяча", settings["ball_shape"]),
        SettingsButton(settings_frame.rect.x + 50, settings_frame.rect.y + 260, 400, 40, "Цвет мяча", "Выбрать"),
    ]
    
    # Кнопки выбора сложности
    difficulty_buttons = [
        Button(difficulty_frame.rect.x + 50, difficulty_frame.rect.y + 60, 200, 50, "Легкий", 'success'),
        Button(difficulty_frame.rect.x + 50, difficulty_frame.rect.y + 130, 200, 50, "Средний", 'warning'),
        Button(difficulty_frame.rect.x + 50, difficulty_frame.rect.y + 200, 200, 50, "Сложный", 'danger')
    ]
    
    # Кнопки управления
    control_buttons = [
        Button(WINDOW_WIDTH//2 - 250, WINDOW_HEIGHT - 100, 200, 50, "Кастомизация", 'primary'),
        Button(WINDOW_WIDTH//2 + 50, WINDOW_HEIGHT - 100, 200, 50, "Сохранить", 'success')
    ]

    while True:
        screen.fill(StyleManager.get_color('dark'))
        
        # Отрисовка заголовка
        title = StyleManager.render_text("PONG", 'title')
        title_rect = title.get_rect(center=(WINDOW_WIDTH//2, 80))
        screen.blit(title, title_rect)

        # Отрисовка описания
        description = StyleManager.render_text("Выберите уровень сложности и настройки", 'description')
        desc_rect = description.get_rect(center=(WINDOW_WIDTH//2, 150))
        screen.blit(description, desc_rect)

        # Отрисовка фреймов
        difficulty_frame.draw(screen)
        settings_frame.draw(screen)

        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "easy", settings

            # Обработка нажатий на кнопки настроек
            for button in mode_buttons:
                if button.handle_event(event):
                    if button.text == "Режим":
                        modes = ["infinite", "time", "score"]
                        current_index = modes.index(button.value)
                        button.value = modes[(current_index + 1) % len(modes)]
                        settings["game_mode"] = button.value
                    elif button.text == "Время (сек)":
                        settings["time_limit"] = (settings["time_limit"] + 30) % 360
                        button.value = settings["time_limit"]
                    elif button.text == "Очки":
                        settings["score_limit"] = (settings["score_limit"] + 1) % 11
                        button.value = settings["score_limit"]
                    elif button.text == "Форма мяча":
                        shapes = ["circle", "square", "triangle"]
                        current_index = shapes.index(button.value)
                        button.value = shapes[(current_index + 1) % len(shapes)]
                        settings["ball_shape"] = button.value
                    elif button.text == "Цвет мяча":
                        from customization import show_customization_menu
                        settings = show_customization_menu(settings)

            # Обработка нажатий на кнопки сложности
            for button, difficulty in zip(difficulty_buttons, ["easy", "medium", "hard"]):
                if button.handle_event(event):
                    return difficulty, settings

            # Обработка кнопок управления
            for button in control_buttons:
                if button.handle_event(event):
                    if button.text == "Сохранить":
                        save_settings(settings)
                        return "easy", settings
                    elif button.text == "Кастомизация":
                        from customization import show_customization_menu
                        settings = show_customization_menu(settings)

        # Отрисовка кнопок
        for button in mode_buttons + difficulty_buttons + control_buttons:
            button.draw(screen)

        pygame.display.flip()
        clock.tick(60)

def show_menu():
    return show_settings_menu()

def main():
    difficulty, settings = show_menu()
    print(f"Выбран уровень сложности: {difficulty}")
    print(f"Настройки: {settings}")
    # Запуск игры пинг-понг
    import ping_pong
    ping_pong.main(difficulty, settings)

if __name__ == "__main__":
    main() 