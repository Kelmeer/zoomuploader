# Zoom Auto Publisher - Daily Version

Автоматическая система для ежедневной обработки записей Zoom с загрузкой в VK, YouTube и отправкой в Telegram.

## 🚀 Возможности

- **Автоматическое скачивание** записей Zoom (исключая JSON и CSV файлы)
- **Правильное именование файлов** согласно требованиям
- **Загрузка в VK** с настройкой приватности "У кого есть ссылка"
- **Загрузка в YouTube** с параметром "unlisted" (по ссылке)
- **Отправка в Telegram** через Local Bot API (поддержка файлов до 2GB)
- **Обновление Google Sheets** с информацией о записях
- **Лаконичные уведомления** без предпросмотра ссылок
- **Автоматическое удаление** обработанных записей из Zoom

## 📋 Требования

- Python 3.8+
- Telegram Local Bot API (для больших файлов)
- Доступ к API: Zoom, VK, YouTube, Google Sheets

## 🛠 Установка

1. Клонируйте репозиторий:
```bash
git clone https://github.com/Kelmeer/zoomuploader.git
cd zoomuploader
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Скопируйте и настройте конфигурацию:
```bash
cp secrets.env.template secrets.env
# Отредактируйте secrets.env с вашими API ключами
```

4. Настройте Google Service Account:
```bash
# Поместите файл google_service_account.json в корневую папку
```

## ⚙️ Конфигурация

### Основные файлы:
- `secrets.env` - API ключи и токены
- `config_daily.py` - настройки системы
- `google_service_account.json` - ключи Google Sheets

### Настройка Telegram Local Bot API:
```bash
# Запустите Local Bot API на порту 8081
telegram-bot-api --api-id=YOUR_API_ID --api-hash=YOUR_API_HASH --local
```

## 🎯 Правила именования файлов

- **Видео**: `"Полное название".MP4`
- **Аудио**: `"Дата записи + вид".M4A`
- **Транскрипт**: `TRANSCRIPT.VTT`
- **Субтитры**: `CC.VTT`
- **Чат**: `CHAT.TXT`

## 🔧 Использование

### Ручной запуск:
```bash
python3 zoom_publisher_daily.py
```

### Автоматический запуск (cron):
```bash
# Добавьте в crontab для запуска каждый день в 04:00
0 4 * * * /path/to/zoom_publisher_daily.py
```

## 📊 Структура Google Sheets

Система автоматически добавляет строки со следующими колонками:
1. Дата обработки
2. Название записи
3. **Дата проведения мероприятия** (новая колонка)
4. VK ссылка
5. YouTube ссылка
6. **Ссылка на пост в Telegram** (вместо количества файлов)
7. Примечания

## 🔐 Настройки приватности

- **VK**: "У кого есть ссылка" (параметр '3')
- **YouTube**: "unlisted" (доступно по ссылке)
- **Telegram**: Отправка через Local Bot API для больших файлов

## 📝 Логирование

Логи сохраняются в `logs/zoom_publisher_daily.log` с ротацией файлов.

## 🚨 Устранение неполадок

### Проблемы с Telegram:
- Убедитесь, что Local Bot API запущен на порту 8081
- Проверьте размер файлов (лимит 2GB для Local Bot API)

### Проблемы с YouTube:
- Проверьте refresh_token в secrets.env
- Убедитесь в правильности client_id и client_secret

### Проблемы с VK:
- Проверьте access_token и права доступа
- Убедитесь в правильности group_id

## 📄 Лицензия

MIT License

## 🤝 Вклад в проект

Приветствуются pull requests и issues для улучшения функциональности.

## 📞 Поддержка

Для вопросов и поддержки создайте issue в репозитории.

---

**Версия**: 2.0 (исправленная)  
**Дата обновления**: Октябрь 2025  
**Статус**: Полностью функциональная