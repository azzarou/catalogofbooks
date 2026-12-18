import asyncio
import os

import aiosqlite
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BotCommand, Message

import catalog


class Entry(StatesGroup):
    number = State()
    title = State()
    author = State()
    genre = State()


dp = Dispatcher()
menu = {"start": "Справка", "add_book": "Добавить книгу",
        "books": "Открыть каталог", "cancel": "Отменить ввод"}
duplicate = "Номер уже занят. Введите другой номер книги."


def card(number, title, author, genre):
    return f"№ {number} · {title}\nАвтор: {author}\nЖанр: {genre}"


@dp.message(Command("start", "cancel"))
async def welcome(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Каталог книг · azzarou\n" + "\n".join(
        f"/{name} — {label}" for name, label in menu.items()
    ))


@dp.message(Command("books"))
async def show(message: Message, db):
    rows = await catalog.records(db)
    if not rows:
        await message.answer("Каталог пока пуст. Добавьте книгу через /add_book.")
    for row in rows:
        await message.answer(card(*row))


@dp.message(Command("add_book"))
async def begin(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(Entry.number)
    await message.answer("Введите номер книги.")


@dp.message(Entry.number)
async def number(message: Message, state: FSMContext, db):
    value = (message.text or "").strip()
    if not (value.isdecimal() and len(value) <= 19 and int(value) < 2**63):
        await message.answer("Введите целое число от 0 до 9223372036854775807.")
        return
    if await catalog.exists(db, int(value)):
        await message.answer(duplicate)
        return
    await state.update_data(number=int(value))
    await state.set_state(Entry.title)
    await message.answer("Как называется книга?")


@dp.message(Entry.title)
@dp.message(Entry.author)
@dp.message(Entry.genre)
async def details(message: Message, state: FSMContext, db):
    value = (message.text or "").strip()
    if not 1 <= len(value) <= 1000 or value.startswith("/"):
        await message.answer("Введите текст от 1 до 1000 символов или /cancel.")
        return
    step = await state.get_state()
    if step == Entry.title.state:
        await state.update_data(title=value)
        await state.set_state(Entry.author)
        await message.answer("Кто автор?")
    elif step == Entry.author.state:
        await state.update_data(author=value)
        await state.set_state(Entry.genre)
        await message.answer("Укажите жанр.")
    else:
        book = dict(await state.get_data(), genre=value)
        if not await catalog.save(db, **book):
            await state.set_state(Entry.number)
            await message.answer(duplicate)
            return
        await state.clear()
        await message.answer("Книга добавлена!\n" + card(**book))


async def main():
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise SystemExit("Для запуска задайте BOT_TOKEN.")
    async with Bot(token) as bot, aiosqlite.connect("books.sqlite3") as db:
        await catalog.initialize(db)
        await bot.set_my_commands([BotCommand(command=k, description=v)
                                   for k, v in menu.items()])
        # Serialize updates so transactions on the shared connection cannot overlap.
        await dp.start_polling(bot, db=db, handle_as_tasks=False)


if __name__ == "__main__":
    asyncio.run(main())
