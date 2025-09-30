# 🚀 Инструкции по деплою Telegram бота

## 📦 Docker образ готов!

Ваш бот упакован в Docker образ `telegram-bot:latest` (272MB).

## 🎯 Варианты деплоя

### 1. **Railway** (Рекомендуется)
```bash
# 1. Зарегистрируйтесь на railway.app
# 2. Подключите GitHub репозиторий
# 3. Railway автоматически обнаружит Dockerfile
# 4. Добавьте переменные окружения в настройках
```

**Переменные окружения для Railway:**
- `BOT_TOKEN` - токен бота от @BotFather
- `DEEPSEEK_API_KEY` - API ключ DeepSeek
- `CHANNEL_ID` - ID канала для публикации
- `ADMIN_USER_IDS` - ID администраторов (через запятую)
- `LOG_LEVEL` - уровень логирования (INFO)
- `RATE_LIMIT` - лимит сообщений (10)

### 2. **Heroku**
```bash
# 1. Установите Heroku CLI
# 2. Создайте приложение
heroku create your-bot-name

# 3. Добавьте переменные окружения
heroku config:set BOT_TOKEN=your_token
heroku config:set DEEPSEEK_API_KEY=your_key
heroku config:set CHANNEL_ID=your_channel
heroku config:set ADMIN_USER_IDS=your_admin_ids

# 4. Деплой
git push heroku main
```

### 3. **DigitalOcean App Platform**
```bash
# 1. Создайте приложение в DigitalOcean
# 2. Выберите "Docker" как тип приложения
# 3. Подключите GitHub репозиторий
# 4. Добавьте переменные окружения
# 5. Деплой автоматический
```

### 4. **VPS (Vultr, DigitalOcean, AWS)**
```bash
# 1. Создайте VPS с Ubuntu 20.04+
# 2. Установите Docker
sudo apt update
sudo apt install docker.io docker-compose

# 3. Скопируйте файлы на сервер
scp -r . user@your-server:/home/user/bot/

# 4. Запустите бота
cd /home/user/bot
docker-compose up -d

# 5. Проверьте статус
docker-compose logs -f
```

### 5. **Локальный запуск с Docker**
```bash
# Запуск с docker-compose
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

## 🔧 Полезные команды

### Docker команды
```bash
# Сборка образа
docker build -t telegram-bot .

# Запуск контейнера
docker run -d --name telegram-bot --env-file .env telegram-bot

# Просмотр логов
docker logs -f telegram-bot

# Остановка контейнера
docker stop telegram-bot

# Удаление контейнера
docker rm telegram-bot
```

### Мониторинг
```bash
# Проверка статуса
docker ps

# Использование ресурсов
docker stats telegram-bot

# Вход в контейнер
docker exec -it telegram-bot bash
```

## 📋 Чек-лист перед деплоем

- [ ] ✅ Docker образ собран
- [ ] ✅ Переменные окружения настроены
- [ ] ✅ Бот протестирован локально
- [ ] ✅ Выбрана платформа для деплоя
- [ ] ✅ Настроен мониторинг

## 🆘 Решение проблем

### Бот не отвечает
1. Проверьте логи: `docker logs telegram-bot`
2. Убедитесь, что переменные окружения установлены
3. Проверьте подключение к интернету

### Ошибки AI
1. Проверьте `DEEPSEEK_API_KEY`
2. Убедитесь, что у вас есть кредиты на DeepSeek
3. Проверьте лимиты API

### Проблемы с каналом
1. Убедитесь, что бот добавлен в канал как администратор
2. Проверьте правильность `CHANNEL_ID`
3. Убедитесь, что бот может отправлять сообщения

## 🎉 Готово!

Ваш бот готов к деплою! Выберите подходящую платформу и следуйте инструкциям выше.
