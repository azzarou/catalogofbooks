# Каталог книг — azzarou

Telegram-бот на Python 3.12, aiogram 3 и SQLite. Общий каталог для всех пользователей бота. Реализация по мотивам https://github.com/stmkr1stal/control-work-2.

В каталоге проекта выполните в Bash

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
```

Для локального запуска с доступом к Telegram введите действующий токен от @BotFather в скрытом запросе терминала.

```bash
read -rsp 'Токен бота: ' BOT_TOKEN
echo
BOT_TOKEN="$BOT_TOKEN" python main.py
unset BOT_TOKEN
```

Откройте бота, отправьте /start, затем /add_book. Введите по очереди уникальный номер, название, автора и жанр. Команда /books показывает каталог, /cancel отменяет ввод. Данные сохраняются в books.sqlite3. Тест использует отдельную базу в памяти и имитирует ответы Telegram.
