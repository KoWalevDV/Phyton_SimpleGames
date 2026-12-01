import pygame
import sys
from styles import StyleManager

# Инициализация Pygame
pygame.init()

# Константы
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600

# Создание окна
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Modern Pong - Customization")
clock = pygame.time.Clock()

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

class ColorButton(Button):
    def __init__(self, x, y, width, height, color):
        super().__init__(x, y, width, height, "", 'default')
        self.color = color
        self.hover_color = tuple(min(c + 30, 255) for c in color)

    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=self.style['border_radius'])
        pygame.draw.rect(surface, self.style['border_color'], self.rect, self.style['border_width'], border_radius=self.style['border_radius'])

def show_customization_menu(settings):
    # Создание фреймов
    color_frame = Frame(50, 200, 400, 300, "Цвет мяча")
    preview_frame = Frame(500, 200, 400, 300, "Предпросмотр")
    
    # Цвета для выбора
    colors = [
        StyleManager.get_color('light'),  # Белый
        StyleManager.get_color('danger'),  # Красный
        StyleManager.get_color('success'),  # Зеленый
        StyleManager.get_color('primary'),  # Синий
        StyleManager.get_color('warning'),  # Желтый
        (255, 0, 255),    # Пурпурный
        StyleManager.get_color('info'),    # Голубой
        (255, 165, 0),    # Оранжевый
    ]
    
    # Создание кнопок выбора цвета
    color_buttons = []
    for i, color in enumerate(colors):
        row = i // 4
        col = i % 4
        x = color_frame.rect.x + 50 + col * 80
        y = color_frame.rect.y + 60 + row * 80
        color_buttons.append(ColorButton(x, y, 60, 60, color))
    
    # Кнопки управления
    control_buttons = [
        Button(WINDOW_WIDTH//2 - 250, WINDOW_HEIGHT - 100, 200, 50, "Отмена", 'danger'),
        Button(WINDOW_WIDTH//2 + 50, WINDOW_HEIGHT - 100, 200, 50, "Применить", 'success')
    ]

    while True:
        screen.fill(StyleManager.get_color('dark'))
        
        # Отрисовка заголовка
        title = StyleManager.render_text("Кастомизация мяча", 'title')
        title_rect = title.get_rect(center=(WINDOW_WIDTH//2, 80))
        screen.blit(title, title_rect)

        # Отрисовка описания
        description = StyleManager.render_text("Выберите цвет мяча", 'description')
        desc_rect = description.get_rect(center=(WINDOW_WIDTH//2, 150))
        screen.blit(description, desc_rect)

        # Отрисовка фреймов
        color_frame.draw(screen)
        preview_frame.draw(screen)

        # Отрисовка предпросмотра мяча
        ball_radius = 30
        ball_x = preview_frame.rect.centerx
        ball_y = preview_frame.rect.centery
        pygame.draw.circle(screen, settings["ball_color"], (ball_x, ball_y), ball_radius)
        pygame.draw.circle(screen, StyleManager.get_color('light'), (ball_x, ball_y), ball_radius, 2)

        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return settings

            # Обработка нажатий на кнопки цвета
            for button in color_buttons:
                if button.handle_event(event):
                    settings["ball_color"] = button.color

            # Обработка кнопок управления
            for button in control_buttons:
                if button.handle_event(event):
                    if button.text == "Применить":
                        return settings
                    elif button.text == "Отмена":
                        return settings

        # Отрисовка кнопок
        for button in color_buttons + control_buttons:
            button.draw(screen)

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    settings = {
        "ball_color": StyleManager.get_color('light'),
        "ball_shape": "circle",
        "ball_pattern": "none"
    }
    settings = show_customization_menu(settings)
    print(f"Настройки: {settings}") 