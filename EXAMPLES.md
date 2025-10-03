# Примеры использования Zoom Auto Publisher

## 🚀 Быстрый старт

### Базовый запуск
```bash
# Активация виртуального окружения
source venv/bin/activate

# Запуск обработки
python3 zoom_publisher_daily.py
```

### Проверка статуса системы
```bash
# Запуск скрипта проверки
./check_status.sh
```

## 📋 Примеры конфигурации

### secrets.env (пример)
```env
# Zoom API (получить на https://marketplace.zoom.us/)
ZOOM_API_KEY=your_zoom_api_key_here
ZOOM_API_SECRET=your_zoom_api_secret_here
ZOOM_ACCOUNT_ID=your_zoom_account_id_here

# VK API (получить на https://dev.vk.com/)
VK_ACCESS_TOKEN=vk1.a.your_vk_access_token_here
VK_GROUP_ID=123456789

# YouTube API (получить на https://console.developers.google.com/)
YOUTUBE_CLIENT_ID=your_client_id.apps.googleusercontent.com
YOUTUBE_CLIENT_SECRET=GOCSPX-your_client_secret_here
YOUTUBE_REFRESH_TOKEN=1//your_refresh_token_here

# Telegram (получить у @BotFather)
TELEGRAM_BOT_TOKEN=1234567890:your_telegram_bot_token_here
TELEGRAM_CHAT_ID=-1001234567890
TELEGRAM_API_ID=12345678
TELEGRAM_API_HASH=your_telegram_api_hash_here

# Google Sheets (ID из URL таблицы)
GOOGLE_SHEETS_ID=1your_google_sheets_id_here
```

## 🔧 Настройка cron

### Ежедневный запуск в 4:00
```bash
# Открыть crontab
crontab -e

# Добавить строку
0 4 * * * /path/to/zoomuploader/venv/bin/python /path/to/zoomuploader/zoom_publisher_daily.py >> /path/to/zoomuploader/logs/cron.log 2>&1
```

### Запуск каждые 6 часов
```bash
0 */6 * * * /path/to/zoomuploader/venv/bin/python /path/to/zoomuploader/zoom_publisher_daily.py
```

## 📊 Мониторинг и логи

### Просмотр логов в реальном времени
```bash
# Основные логи
tail -f logs/zoom_publisher_daily.log

# Логи cron
tail -f logs/cron.log

# Системные логи Telegram Bot API
sudo journalctl -u telegram-bot-api -f
```

### Анализ статистики
```bash
# Количество обработанных записей
python3 -c "
import json
try:
    with open('processed_recordings.json', 'r') as f:
        data = json.load(f)
    print(f'Обработано записей: {len(data)}')
except:
    print('Файл статистики не найден')
"

# Размер логов
du -sh logs/

# Последние ошибки
grep "ERROR" logs/zoom_publisher_daily.log | tail -10
```

## 🧪 Тестирование компонентов

### Тест Zoom API
```python
import requests
from config_daily import *

# Получение токена
auth_url = "https://zoom.us/oauth/token"
auth_data = {
    'grant_type': 'account_credentials',
    'account_id': ZOOM_ACCOUNT_ID
}

response = requests.post(auth_url, data=auth_data, auth=(ZOOM_API_KEY, ZOOM_API_SECRET))
if response.status_code == 200:
    print("✅ Zoom API работает")
else:
    print("❌ Ошибка Zoom API")
```

### Тест VK API
```python
import requests
from config_daily import *

url = "https://api.vk.com/method/users.get"
params = {
    'access_token': VK_ACCESS_TOKEN,
    'v': '5.131'
}

response = requests.get(url, params=params)
if response.status_code == 200 and 'error' not in response.json():
    print("✅ VK API работает")
else:
    print("❌ Ошибка VK API")
```

### Тест Telegram Local Bot API
```bash
# Проверка статуса бота
curl http://localhost:8081/bot$TELEGRAM_BOT_TOKEN/getMe

# Отправка тестового сообщения
curl -X POST http://localhost:8081/bot$TELEGRAM_BOT_TOKEN/sendMessage \
  -H "Content-Type: application/json" \
  -d "{\"chat_id\": \"$TELEGRAM_CHAT_ID\", \"text\": \"🧪 Тест Local Bot API\"}"
```

## 🔄 Обслуживание системы

### Очистка старых логов
```bash
# Удаление логов старше 30 дней
find logs/ -name "*.log*" -mtime +30 -delete

# Ротация текущего лога
mv logs/zoom_publisher_daily.log logs/zoom_publisher_daily.log.$(date +%Y%m%d)
```

### Очистка временных файлов
```bash
# Удаление старых загрузок
find downloads/ -type d -mtime +7 -exec rm -rf {} +

# Очистка кэша Python
find . -name "__pycache__" -exec rm -rf {} +
find . -name "*.pyc" -delete
```

### Резервное копирование конфигурации
```bash
# Создание резервной копии
tar -czf backup_$(date +%Y%m%d).tar.gz \
  secrets.env \
  google_service_account.json \
  processed_recordings.json \
  logs/

# Восстановление из резервной копии
tar -xzf backup_20251004.tar.gz
```

## 🚨 Аварийное восстановление

### При сбое Telegram Bot API
```bash
# Перезапуск сервиса
sudo systemctl restart telegram-bot-api

# Проверка статуса
sudo systemctl status telegram-bot-api

# Просмотр логов
sudo journalctl -u telegram-bot-api --since "1 hour ago"
```

### При переполнении диска
```bash
# Очистка старых файлов
find downloads/ -type f -mtime +1 -delete
find logs/ -name "*.log.*" -mtime +7 -delete

# Проверка свободного места
df -h
```

### При ошибках API
```bash
# Проверка сетевого подключения
ping -c 3 api.zoom.us
ping -c 3 api.vk.com
ping -c 3 www.googleapis.com

# Обновление токенов
# Отредактируйте secrets.env с новыми токенами
nano secrets.env
```

## 📈 Оптимизация производительности

### Настройка для больших файлов
```python
# В config_daily.py увеличьте timeout
UPLOAD_TIMEOUT = 1800  # 30 минут для очень больших файлов

# Настройка размера чанков для загрузки
CHUNK_SIZE = 16384  # 16KB чанки для медленных соединений
```

### Параллельная обработка (экспериментально)
```python
# Можно добавить многопоточность для загрузки в разные сервисы
import concurrent.futures

def upload_parallel(video_file, recording_data):
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        vk_future = executor.submit(upload_to_vk, video_file)
        youtube_future = executor.submit(upload_to_youtube, video_file)
        # Telegram остается последовательным из-за размера файлов
```

## 🎯 Кастомизация

### Изменение формата уведомлений
```python
# В методе send_notification можно изменить шаблон
message = f"""🎬 {recording_data['topic']}
📅 {date_str} | ⏱️ {duration_min} мин
🔗 VK: {vk_url}
🔗 YouTube: {youtube_url}
#zoom #recording"""
```

### Добавление новых платформ
```python
# Создайте новый метод upload_to_platform
def upload_to_new_platform(self, video_file, metadata):
    # Ваша логика загрузки
    pass

# Добавьте вызов в process_daily_recording
results['new_platform_url'] = self.upload_to_new_platform(video_file, metadata)
```