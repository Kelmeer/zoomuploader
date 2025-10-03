# Руководство по установке Zoom Auto Publisher

## 📋 Системные требования

- **ОС**: Linux (Ubuntu 20.04+ рекомендуется)
- **Python**: 3.8 или выше
- **RAM**: Минимум 2GB (рекомендуется 4GB для больших файлов)
- **Диск**: Минимум 10GB свободного места
- **Сеть**: Стабильное интернет-соединение

## 🔧 Пошаговая установка

### 1. Подготовка системы

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Python и pip
sudo apt install python3 python3-pip python3-venv -y

# Установка дополнительных зависимостей
sudo apt install curl wget git -y
```

### 2. Клонирование репозитория

```bash
# Клонирование проекта
git clone https://github.com/Kelmeer/zoomuploader.git
cd zoomuploader

# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

### 3. Настройка Telegram Local Bot API

```bash
# Скачивание Telegram Bot API
wget https://github.com/tdlib/telegram-bot-api/releases/latest/download/telegram-bot-api-linux-x86_64.tar.gz
tar -xzf telegram-bot-api-linux-x86_64.tar.gz

# Запуск Local Bot API
./telegram-bot-api --api-id=YOUR_API_ID --api-hash=YOUR_API_HASH --local --http-port=8081
```

### 4. Настройка конфигурации

```bash
# Копирование шаблона секретов
cp secrets.env.template secrets.env

# Редактирование конфигурации
nano secrets.env
```

#### Заполните следующие параметры в `secrets.env`:

```env
# Zoom API
ZOOM_API_KEY=your_zoom_api_key
ZOOM_API_SECRET=your_zoom_api_secret
ZOOM_ACCOUNT_ID=your_zoom_account_id

# VK API
VK_ACCESS_TOKEN=your_vk_access_token
VK_GROUP_ID=your_vk_group_id

# YouTube API
YOUTUBE_CLIENT_ID=your_youtube_client_id
YOUTUBE_CLIENT_SECRET=your_youtube_client_secret
YOUTUBE_REFRESH_TOKEN=your_youtube_refresh_token

# Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
TELEGRAM_API_ID=your_telegram_api_id
TELEGRAM_API_HASH=your_telegram_api_hash

# Google Sheets
GOOGLE_SHEETS_ID=your_google_sheets_id
```

### 5. Настройка Google Service Account

1. Перейдите в [Google Cloud Console](https://console.cloud.google.com/)
2. Создайте новый проект или выберите существующий
3. Включите Google Sheets API
4. Создайте Service Account
5. Скачайте JSON ключ и сохраните как `google_service_account.json`

```bash
# Поместите файл в корневую папку проекта
mv /path/to/downloaded/key.json ./google_service_account.json
```

### 6. Настройка автозапуска (cron)

```bash
# Открытие crontab
crontab -e

# Добавление задачи (запуск каждый день в 04:00)
0 4 * * * /path/to/zoomuploader/venv/bin/python /path/to/zoomuploader/zoom_publisher_daily.py
```

### 7. Создание systemd сервиса для Telegram Bot API

```bash
# Создание сервиса
sudo nano /etc/systemd/system/telegram-bot-api.service
```

Содержимое файла:
```ini
[Unit]
Description=Telegram Bot API
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/zoomuploader
ExecStart=/path/to/telegram-bot-api --api-id=YOUR_API_ID --api-hash=YOUR_API_HASH --local --http-port=8081
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Активация сервиса
sudo systemctl daemon-reload
sudo systemctl enable telegram-bot-api
sudo systemctl start telegram-bot-api
```

## 🧪 Тестирование установки

### 1. Проверка конфигурации

```bash
# Активация виртуального окружения
source venv/bin/activate

# Тест конфигурации
python3 -c "from config_daily import *; print('✅ Конфигурация загружена')"
```

### 2. Проверка API подключений

```bash
# Тест Telegram Local Bot API
curl http://localhost:8081/bot$TELEGRAM_BOT_TOKEN/getMe

# Запуск основного скрипта в тестовом режиме
python3 zoom_publisher_daily.py
```

## 🔍 Устранение проблем

### Проблема: "Module not found"
```bash
# Переустановка зависимостей
pip install --upgrade -r requirements.txt
```

### Проблема: "Permission denied"
```bash
# Установка прав на выполнение
chmod +x zoom_publisher_daily.py
```

### Проблема: "Telegram Local Bot API не отвечает"
```bash
# Проверка статуса сервиса
sudo systemctl status telegram-bot-api

# Перезапуск сервиса
sudo systemctl restart telegram-bot-api
```

### Проблема: "Google Sheets access denied"
```bash
# Проверка прав Service Account
# Убедитесь, что Service Account добавлен в Google Sheets с правами редактора
```

## 📊 Мониторинг

### Просмотр логов
```bash
# Логи основного скрипта
tail -f logs/zoom_publisher_daily.log

# Логи Telegram Bot API
sudo journalctl -u telegram-bot-api -f
```

### Проверка статуса
```bash
# Создайте скрипт для проверки статуса
./check_status.sh
```

## 🔄 Обновление

```bash
# Получение обновлений
git pull origin main

# Обновление зависимостей
pip install --upgrade -r requirements.txt

# Перезапуск сервисов
sudo systemctl restart telegram-bot-api
```

## 📞 Поддержка

При возникновении проблем:
1. Проверьте логи в `logs/zoom_publisher_daily.log`
2. Убедитесь в правильности всех API ключей
3. Проверьте статус всех сервисов
4. Создайте issue в GitHub репозитории