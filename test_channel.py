#!/usr/bin/env python3
"""
Скрипт для тестирования публикации в канал
"""

import asyncio
from aiogram import Bot
from config import config

async def test_channel_publish():
    """Тестирует публикацию сообщения в канал"""
    bot = Bot(token=config.BOT_TOKEN)
    
    try:
        # Тестовое сообщение
        test_message = """
🧪 **Тест публикации в канал**

Это тестовое сообщение для проверки настроек бота.

✅ Если вы видите это сообщение, значит настройки корректны!
        """
        
        # Пытаемся отправить сообщение
        await bot.send_message(
            chat_id=config.CHANNEL_ID,
            text=test_message,
            parse_mode="Markdown"
        )
        
        print("✅ Тестовое сообщение успешно отправлено в канал!")
        
    except Exception as e:
        print(f"❌ Ошибка при отправке в канал: {e}")
        print("\n🔧 Возможные причины:")
        print("1. Бот не добавлен как администратор канала")
        print("2. Неправильный CHANNEL_ID в .env файле")
        print("3. У бота нет прав на отправку сообщений")
        
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(test_channel_publish())
