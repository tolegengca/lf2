"""
Telegram Bot для автоматического структурирования объявлений о потерянных и найденных вещах
с использованием DeepSeek AI для валидации и форматирования постов.
"""

import asyncio
import logging
import re
from typing import Optional

from openai import AsyncOpenAI
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import Message

from config import config

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher()

# Инициализация DeepSeek клиента
deepseek_client = AsyncOpenAI(
    api_key=config.DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

# Словарь для хранения временных данных пользователей
user_sessions = {}

# Словарь для отслеживания лимитов пользователей
user_limits = {}

def cleanup_user_session(user_id: int):
    """Очищает сессию пользователя"""
    if user_id in user_sessions:
        del user_sessions[user_id]

def check_user_rate_limit(user_id: int) -> bool:
    """Проверяет лимит сообщений пользователя (10 в час)"""
    # Администраторы не ограничены лимитами
    if user_id in config.ADMIN_USER_IDS:
        logger.info(f"Admin user {user_id} bypassed rate limit")
        return True
    
    current_time = asyncio.get_event_loop().time()
    hour_ago = current_time - 3600  # 1 час назад
    
    if user_id not in user_limits:
        user_limits[user_id] = []
    
    # Удаляем старые записи (старше часа)
    user_limits[user_id] = [timestamp for timestamp in user_limits[user_id] if timestamp > hour_ago]
    
    # Проверяем лимит
    if len(user_limits[user_id]) >= 10:
        return False
    
    # Добавляем текущее время
    user_limits[user_id].append(current_time)
    return True

async def ai_copywriter(text: str) -> str:
    """AI-копирайтер: объединяет и редактирует текст"""
    try:
        response = await deepseek_client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {
                    "role": "system",
                    "content": """Ты профессиональный копирайтер объявлений о потерянных и найденных вещах.
                    
                    Твоя задача:
                    1. Объединить разрозненную информацию в связный текст
                    2. Добавить недостающие детали (место, время) если их нет
                    3. Сделать текст читабельным и понятным
                    4. Использовать естественный язык, как настоящий человек
                    
                    Формат ответа:
                    #потеряно или #найдено
                    [место, дата и время] + [описание предмета].
                    Контактная информация.
                    
                    Если место/время не указаны - ничего не пиши
                    
                    Будь естественным и дружелюбным, как настоящий человек."""
                },
                {
                    "role": "user",
                    "content": f"Обработай это объявление: {text}"
                }
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        result = response.choices[0].message.content.strip()
        logger.info(f"Copywriter result: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Ошибка копирайтера: {e}")
        return text  # Возвращаем оригинальный текст при ошибке

async def ai_moderator(text: str) -> tuple[bool, str]:
    """AI-модератор: проверяет текст на читабельность и нормы"""
    try:
        response = await deepseek_client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {
                    "role": "system",
                    "content": """Ты строгий модератор объявлений. Проверяешь текст как обычный клиент.
                    
                    ОТКЛОНИ, если текст:
                    - Упоминает оружие, наркотики, запрещенные предметы
                    - Спам или реклама
                    - Менее 20 символов
                    - Нарушает нормы приличия
                    - тупой прикол и невежливый текст
                    
                    ОДОБРИ, если текст:
                    - О конкретном предмете и понятно что человек потерял или нашел
                    - Читабельный и понятный
                    - Содержит контактную информацию
                    - Соответствует нормам
                    
                    Ответь: ОДОБРЕНО или ОТКЛОНЕНО: [причина]"""
                },
                {
                    "role": "user",
                    "content": f"Проверь этот текст: {text}"
                }
            ],
            max_tokens=150,
            temperature=0.1
        )
        
        result = response.choices[0].message.content.strip()
        logger.info(f"Moderator result: {result}")
        
        if result.startswith("ОДОБРЕНО"):
            return True, ""
        elif result.startswith("ОТКЛОНЕНО"):
            reason = result.split(":", 1)[1].strip() if ":" in result else "Нарушает правила"
            return False, reason
        else:
            return False, "Не удалось проверить содержимое"
            
    except Exception as e:
        logger.error(f"Ошибка модератора: {e}")
        return False, "Ошибка при проверке"

def escape_markdown(text: str) -> str:
    """Возвращает текст без экранирования Markdown"""
    return text

async def process_user_message(message: types.Message):
    """Обрабатывает сообщение пользователя с возможностью объединения"""
    user_id = message.from_user.id
    current_time = asyncio.get_event_loop().time()
    
    # Проверяем лимит сообщений пользователя
    if not check_user_rate_limit(user_id):
        await message.reply(
            "⏰ **Лимит превышен!**\n\n"
            "Вы можете отправлять максимум **10 сообщений в час**.\n"
            "Попробуйте позже или используйте команду `/send` для принудительной отправки накопленных сообщений."
        )
        return
    
    # Получаем текст сообщения
    user_text = message.caption if message.caption else message.text
    
    # Проверяем, является ли сообщение пересылкой
    forwarded_from = None
    if message.forward_from:
        forwarded_from = {
            'id': message.forward_from.id,
            'username': message.forward_from.username,
            'first_name': message.forward_from.first_name,
            'last_name': message.forward_from.last_name
        }
        logger.info(f"Пересланное сообщение от: {forwarded_from['first_name']} (@{forwarded_from['username']}, ID: {forwarded_from['id']})")
    
    # Инициализируем сессию пользователя если её нет
    if user_id not in user_sessions:
        user_sessions[user_id] = {
            'messages': [],
            'photos': [],
            'processing': False,
            'forwarded_from': forwarded_from
        }
    
    session = user_sessions[user_id]
    
    # Если уже обрабатывается, игнорируем
    if session['processing']:
        return
    
    # Добавляем текст в сессию
    if user_text:
        session['messages'].append(user_text)
        logger.info(f"Добавлено сообщение от пользователя {user_id}: {user_text[:50]}...")
    
    # Добавляем фото в сессию
    if message.photo:
        photo = message.photo[-1]  # Берем фото наибольшего размера
        session['photos'].append(photo.file_id)
        logger.info(f"Добавлено фото от пользователя {user_id}")
    
    # Если есть текст и фото, или только текст, обрабатываем
    if session['messages'] and (session['photos'] or len(session['messages']) >= 1):
        await process_and_publish(user_id, message)

async def process_and_publish(user_id: int, message: types.Message):
    """Обрабатывает накопленные сообщения и публикует пост"""
    session = user_sessions[user_id]
    session['processing'] = True
    
    try:
        # Объединяем все сообщения
        combined_text = ' '.join(session['messages'])
        
        # Если это пересылка и нет контакта в тексте, добавляем контакт из пересылки
        if session['forwarded_from'] and not any(word in combined_text.lower() for word in ['писать', '@', 'контакт', 'звонить', 'телефон']):
            forwarded_info = session['forwarded_from']
            contact_info = f"Писать @{forwarded_info['username']}" if forwarded_info['username'] else f"Писать ID: {forwarded_info['id']}"
            combined_text += f" {contact_info}"
            logger.info(f"Добавлен контакт из пересылки: {contact_info}")
        
        await message.reply("🤖 Обрабатываю ваше объявление...")
        
        # Этап 1: Копирайтер обрабатывает текст
        await message.reply("✍️ Копирайтер редактирует текст...")
        formatted_text = await ai_copywriter(combined_text)
        
        # Этап 2: Модератор проверяет текст
        await message.reply("🔍 Модератор проверяет содержимое...")
        is_valid, moderation_reason = await ai_moderator(formatted_text)
        
        # Если модератор отклонил - отправляем обратно копирайтеру
        max_attempts = 3
        attempt = 1
        
        while not is_valid and attempt <= max_attempts:
            await message.reply(f"⚠️ Модератор отклонил (попытка {attempt}/{max_attempts}):\n{moderation_reason}")
            await message.reply("✍️ Копирайтер исправляет ошибки...")
            
            # Отправляем копирайтеру оригинальный текст + замечания модератора
            correction_prompt = f"Исходный текст: {combined_text}\n\nЗамечания модератора: {moderation_reason}\n\nИсправь текст согласно замечаниям."
            formatted_text = await ai_copywriter(correction_prompt)
            
            # Повторная проверка модератором
            is_valid, moderation_reason = await ai_moderator(formatted_text)
            attempt += 1
        
        # Если после всех попыток текст не прошел модерацию
        if not is_valid:
            await message.reply(f"❌ **Пост отклонен!**\n\n**Причина:** {moderation_reason}\n\nПопробуйте переформулировать объявление.")
            cleanup_user_session(user_id)
            return
        
        await message.reply("✅ **Текст одобрен модератором!**\n\n📤 Публикую в канал...")
        logger.info(f"Final approved text: {formatted_text}")
        
        # Публикуем в канале
        await publish_to_channel(formatted_text, session['photos'])
        
        # Очищаем сессию
        cleanup_user_session(user_id)
        
        await message.reply("✅ **Объявление опубликовано!**\n\nВаш пост успешно размещен в канале.")
        
    except Exception as e:
        logger.error(f"Ошибка при обработке сообщения: {e}")
        await message.reply("❌ Произошла ошибка при обработке объявления. Попробуйте еще раз.")
        session['processing'] = False
    finally:
        session['processing'] = False

async def publish_to_channel(text: str, photos: list):
    """Публикует пост в канале"""
    try:
        channel_id = config.CHANNEL_ID
        logger.info(f"Attempting to publish to channel: {channel_id}")
        
        # Экранируем текст для Markdown
        escaped_text = escape_markdown(text)
        logger.info(f"Formatted post content: {text}")
        logger.info(f"Escaped post content: {escaped_text}")
        
        if photos:
            logger.info(f"Sending {len(photos)} photos to channel")
            # Отправляем фото с текстом без Markdown
            media = []
            for i, photo_id in enumerate(photos):
                if i == 0:
                    media.append(types.InputMediaPhoto(media=photo_id, caption=text))
                else:
                    media.append(types.InputMediaPhoto(media=photo_id))
            
            try:
                await bot.send_media_group(chat_id=channel_id, media=media)
            except Exception as media_error:
                logger.error(f"Media group failed, sending first photo only: {media_error}")
                # Если медиагруппа не работает, отправляем только первое фото
                await bot.send_photo(chat_id=channel_id, photo=photos[0], caption=text)
        else:
            # Отправляем только текст без Markdown
            await bot.send_message(chat_id=channel_id, text=text)
        
        logger.info(f"Post successfully published to channel {channel_id}")
        
    except Exception as e:
        logger.error(f"Error publishing to channel: {e}")
        raise

@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    welcome_text = """
🤖 **Добро пожаловать в бот объявлений!**

Я помогу вам структурировать и опубликовать объявления о потерянных и найденных вещах.

**Как пользоваться:**
1. Отправьте описание потерянной или найденной вещи
2. Укажите место, время и ваши контактные данные
3. Можете прикрепить фотографию к объявлению!
    """
    await message.reply(welcome_text, parse_mode="Markdown")


@dp.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    help_text = """
📋 **Как пользоваться ботом:**

1. **Отправьте объявление** с описанием потерянной или найденной вещи
2. **Обязательно укажите:**
   - Что именно потеряно/найдено
   - Где и когда это произошло
   - Ваши контактные данные (@юзернейм или телефон)
3. **Можете прикрепить фото** для лучшего описания
4. Бот автоматически отформатирует и опубликует пост в канале

**💡 Новые возможности:**
• Можете отправлять сообщения **частями** - бот объединит их автоматически
• Можете отправить **несколько фото** - бот опубликует все фото в одном посте
• Используйте `/send` для **принудительной отправки** накопленных сообщений
• **Пересылка сообщений** - если нет контакта, бот использует ID оригинального отправителя
• **Лимит:** максимум 10 сообщений в час на пользователя
• **Администраторы** не ограничены лимитами
• Используйте `/limit` для проверки вашего лимита

**🚫 Ограничения (проверяются AI-модератором):**
• Нельзя публиковать объявления о людях или животных
• Запрещено оружие, наркотики, запрещенные предметы, порнография, кража, взлом
• Минимальная длина описания: 20 символов
• Спам и реклама не допускаются

**Примеры правильных объявлений:**
• "Потерял ключи от квартиры вчера в торговом центре. Писать @username"
• "Нашел телефон Samsung в парке сегодня утром. Звонить +7xxx"
    """
    await message.reply(help_text, parse_mode="Markdown")

@dp.message(Command("limit"))
async def cmd_limit(message: Message):
    """Показывает текущий лимит пользователя"""
    user_id = message.from_user.id
    
    # Проверяем, является ли пользователь администратором
    if user_id in config.ADMIN_USER_IDS:
        await message.reply(
            f"👑 **Статус администратора**\n\n"
            f"Вы являетесь администратором бота.\n"
            f"Лимиты сообщений **не применяются** к вам.\n"
            f"Можете отправлять неограниченное количество сообщений."
        )
        return
    
    current_time = asyncio.get_event_loop().time()
    hour_ago = current_time - 3600  # 1 час назад
    
    if user_id not in user_limits:
        user_limits[user_id] = []
    
    # Удаляем старые записи (старше часа)
    user_limits[user_id] = [timestamp for timestamp in user_limits[user_id] if timestamp > hour_ago]
    
    used_messages = len(user_limits[user_id])
    remaining_messages = 10 - used_messages
    
    if remaining_messages <= 0:
        # Вычисляем время до сброса лимита
        oldest_message = min(user_limits[user_id])
        time_left = int(3600 - (current_time - oldest_message))
        await message.reply(
            f"⏰ **Лимит исчерпан!**\n\n"
            f"Использовано: **{used_messages}/10** сообщений\n"
            f"Лимит сбросится через: **{time_left//60} мин {time_left%60} сек**"
        )
    else:
        await message.reply(
            f"📊 **Ваш лимит:**\n\n"
            f"Использовано: **{used_messages}/10** сообщений\n"
            f"Осталось: **{remaining_messages}** сообщений\n"
            f"Лимит сбрасывается каждый час"
        )


@dp.message(Command("send"))
async def cmd_send(message: Message):
    """Принудительная отправка накопленных сообщений"""
    user_id = message.from_user.id
    
    if user_id not in user_sessions:
        await message.reply("❌ У вас нет накопленных сообщений для отправки.")
        return
    
    session = user_sessions[user_id]
    
    if session['processing']:
        await message.reply("⏳ Ваши сообщения уже обрабатываются...")
        return
    
    if not session['messages']:
        await message.reply("❌ У вас нет текстовых сообщений для отправки.")
        return
    
    # Принудительно обрабатываем
    await process_and_publish(user_id, message)


@dp.message(F.text | F.photo)
async def process_post(message: types.Message):
    """Основной обработчик для структурирования и публикации постов"""
    # Используем новую функцию для обработки с объединением сообщений
    await process_user_message(message)


@dp.message()
async def handle_other_messages(message: Message):
    """Обработчик для всех остальных типов сообщений"""
    await message.reply(
        "🤔 Я понимаю только текстовые сообщения и фото с описанием. "
        "Используйте /help для получения инструкций."
    )


async def main():
    """Основная функция для запуска бота"""
    logger.info("Starting bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
