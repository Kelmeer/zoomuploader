#!/usr/bin/env python3
"""
Zoom Auto Publisher - Ежедневная версия (исправленная)
Запускается 1 раз в день в 04:00
Обрабатывает только 1 самую старую запись в Zoom
"""

import os
import sys
import requests
import time
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
import gspread
from google.oauth2.service_account import Credentials
from logging.handlers import RotatingFileHandler

# Импортируем конфигурацию для ежедневного режима
try:
    from config_daily import *
except ImportError:
    print("❌ Не удалось загрузить config_daily.py")
    print("Убедитесь, что файл config_daily.py находится в той же директории")
    sys.exit(1)

# Проверяем наличие python-dotenv
try:
    from dotenv import load_dotenv
except ImportError:
    print("❌ Модуль python-dotenv не установлен")
    print("Установите его: pip install python-dotenv")
    sys.exit(1)

# Настройка логирования с ротацией
def setup_logging():
    """Настраиваем логирование с ротацией файлов"""
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, LOG_LEVEL))

    # Очищаем существующие обработчики
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Создаем форматтер
    formatter = logging.Formatter(LOG_FORMAT)

    # Обработчик для файла с ротацией
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=LOG_MAX_SIZE,
        backupCount=LOG_BACKUP_COUNT,
        encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Обработчик для консоли
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger

logger = setup_logging()

class ZoomAutoPublisherDaily:
    """Класс для ежедневной обработки записей Zoom"""

    def __init__(self):
        """Инициализация"""
        self.session = None
        self.zoom_token = None
        self.google_sheets = None
        self.processed_recordings_file = Path("processed_recordings.json")

        # Загружаем список уже обработанных записей
        self.processed_recordings = self._load_processed_recordings()

        # Проверяем конфигурацию при инициализации
        if not self._validate_secrets():
            logger.error("❌ Ошибка в конфигурации секретов")
            raise ValueError("Некорректная конфигурация")

        # Инициализируем компоненты
        self._init_session()
        self._init_zoom_api()
        self._init_google_sheets()

        logger.info("🌅 Zoom Auto Publisher (Daily) инициализирован")

    def _load_processed_recordings(self):
        """Загружаем список уже обработанных записей"""
        try:
            if self.processed_recordings_file.exists():
                with open(self.processed_recordings_file, 'r') as f:
                    data = json.load(f)
                    logger.info(f"📋 Загружено {len(data)} обработанных записей")
                    return set(data)
            else:
                logger.info("📋 Файл обработанных записей не найден, создаем новый")
                return set()
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки обработанных записей: {e}")
            return set()

    def _save_processed_recordings(self):
        """Сохраняем список обработанных записей"""
        try:
            with open(self.processed_recordings_file, 'w') as f:
                json.dump(list(self.processed_recordings), f, indent=2)
            logger.info(f"💾 Сохранено {len(self.processed_recordings)} обработанных записей")
        except Exception as e:
            logger.error(f"❌ Ошибка сохранения обработанных записей: {e}")

    def _validate_secrets(self):
        """Проверяем наличие всех необходимых секретов"""
        required_secrets = [
            ZOOM_API_KEY, ZOOM_API_SECRET, ZOOM_ACCOUNT_ID,
            VK_ACCESS_TOKEN, VK_GROUP_ID,
            TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID,
            GOOGLE_SHEETS_ID
        ]

        missing_secrets = [secret for secret in required_secrets if not secret]

        if missing_secrets:
            logger.error(f"❌ Отсутствуют секреты: {len(missing_secrets)} из {len(required_secrets)}")
            return False

        logger.info("✅ Все секреты загружены успешно")
        return True

    def _init_session(self):
        """Инициализируем HTTP сессию"""

        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'ZoomAutoPublisher-Daily/1.0'
        })

    def _init_zoom_api(self):
        """Инициализация Zoom API"""
        try:
            # Получаем токен доступа
            auth_url = "https://zoom.us/oauth/token"
            auth_data = {
                'grant_type': 'account_credentials',
                'account_id': ZOOM_ACCOUNT_ID
            }

            response = self.session.post(
                auth_url,
                data=auth_data,
                auth=(ZOOM_API_KEY, ZOOM_API_SECRET)
            )

            if response.status_code == 200:
                self.zoom_token = response.json()['access_token']
                logger.info("✅ Zoom API инициализирован")
            else:
                logger.error(f"❌ Ошибка авторизации Zoom: {response.text}")

        except Exception as e:
            logger.error(f"❌ Ошибка инициализации Zoom API: {e}")

    def _init_google_sheets(self):
        """Инициализация Google Sheets"""
        try:
            if Path(GOOGLE_SERVICE_ACCOUNT_FILE).exists():
                scope = [
                    'https://spreadsheets.google.com/feeds',
                    'https://www.googleapis.com/auth/drive'
                ]

                credentials = Credentials.from_service_account_file(
                    GOOGLE_SERVICE_ACCOUNT_FILE,
                    scopes=scope
                )

                gc = gspread.authorize(credentials)
                self.google_sheets = gc.open_by_key(GOOGLE_SHEETS_ID)
                logger.info("✅ Google Sheets инициализирован")
            else:
                logger.warning("⚠️ Файл Google Service Account не найден")

        except Exception as e:
            logger.error(f"❌ Ошибка инициализации Google Sheets: {e}")

    def get_oldest_unprocessed_recording(self):
        """Получаем самую старую необработанную запись"""
        try:
            if not self.zoom_token:
                logger.error("❌ Zoom токен не получен")
                return None

            # Получаем записи за последние MAX_RECORDING_AGE_DAYS дней
            from_date = (datetime.now() - timedelta(days=MAX_RECORDING_AGE_DAYS)).strftime('%Y-%m-%d')
            to_date = datetime.now().strftime('%Y-%m-%d')

            url = f"https://api.zoom.us/v2/users/me/recordings"
            headers = {
                'Authorization': f'Bearer {self.zoom_token}',
                'Content-Type': 'application/json'
            }

            params = {
                'from': from_date,
                'to': to_date,
                'page_size': 300
            }

            response = self.session.get(url, headers=headers, params=params)

            if response.status_code == 200:
                data = response.json()
                all_recordings = data.get('meetings', [])
                logger.info(f"📹 Найдено {len(all_recordings)} записей в Zoom")

                # Фильтруем необработанные записи
                unprocessed_recordings = [
                    rec for rec in all_recordings
                    if rec['id'] not in self.processed_recordings
                ]

                logger.info(f"📋 Необработанных записей: {len(unprocessed_recordings)}")

                if not unprocessed_recordings:
                    return None

                # Сортируем по дате (самые старые первыми)
                unprocessed_recordings.sort(key=lambda x: x['start_time'])

                oldest_recording = unprocessed_recordings[0]
                logger.info(f"🎯 Выбрана самая старая запись: {oldest_recording['topic']} ({oldest_recording['start_time']})")

                return oldest_recording
            else:
                logger.error(f"❌ Ошибка получения записей: {response.text}")
                return None

        except Exception as e:
            logger.error(f"❌ Ошибка получения записей Zoom: {e}")
            return None

    def download_recording_files(self, recording):
        """Скачиваем файлы записи (исключая JSON и CSV)"""
        try:
            meeting_id = recording['id']
            topic = recording['topic']
            start_time = recording['start_time']
            duration = recording.get('duration', 0)

            logger.info(f"📥 Скачиваем файлы для: {topic}")

            # Создаем папку для записи
            recording_dir = DOWNLOAD_DIR / f"{meeting_id}_{start_time[:10]}"
            recording_dir.mkdir(exist_ok=True)

            downloaded_files = []

            # Скачиваем все файлы записи (кроме JSON и CSV)
            for file_info in recording.get('recording_files', []):
                if file_info.get('status') == 'completed':
                    file_type = file_info.get('file_type', 'unknown')
                    file_extension = file_info.get('file_extension', '')

                    # Пропускаем JSON и CSV файлы
                    if file_extension.lower() in ['json', 'csv']:
                        logger.info(f"⏭️ Пропускаем файл: {file_type}.{file_extension}")
                        continue

                    file_url = file_info['download_url']

                    # Формируем имя файла согласно требованиям
                    filename = self._generate_filename(topic, start_time, file_type, file_extension)
                    file_path = recording_dir / filename

                    # Скачиваем файл
                    headers = {'Authorization': f'Bearer {self.zoom_token}'}

                    logger.info(f"⬇️ Скачиваем: {filename}")
                    with self.session.get(file_url, headers=headers, stream=True) as r:
                        r.raise_for_status()
                        with open(file_path, 'wb') as f:
                            for chunk in r.iter_content(chunk_size=8192):
                                f.write(chunk)

                    downloaded_files.append({
                        'path': file_path,
                        'type': file_type,
                        'size': file_path.stat().st_size
                    })

                    logger.info(f"✅ Скачан: {filename} ({file_path.stat().st_size / 1024 / 1024:.1f} MB)")

            return {
                'meeting_id': meeting_id,
                'topic': topic,
                'start_time': start_time,
                'duration': duration,
                'files': downloaded_files,
                'directory': recording_dir
            }

        except Exception as e:
            logger.error(f"❌ Ошибка скачивания файлов: {e}")
            return None

    def _generate_filename(self, topic, start_time, file_type, file_extension):
        """Генерируем имя файла согласно требованиям"""
        # Очищаем название от недопустимых символов
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
        
        # Парсим дату
        try:
            date_obj = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            date_str = date_obj.strftime('%Y-%m-%d')
        except:
            date_str = start_time[:10]

        # Определяем тип файла и формируем имя
        if file_type in ['shared_screen_with_speaker_view', 'MP4'] and file_extension.lower() == 'mp4':
            # Для видео: "Полное название".MP4
            return f"{safe_topic}.MP4"
        elif file_extension.lower() == 'm4a':
            # Для аудио: "Дата записи + вид".M4A
            return f"{date_str} {file_type}.M4A"
        elif file_extension.lower() == 'vtt' and 'transcript' in file_type.lower():
            # Для транскрипта: TRANSCRIPT.VTT
            return "TRANSCRIPT.VTT"
        elif file_extension.lower() == 'vtt' and 'cc' in file_type.lower():
            # Для субтитров: CC.VTT
            return "CC.VTT"
        elif file_extension.lower() == 'txt' and 'chat' in file_type.lower():
            # Для чата: CHAT.TXT
            return "CHAT.TXT"
        else:
            # Для остальных файлов: "Дата записи + вид".расширение
            return f"{date_str} {file_type}.{file_extension.upper()}"

    def upload_to_vk(self, video_file, topic, start_time):
        """Загружаем видео в VK с правильными параметрами приватности"""
        try:
            logger.info("📤 Загружаем видео в VK...")

            # Получаем сервер для загрузки с правильными параметрами приватности
            upload_url_response = self.session.get(
                'https://api.vk.com/method/video.save',
                params={
                    'access_token': VK_ACCESS_TOKEN,
                    'group_id': VK_GROUP_ID,
                    'name': topic,
                    'description': f"Запись от {start_time}",
                    'privacy_view': '3',  # Правильный параметр приватности - по ссылке
                    'v': '5.131'
                }
            )

            if upload_url_response.status_code != 200:
                raise Exception(f"Ошибка получения URL для загрузки: {upload_url_response.text}")

            upload_data = upload_url_response.json()
            if 'error' in upload_data:
                raise Exception(f"VK API ошибка: {upload_data['error']}")

            upload_url = upload_data['response']['upload_url']

            # Загружаем файл
            with open(video_file, 'rb') as f:
                files = {'video_file': f}
                upload_response = self.session.post(upload_url, files=files, timeout=UPLOAD_TIMEOUT)

            if upload_response.status_code == 200:
                result = upload_response.json()
                video_id = result.get('video_id')
                owner_id = result.get('owner_id', f"-{VK_GROUP_ID}")

                vk_url = f"https://vk.com/video{owner_id}_{video_id}"
                logger.info(f"✅ VK загрузка завершена: {vk_url}")
                return vk_url
            else:
                raise Exception(f"Ошибка загрузки: {upload_response.text}")

        except Exception as e:
            logger.error(f"❌ Ошибка загрузки в VK: {e}")
            return None

    def upload_to_youtube(self, video_file, topic, start_time):
        """Загружаем видео в YouTube с правильными параметрами"""
        try:
            logger.info("📤 Загружаем видео в YouTube...")
            
            # Импортируем необходимые модули для YouTube API
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from googleapiclient.discovery import build
            from googleapiclient.http import MediaFileUpload

            # Создаем credentials из конфигурации
            credentials = Credentials(
                token=None,
                refresh_token=YOUTUBE_REFRESH_TOKEN,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=YOUTUBE_CLIENT_ID,
                client_secret=YOUTUBE_CLIENT_SECRET,
                scopes=['https://www.googleapis.com/auth/youtube.upload']
            )

            # Обновляем токен если нужно
            if not credentials.valid:
                if credentials.expired and credentials.refresh_token:
                    credentials.refresh(Request())

            # Создаем сервис YouTube API
            youtube = build('youtube', 'v3', credentials=credentials)

            # Подготавливаем метаданные
            date_str = datetime.fromisoformat(start_time.replace('Z', '+00:00')).strftime("%d.%m.%Y")
            title = f"{topic} - {date_str}"
            
            # Ограничиваем длину заголовка
            if len(title) > 100:
                title = title[:97] + "..."

            description = f"""Запись встречи: {topic}
Дата проведения: {date_str}

Автоматически загружено системой Zoom Auto Publisher."""

            metadata = {
                'snippet': {
                    'title': title,
                    'description': description,
                    'tags': ["zoom", "meeting", "recording"],
                    'categoryId': '22',  # People & Blogs
                    'defaultLanguage': 'ru'
                },
                'status': {
                    'privacyStatus': 'unlisted',  # Правильный параметр - по ссылке
                    'selfDeclaredMadeForKids': False
                }
            }

            # Создаем объект для загрузки файла
            media = MediaFileUpload(
                str(video_file),
                chunksize=-1,
                resumable=True,
                mimetype='video/*'
            )

            # Выполняем загрузку с обработкой ошибок
            insert_request = youtube.videos().insert(
                part=','.join(metadata.keys()),
                body=metadata,
                media_body=media
            )

            response = None
            error = None
            retry_count = 0
            max_retries = 3

            while response is None and retry_count < max_retries:
                try:
                    status, response = insert_request.next_chunk()
                    if status:
                        progress = int(status.progress() * 100)
                        logger.info(f"YouTube загрузка: {progress}%")
                except Exception as e:
                    retry_count += 1
                    logger.warning(f"YouTube загрузка прервана, попытка {retry_count}/{max_retries}: {e}")
                    if retry_count >= max_retries:
                        raise Exception(f"YouTube загрузка не удалась после {max_retries} попыток: {e}")
                    time.sleep(2 ** retry_count)  # Экспоненциальная задержка

            if response is None:
                raise Exception("YouTube загрузка не завершена - нет ответа от API")

            video_id = response['id']
            youtube_url = f"https://www.youtube.com/watch?v={video_id}"
            
            # Проверяем статус загруженного видео
            logger.info(f"📹 Проверяем статус видео {video_id}...")
            try:
                video_info = youtube.videos().list(part='status,processingDetails', id=video_id).execute()
                if video_info['items']:
                    upload_status = video_info['items'][0]['status']['uploadStatus']
                    logger.info(f"📊 Статус загрузки: {upload_status}")
                    
                    if upload_status == 'uploaded':
                        logger.info("✅ YouTube загрузка успешно завершена")
                    elif upload_status == 'processed':
                        logger.info("✅ YouTube видео обработано и готово")
                    else:
                        logger.warning(f"⚠️ YouTube видео в статусе: {upload_status}")
            except Exception as status_error:
                logger.warning(f"⚠️ Не удалось проверить статус видео: {status_error}")

            logger.info(f"✅ YouTube загрузка завершена: {youtube_url}")
            return youtube_url

        except Exception as e:
            logger.error(f"❌ Ошибка загрузки в YouTube: {e}")
            return None

    def send_to_telegram(self, files_data):
        """Отправляем файлы в Telegram через Local Bot API"""
        try:
            logger.info("📤 Отправляем файлы в Telegram...")

            sent_files = []

            for file_info in files_data['files']:
                file_path = file_info['path']
                file_size = file_info['size']

                # Local Bot API поддерживает файлы до 2GB
                if file_size > 2 * 1024 * 1024 * 1024:
                    logger.warning(f"⚠️ Файл слишком большой даже для Local Bot API: {file_path.name} ({file_size / 1024 / 1024:.1f} MB)")
                    continue

                # Отправляем файл
                url = f"{TELEGRAM_API_URL}/sendDocument"

                logger.info(f"📤 Отправляем: {file_path.name} ({file_size / 1024 / 1024:.1f} MB)")

                with open(file_path, 'rb') as f:
                    files = {'document': f}
                    data = {
                        'chat_id': TELEGRAM_CHAT_ID
                    }

                    # Увеличиваем timeout для больших файлов
                    timeout = max(300, file_size // (1024 * 1024))  # 1 сек на MB, минимум 5 мин
                    response = requests.post(url, files=files, data=data, timeout=timeout)

                if response.status_code == 200:
                    result = response.json()
                    if result.get('ok'):
                        sent_files.append(file_path.name)
                        message_id = result['result']['message_id']
                        logger.info(f"✅ Отправлен в Telegram: {file_path.name} (ID: {message_id})")
                    else:
                        logger.error(f"❌ Telegram API ошибка: {result}")
                else:
                    logger.error(f"❌ Ошибка отправки в Telegram: {response.text}")

            # Формируем ссылку на первое сообщение если есть отправленные файлы
            if sent_files:
                # Получаем ID первого сообщения из последнего ответа
                try:
                    if 'result' in locals() and result.get('ok'):
                        message_id = result['result']['message_id'] - len(sent_files) + 1  # ID первого сообщения
                        if TELEGRAM_CHAT_ID.startswith('-100'):
                            chat_id = TELEGRAM_CHAT_ID[4:]  # Убираем -100
                            telegram_link = f"https://t.me/c/{chat_id}/{message_id}"
                        else:
                            telegram_link = f"https://t.me/{TELEGRAM_CHAT_ID.replace('@', '')}/{message_id}"
                        return telegram_link
                except:
                    pass
            
            return sent_files

        except Exception as e:
            logger.error(f"❌ Ошибка отправки в Telegram: {e}")
            import traceback
            traceback.print_exc()
            return []

    def update_google_sheets(self, recording_data, vk_url, youtube_url, telegram_link):
        """Обновляем Google Sheets с новой колонкой даты проведения"""
        try:
            if not self.google_sheets:
                logger.warning("⚠️ Google Sheets не инициализирован")
                return False

            worksheet = self.google_sheets.sheet1

            # Парсим дату проведения
            try:
                event_date = datetime.fromisoformat(recording_data['start_time'].replace('Z', '+00:00')).strftime('%Y-%m-%d')
            except:
                event_date = recording_data['start_time'][:10]

            # Добавляем новую строку
            row_data = [
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),  # Дата обработки
                recording_data['topic'],  # Название
                event_date,  # Дата проведения мероприятия
                vk_url or 'Ошибка загрузки',  # VK ссылка
                youtube_url or 'Ошибка загрузки',  # YouTube ссылка
                telegram_link or 'Ошибка отправки',  # Telegram статус
                f"ID: {recording_data['meeting_id']}"  # Примечания
            ]

            worksheet.append_row(row_data)
            logger.info("✅ Google Sheets обновлен")
            return True

        except Exception as e:
            logger.error(f"❌ Ошибка обновления Google Sheets: {e}")
            return False

    def delete_zoom_recording(self, meeting_id):
        """Удаляем запись из Zoom"""
        try:
            if not AUTO_DELETE_ZOOM_RECORDINGS:
                logger.info("🔒 Автоудаление записей отключено")
                return False

            url = f"https://api.zoom.us/v2/meetings/{meeting_id}/recordings"
            headers = {
                'Authorization': f'Bearer {self.zoom_token}',
                'Content-Type': 'application/json'
            }

            response = self.session.delete(url, headers=headers)

            if response.status_code == 204:
                logger.info(f"🗑️ Запись {meeting_id} удалена из Zoom")
                return True
            else:
                logger.error(f"❌ Ошибка удаления записи: {response.text}")
                return False

        except Exception as e:
            logger.error(f"❌ Ошибка удаления записи Zoom: {e}")
            return False

    def send_notification(self, recording_data, vk_url, youtube_url):
        """Отправляем лаконичное уведомление"""
        try:
            if not SEND_NOTIFICATIONS:
                return

            # Парсим дату и длительность
            try:
                date_obj = datetime.fromisoformat(recording_data['start_time'].replace('Z', '+00:00'))
                date_str = date_obj.strftime('%d.%m.%Y')
            except:
                date_str = recording_data['start_time'][:10]

            duration_min = recording_data.get('duration', 0) // 60

            # Формируем лаконичное сообщение
            message = f"""📹 {recording_data['topic']}
📅 Дата: {date_str}
⏱️ Длительность: {duration_min} мин
🔗 Ссылки:"""

            if vk_url:
                message += f"\n• VK ({vk_url})"
            if youtube_url:
                message += f"\n• YouTube ({youtube_url})"

            url = f"{TELEGRAM_API_URL}/sendMessage"
            data = {
                'chat_id': TELEGRAM_CHAT_ID,
                'text': message,
                'disable_web_page_preview': True  # Отключаем предпросмотр ссылок
            }

            response = self.session.post(url, data=data)

            if response.status_code == 200:
                logger.info("📢 Уведомление отправлено")
            else:
                logger.error(f"❌ Ошибка отправки уведомления: {response.text}")

        except Exception as e:
            logger.error(f"❌ Ошибка отправки уведомления: {e}")

    def cleanup_files(self, directory):
        """Очищаем временные файлы"""
        try:
            import shutil
            shutil.rmtree(directory)
            logger.info(f"🧹 Временные файлы удалены: {directory}")
        except Exception as e:
            logger.error(f"❌ Ошибка очистки файлов: {e}")

    def process_daily_recording(self):
        """Обрабатываем одну запись в ежедневном режиме"""
        try:
            logger.info("🌅 Начинаем ежедневную обработку записей")

            # Получаем самую старую необработанную запись
            recording = self.get_oldest_unprocessed_recording()

            if not recording:
                logger.info("📭 Нет записей для обработки")
                return {'success': True, 'processed': False, 'reason': 'no_recordings'}

            logger.info(f"🎬 Обрабатываем запись: {recording['topic']}")

            # Скачиваем файлы (исключая JSON и CSV)
            files_data = self.download_recording_files(recording)
            if not files_data:
                raise Exception("Не удалось скачать файлы")

            # Находим видеофайл
            video_file = None
            for file_info in files_data['files']:
                if file_info['type'] in ['shared_screen_with_speaker_view', 'MP4'] and str(file_info['path']).endswith('.MP4'):
                    video_file = file_info['path']
                    break

            results = {
                'vk_url': None,
                'youtube_url': None,
                'telegram_link': None,
                'success': True,
                'errors': []
            }

            # Загружаем в VK с правильными параметрами приватности
            if video_file:
                results['vk_url'] = self.upload_to_vk(video_file, files_data['topic'], files_data['start_time'])
                if not results['vk_url']:
                    results['errors'].append("VK загрузка")

            # Загружаем в YouTube с правильными параметрами
            if video_file:
                results['youtube_url'] = self.upload_to_youtube(video_file, files_data['topic'], files_data['start_time'])
                if not results['youtube_url']:
                    results['errors'].append("YouTube загрузка")

            # Отправляем все файлы одним сообщением в Telegram
            telegram_result = self.send_to_telegram(files_data)
            if isinstance(telegram_result, list):
                results['telegram_link'] = f"Отправлено файлов: {len(telegram_result)}"
            else:
                results['telegram_link'] = telegram_result
            if not results['telegram_link']:
                results['errors'].append("Telegram отправка")

            # Обновляем Google Sheets с новой колонкой
            self.update_google_sheets(
                files_data,
                results['vk_url'],
                results['youtube_url'],
                results['telegram_link']
            )

            # Определяем статус обработки
            if results['errors']:
                results['success'] = False
                logger.error(f"❌ Ошибки обработки: {', '.join(results['errors'])}")
            else:
                # Успешная обработка
                # Добавляем в список обработанных
                self.processed_recordings.add(recording['id'])
                self._save_processed_recordings()

                # Удаляем запись из Zoom
                self.delete_zoom_recording(recording['id'])

                # Отправляем лаконичное уведомление
                self.send_notification(files_data, results['vk_url'], results['youtube_url'])

            # Очищаем временные файлы
            self.cleanup_files(files_data['directory'])

            logger.info(f"✅ Ежедневная обработка завершена. Успех: {results['success']}")

            return {
                'success': results['success'],
                'processed': True,
                'recording': files_data,
                'results': results
            }

        except Exception as e:
            logger.error(f"❌ Ошибка ежедневной обработки: {e}")
            return {'success': False, 'processed': False, 'error': str(e)}

def main():
    """Основная функция для ежедневного запуска"""
    print("🌅 Zoom Auto Publisher - Ежедневный режим (исправленная версия)")
    print("=" * 60)
    print(f"⏰ Запуск: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Проверяем конфигурацию
    if not validate_config():
        logger.error("❌ Ошибки в конфигурации")
        return 1

    # Создаем экземпляр издателя
    try:
        publisher = ZoomAutoPublisherDaily()
    except ValueError as e:
        logger.error(f"❌ Ошибка инициализации: {e}")
        return 1

    # Запускаем ежедневную обработку
    result = publisher.process_daily_recording()

    if result['success']:
        if result['processed']:
            logger.info("🎉 Ежедневная обработка успешно завершена")
        else:
            logger.info("📭 Нет записей для обработки")
        return 0
    else:
        logger.error("❌ Ошибка в ежедневной обработке")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)