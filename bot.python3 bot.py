"""
Телеграм бот для спортивного клуба "Северная звезда"
Художественная гимнастика для девочек 3–6 лет | Петрозаводск
"""

import asyncio
import logging
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardRemove

# ========== ТОКЕН БОТА (ЗАМЕНИ НА СВОЙ) ==========
BOT_TOKEN = 8818547128:AAHSis40jiAgiUkAH6HhH4XQPQISTKgNpZY # <- ВСТАВЬ СВОЙ ТОКЕН СЮДА

# ========== КОНФИГУРАЦИЯ ==========
CLUB_NAME = "Северная Звезда"
CLUB_ADDRESS = "Петрозаводск, Березовая аллея, 23"
CLUB_PHONE = "+79214208588"

# ========== ЛОГИРОВАНИЕ ==========
logging.basicConfig(level=logging.INFO)

# ========== СОСТОЯНИЯ ==========
class BookingStates(StatesGroup):
    waiting_for_child_name = State()
    waiting_for_child_age = State()
    waiting_for_phone = State()

# ========== КЛАВИАТУРЫ ==========
def get_main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⭐ Записаться на пробное")],
            [KeyboardButton(text="📅 Расписание"), KeyboardButton(text="💰 Цены")],
            [KeyboardButton(text="👩‍🏫 Тренеры"), KeyboardButton(text="⭐ Отзывы")],
            [KeyboardButton(text="📞 Контакты")]
        ],
        resize_keyboard=True
    )

# ========== ИНИЦИАЛИЗАЦИЯ ==========
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ========== КОМАНДЫ ==========
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    welcome_text = f"""
🌟 *Добро пожаловать в {CLUB_NAME}!* 🌟

Художественная гимнастика для девочек 3–6 лет в Петрозаводске

✨ *Первое занятие — БЕСПЛАТНО!*

📍 {CLUB_ADDRESS}

Нажмите на кнопку «Записаться на пробное» 👇
"""
    await message.answer(welcome_text, parse_mode="Markdown", reply_markup=get_main_keyboard())

# ========== КНОПКИ ==========
@dp.message(F.text == "⭐ Записаться на пробное")
async def start_booking(message: types.Message, state: FSMContext):
    await state.set_state(BookingStates.waiting_for_child_name)
    await message.answer(
        "🌸 Как зовут вашу девочку?",
        reply_markup=ReplyKeyboardRemove()
    )

@dp.message(BookingStates.waiting_for_child_name)
async def get_child_name(message: types.Message, state: FSMContext):
    await state.update_data(child_name=message.text)
    await state.set_state(BookingStates.waiting_for_child_age)
    await message.answer(f"Сколько лет {message.text}? (напишите цифру от 3 до 6)")

@dp.message(BookingStates.waiting_for_child_age)
async def get_child_age(message: types.Message, state: FSMContext):
    age = message.text.strip()
    if not age.isdigit() or int(age) < 3 or int(age) > 6:
        await message.answer("Пожалуйста, напишите возраст от 3 до 6 лет цифрой")
        return
    await state.update_data(child_age=int(age))
    await state.set_state(BookingStates.waiting_for_phone)
    await message.answer("📞 Оставьте ваш номер телефона для связи")

@dp.message(BookingStates.waiting_for_phone)
async def get_phone(message: types.Message, state: FSMContext):
    data = await state.get_data()
    
    await message.answer(
        f"✅ *Запись подтверждена!*\n\n"
        f"👧 {data.get('child_name')}, {data.get('child_age')} года\n"
        f"📞 {message.text}\n\n"
        f"📍 Адрес: {CLUB_ADDRESS}\n\n"
        f"Мы перезвоним вам для подтверждения!\n"
        f"Первое занятие — БЕСПЛАТНО 🎁",
        parse_mode="Markdown"
    )
    await state.clear()
    await message.answer("Главное меню:", reply_markup=get_main_keyboard())

@dp.message(F.text == "📅 Расписание")
async def show_schedule(message: types.Message):
    text = """
📅 *РАСПИСАНИЕ*

👧 *3–4 года*: Пн / Ср / Пт — 16:00–17:00
👧 *4–5 лет*: Вт / Чт — 17:15–18:15
👧 *5–6 лет*: Пн / Чт — 18:30–19:30

📍 Петрозаводск, ул. Спортивная, 8
"""
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "💰 Цены")
async def show_prices(message: types.Message):
    text = """
💰 *ЦЕНЫ*

• Пробное занятие — *0 ₽*
• Абонемент на 8 занятий — *2 900 ₽*
• Безлимит на месяц — *4 900 ₽*
• Разовое занятие — *700 ₽*

🎁 Приведи подружку — скидка 10%!
"""
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "👩‍🏫 Тренеры")
async def show_trainers(message: types.Message):
    text = """
👩‍🏫 *НАШИ ТРЕНЕРЫ*

✨ *Лукина Ирина Романовна*
МС, стаж 10 лет
Опыт с детьми 10 лет

✨ *Назарова Наталья Александровна *
Мастер спорта
Опыт с детьми 15 лет
"""
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "⭐ Отзывы")
async def show_reviews(message: types.Message):
    text = """
⭐ *ОТЗЫВЫ*

🗣 *Анастасия, мама Софии 4 года:*
«Дочка бежит на тренировку с улыбкой! Спасибо!»

🗣 *Екатерина, мама Варвары 5 лет:*
«Осанка стала лучше, дочка полюбила гимнастику»

🗣 *Марина, мама Алисы 3,5 года:*
«Зал чистый, тренеры внимательные. Очень нравится!»
"""
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "📞 Контакты")
async def show_contacts(message: types.Message):
    text = f"""
📞 *КОНТАКТЫ*

📍 {CLUB_ADDRESS}
📱 {CLUB_PHONE}

💬 Напишите нам — ответим на все вопросы!
"""
    await message.answer(text, parse_mode="Markdown")

# ========== ЗАПУСК ==========
async def main():
    print("🤖 Бот 'Северная Звезда' запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
