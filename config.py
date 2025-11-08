"""
Конфигурация Discord бота для системы вайтлиста
"""
import os
from dotenv import load_dotenv

# Загрузка переменных окружения
load_dotenv()

# Discord конфигурация
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
GUILD_ID = int(os.getenv('GUILD_ID', 0))
APPLICATION_CHANNEL_ID = int(os.getenv('APPLICATION_CHANNEL_ID', 0))
ADMIN_ROLE_ID = int(os.getenv('ADMIN_ROLE_ID', 0))

# Minecraft конфигурация
WHITELIST_PATH = os.getenv('WHITELIST_PATH', './whitelist.json')

# База данных
DATABASE_PATH = os.getenv('DATABASE_PATH', './applications.db')

# Настройки валидации никнеймов
MIN_NICKNAME_LENGTH = 3
MAX_NICKNAME_LENGTH = 16
ALLOWED_NICKNAME_CHARS = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_'

# Запрещенные никнеймы (можно расширить список)
FORBIDDEN_NICKNAMES = [
    'admin',
    'administrator',
    'moderator',
    'owner',
    'server',
]

# Цвета для embed сообщений
COLOR_PENDING = 0xFFA500  # Оранжевый - ожидание
COLOR_APPROVED = 0x00FF00  # Зеленый - одобрено
COLOR_REJECTED = 0xFF0000  # Красный - отклонено
COLOR_ERROR = 0xFF0000     # Красный - ошибка

# Тексты сообщений
MESSAGES = {
    'ru': {
        'button_apply': '📝 Подать заявку на вайтлист',
        'modal_title': 'Заявка на вайтлист',
        'modal_nickname_label': 'Minecraft никнейм',
        'modal_nickname_placeholder': 'Введите ваш игровой никнейм',
        
        'application_title': '📋 Новая заявка на вайтлист',
        'application_user': 'Пользователь',
        'application_nickname': 'Minecraft никнейм',
        'application_date': 'Дата подачи',
        'application_status': 'Статус',
        
        'button_approve': '✅ Одобрить',
        'button_reject': '❌ Отклонить',
        
        'status_pending': '⏳ Ожидает рассмотрения',
        'status_approved': '✅ Одобрено',
        'status_rejected': '❌ Отклонено',
        
        'error_already_applied': '❌ Вы уже подали заявку! Пожалуйста, дождитесь её рассмотрения.',
        'error_invalid_nickname': '❌ Неверный формат никнейма!\n\nНикнейм должен:\n- Содержать от 3 до 16 символов\n- Состоять только из латинских букв, цифр и подчеркивания\n- Не быть запрещенным словом',
        'error_forbidden_nickname': '❌ Этот никнейм запрещен к использованию!',
        'error_whitelist_exists': '❌ Этот никнейм уже есть в вайтлисте!',
        
        'success_applied': '✅ Ваша заявка успешно подана!\n\nМы уведомим вас, когда она будет рассмотрена.',
        'success_approved': '🎉 Поздравляем! Ваша заявка одобрена!\n\nВаш никнейм: **{nickname}**\nТеперь вы можете зайти на сервер!',
        'success_rejected': '😔 К сожалению, ваша заявка была отклонена.\n\nВы можете подать новую заявку позже.',
        
        'admin_approved': 'Заявка одобрена администратором {admin}',
        'admin_rejected': 'Заявка отклонена администратором {admin}',
        
        'reviewer': 'Рассмотрел',
    }
}

def get_message(key: str, lang: str = 'ru', **kwargs) -> str:
    """
    Получить текст сообщения с подстановкой параметров
    
    Args:
        key: Ключ сообщения
        lang: Язык (по умолчанию 'ru')
        **kwargs: Параметры для форматирования
    
    Returns:
        Отформатированное сообщение
    """
    message = MESSAGES.get(lang, {}).get(key, key)
    if kwargs:
        return message.format(**kwargs)
    return message


def validate_config():
    """
    Проверка обязательных параметров конфигурации
    
    Raises:
        ValueError: Если какой-то обязательный параметр не установлен
    """
    if not DISCORD_TOKEN:
        raise ValueError("DISCORD_TOKEN не установлен в .env файле!")
    
    if GUILD_ID == 0:
        raise ValueError("GUILD_ID не установлен в .env файле!")
    
    if APPLICATION_CHANNEL_ID == 0:
        raise ValueError("APPLICATION_CHANNEL_ID не установлен в .env файле!")
    
    if ADMIN_ROLE_ID == 0:
        raise ValueError("ADMIN_ROLE_ID не установлен в .env файле!")
    
    print("✅ Конфигурация успешно загружена")


if __name__ == '__main__':
    # Тест конфигурации
    try:
        validate_config()
        print(f"Guild ID: {GUILD_ID}")
        print(f"Channel ID: {APPLICATION_CHANNEL_ID}")
        print(f"Admin Role ID: {ADMIN_ROLE_ID}")
        print(f"Whitelist Path: {WHITELIST_PATH}")
        print(f"Database Path: {DATABASE_PATH}")
    except ValueError as e:
        print(f"❌ Ошибка конфигурации: {e}")

