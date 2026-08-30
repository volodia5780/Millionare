# -*- coding: utf-8 -*-
"""
settings_manager.py
Зберігання та завантаження налаштувань гри (гучність музики та звукових
ефектів) у файл data/settings.json, щоб налаштування зберігались між
запусками гри.
"""

import json
import os

from constants import SETTINGS_FILE, DEFAULT_MUSIC_VOLUME, DEFAULT_SFX_VOLUME


class SettingsManager:
    def __init__(self):
        self.music_volume = DEFAULT_MUSIC_VOLUME  # 0.0 - 1.0
        self.sfx_volume = DEFAULT_SFX_VOLUME       # 0.0 - 1.0
        self.load()

    def load(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.music_volume = float(data.get("music_volume", DEFAULT_MUSIC_VOLUME))
                self.sfx_volume = float(data.get("sfx_volume", DEFAULT_SFX_VOLUME))
            except (json.JSONDecodeError, OSError, ValueError):
                pass
        self._clamp()

    def save(self):
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        data = {
            "music_volume": round(self.music_volume, 3),
            "sfx_volume": round(self.sfx_volume, 3),
        }
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except OSError as e:
            print(f"[settings] Не вдалося зберегти налаштування: {e}")

    def _clamp(self):
        self.music_volume = max(0.0, min(1.0, self.music_volume))
        self.sfx_volume = max(0.0, min(1.0, self.sfx_volume))

    def set_music_volume(self, value):
        self.music_volume = value
        self._clamp()

    def set_sfx_volume(self, value):
        self.sfx_volume = value
        self._clamp()
