from buildozer.specs.toolchain import ToolchainCL
import os

# Создаем spec файл для Buildozer
spec_content = """
[app]
title = GameHub
package.name = gamehub
package.domain = org.gamehub
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0

requirements = python3,kivy,pygame

orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 31
android.minapi = 21
android.ndk = 23b
android.sdk = 31
android.arch = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
"""

# Записываем spec файл
with open('buildozer.spec', 'w') as f:
    f.write(spec_content)

# Создаем main.py для Android
main_content = """
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
import subprocess
import sys
import os

class GameButton(Button):
    def __init__(self, game_name, **kwargs):
        super().__init__(**kwargs)
        self.game_name = game_name
        self.text = game_name
        self.size_hint = (1, None)
        self.height = '48dp'
        self.background_color = (0.2, 0.6, 1, 1)

class MainMenu(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        games = ['Chess', 'Basketball', 'Minesweeper', 'Dino Runner', 'Ping Pong']
        for game in games:
            btn = GameButton(game)
            btn.bind(on_press=self.launch_game)
            layout.add_widget(btn)
            
        self.add_widget(layout)
    
    def launch_game(self, instance):
        game_name = instance.game_name.lower().replace(' ', '_')
        try:
            # Запускаем игру как отдельный процесс
            subprocess.Popen([sys.executable, f'{game_name}.py'])
        except Exception as e:
            print(f"Error launching {game_name}: {e}")

class GameHubApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MainMenu(name='menu'))
        return sm

if __name__ == '__main__':
    GameHubApp().run()
"""

# Записываем main.py
with open('main.py', 'w') as f:
    f.write(main_content)

# Создаем requirements.txt для Android
android_requirements = """
kivy==2.2.1
pygame==2.5.2
buildozer==1.5.0
"""

with open('android_requirements.txt', 'w') as f:
    f.write(android_requirements)

print("""
Для сборки Android-приложения выполните следующие шаги:

1. Установите необходимые зависимости:
   pip install -r android_requirements.txt

2. Установите Buildozer:
   pip install buildozer

3. Инициализируйте проект:
   buildozer init

4. Соберите APK:
   buildozer android debug

После сборки APK-файл будет находиться в папке bin/
""") 