"""
Утилита для загрузки переменных окружения из .env файла
"""

import os
from typing import Optional

def load_env_file(env_file: str = ".env") -> None:
    """
    Загружает переменные окружения из .env файла
    
    Args:
        env_file: Путь к файлу с переменными окружения
    """
    if not os.path.exists(env_file):
        print(f"⚠️  Файл {env_file} не найден. Используются переменные окружения системы.")
        return
    
    try:
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                
                # Пропускаем пустые строки и комментарии
                if not line or line.startswith('#'):
                    continue
                
                # Разделяем на ключ и значение
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # Устанавливаем переменную окружения только если она еще не установлена
                    if key and value and key not in os.environ:
                        os.environ[key] = value
                        
        print(f"✅ Переменные окружения загружены из {env_file}")
        
    except Exception as e:
        print(f"❌ Ошибка при загрузке {env_file}: {e}")

def get_env_var(key: str, default: Optional[str] = None) -> Optional[str]:
    """
    Получает переменную окружения с возможностью значения по умолчанию
    
    Args:
        key: Ключ переменной окружения
        default: Значение по умолчанию
        
    Returns:
        Значение переменной окружения или значение по умолчанию
    """
    return os.getenv(key, default)
