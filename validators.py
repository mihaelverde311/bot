"""
Валидаторы для проверки Minecraft никнеймов
"""
import re
from typing import Tuple
from config import (
    MIN_NICKNAME_LENGTH,
    MAX_NICKNAME_LENGTH,
    ALLOWED_NICKNAME_CHARS,
    FORBIDDEN_NICKNAMES,
    get_message
)


def validate_nickname_format(nickname: str) -> Tuple[bool, str]:
    """
    Проверка формата Minecraft никнейма
    
    Args:
        nickname: Никнейм для проверки
    
    Returns:
        Tuple[bool, str]: (valid, error_message)
            - valid: True если никнейм валиден, False если нет
            - error_message: Сообщение об ошибке (пустая строка если валиден)
    """
    # Убираем пробелы в начале и конце
    nickname = nickname.strip()
    
    # Проверка длины
    if len(nickname) < MIN_NICKNAME_LENGTH:
        return False, f"Никнейм слишком короткий (минимум {MIN_NICKNAME_LENGTH} символа)"
    
    if len(nickname) > MAX_NICKNAME_LENGTH:
        return False, f"Никнейм слишком длинный (максимум {MAX_NICKNAME_LENGTH} символов)"
    
    # Проверка допустимых символов
    if not all(char in ALLOWED_NICKNAME_CHARS for char in nickname):
        return False, "Никнейм может содержать только латинские буквы, цифры и подчеркивание (_)"
    
    # Проверка на запрещенные никнеймы
    if nickname.lower() in [name.lower() for name in FORBIDDEN_NICKNAMES]:
        return False, get_message('error_forbidden_nickname')
    
    # Проверка что никнейм не состоит только из цифр
    if nickname.isdigit():
        return False, "Никнейм не может состоять только из цифр"
    
    # Проверка что никнейм не начинается с подчеркивания
    if nickname.startswith('_'):
        return False, "Никнейм не может начинаться с подчеркивания"
    
    return True, ""


def validate_minecraft_nickname(nickname: str) -> Tuple[bool, str]:
    """
    Полная валидация Minecraft никнейма
    
    Проверяет:
    - Формат никнейма (длина, символы, запрещенные слова)
    - Соответствие правилам Minecraft
    
    Args:
        nickname: Никнейм для проверки
    
    Returns:
        Tuple[bool, str]: (valid, error_message)
    """
    nickname = nickname.strip()
    
    # Основная проверка формата
    valid, error = validate_nickname_format(nickname)
    if not valid:
        return False, error
    
    # Дополнительные проверки по правилам Minecraft
    # Minecraft не разрешает определенные паттерны
    
    # Проверка на множественные подчеркивания подряд
    if '__' in nickname:
        return False, "Никнейм не может содержать несколько подчеркиваний подряд"
    
    return True, ""


def sanitize_nickname(nickname: str) -> str:
    """
    Очистка и нормализация никнейма
    
    Args:
        nickname: Исходный никнейм
    
    Returns:
        Очищенный никнейм
    """
    # Убираем пробелы
    nickname = nickname.strip()
    
    # Удаляем недопустимые символы
    nickname = ''.join(char for char in nickname if char in ALLOWED_NICKNAME_CHARS)
    
    return nickname


def is_valid_nickname_quick(nickname: str) -> bool:
    """
    Быстрая проверка валидности никнейма (без детального сообщения об ошибке)
    
    Args:
        nickname: Никнейм для проверки
    
    Returns:
        True если никнейм валиден, False если нет
    """
    valid, _ = validate_minecraft_nickname(nickname)
    return valid


# Тестовые примеры
if __name__ == '__main__':
    test_nicknames = [
        "Steve",           # Valid
        "Notch",           # Valid
        "Player_123",      # Valid
        "Ab",              # Too short
        "ThisIsAVeryLongNicknameForMinecraft",  # Too long
        "Player#123",      # Invalid characters
        "Admin",           # Forbidden
        "123456",          # Only digits
        "_Steve",          # Starts with underscore
        "Player__123",     # Double underscore
        "Test_User",       # Valid
    ]
    
    print("Тестирование валидатора никнеймов:\n")
    for nickname in test_nicknames:
        valid, error = validate_minecraft_nickname(nickname)
        status = "✅" if valid else "❌"
        print(f"{status} {nickname:30s} - {error if error else 'Валидный'}")

