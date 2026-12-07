# Бот-викторина для Telegram и ВКонтакте

Проект содержит двух чат-ботов для викторины по вопросам базы «Что? Где? Когда?». Боты выдают случайный вопрос, проверяют ответ и по кнопке «Сдаться» показывают правильный вариант. Текущий вопрос хранится в Redis.

### Демонстрация и работающие версии

* **Telegram-бот:** [@history_museum_001_bot](https://t.me/history_museum_001_bot)
* **Группа ВКонтакте:** [vk.ru/test_group](https://vk.ru/club243102611)

---

### Как установить

Для работы ботов требуется **Python 3.11**. На Python 3.13+ проект не запустится: `python-telegram-bot==13.15` использует удалённый модуль `imghdr`.

1. Скачайте код проекта и перейдите в папку с ним:
   ```bash
   git clone https://github.com/daschaosipova/history_museum_bot.git
   cd history_museum_bot
   ```

2. Создайте виртуальное окружение и установите зависимости:
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
   Для Windows:
   ```powershell
   py -3.11 -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Запустите Redis. Например, через Docker:
   ```bash
   docker run -d --name quiz-redis -p 6379:6379 redis:7
   ```

### Переменные окружения

Создайте в корне проекта файл `.env` по образцу `.env.example`:

```env
TG_TOKEN=Ваш_токен_телеграм_бота
VK_TOKEN=Ваш_токен_сообщества_вконтакте
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
```

`REDIS_PASSWORD` можно оставить пустым, если Redis запущен без пароля. Файл `.env` уже добавлен в `.gitignore` — не коммитьте его.

### Как запустить

Telegram:
```bash
python tg_bot.py
```

ВКонтакте:
```bash
python vk_bot.py
```

По умолчанию боты читают вопросы из папки `quiz-questions/`. Другой путь можно передать аргументом:

```bash
python tg_bot.py --questions path/to/quiz-questions
```

Текущий вопрос хранится в Redis под ключом `tg-<chat_id>` или `vk-<user_id>`. Префикс не даёт данным Telegram и VK пересечься, даже если id совпадают.

### Проверка стиля

Установите инструменты разработки:

```bash
pip install -r requirements-dev.txt
```

Проверка без изменений в коде:

```bash
isort --check-only answer_normalizer.py quiz_loader.py tg_bot.py vk_bot.py
black --check answer_normalizer.py quiz_loader.py tg_bot.py vk_bot.py
flake8 answer_normalizer.py quiz_loader.py tg_bot.py vk_bot.py
```

Автоисправление сортировки импортов и форматирования:

```bash
isort answer_normalizer.py quiz_loader.py tg_bot.py vk_bot.py
black answer_normalizer.py quiz_loader.py tg_bot.py vk_bot.py
```

Настройки лежат в `pyproject.toml` и `.flake8`. Длина строки — 79 символов, как требует PEP 8 и школа Девман.

### Цель проекта

Код написан в образовательных целях для онлайн-интенсива [Девман](https://dvmn.org/).

### Лицензия

Код распространяется по лицензии MIT — см. [`LICENSE`](LICENSE). Вопросы в `quiz-questions/` имеют отдельную лицензию: см. [`quiz-questions/COPYRIGHT`](quiz-questions/COPYRIGHT). Коммерческое использование вопросов запрещено.
