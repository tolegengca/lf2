"""
Конфигурационный файл для Telegram бота с Gemini AI
Замените значения на ваши реальные токены и настройки
"""

import os
from typing import Optional

# Загружаем переменные окружения из .env файла
try:
    from env_loader import load_env_file
    load_env_file()
except ImportError:
    pass  # Если env_loader недоступен, используем системные переменные

class Config:
    """Класс конфигурации для бота"""
    
    # Telegram Bot Configuration
    BOT_TOKEN: str = os.getenv("BOT_TOKEN")
    
    # DeepSeek AI Configuration  
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY")
    
    # Channel Configuration
    CHANNEL_ID: str = os.getenv("CHANNEL_ID")
    
    # Bot Settings
    ADMIN_USER_IDS: list = [int(x) for x in os.getenv("ADMIN_USER_IDS", "").split(",") if x]
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: Optional[str] = os.getenv("LOG_FILE", None)
    
    # Rate Limiting (messages per minute per user)
    RATE_LIMIT: int = int(os.getenv("RATE_LIMIT", "10"))
    
    @classmethod
    def validate(cls) -> bool:
        """Проверяет корректность конфигурации"""
        errors = []
        
        if cls.BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
            errors.append("BOT_TOKEN не установлен")
            
        if cls.DEEPSEEK_API_KEY == "YOUR_DEEPSEEK_API_KEY_HERE":
            errors.append("DEEPSEEK_API_KEY не установлен")
            
        if cls.CHANNEL_ID == "@your_channel_ID":
            errors.append("CHANNEL_ID не установлен")
            
        if errors:
            print("❌ Ошибки конфигурации:")
            for error in errors:
                print(f"  - {error}")
            return False
            
        return True

# Создаем экземпляр конфигурации
config = Config()
