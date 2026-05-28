import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# БАЗА РАСПИСАНИЯ
schedule = {
    "10A": {
        "monday": [
            "Математика",
            "Русский",
            "История"
        ],
        "tuesday": [
            "Физика",
            "Английский",
            "Информатика"
        ]
    },

    "11B": {
        "monday": [
            "Химия",
            "Алгебра",
            "Литература"
        ],
        "tuesday": [
            "Биология",
            "География",
            "Физкультура"
        ]
    }
}


# START
@dp.message(CommandStart())
async def start(message: Message):

    kb = InlineKeyboardBuilder()

    kb.button(text="📚 Посмотреть расписание", callback_data="schedule")

    await message.answer(
        "Добро пожаловать!\n\nВыбери действие:",
        reply_markup=kb.as_markup()
    )


# ВЫБОР КЛАССА
@dp.callback_query(F.data == "schedule")
async def choose_class(callback: CallbackQuery):

    kb = InlineKeyboardBuilder()

    kb.button(text="10A", callback_data="class_10A")
    kb.button(text="11B", callback_data="class_11B")

    kb.adjust(1)

    await callback.message.answer(
        "Выбери класс:",
        reply_markup=kb.as_markup()
    )

    await callback.answer()


# ВЫБОР ДНЯ
@dp.callback_query(F.data.startswith("class_"))
async def choose_day(callback: CallbackQuery):

    selected_class = callback.data.replace("class_", "")

    kb = InlineKeyboardBuilder()

    kb.button(
        text="Понедельник",
        callback_data=f"day_{selected_class}_monday"
    )

    kb.button(
        text="Вторник",
        callback_data=f"day_{selected_class}_tuesday"
    )

    kb.adjust(1)

    await callback.message.answer(
        f"Класс: {selected_class}\n\nВыбери день:",
        reply_markup=kb.as_markup()
    )

    await callback.answer()


# ПОКАЗ РАСПИСАНИЯ
@dp.callback_query(F.data.startswith("day_"))
async def show_schedule(callback: CallbackQuery):

    data = callback.data.split("_")

    selected_class = data[1]
    selected_day = data[2]

    lessons = schedule[selected_class][selected_day]

    days_ru = {
        "monday": "Понедельник",
        "tuesday": "Вторник"
    }

    text = f"📚 Расписание\n\n"
    text += f"Класс: {selected_class}\n"
    text += f"День: {days_ru[selected_day]}\n\n"

    for i, lesson in enumerate(lessons, start=1):
        text += f"{i}. {lesson}\n"

    await callback.message.answer(text)

    await callback.answer()


# ЗАПУСК БОТА
async def main():
    print("BOT STARTED")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())