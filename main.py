import asyncio
import os

import aiosqlite
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from database import db as catalog
from handlers import commands, fsm_add_book

dp = Dispatcher()
dp.include_routers(commands.router, fsm_add_book.router)


async def main():
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise SystemExit("Для запуска задайте BOT_TOKEN.")
    async with Bot(token) as bot, aiosqlite.connect("books.sqlite3") as db:
        await catalog.initialize(db)
        await bot.set_my_commands([BotCommand(command=k, description=v)
                                   for k, v in commands.menu.items()])
        # Serialize updates so transactions on the shared connection cannot overlap.
        await dp.start_polling(bot, db=db, handle_as_tasks=False)


if __name__ == "__main__":
    asyncio.run(main())
