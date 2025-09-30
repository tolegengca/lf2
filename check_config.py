#!/usr/bin/env python3
"""
Скрипт для проверки конфигурации бота
"""

from config import config

def main():
    """Проверяет корректность конфигурации"""
    print("🔍 Проверка конфигурации бота...")
    print()
    
    # Проверяем основные настройки
    print("📋 Основные настройки:")
    print(f"  BOT_TOKEN: {'✅ Установлен' if config.BOT_TOKEN != 'YOUR_BOT_TOKEN_HERE' else '❌ Не установлен'}")
    print(f"  DEEPSEEK_API_KEY: {'✅ Установлен' if config.DEEPSEEK_API_KEY != 'YOUR_DEEPSEEK_API_KEY_HERE' else '❌ Не установлен'}")
    print(f"  CHANNEL_ID: {'✅ Установлен' if config.CHANNEL_ID != '@your_channel_username' else '❌ Не установлен'}")
    print()
    
    # Проверяем дополнительные настройки
    print("⚙️  Дополнительные настройки:")
    print(f"  LOG_LEVEL: {config.LOG_LEVEL}")
    print(f"  LOG_FILE: {config.LOG_FILE or 'Консоль'}")
    print(f"  RATE_LIMIT: {config.RATE_LIMIT} сообщений/мин")
    print(f"  ADMIN_USER_IDS: {config.ADMIN_USER_IDS or 'Не установлены'}")
    print()
    
    # Валидация
    if config.validate():
        print("✅ Конфигурация корректна! Бот готов к запуску.")
        return True
    else:
        print("❌ Конфигурация содержит ошибки. Исправьте их перед запуском.")
        return False

if __name__ == "__main__":
    main()
