# -*- coding: utf-8 -*-
"""
sound_manager.py
Обгортка над pygame.mixer для зручного відтворення музики та звукових
ефектів. Якщо файл звуку відсутній на диску - гра НЕ падає, просто
тихо пропускає відтворення (щоб можна було спочатку зробити гру,
а звуки/музику докинути пізніше).

Як додати свої звуки:
- поклади файли у папку assets/sounds/ з іменами, вказаними в constants.py
  (SOUND_CLICK, SOUND_CORRECT, SOUND_WRONG, SOUND_TIMEOUT, SOUND_TICK,
   SOUND_FIFTY, SOUND_WIN, MUSIC_MENU, MUSIC_GAME)
- підтримуються формати .mp3, .ogg, .wav
"""

import os
import pygame

from constants import (
    SOUND_CLICK, SOUND_CORRECT, SOUND_WRONG, SOUND_TIMEOUT,
    SOUND_TICK, SOUND_FIFTY, SOUND_WIN,
)


class SoundManager:
    def __init__(self, settings):
        self.settings = settings
        self._sounds = {}  # name -> pygame.mixer.Sound
        self._current_music = None

        try:
            pygame.mixer.init()
        except pygame.error as e:
            print(f"[sound] Не вдалося ініціалізувати мікшер звуку: {e}")

        self._load_sfx("click", SOUND_CLICK)
        self._load_sfx("correct", SOUND_CORRECT)
        self._load_sfx("wrong", SOUND_WRONG)
        self._load_sfx("timeout", SOUND_TIMEOUT)
        self._load_sfx("tick", SOUND_TICK)
        self._load_sfx("fifty", SOUND_FIFTY)
        self._load_sfx("win", SOUND_WIN)

        self.apply_volumes()

    # ---------------- SFX ----------------
    def _load_sfx(self, name, path):
        if os.path.exists(path):
            try:
                self._sounds[name] = pygame.mixer.Sound(path)
            except pygame.error as e:
                print(f"[sound] Не вдалося завантажити '{path}': {e}")
        else:
            # Файлу ще немає - це нормально, просто попереджаємо в консолі
            self._sounds[name] = None

    def play(self, name):
        """Відтворити звуковий ефект за назвою (click/correct/wrong/timeout/tick/fifty/win)."""
        snd = self._sounds.get(name)
        if snd is not None:
            snd.set_volume(self.settings.sfx_volume)
            snd.play()

    # ---------------- МУЗИКА ----------------
    def play_music(self, path, loop=True):
        """Запустити фонову музику по колу. Якщо файл відсутній - нічого не робить."""
        if not os.path.exists(path):
            return
        if self._current_music == path:
            return  # вже грає ця музика
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.settings.music_volume)
            pygame.mixer.music.play(-1 if loop else 0)
            self._current_music = path
        except pygame.error as e:
            print(f"[sound] Не вдалося відтворити музику '{path}': {e}")

    def stop_music(self):
        pygame.mixer.music.stop()
        self._current_music = None

    # ---------------- ГУЧНІСТЬ ----------------
    def apply_volumes(self):
        """Застосувати поточні значення гучності з settings до всіх звуків."""
        pygame.mixer.music.set_volume(self.settings.music_volume)
        for snd in self._sounds.values():
            if snd is not None:
                snd.set_volume(self.settings.sfx_volume)
