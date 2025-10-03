#!/usr/bin/env python3
"""
Конфигурация для ежедневного запуска Zoom Auto Publisher
Обрабатывает 1 самую старую запись в день в 04:00
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем секреты из файла
secrets_file = Path(__file__).parent / "secrets.env"
if secrets_file.exists():
    load_dotenv(secrets_file)
else:
    print(f"ВНИМАНИЕ: Файл секретов не найден: {secrets_file}")
    print("Создайте файл secrets.env с необходимыми переменными")

# =============================================================================
# ZOOM API НАСТРОЙКИ
# =============================================================================
ZOOM_API_KEY = os.getenv("ZOOM_API_KEY", "")
ZOOM_API_SECRET = os.getenv("ZOOM_API_SECRET", "")
ZOOM_ACCOUNT_ID = os.getenv("ZOOM_ACCOUNT_ID", "")

# =============================================================================
# VK API НАСТРОЙКИ
# =============================================================================
VK_ACCESS_TOKEN = os.getenv("VK_ACCESS_TOKEN", "")
VK_GROUP_ID = os.getenv("VK_GROUP_ID", "")
VK_SECURE_KEY = os.getenv("VK_SECURE_KEY", "")
VK_SERVICE_TOKEN = os.getenv("VK_SERVICE_TOKEN", "")

# =============================================================================
# YOUTUBE API НАСТРОЙКИ
# =============================================================================
YOUTUBE_CLIENT_SECRETS_FILE = "client_secrets.json"
YOUTUBE_OAUTH_SCOPE = ["https://www.googleapis.com/auth/youtube.upload"]
YOUTUBE_API_SERVICE_NAME = "youtube"
YOUTUBE_API_VERSION = "v3"
YOUTUBE_CLIENT_ID = os.getenv("YOUTUBE_CLIENT_ID", "")
YOUTUBE_CLIENT_SECRET = os.getenv("YOUTUBE_CLIENT_SECRET", "")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")
YOUTUBE_REFRESH_TOKEN = os.getenv("YOUTUBE_REFRESH_TOKEN", "")

# =============================================================================
# TELEGRAM НАСТРОЙКИ (LOCAL BOT API)
# =============================================================================
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
TELEGRAM_API_ID = os.getenv("TELEGRAM_API_ID", "")
TELEGRAM_API_HASH = os.getenv("TELEGRAM_API_HASH", "")

# Настройки для Local Bot API (для файлов до 2GB)
USE_LOCAL_BOT_API = True
LOCAL_BOT_API_URL = "http://localhost:8081"
TELEGRAM_API_URL = f"{LOCAL_BOT_API_URL}/bot{TELEGRAM_BOT_TOKEN}" if USE_LOCAL_BOT_API else f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

# =============================================================================
# GOOGLE SHEETS НАСТРОЙКИ
# =============================================================================
GOOGLE_SERVICE_ACCOUNT_FILE = "google_service_account.json"
GOOGLE_SHEETS_ID = os.getenv("GOOGLE_SHEETS_ID", "")
GOOGLE_SHEETS_RANGE = "Sheet1!A:F"

# =============================================================================
# ФАЙЛОВЫЕ НАСТРОЙКИ
# =============================================================================
DOWNLOAD_DIR = Path("downloads")
TEMP_DIR = Path("temp")
LOGS_DIR = Path("logs")

# Создаем директории если их нет
for directory in [DOWNLOAD_DIR, TEMP_DIR, LOGS_DIR]:
    directory.mkdir(exist_ok=True)

# =============================================================================
# НАСТРОЙКИ ЕЖЕДНЕВНОЙ ОБРАБОТКИ
# =============================================================================
# Обрабатывать только одну запись за раз
PROCESS_SINGLE_RECORDING = True

# Обрабатывать самую старую запись
PROCESS_OLDEST_FIRST = True

# Автоматическое удаление записей Zoom после успешной обработки
AUTO_DELETE_ZOOM_RECORDINGS = True

# Максимальный размер файла для загрузки (в байтах)
MAX_FILE_SIZE = 2 * 1024 * 1024 * 1024  # 2GB для Local Bot API

# Таймаут для загрузки файлов (в секундах)
UPLOAD_TIMEOUT = 3600  # 1 час

# Время запуска (для cron)
DAILY_RUN_TIME = "04:00"

# Максимальный возраст записей для обработки (в днях)
MAX_RECORDING_AGE_DAYS = 90

# =============================================================================
# НАСТРОЙКИ ЛОГИРОВАНИЯ
# =============================================================================
LOG_LEVEL = "INFO"
LOG_FILE = LOGS_DIR / "zoom_publisher_daily.log"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Максимальный размер лог файла (в байтах)
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB

# Количество резервных копий логов
LOG_BACKUP_COUNT = 5

# =============================================================================
# НАСТРОЙКИ УВЕДОМЛЕНИЙ
# =============================================================================
# Отправлять уведомления о результатах обработки
SEND_NOTIFICATIONS = True

# Отправлять ежедневный отчет даже если нет записей
SEND_DAILY_REPORT = True

# Шаблоны сообщений
NOTIFICATION_TEMPLATES = {
    "daily_success": """
🌅 Ежедневная обработка завершена

📹 Обработана запись: {title}
📅 Дата записи: {date}
⏱️ Длительность: {duration}

🔗 Результаты:
• VK: {vk_url}
• YouTube: {youtube_url}
• Telegram: {telegram_count} файлов отправлено

🗑️ Запись удалена из Zoom
⏰ Следующий запуск: завтра в {next_run}
    """,
    
    "daily_no_recordings": """
🌅 Ежедневная проверка завершена

📭 Новых записей для обработки не найдено

📊 Статистика:
• Всего записей в Zoom: {total_recordings}
• Уже обработанных: {processed_recordings}

⏰ Следующий запуск: завтра в {next_run}
    """,
    
    "daily_error": """
🌅 Ошибка ежедневной обработки

❌ Ошибка: {error}

📹 Запись: {title}
📅 Дата: {date}

ℹ️ Запись сохранена для повторной обработки
⏰ Следующий запуск: завтра в {next_run}
    """,
    
    "daily_skipped": """
🌅 Ежедневная обработка пропущена

⚠️ Причина: {reason}

⏰ Следующий запуск: завтра в {next_run}
    """
}

# =============================================================================
# ДОПОЛНИТЕЛЬНЫЕ НАСТРОЙКИ
# =============================================================================
# Префикс для названий файлов
FILE_PREFIX = "zoom_recording"

# Форматы видео для обработки
SUPPORTED_VIDEO_FORMATS = [".mp4", ".mov", ".avi", ".mkv"]

# Форматы аудио для обработки
SUPPORTED_AUDIO_FORMATS = [".mp3", ".wav", ".m4a"]

# Максимальное количество попыток загрузки
MAX_RETRY_ATTEMPTS = 3

# Задержка между попытками (в секундах)
RETRY_DELAY = 60

# =============================================================================
# ПРОВЕРКА КОНФИГУРАЦИИ
# =============================================================================
def validate_config():
    """Проверяем корректность конфигурации"""
    errors = []
    warnings = []
    
    # Проверяем обязательные параметры
    required_params = [
        ("ZOOM_API_KEY", ZOOM_API_KEY),
        ("ZOOM_API_SECRET", ZOOM_API_SECRET),
        ("ZOOM_ACCOUNT_ID", ZOOM_ACCOUNT_ID),
        ("VK_ACCESS_TOKEN", VK_ACCESS_TOKEN),
        ("VK_GROUP_ID", VK_GROUP_ID),
        ("TELEGRAM_BOT_TOKEN", TELEGRAM_BOT_TOKEN),
        ("TELEGRAM_CHAT_ID", TELEGRAM_CHAT_ID),
        ("TELEGRAM_API_ID", TELEGRAM_API_ID),
        ("TELEGRAM_API_HASH", TELEGRAM_API_HASH),
        ("GOOGLE_SHEETS_ID", GOOGLE_SHEETS_ID),
    ]
    
    for param_name, param_value in required_params:
        if not param_value:
            errors.append(f"❌ {param_name} не настроен в secrets.env")
    
    # Проверяем файлы
    required_files = [
        ("Google Service Account", GOOGLE_SERVICE_ACCOUNT_FILE),
        ("YouTube Client Secrets", YOUTUBE_CLIENT_SECRETS_FILE),
    ]
    
    for file_name, file_path in required_files:
        if not Path(file_path).exists():
            errors.append(f"❌ Файл {file_name} не найден: {file_path}")
    
    # Проверяем файл секретов
    if not secrets_file.exists():
        errors.append(f"❌ Файл секретов не найден: {secrets_file}")
    
    # Проверяем Local Bot API
    try:
        import requests
        response = requests.get("http://localhost:8081", timeout=5)
        if response.status_code != 200:
            warnings.append("⚠️ Local Bot API может быть не запущен (порт 8081)")
    except:
        warnings.append("⚠️ Local Bot API не отвечает на порту 8081")
    
    # Выводим результаты
    if errors:
        print("🚫 Ошибки конфигурации:")
        for error in errors:
            print(f"  {error}")
    
    if warnings:
        print("⚠️ Предупреждения:")
        for warning in warnings:
            print(f"  {warning}")
    
    if not errors and not warnings:
        print("✅ Конфигурация полностью корректна")
        return True
    elif not errors:
        print("✅ Конфигурация корректна (есть предупреждения)")
        return True
    else:
        return False

def get_config_summary():
    """Возвращает сводку конфигурации для ежедневного режима"""
    return {
        "zoom_configured": bool(ZOOM_API_KEY and ZOOM_API_SECRET and ZOOM_ACCOUNT_ID),
        "vk_configured": bool(VK_ACCESS_TOKEN and VK_GROUP_ID),
        "telegram_configured": bool(TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID),
        "telegram_local_api_configured": bool(TELEGRAM_API_ID and TELEGRAM_API_HASH),
        "google_sheets_configured": bool(GOOGLE_SHEETS_ID),
        "youtube_configured": bool(YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET),
        "use_local_bot_api": USE_LOCAL_BOT_API,
        "auto_delete_recordings": AUTO_DELETE_ZOOM_RECORDINGS,
        "max_file_size_gb": MAX_FILE_SIZE / (1024**3),
        "daily_run_time": DAILY_RUN_TIME,
        "process_single_recording": PROCESS_SINGLE_RECORDING,
        "process_oldest_first": PROCESS_OLDEST_FIRST,
        "max_recording_age_days": MAX_RECORDING_AGE_DAYS
    }

if __name__ == "__main__":
    print("🌅 Проверка конфигурации Zoom Auto Publisher (Daily)")
    print("=" * 55)
    
    # Показываем сводку
    summary = get_config_summary()
    print("\n📊 Сводка конфигурации (ежедневный режим):")
    for key, value in summary.items():
        status = "✅" if value else "❌"
        print(f"  {status} {key}: {value}")
    
    print("\n" + "=" * 55)
    validate_config()