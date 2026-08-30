# -*- coding: utf-8 -*-
"""
main.py
"Хто хоче стати мільйонером?" - гра на Python 3.12 + pygame.

Запуск:
    python main.py

Структура станів гри (game_state):
    MENU        - головне меню
    DIFFICULTY  - вибір складності
    SETTINGS    - налаштування звуку (мікшери музики та ефектів)
    GAME        - ігровий процес (питання/відповіді/таймер/підказки)
    TIMEOUT     - спливаюче вікно "час вичерпано"
    RESULT      - фінальний екран (виграш/програш)
"""

import os
import sys
import random

import pygame

from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, GAME_TITLE,
    NAVY_BG, DARK_BLUE, DARK_BLUE_2, DARK_BLUE_HOVER,
    GOLD, GOLD_DARK, GOLD_LIGHT, WHITE, BLACK, GREEN, RED, GRAY,
    QUESTION_TIME, DIFFICULTIES, QUESTIONS_PER_GAME,
    PRIZE_LADDER, SAFE_POINTS_INDEXES,
    BACKGROUND_MENU_IMG, BACKGROUND_GAME_IMG, LOGO_IMG,
    MUSIC_MENU, MUSIC_GAME,
)
from settings_manager import SettingsManager
from sound_manager import SoundManager
from ui_widgets import Button, Slider
from questions import get_game_questions


# ============================================================
#  ДОПОМІЖНІ ФУНКЦІЇ
# ============================================================

def load_image_safe(path, size=None):
    """
    Завантажує зображення з диску. Якщо файлу немає - повертає None
    (гра не падає, просто малює однотонний фон замість картинки).
    Постав власне фото за вказаним шляхом (див. constants.py), і воно
    автоматично підхопиться.
    """
    if not os.path.exists(path):
        return None
    try:
        img = pygame.image.load(path).convert_alpha()
        if size:
            img = pygame.transform.smoothscale(img, size)
        return img
    except pygame.error as e:
        print(f"[image] Не вдалося завантажити '{path}': {e}")
        return None


def format_prize(amount):
    return f"{amount:,} грн".replace(",", " ")


def draw_gradient_background(surface, top_color, bottom_color):
    """Малює вертикальний градієнт як фон (використовується, якщо немає фото)."""
    h = surface.get_height()
    w = surface.get_width()
    for y in range(h):
        ratio = y / h
        r = int(top_color[0] + (bottom_color[0] - top_color[0]) * ratio)
        g = int(top_color[1] + (bottom_color[1] - top_color[1]) * ratio)
        b = int(top_color[2] + (bottom_color[2] - top_color[2]) * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (w, y))


def wrap_text(text, font, max_width):
    """Розбиває довгий текст на рядки, щоб вміщувався у max_width пікселів."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        test = (current + " " + word).strip()
        if font.size(test)[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ============================================================
#  ГОЛОВНИЙ КЛАС ГРИ
# ============================================================

class MillionaireGame:
    STATE_MENU = "menu"
    STATE_DIFFICULTY = "difficulty"
    STATE_SETTINGS = "settings"
    STATE_GAME = "game"
    STATE_TIMEOUT_POPUP = "timeout_popup"
    STATE_ANSWER_REVEAL = "answer_reveal"
    STATE_RESULT = "result"

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        # ---------- Шрифти ----------
        # Для кирилиці краще використовувати системний шрифт, що підтримує укр. літери
        self.font_small = pygame.font.SysFont("arial", 20)
        self.font_medium = pygame.font.SysFont("arial", 26, bold=True)
        self.font_large = pygame.font.SysFont("arial", 40, bold=True)
        self.font_title = pygame.font.SysFont("arial", 60, bold=True)

        # ---------- Налаштування та звук ----------
        self.settings = SettingsManager()
        self.sound = SoundManager(self.settings)

        # ---------- Зображення (постав свої файли в assets/images/) ----------
        self.bg_menu_img = load_image_safe(BACKGROUND_MENU_IMG, (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.bg_game_img = load_image_safe(BACKGROUND_GAME_IMG, (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.logo_img = load_image_safe(LOGO_IMG)

        # ---------- Стан гри ----------
        self.state = self.STATE_MENU
        self.previous_state_before_settings = self.STATE_MENU

        self.selected_difficulty = None
        self.questions = []
        self.current_question_index = 0
        self.current_prize_index = -1  # індекс в PRIZE_LADDER (поточна вигранна сума)
        self.score_correct = 0

        self.answer_buttons = []
        self.hidden_options = set()  # індекси прихованих варіантів (для 50/50)
        self.fifty_used = False
        self.selected_answer_index = None
        self.reveal_timer_ms = 0  # затримка перед переходом до наступного питання

        self.timeout_reason_text = ""
        self.result_won = False
        self.result_prize = 0

        # ---------- Таймер питання ----------
        self.time_left = QUESTION_TIME
        self.last_tick_second = None
        self._question_start_ticks = 0

        self._build_menu_buttons()
        self._build_difficulty_buttons()
        self._build_settings_widgets()

        self.sound.play_music(MUSIC_MENU)

    # ============================================================
    #  ПОБУДОВА КНОПОК ЕКРАНІВ
    # ============================================================

    def _build_menu_buttons(self):
        btn_w, btn_h = 360, 70
        cx = SCREEN_WIDTH // 2
        self.btn_play = Button(
            (cx - btn_w // 2, 320, btn_w, btn_h), "Грати", self.font_large
        )
        self.btn_settings = Button(
            (cx - btn_w // 2, 410, btn_w, btn_h), "Налаштування", self.font_large
        )
        self.btn_quit = Button(
            (cx - btn_w // 2, 500, btn_w, btn_h), "Вийти", self.font_large
        )

    def _build_difficulty_buttons(self):
        self.difficulty_buttons = []
        btn_w, btn_h = 420, 65
        cx = SCREEN_WIDTH // 2
        start_y = 220
        gap = 85
        for i, diff in enumerate(DIFFICULTIES):
            rect = (cx - btn_w // 2, start_y + i * gap, btn_w, btn_h)
            self.difficulty_buttons.append(Button(rect, diff, self.font_medium))

        self.btn_back_from_difficulty = Button(
            (40, SCREEN_HEIGHT - 90, 200, 55), "Назад", self.font_medium
        )

    def _build_settings_widgets(self):
        slider_width = 500
        cx = SCREEN_WIDTH // 2
        self.slider_music = Slider(
            cx - slider_width // 2, 300, slider_width,
            self.settings.music_volume, "Гучність музики"
        )
        self.slider_sfx = Slider(
            cx - slider_width // 2, 420, slider_width,
            self.settings.sfx_volume, "Гучність звукових ефектів"
        )
        self.btn_back_from_settings = Button(
            (40, SCREEN_HEIGHT - 90, 200, 55), "Назад", self.font_medium
        )

    def _build_answer_buttons(self):
        """Створює 4 кнопки відповідей для поточного питання."""
        self.answer_buttons = []
        btn_w, btn_h = 900, 70
        cx = SCREEN_WIDTH // 2
        start_y = 430
        gap = 85
        letters = ["A", "Б", "В", "Г"]
        question = self.questions[self.current_question_index]
        for i, option_text in enumerate(question.options):
            rect = (cx - btn_w // 2, start_y + i * gap, btn_w, btn_h)
            label = f"{letters[i]}: {option_text}"
            btn = Button(rect, label, self.font_medium)
            self.answer_buttons.append(btn)

        self.btn_fifty = Button(
            (40, SCREEN_HEIGHT - 90, 140, 55), "50/50", self.font_medium,
            base_color=GOLD_DARK, text_color=BLACK, border_color=GOLD
        )

    # ============================================================
    #  ЛОГІКА ПОЧАТКУ ГРИ
    # ============================================================

    def start_new_game(self, difficulty):
        self.selected_difficulty = difficulty
        self.questions = get_game_questions(difficulty, QUESTIONS_PER_GAME)

        if not self.questions:
            # Немає жодного питання для цієї складності - повертаємось в меню
            self.timeout_reason_text = (
                f"Для складності '{difficulty}' ще немає питань.\n"
                f"Додай їх у data/questions.json"
            )
            self.state = self.STATE_MENU
            return

        self.current_question_index = 0
        self.current_prize_index = -1
        self.score_correct = 0
        self.fifty_used = False
        self.hidden_options = set()
        self.selected_answer_index = None

        self.sound.play_music(MUSIC_GAME)
        self._start_question()
        self.state = self.STATE_GAME

    def _start_question(self):
        """Готує нове питання: скидає таймер, кнопки, підказки-приховування."""
        self.hidden_options = set()
        self.selected_answer_index = None
        self._build_answer_buttons()

        self.time_left = QUESTION_TIME
        self.last_tick_second = QUESTION_TIME
        self._question_start_ticks = pygame.time.get_ticks()

        # Кнопка 50/50 недоступна, якщо вже використана
        self.btn_fifty.enabled = not self.fifty_used

    # ============================================================
    #  ПЕРЕВІРКА ТАЙМЕРА ПИТАННЯ
    # ============================================================

    def _update_timer(self):
        if self.state != self.STATE_GAME:
            return

        elapsed_ms = pygame.time.get_ticks() - self._question_start_ticks
        elapsed_sec = elapsed_ms / 1000.0
        self.time_left = max(0.0, QUESTION_TIME - elapsed_sec)

        current_second = int(self.time_left)
        # Звук цокання в останні 10 секунд (раз на секунду)
        if current_second != self.last_tick_second:
            self.last_tick_second = current_second
            if current_second <= 10 and current_second > 0:
                self.sound.play("tick")

        if self.time_left <= 0:
            self._handle_timeout()

    def _handle_timeout(self):
        """
        Спливає, коли ТАЙМЕР ПИТАННЯ ДІЙШОВ ДО КІНЦЯ:
        - показує вікно з інформацією про витрачений час,
        - зараховує відповідь як НЕПРАВИЛЬНУ,
        - після закриття вікна гра завершується (як в оригінальному шоу)
          АБО переходить до підсумку з поточним виграшем.
        """
        self.sound.play("timeout")
        self.timeout_reason_text = (
            f"Час вичерпано! Ви витратили усі {QUESTION_TIME} секунд на відповідь."
        )
        self.state = self.STATE_TIMEOUT_POPUP

    # ============================================================
    #  ПЕРЕВІРКА НАТИСКАННЯ КНОПКИ ВІДПОВІДІ + ПЕРЕВІРКА ПРАВИЛЬНОСТІ
    # ============================================================

    def _handle_answer_click(self, event):
        """
        1) ПЕРЕВІРКА, ЧИ КНОПКУ БУЛО НАТИСНУТО (button.is_clicked(event))
        2) ПЕРЕВІРКА, ЧИ ВІДПОВІДЬ ПРАВИЛЬНА (question.is_correct(index))
        """
        if self.selected_answer_index is not None:
            return  # відповідь вже обрана, чекаємо переходу до наступного питання

        question = self.questions[self.current_question_index]

        for i, btn in enumerate(self.answer_buttons):
            if i in self.hidden_options:
                continue  # приховані підказкою 50/50 кнопки не клікабельні

            # --- КРОК 1: чи натиснута САМЕ ЦЯ кнопка ---
            if btn.is_clicked(event):
                self.sound.play("click")
                self.selected_answer_index = i

                # --- КРОК 2: перевірка правильності обраної відповіді ---
                is_correct = question.is_correct(i)

                if is_correct:
                    btn.state = Button.STATE_CORRECT
                    self.sound.play("correct")
                    self.current_prize_index += 1
                    self.score_correct += 1
                else:
                    btn.state = Button.STATE_WRONG
                    self.sound.play("wrong")
                    # також підсвітимо правильну відповідь зеленим
                    self.answer_buttons[question.correct_index].state = Button.STATE_CORRECT

                for j, other_btn in enumerate(self.answer_buttons):
                    if j != i:
                        other_btn.enabled = False

                self.reveal_timer_ms = pygame.time.get_ticks()
                self.state = self.STATE_ANSWER_REVEAL
                return

    def _update_answer_reveal(self):
        """Невелика пауза (1.6 сек), щоб гравець побачив правильну/неправильну відповідь."""
        question = self.questions[self.current_question_index]
        if pygame.time.get_ticks() - self.reveal_timer_ms < 1600:
            return

        was_correct = question.is_correct(self.selected_answer_index)
        if was_correct:
            self._advance_to_next_question()
        else:
            self._finish_game(won=False)

    def _advance_to_next_question(self):
        self.current_question_index += 1
        if self.current_question_index >= len(self.questions):
            self._finish_game(won=True)
        else:
            self._start_question()
            self.state = self.STATE_GAME

    def _current_safe_prize(self):
        """Розраховує 'незгорану' суму на основі пройдених питань."""
        safe_prize = 0
        for idx in SAFE_POINTS_INDEXES:
            if self.current_prize_index >= idx:
                safe_prize = PRIZE_LADDER[idx]
        return safe_prize

    def _finish_game(self, won):
        self.result_won = won
        if won:
            self.result_prize = PRIZE_LADDER[-1]
            self.sound.play("win")
        else:
            self.result_prize = self._current_safe_prize()
        self.sound.play_music(MUSIC_MENU)
        self.state = self.STATE_RESULT

    # ============================================================
    #  ПІДКАЗКА 50/50
    # ============================================================

    def _use_fifty_fifty(self):
        """
        Підказка 50/50: прибирає 2 НЕправильні відповіді, залишаючи
        правильну + одну випадкову неправильну.
        """
        if self.fifty_used:
            return

        question = self.questions[self.current_question_index]
        wrong_indexes = [i for i in range(len(question.options)) if i != question.correct_index]
        random.shuffle(wrong_indexes)
        to_hide = wrong_indexes[:2]  # ховаємо 2 з 3 неправильних варіантів

        self.hidden_options.update(to_hide)
        for idx in to_hide:
            self.answer_buttons[idx].enabled = False
            self.answer_buttons[idx].set_text("")

        self.fifty_used = True
        self.btn_fifty.enabled = False
        self.sound.play("fifty")

    # ============================================================
    #  ОБРОБКА ПОДІЙ
    # ============================================================

    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if self.state == self.STATE_SETTINGS:
                    self.state = self.previous_state_before_settings
                elif self.state in (self.STATE_GAME, self.STATE_DIFFICULTY):
                    self.state = self.STATE_MENU

            if self.state == self.STATE_MENU:
                self._handle_menu_events(event, mouse_pos)
            elif self.state == self.STATE_DIFFICULTY:
                self._handle_difficulty_events(event, mouse_pos)
            elif self.state == self.STATE_SETTINGS:
                self._handle_settings_events(event, mouse_pos)
            elif self.state == self.STATE_GAME:
                self._handle_game_events(event, mouse_pos)
            elif self.state == self.STATE_TIMEOUT_POPUP:
                self._handle_timeout_popup_events(event, mouse_pos)
            elif self.state == self.STATE_RESULT:
                self._handle_result_events(event, mouse_pos)

    def _handle_menu_events(self, event, mouse_pos):
        if self.btn_play.is_clicked(event, mouse_pos):
            self.sound.play("click")
            self.state = self.STATE_DIFFICULTY
        elif self.btn_settings.is_clicked(event, mouse_pos):
            self.sound.play("click")
            self.previous_state_before_settings = self.STATE_MENU
            self.state = self.STATE_SETTINGS
        elif self.btn_quit.is_clicked(event, mouse_pos):
            self.running = False

    def _handle_difficulty_events(self, event, mouse_pos):
        for i, btn in enumerate(self.difficulty_buttons):
            if btn.is_clicked(event, mouse_pos):
                self.sound.play("click")
                self.start_new_game(DIFFICULTIES[i])
                return
        if self.btn_back_from_difficulty.is_clicked(event, mouse_pos):
            self.sound.play("click")
            self.state = self.STATE_MENU

    def _handle_settings_events(self, event, mouse_pos):
        if self.slider_music.handle_event(event):
            self.settings.set_music_volume(self.slider_music.value)
            self.sound.apply_volumes()
            self.settings.save()
        if self.slider_sfx.handle_event(event):
            self.settings.set_sfx_volume(self.slider_sfx.value)
            self.sound.apply_volumes()
            self.settings.save()

        if self.btn_back_from_settings.is_clicked(event, mouse_pos):
            self.sound.play("click")
            self.state = self.previous_state_before_settings

    def _handle_game_events(self, event, mouse_pos):
        # Кнопка виклику налаштувань прямо під час гри (пауза таймера не робиться навмисно,
        # щоб таймер відповідав реальному часу - за бажання можна додати паузу)
        if self.btn_fifty.is_clicked(event, mouse_pos):
            self.sound.play("click")
            self._use_fifty_fifty()
            return
        self._handle_answer_click(event)

    def _handle_timeout_popup_events(self, event, mouse_pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_timeout_ok.collidepoint(mouse_pos):
                self.sound.play("click")
                # Час вичерпано зараховується як неправильна відповідь -> кінець гри
                self._finish_game(won=False)

    def _handle_result_events(self, event, mouse_pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_result_menu.collidepoint(mouse_pos):
                self.sound.play("click")
                self.state = self.STATE_MENU

    # ============================================================
    #  ОНОВЛЕННЯ (UPDATE)
    # ============================================================

    def update(self):
        if self.state == self.STATE_GAME:
            self._update_timer()
        elif self.state == self.STATE_ANSWER_REVEAL:
            self._update_answer_reveal()

    # ============================================================
    #  МАЛЮВАННЯ ЕКРАНІВ
    # ============================================================

    def draw(self):
        if self.state == self.STATE_MENU:
            self._draw_menu()
        elif self.state == self.STATE_DIFFICULTY:
            self._draw_difficulty()
        elif self.state == self.STATE_SETTINGS:
            self._draw_settings()
        elif self.state in (self.STATE_GAME, self.STATE_ANSWER_REVEAL):
            self._draw_game()
        elif self.state == self.STATE_TIMEOUT_POPUP:
            self._draw_game()  # фон гри позаду попапу
            self._draw_timeout_popup()
        elif self.state == self.STATE_RESULT:
            self._draw_result()

        pygame.display.flip()

    def _draw_background(self, image):
        if image is not None:
            self.screen.blit(image, (0, 0))
        else:
            draw_gradient_background(self.screen, NAVY_BG, DARK_BLUE_2)

    def _draw_menu(self):
        self._draw_background(self.bg_menu_img)

        if self.logo_img:
            logo_rect = self.logo_img.get_rect(center=(SCREEN_WIDTH // 2, 150))
            self.screen.blit(self.logo_img, logo_rect)
        else:
            title_surf = self.font_title.render(GAME_TITLE, True, GOLD)
            title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 150))
            self.screen.blit(title_surf, title_rect)

        mouse_pos = pygame.mouse.get_pos()
        self.btn_play.draw(self.screen, mouse_pos)
        self.btn_settings.draw(self.screen, mouse_pos)
        self.btn_quit.draw(self.screen, mouse_pos)

    def _draw_difficulty(self):
        self._draw_background(self.bg_menu_img)

        title_surf = self.font_large.render("Оберіть складність", True, GOLD)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 140))
        self.screen.blit(title_surf, title_rect)

        mouse_pos = pygame.mouse.get_pos()
        for btn in self.difficulty_buttons:
            btn.draw(self.screen, mouse_pos)
        self.btn_back_from_difficulty.draw(self.screen, mouse_pos)

    def _draw_settings(self):
        self._draw_background(self.bg_menu_img)

        title_surf = self.font_large.render("Налаштування звуку", True, GOLD)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 160))
        self.screen.blit(title_surf, title_rect)

        self.slider_music.draw(self.screen, self.font_medium)
        self.slider_sfx.draw(self.screen, self.font_medium)

        mouse_pos = pygame.mouse.get_pos()
        self.btn_back_from_settings.draw(self.screen, mouse_pos)

    def _draw_game(self):
        self._draw_background(self.bg_game_img)
        mouse_pos = pygame.mouse.get_pos()

        question = self.questions[self.current_question_index]

        # ---- Верхня панель: номер питання, складність, поточний виграш ----
        info_text = (
            f"Питання {self.current_question_index + 1}/{len(self.questions)}   "
            f"|   Складність: {self.selected_difficulty}   "
            f"|   Виграш: {format_prize(self._current_display_prize())}"
        )
        info_surf = self.font_small.render(info_text, True, GOLD_LIGHT)
        self.screen.blit(info_surf, (30, 20))

        # ---- Таймер ----
        self._draw_timer(mouse_pos)

        # ---- Текст питання (з переносом рядків) ----
        box_rect = pygame.Rect(SCREEN_WIDTH // 2 - 500, 130, 1000, 150)
        pygame.draw.rect(self.screen, DARK_BLUE, box_rect, border_radius=16)
        pygame.draw.rect(self.screen, GOLD, box_rect, width=3, border_radius=16)

        lines = wrap_text(question.text, self.font_medium, box_rect.width - 40)
        total_h = len(lines) * 32
        start_y = box_rect.centery - total_h // 2
        for i, line in enumerate(lines):
            line_surf = self.font_medium.render(line, True, WHITE)
            line_rect = line_surf.get_rect(center=(box_rect.centerx, start_y + i * 32))
            self.screen.blit(line_surf, line_rect)

        # ---- Кнопки відповідей ----
        for btn in self.answer_buttons:
            btn.draw(self.screen, mouse_pos)

        # ---- Кнопка підказки 50/50 ----
        self.btn_fifty.draw(self.screen, mouse_pos)

        # ---- Драбина призів (справа) ----
        self._draw_prize_ladder()

    def _current_display_prize(self):
        if self.current_prize_index < 0:
            return 0
        return PRIZE_LADDER[self.current_prize_index]

    def _draw_timer(self, mouse_pos):
        """Малює коло/панель таймера з кольором, що змінюється при наближенні до 0."""
        timer_center = (SCREEN_WIDTH - 100, 90)
        radius = 55

        if self.time_left > 30:
            color = GREEN
        elif self.time_left > 10:
            color = GOLD
        else:
            color = RED

        pygame.draw.circle(self.screen, DARK_BLUE, timer_center, radius)
        pygame.draw.circle(self.screen, color, timer_center, radius, width=6)

        seconds_left = max(0, int(self.time_left) + 1) if self.time_left > 0 else 0
        time_surf = self.font_large.render(str(seconds_left), True, WHITE)
        time_rect = time_surf.get_rect(center=timer_center)
        self.screen.blit(time_surf, time_rect)

        label_surf = self.font_small.render("секунд", True, GOLD_LIGHT)
        label_rect = label_surf.get_rect(center=(timer_center[0], timer_center[1] + radius + 20))
        self.screen.blit(label_surf, label_rect)

    def _draw_prize_ladder(self):
        panel_w = 210
        panel_x = 20
        panel_y = 130
        row_h = 27
        visible_count = min(len(PRIZE_LADDER), 15)

        panel_rect = pygame.Rect(panel_x, panel_y, panel_w, row_h * visible_count + 10)
        pygame.draw.rect(self.screen, DARK_BLUE, panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, GOLD_DARK, panel_rect, width=2, border_radius=10)

        for i in range(visible_count - 1, -1, -1):
            row_index_from_bottom = visible_count - 1 - i
            y = panel_y + 5 + row_index_from_bottom * row_h
            is_current = (i == self.current_prize_index + 1) and self.state == self.STATE_GAME
            is_safe = i in SAFE_POINTS_INDEXES
            is_reached = i <= self.current_prize_index

            if is_current:
                row_color = GOLD
                text_color = BLACK
            elif is_reached:
                row_color = DARK_BLUE_2
                text_color = GOLD_LIGHT
            else:
                row_color = None
                text_color = WHITE if not is_safe else GOLD_LIGHT

            row_rect = pygame.Rect(panel_x + 4, y, panel_w - 8, row_h - 3)
            if row_color:
                pygame.draw.rect(self.screen, row_color, row_rect, border_radius=6)

            num_text = f"{i + 1}. {format_prize(PRIZE_LADDER[i])}"
            num_surf = self.font_small.render(num_text, True, text_color)
            self.screen.blit(num_surf, (panel_x + 10, y + 4))

    def _draw_timeout_popup(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        box_w, box_h = 640, 300
        box_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - box_w // 2, SCREEN_HEIGHT // 2 - box_h // 2, box_w, box_h
        )
        pygame.draw.rect(self.screen, DARK_BLUE, box_rect, border_radius=20)
        pygame.draw.rect(self.screen, GOLD, box_rect, width=4, border_radius=20)

        title_surf = self.font_large.render("Час вийшов!", True, RED)
        title_rect = title_surf.get_rect(center=(box_rect.centerx, box_rect.top + 60))
        self.screen.blit(title_surf, title_rect)

        lines = wrap_text(self.timeout_reason_text, self.font_medium, box_w - 60)
        for i, line in enumerate(lines):
            line_surf = self.font_medium.render(line, True, WHITE)
            line_rect = line_surf.get_rect(center=(box_rect.centerx, box_rect.top + 130 + i * 32))
            self.screen.blit(line_surf, line_rect)

        self.btn_timeout_ok = pygame.Rect(box_rect.centerx - 100, box_rect.bottom - 80, 200, 55)
        mouse_pos = pygame.mouse.get_pos()
        hover = self.btn_timeout_ok.collidepoint(mouse_pos)
        pygame.draw.rect(self.screen, DARK_BLUE_HOVER if hover else GOLD_DARK,
                          self.btn_timeout_ok, border_radius=12)
        pygame.draw.rect(self.screen, GOLD, self.btn_timeout_ok, width=3, border_radius=12)
        ok_surf = self.font_medium.render("Зрозуміло", True, WHITE)
        ok_rect = ok_surf.get_rect(center=self.btn_timeout_ok.center)
        self.screen.blit(ok_surf, ok_rect)

    def _draw_result(self):
        self._draw_background(self.bg_menu_img)

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        self.screen.blit(overlay, (0, 0))

        if self.result_won:
            title_text = "Вітаємо! Ви виграли МІЛЬЙОН!"
            title_color = GOLD
        else:
            title_text = "Гру завершено"
            title_color = GOLD

        title_surf = self.font_title.render(title_text, True, title_color)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 220))
        self.screen.blit(title_surf, title_rect)

        prize_surf = self.font_large.render(
            f"Ваш виграш: {format_prize(self.result_prize)}", True, WHITE
        )
        prize_rect = prize_surf.get_rect(center=(SCREEN_WIDTH // 2, 300))
        self.screen.blit(prize_surf, prize_rect)

        stats_surf = self.font_medium.render(
            f"Правильних відповідей: {self.score_correct} / {len(self.questions)}",
            True, GOLD_LIGHT
        )
        stats_rect = stats_surf.get_rect(center=(SCREEN_WIDTH // 2, 350))
        self.screen.blit(stats_surf, stats_rect)

        self.btn_result_menu = pygame.Rect(SCREEN_WIDTH // 2 - 150, 440, 300, 65)
        mouse_pos = pygame.mouse.get_pos()
        hover = self.btn_result_menu.collidepoint(mouse_pos)
        pygame.draw.rect(self.screen, DARK_BLUE_HOVER if hover else DARK_BLUE,
                          self.btn_result_menu, border_radius=14)
        pygame.draw.rect(self.screen, GOLD, self.btn_result_menu, width=3, border_radius=14)
        menu_surf = self.font_medium.render("У головне меню", True, GOLD_LIGHT)
        menu_rect = menu_surf.get_rect(center=self.btn_result_menu.center)
        self.screen.blit(menu_surf, menu_rect)

    # ============================================================
    #  ГОЛОВНИЙ ЦИКЛ
    # ============================================================

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = MillionaireGame()
    game.run()
