# AI Chat — DeepSeek V4.1 Flash

Небольшое веб-приложение с чатом на FastAPI и чистом JavaScript. Браузер общается с сервером по WebSocket, сервер обращается к DeepSeek API.

![Демонстрация](Анимация.gif)

## Требования

- Python **3.15** (строго эта версия)
- API-ключ DeepSeek (или агрегатора LLM с OpenAI-совместимым API)
- Доступ в интернет

## Установка и запуск

1. Создайте и активируйте виртуальное окружение:

   ```bash
   python3.15 -m venv .venv
   # Linux/macOS:
   source .venv/bin/activate
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   ```

2. Установите зависимости:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Настройте ключ через файл `.env`. Скопируйте пример и впишите свой ключ:

   ```bash
   # Linux/macOS
   cp .env.example .env

   # Windows PowerShell
   Copy-Item .env.example .env
   ```

   Откройте `.env` и укажите ключ (без пробелов вокруг `=`):

   ```
   DEEPSEEK_API_KEY=ваш_ключ
   ```

   Файл `.env` лежит рядом с `chat_server.py`, сервер читает его при запуске. Он добавлен в `.gitignore` и не попадает в репозиторий. В исходном коде ключа нет.

   Если не хотите использовать `.env`, ключ можно передать переменной окружения (она имеет приоритет над `.env`):

   ```bash
   # Linux/macOS
   export DEEPSEEK_API_KEY="ваш_ключ"

   # Windows PowerShell
   $env:DEEPSEEK_API_KEY="ваш_ключ"
   ```

4. Запустите сервер:

   ```bash
   python chat_server.py
   ```

5. Откройте в браузере http://127.0.0.1:8000

## Настройки (файл `.env`)

| Переменная | Назначение | По умолчанию |
|---|---|---|
| `DEEPSEEK_API_KEY` | API-ключ (обязательно) | — |
| `DEEPSEEK_MODEL` | идентификатор модели | `deepseek-v4-flash` |
| `DEEPSEEK_API_URL` | URL chat completions | `https://api.deepseek.com/chat/completions` |

```

## Как работает приложение

1. `GET /` возвращает `index.html`.
2. JavaScript устанавливает соединение с `/ws`.
3. Сообщение пользователя отправляется в WebSocket в формате JSON.
4. FastAPI добавляет сообщение в историю текущего соединения и отправляет её в Chat Completions API.
5. Ответ модели возвращается браузеру по WebSocket и отображается в чате.

История диалога хранится в памяти одного WebSocket-соединения (последние 20 сообщений) и очищается при его закрытии.

## Ограничения и безопасность

- API-ключ читается только на сервере из `.env` или окружения.
- Длина сообщения ограничена 4000 символов.
- Ответ приходит целиком, потоковая генерация не используется.

## Структура

```text
ai-chat/
├── chat_server.py
├── index.html
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
└── Анимация.gif
```