from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from database import db as catalog

router = Router()
menu = {"start": "Справка", "add_book": "Добавить книгу",
        "books": "Открыть каталог", "cancel": "Отменить ввод"}


def card(number, title, author, genre):
    return f"№ {number} · {title}\nАвтор: {author}\nЖанр: {genre}"


@router.message(Command("start", "cancel"))
async def welcome(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Каталог книг · azzarou\n" + "\n".join(
        f"/{name} — {label}" for name, label in menu.items()
    ))


@router.message(Command("books"))
async def show(message: Message, db):
    rows = await catalog.records(db)
    if not rows:
        await message.answer("Каталог пока пуст. Добавьте книгу через /add_book.")
    for row in rows:
        await message.answer(card(*row))
