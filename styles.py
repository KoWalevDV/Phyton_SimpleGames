import pygame

# Цветовая палитра
COLORS = {
    'primary': (0, 100, 255),      # Основной цвет
    'secondary': (100, 150, 255),  # Вторичный цвет
    'success': (50, 255, 50),      # Цвет успеха
    'danger': (255, 50, 50),       # Цвет опасности
    'warning': (255, 255, 0),      # Цвет предупреждения
    'info': (0, 255, 255),         # Информационный цвет
    'light': (255, 255, 255),      # Светлый цвет
    'dark': (0, 0, 0),             # Темный цвет
    'gray': (100, 100, 100),       # Серый цвет
    'dark_gray': (50, 50, 50),     # Темно-серый цвет
}

# Стили для фреймов
FRAME_STYLES = {
    'default': {
        'background_color': COLORS['dark_gray'],
        'border_color': COLORS['secondary'],
        'border_width': 2,
        'border_radius': 15,
        'padding': 20,
        'title_color': COLORS['light'],
        'title_size': 40,
    },
    'primary': {
        'background_color': COLORS['primary'],
        'border_color': COLORS['light'],
        'border_width': 2,
        'border_radius': 15,
        'padding': 20,
        'title_color': COLORS['light'],
        'title_size': 40,
    }
}

# Стили для кнопок
BUTTON_STYLES = {
    'default': {
        'background_color': COLORS['gray'],
        'hover_color': COLORS['primary'],
        'border_color': COLORS['light'],
        'border_width': 2,
        'border_radius': 15,
        'text_color': COLORS['light'],
        'text_size': 60,
        'padding': 10,
    },
    'primary': {
        'background_color': COLORS['primary'],
        'hover_color': (0, 50, 150),
        'border_color': COLORS['light'],
        'border_width': 2,
        'border_radius': 15,
        'text_color': COLORS['light'],
        'text_size': 60,
        'padding': 10,
    },
    'success': {
        'background_color': COLORS['success'],
        'hover_color': (0, 200, 0),
        'border_color': COLORS['light'],
        'border_width': 2,
        'border_radius': 15,
        'text_color': COLORS['light'],
        'text_size': 60,
        'padding': 10,
    },
    'danger': {
        'background_color': COLORS['danger'],
        'hover_color': (200, 0, 0),
        'border_color': COLORS['light'],
        'border_width': 2,
        'border_radius': 15,
        'text_color': COLORS['light'],
        'text_size': 60,
        'padding': 10,
    }
}

# Стили для текста
TEXT_STYLES = {
    'title': {
        'color': COLORS['light'],
        'size': 100,
        'font': None,  # Используем системный шрифт
    },
    'subtitle': {
        'color': COLORS['light'],
        'size': 80,
        'font': None,
    },
    'menu': {
        'color': COLORS['light'],
        'size': 60,
        'font': None,
    },
    'settings': {
        'color': COLORS['light'],
        'size': 40,
        'font': None,
    },
    'description': {
        'color': COLORS['light'],
        'size': 30,
        'font': None,
    }
}

class StyleManager:
    @staticmethod
    def get_frame_style(style_name='default'):
        return FRAME_STYLES.get(style_name, FRAME_STYLES['default'])

    @staticmethod
    def get_button_style(style_name='default'):
        return BUTTON_STYLES.get(style_name, BUTTON_STYLES['default'])

    @staticmethod
    def get_text_style(style_name='menu'):
        return TEXT_STYLES.get(style_name, TEXT_STYLES['menu'])

    @staticmethod
    def get_color(color_name):
        return COLORS.get(color_name, COLORS['light'])

    @staticmethod
    def create_font(style_name):
        style = TEXT_STYLES.get(style_name, TEXT_STYLES['menu'])
        return pygame.font.Font(style['font'], style['size'])

    @staticmethod
    def render_text(text, style_name='menu'):
        style = TEXT_STYLES.get(style_name, TEXT_STYLES['menu'])
        font = pygame.font.Font(style['font'], style['size'])
        return font.render(text, True, style['color']) 