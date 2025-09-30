#!/usr/bin/env python3
"""
Скрипт для запуска Telegram бота
"""

import sys
import asyncio
from config import config

def main():
    """Запускает бота с проверкой конфигурации"""
    print("🚀 Запуск Telegram бота для объявлений...")
    print()
    
    # Проверяем конфигурацию
    if not config.validate():
        print("❌ Конфигурация содержит ошибки!")
        print("💡 Запустите 'python check_config.py' для диагностики")
        sys.exit(1)
    
    print("✅ Конфигурация проверена")
    print("🤖 Запуск бота...")
    print()
    
    # Импортируем и запускаем основной модуль
    try:
        from main import main as bot_main
        asyncio.run(bot_main())
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен пользователем")
    except Exception as e:
        print(f"❌ Ошибка при запуске бота: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
