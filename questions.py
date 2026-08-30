# -*- coding: utf-8 -*-
"""
questions.py
Завантаження питань з data/questions.json та вибір випадкових питань
для обраної складності.

Формат JSON:
{
    "Легко": [
        {"question": "...", "options": ["A", "B", "C", "D"], "correct": 0},
        ...
    ],
    "Нормально": [...],
    ...
}

Щоб додати СВОЇ питання - просто відредагуй data/questions.json
(зберігай той самий формат: 4 варіанти відповіді, "correct" - індекс
правильної відповіді від 0 до 3).
"""

import json
import os
import random

from constants import QUESTIONS_FILE, DIFFICULTIES


class Question:
    """Клас одного питання."""

    def __init__(self, text, options, correct_index):
        self.text = text
        self.options = list(options)
        self.correct_index = correct_index

    def is_correct(self, chosen_index):
        """
        ПЕРЕВІРКА ПРАВИЛЬНОСТІ ВІДПОВІДІ.
        Повертає True, якщо обраний індекс відповіді (0-3) є правильним.
        """
        return chosen_index == self.correct_index

    def __repr__(self):
        return f"<Question '{self.text[:30]}...'>"


def _load_raw_questions():
    """Читає json-файл з питаннями. Якщо файл відсутній/пошкоджений - повертає порожній набір."""
    if not os.path.exists(QUESTIONS_FILE):
        print(f"[questions] Файл {QUESTIONS_FILE} не знайдено. Створюю порожній набір.")
        return {d: [] for d in DIFFICULTIES}

    try:
        with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print(f"[questions] Помилка читання {QUESTIONS_FILE}: {e}")
        return {d: [] for d in DIFFICULTIES}

    # гарантуємо, що всі складності присутні
    for d in DIFFICULTIES:
        data.setdefault(d, [])
    return data


def load_questions_by_difficulty(difficulty):
    """
    Повертає список об'єктів Question для обраної складності.
    """
    raw = _load_raw_questions()
    items = raw.get(difficulty, [])
    questions = []
    for item in items:
        try:
            q = Question(item["question"], item["options"], int(item["correct"]))
            if len(q.options) >= 2:  # мінімум 2 варіанти, щоб гра мала сенс
                questions.append(q)
        except (KeyError, ValueError, TypeError):
            continue
    return questions


def get_game_questions(difficulty, count):
    """
    Повертає до `count` випадкових питань для гри (без повторів).
    Якщо в наборі менше питань ніж `count` - поверне всі наявні
    (та може повторити деякі, щоб гра тривала весь час, якщо їх зовсім мало).
    """
    pool = load_questions_by_difficulty(difficulty)

    if not pool:
        return []

    random.shuffle(pool)

    if len(pool) >= count:
        return pool[:count]

    # Якщо питань не вистачає - домішуємо повторення (щоб не падала гра)
    result = list(pool)
    while len(result) < count:
        result.append(random.choice(pool))
    random.shuffle(result)
    return result[:count]
