# -*- coding: utf-8 -*-
"""
ui_widgets.py
Багаторазові UI-елементи: кнопка (Button) з ПЕРЕВІРКОЮ НАТИСКАННЯ
та слайдер (Slider) для мікшера гучності у вікні Налаштувань.

Дизайн: темно-синій фон кнопки + золото-жовта рамка/текст.
"""

import pygame

from constants import (
    DARK_BLUE, DARK_BLUE_HOVER, GOLD, GOLD_DARK, GOLD_LIGHT,
    WHITE, GREEN, RED, GRAY, BLACK,
)


class Button:
    """
    Кнопка з перевіркою: чи наведена миша (is_hovered) та
    чи саме ЦЯ кнопка була НАТИСНУТА (is_clicked).
    """

    STATE_NORMAL = "normal"
    STATE_CORRECT = "correct"
    STATE_WRONG = "wrong"
    STATE_DISABLED = "disabled"

    def __init__(self, rect, text, font, base_color=DARK_BLUE,
                 hover_color=DARK_BLUE_HOVER, text_color=GOLD_LIGHT,
                 border_color=GOLD, border_width=3, border_radius=14):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.base_color = base_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_color = border_color
        self.border_width = border_width
        self.border_radius = border_radius
        self.state = self.STATE_NORMAL
        self.enabled = True

    def set_text(self, text):
        self.text = text

    def is_hovered(self, mouse_pos):
        return self.enabled and self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event, mouse_pos=None):
        """
        ПЕРЕВІРКА НАТИСКАННЯ КНОПКИ.
        Повертає True, якщо в даній події (event) відбулось ліве
        натискання миші саме в межах цієї кнопки.
        Використання:
            for event in pygame.event.get():
                if button.is_clicked(event):
                    ... обробка натискання ...
        """
        if not self.enabled:
            return False
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return False
        pos = mouse_pos if mouse_pos is not None else event.pos
        return self.rect.collidepoint(pos)

    def draw(self, surface, mouse_pos=None):
        if mouse_pos is None:
            mouse_pos = pygame.mouse.get_pos()

        # Колір заливки залежно від стану
        if self.state == self.STATE_CORRECT:
            fill_color = GREEN
            border = WHITE
        elif self.state == self.STATE_WRONG:
            fill_color = RED
            border = WHITE
        elif not self.enabled:
            fill_color = GRAY
            border = GRAY
        elif self.is_hovered(mouse_pos):
            fill_color = self.hover_color
            border = GOLD_LIGHT
        else:
            fill_color = self.base_color
            border = self.border_color

        pygame.draw.rect(surface, fill_color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(surface, border, self.rect, width=self.border_width,
                          border_radius=self.border_radius)

        text_surf = self.font.render(self.text, True,
                                      WHITE if self.state in (self.STATE_CORRECT, self.STATE_WRONG)
                                      else self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def reset_state(self):
        self.state = self.STATE_NORMAL


class Slider:
    """
    Горизонтальний слайдер гучності (0.0 - 1.0) для мікшера
    музики/звукових ефектів у вікні Налаштувань.
    """

    def __init__(self, x, y, width, initial_value=0.5, label=""):
        self.track_rect = pygame.Rect(x, y, width, 8)
        self.width = width
        self.x = x
        self.y = y
        self.value = max(0.0, min(1.0, initial_value))
        self.label = label
        self.dragging = False
        self.handle_radius = 14

    def _handle_pos(self):
        hx = self.x + int(self.value * self.width)
        hy = self.y + self.track_rect.height // 2
        return hx, hy

    def handle_rect(self):
        hx, hy = self._handle_pos()
        return pygame.Rect(hx - self.handle_radius, hy - self.handle_radius,
                            self.handle_radius * 2, self.handle_radius * 2)

    def handle_event(self, event):
        """Обробка подій миші для перетягування повзунка. Повертає True, якщо значення змінилось."""
        changed = False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.handle_rect().collidepoint(event.pos) or self.track_rect.collidepoint(event.pos):
                self.dragging = True
                changed = self._set_value_from_x(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            changed = self._set_value_from_x(event.pos[0])
        return changed

    def _set_value_from_x(self, mouse_x):
        old_value = self.value
        rel_x = mouse_x - self.x
        self.value = max(0.0, min(1.0, rel_x / self.width))
        return abs(self.value - old_value) > 1e-6

    def draw(self, surface, font):
        # Підпис + відсоток
        label_surf = font.render(f"{self.label}: {int(self.value * 100)}%", True, GOLD_LIGHT)
        surface.blit(label_surf, (self.x, self.y - 36))

        # Трек (фон повзунка)
        pygame.draw.rect(surface, DARK_BLUE, self.track_rect, border_radius=4)
        pygame.draw.rect(surface, GOLD_DARK, self.track_rect, width=2, border_radius=4)

        # Заповнена частина треку (золота)
        filled_width = int(self.value * self.width)
        if filled_width > 0:
            filled_rect = pygame.Rect(self.x, self.y, filled_width, self.track_rect.height)
            pygame.draw.rect(surface, GOLD, filled_rect, border_radius=4)

        # Повзунок (гурток)
        hx, hy = self._handle_pos()
        pygame.draw.circle(surface, GOLD, (hx, hy), self.handle_radius)
        pygame.draw.circle(surface, BLACK, (hx, hy), self.handle_radius, width=2)
