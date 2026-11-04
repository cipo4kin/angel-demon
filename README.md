# ⚖️ Ангел и Демон (Telegram Mini App)

> Интерактивный Telegram Mini App сервис для разбора жизненных дилемм и принятия взвешенных решений с помощью искусственного интеллекта.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-2CA5E0?style=flat&logo=telegram&logoColor=white)](https://aiogram.dev)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat&logo=docker&logoColor=white)](https://docker.com)
[![SQLite](https://img.shields.io/badge/SQLite-aiosqlite-003B57?style=flat&logo=sqlite&logoColor=white)](https://sqlite.org)
[![Groq](https://img.shields.io/badge/LLM-Groq_API-F55036?style=flat)](https://groq.com)

---

## 🔗 Live Demo

- **Telegram Bot:** [@angel_demon_ai_bot](https://t.me/angel_demon_ai_bot)
- **Web App URL:** [https://app.angel-demon-bot.ru](https://app.angel-demon-bot.ru)

---

## 🌟 Возможности проекта

- **🕊 Ангел vs 🔥 Демон**: мгновенная генерация двух полярных взглядов на любую ситуацию (долгосрочная польза и совесть против сиюминутного кайфа и выгоды).
- **🔮 Вердикт Судьи**: глубокий психологический анализ дилеммы, объединяющий обе крайности в практичный компромисс.
- **🎭 Система стилей (Скины)**: возможность переключать характер ответов:
  - *Классический*: строгий философский дуализм;
  - *Офисный душнила*: разбор через KPI, дедлайны и корпоративный сарказм;
  - *Пацанский*: аргументы на кортах по понятиям.
- **⭐ Telegram Stars**: полноценная интеграция официальных платежей Telegram для покупки сфер Судьи и разблокировки кастомных скинов.
- **🛡 Отказоустойчивый пул ключей (Key Pool & Failover)**: бэкенд поддерживает балансировку через список API-ключей Groq с автоматическим повтором при возникновении Rate Limit (`429 Too Many Requests`).
- **🔐 Безопасность WebApp (HMAC-SHA256)**: валидация подписи Telegram `initData` с защитой от тайминг-атак через `hmac.compare_digest`.
- **🎨 Clean UI Frontend**: легковесный фронтенд на Vanilla JS и кастомном адаптивном CSS без тяжелых внешних библиотек, оформленный по строгим стандартам темного интерфейса.

---

## 🏗 Архитектура проекта

```text
angel-demon/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI эндпоинты (/dilemma, /choose, /create-invoice, /me)
│   │   ├── database/     # Асинхронные SQL-запросы (aiosqlite) и схема БД
│   │   ├── services/     # Telegram-бот (aiogram 3), пулы Groq LLM и промпты
│   │   ├── config.py     # Валидация переменных окружения (pydantic-settings)
│   │   └── main.py       # Точка входа Uvicorn с асинхронным lifespan
│   ├── requirements.txt  # Зависимости бэкенда
│   └── .env.example      # Пример конфигурации переменных окружения
├── frontend/
│   ├── index.html        # Семантическая разметка Telegram Mini App
│   ├── style.css         # Clean UI стили с адаптивной сеткой
│   └── script.js         # Telegram WebApp SDK, кастомные уведомления
├── docker-compose.yml    # Запуск сервиса в изолированном контейнере
├── Dockerfile            # Multi-stage сборка Python 3.12
├── .dockerignore         # Исключения для сборки контейнера
├── .gitignore            # Защита от коммита секретов и базы данных
└── README.md
```

---

## 🚀 Быстрый старт

### Вариант 1. Запуск через Docker (Рекомендуемый)

1. Клонируйте репозиторий:
   ```bash
   git clone https://github.com/cipo4kin/angel-demon.git
   cd angel-demon
   ```

2. Создайте файл конфигурации `backend/.env` на основе примера:
   ```bash
   cp backend/.env.example backend/.env
   ```
   *(и заполните свои `BOT_TOKEN` и `GROQ_API_KEYS`)*

3. Запустите контейнер:
   ```bash
   docker compose up --build -d
   ```

Сервис готов к работе на `http://localhost:8000`.

---

### Вариант 2. Локальный запуск без Docker

1. Установите зависимости:
   ```bash
   python -m venv venv
   
   # Windows:
   venv\Scripts\activate
   # Linux / macOS:
   source venv/bin/activate

   pip install -r backend/requirements.txt
   ```

2. Настройте файл `backend/.env`.

3. Запустите бэкенд:
   ```bash
   cd backend
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

---

## 📖 Документация API

После запуска приложения интерактивная документация доступна по адресам:
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

---

## 👨‍💻 Автор

- GitHub: [@cipo4kin](https://github.com/cipo4kin)
- Telegram: [@angel_demon_ai_bot](https://t.me/angel_demon_ai_bot)
