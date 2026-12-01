import PyInstaller.__main__
import os

# Получаем текущую директорию
current_dir = os.path.dirname(os.path.abspath(__file__))

# Список всех файлов, которые нужно включить
files_to_include = [
    'launcher.py',
    'basketball.py',
    'minesweeper.py',
    'dino_runner.py',
    'ping_pong.py',
    'styles.py'
]

# Формируем список файлов для PyInstaller
datas = []
for file in files_to_include:
    datas.append(f'--add-data={file}{os.pathsep}.')

# Параметры для PyInstaller
options = [
    'launcher.py',  # Основной файл
    '--onefile',  # Создать один исполняемый файл
    '--noconsole',  # Не показывать консоль
    '--name=GameHub',  # Имя выходного файла
    '--icon=icon-gaming.ico',  # Обновленный путь к иконке
    '--clean',  # Очистить кэш перед сборкой
    '--windowed',  # Приложение без консоли
] + datas

# Запускаем PyInstaller
PyInstaller.__main__.run(options) 