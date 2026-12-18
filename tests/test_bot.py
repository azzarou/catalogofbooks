import unittest
from unittest.mock import AsyncMock, patch

import aiosqlite
from aiogram import Bot
from aiogram.types import Update

from database import db as catalog
from main import dp


class BotTest(unittest.IsolatedAsyncioTestCase):
    async def test_dialog(self):
        async with aiosqlite.connect(":memory:") as db, Bot("123:test") as bot:
            await catalog.initialize(db)
            await catalog.initialize(db)
            with patch.object(bot.session, "make_request", new_callable=AsyncMock) as send:
                async def ask(text, expected):
                    send.reset_mock()
                    update = Update.model_validate({"update_id": 1, "message": {
                        "message_id": 1, "date": 1, "text": text,
                        "chat": {"id": 1, "type": "private"},
                        "from": {"id": 1, "first_name": "Test", "is_bot": False}
                    }})
                    await dp.feed_update(bot, update, db=db)
                    send.assert_awaited_once()
                    self.assertIn(expected, send.await_args.args[1].text)

                await ask("/start", "azzarou")
                await ask("/books", "пуст")
                await ask("/add_book", "номер")
                await ask("-5", "число")
                await ask("7", "называется")
                await ask("Дюна", "автор")
                await ask("Герберт", "жанр")
                await ask("Фантастика", "добавлена")
                await ask("/add_book", "номер")
                await ask("7", "занят")
                await ask("/cancel", "Справка")
                await ask("/books", "Дюна\nАвтор: Герберт\nЖанр: Фантастика")
                self.assertFalse(await catalog.save(db, 7, "X", "Y", "Z"))
                self.assertEqual(len(await catalog.records(db)), 1)
