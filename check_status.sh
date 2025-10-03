#!/bin/bash

echo "=== Zoom Auto Publisher - Проверка статуса ==="
echo

# Проверка Python и зависимостей
echo "🐍 Python и зависимости:"
if python3 -c "import requests, gspread, google, dotenv" 2>/dev/null; then
    echo "  ✅ Все модули установлены"
else
    echo "  ❌ Отсутствуют модули Python"
fi

# Проверка конфигурации
echo
echo "⚙️ Конфигурация:"
if [ -f "secrets.env" ]; then
    echo "  ✅ secrets.env найден"
else
    echo "  ❌ secrets.env не найден"
fi

if [ -f "google_service_account.json" ]; then
    echo "  ✅ google_service_account.json найден"
else
    echo "  ❌ google_service_account.json не найден"
fi

# Проверка Telegram Local Bot API
echo
echo "🤖 Telegram Local Bot API:"
if curl -s http://localhost:8081/healthz >/dev/null 2>&1; then
    echo "  ✅ Запущен на порту 8081"
else
    echo "  ❌ Не отвечает на порту 8081"
fi

# Проверка cron задачи
echo
echo "⏰ Cron задача:"
if crontab -l 2>/dev/null | grep -q "zoom_publisher_daily"; then
    echo "  ✅ Настроена"
    crontab -l | grep "zoom_publisher_daily" | sed 's/^/    /'
else
    echo "  ❌ Не настроена"
fi

# Проверка логов
echo
echo "📋 Логи:"
if [ -f "logs/zoom_publisher_daily.log" ]; then
    echo "  ✅ Лог файл существует"
    echo "  📊 Размер: $(du -h logs/zoom_publisher_daily.log | cut -f1)"
    echo "  📅 Последняя запись: $(tail -1 logs/zoom_publisher_daily.log | cut -d' ' -f1-2)"
else
    echo "  ⚠️ Лог файл не найден"
fi

# Проверка обработанных записей
echo
echo "📊 Обработанные записи:"
if [ -f "processed_recordings.json" ]; then
    count=$(python3 -c "import json; print(len(json.load(open('processed_recordings.json'))))" 2>/dev/null || echo "0")
    echo "  📊 Обработано записей: $count"
else
    echo "  📊 Обработано записей: 0"
fi

# Проверка свободного места
echo
echo "💾 Дисковое пространство:"
df_output=$(df -h . | tail -1)
available=$(echo $df_output | awk '{print $4}')
used_percent=$(echo $df_output | awk '{print $5}')
echo "  💾 Доступно: $available (использовано: $used_percent)"

echo
echo "=== Проверка завершена ==="