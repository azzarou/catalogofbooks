from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from database import db as catalog
from handlers.commands import card

router = Router()
duplicate = "Номер уже занят. Введите другой номер книги."


class Entry(StatesGroup):
    number = State()
    title = State()
    author = State()
    genre = State()


@router.message(Command("add_book"))
async def begin(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(Entry.number)
    await message.answer("Введите номер книги.")


@router.message(Entry.number)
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


@router.message(Entry.title)
@router.message(Entry.author)
@router.message(Entry.genre)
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
