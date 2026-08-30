# -*- coding: utf-8 -*-
"""
constants.py
Усі константи гри: шляхи до файлів, кольори, розміри вікна, налаштування гри.
"""

import os

# ============================================================
#  ШЛЯХИ ДО ФАЙЛІВ
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")
DATA_DIR = os.path.join(BASE_DIR, "data")

QUESTIONS_FILE = os.path.join(DATA_DIR, "questions.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")

# Картинки (просто поклади свої файли з такими іменами в assets/images/)
BACKGROUND_MENU_IMG = os.path.join(IMAGES_DIR, "background_menu.jpg")
BACKGROUND_GAME_IMG = os.path.join(IMAGES_DIR, "background_game.jpg")
LOGO_IMG = os.path.join(IMAGES_DIR, "logo.png")

# Звуки (постав свої файли з такими іменами в assets/sounds/, формати .mp3/.ogg/.wav)
SOUND_CLICK = os.path.join(SOUNDS_DIR, "click.mp3")
SOUND_CORRECT = os.path.join(SOUNDS_DIR, "correct.mp3")
SOUND_WRONG = os.path.join(SOUNDS_DIR, "wrong.mp3")
SOUND_TIMEOUT = os.path.join(SOUNDS_DIR, "timeout.mp3")
SOUND_TICK = os.path.join(SOUNDS_DIR, "tick.mp3")          # цокання таймера (останні 10 сек)
SOUND_FIFTY = os.path.join(SOUNDS_DIR, "fifty.mp3")        # звук підказки 50/50
SOUND_WIN = os.path.join(SOUNDS_DIR, "win.mp3")            # звук перемоги (мільйон)
MUSIC_MENU = os.path.join(SOUNDS_DIR, "menu_music.mp3")
MUSIC_GAME = os.path.join(SOUNDS_DIR, "game_music.mp3")

# ============================================================
#  ЕКРАН
# ============================================================
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
GAME_TITLE = "Хто хоче стати мільйонером?"

# ============================================================
#  КОЛЬОРИ (темно-синій + золото-жовтий дизайн)
# ============================================================
NAVY_BG = (6, 14, 34)          # фон вікна (найтемніший)
DARK_BLUE = (11, 29, 64)       # основний колір кнопок
DARK_BLUE_2 = (18, 44, 92)     # градієнт / рамки
DARK_BLUE_HOVER = (26, 60, 118)  # колір кнопки при наведенні

GOLD = (255, 208, 0)           # основний золотий
GOLD_DARK = (184, 138, 8)      # темніший золотий (тінь/рамка)
GOLD_LIGHT = (255, 232, 140)   # світлий золотий (текст, підсвітка)

WHITE = (245, 245, 245)
BLACK = (0, 0, 0)
GREEN = (46, 196, 105)         # правильна відповідь
RED = (214, 48, 49)            # неправильна відповідь
GRAY = (130, 130, 140)

# ============================================================
#  НАЛАШТУВАННЯ ГРИ
# ============================================================
QUESTION_TIME = 60  # секунд на відповідь для КОЖНОГО питання

DIFFICULTIES = ["Легко", "Нормально", "Складно", "Дуже важко", "Мегамозг"]

# Скільки питань гравець проходить за одну гру (драбина призів)
QUESTIONS_PER_GAME = 15

# Драбина призів (як в оригінальному шоу), 15 рівнів
PRIZE_LADDER = [
    100, 200, 300, 500, 1_000,
    2_000, 4_000, 8_000, 16_000, 32_000,
    64_000, 125_000, 250_000, 500_000, 1_000_000,
]

# "Незгорані" суми - індекси в PRIZE_LADDER (0-based) після яких сума зберігається
# (5-те питання -> індекс 4, 10-те питання -> індекс 9)
SAFE_POINTS_INDEXES = [4, 9]

DEFAULT_MUSIC_VOLUME = 0.5
DEFAULT_SFX_VOLUME = 0.7
