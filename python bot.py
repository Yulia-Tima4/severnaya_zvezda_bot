"""
Телеграм бот для спортивного клуба "Северная звезда"
Художественная гимнастика для девочек 3–6 лет | Петрозаводск

Установка зависимостей:
pip install aiogram python-dotenv

Создай файл .env с содержимым:
BOT_TOKEN=8818547128:AAHSis40jiAgiUkAH6HhH4XQPQISTKgNpZY
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Optional

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, 
    InlineKeyboardButton, WebAppInfo, ReplyKeyboardRemove
)

# ========== КОНФИГУРАЦИЯ ==========
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"  # Замени на свой токен от @BotFather

# ========== ЛОГИРОВАНИЕ ==========
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ========== СОСТОЯНИЯ ДЛЯ FSM ==========
class BookingStates(StatesGroup):
    waiting_for_child_name = State()
    waiting_for_child_age = State()
    waiting_for_phone = State()
    waiting_for_day = State()
    waiting_for_time = State()

class FeedbackStates(StatesGroup):
    waiting_for_feedback = State()

# ========== ДАННЫЕ КЛУБА ==========
CLUB_NAME = "Северная Звезда"
CLUB_CITY = "Петрозаводск"
CLUB_ADDRESS = "ул. Спортивная, 8"
CLUB_PHONE = "+7 (999) 123-45-67"
CLUB_INSTAGRAM = "@severnaya_zvezda"
CLUB_TELEGRAM = "t.me/severnaya_zvezda"

# Расписание
SCHEDULE = {
    "3–4 года": ["Пн / Ср / Пт", "16:00–17:00"],
    "4–5 лет": ["Вт / Чт", "17:15–18:15"],
    "5–6 лет": ["Пн / Чт", "18:30–19:30"],
}

# Цены
PRICES = {
    "Пробное занятие": "0 ₽",
    "Абонемент на 8 занятий": "2 900 ₽",
    "Безлимит на месяц": "4 900 ₽",
    "Разовое занятие": "700 ₽",
}

# Доступные дни для записи
AVAILABLE_DAYS = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница"]
AVAILABLE_TIMES = ["16:00", "17:00", "18:00", "19:00"]

# ========== КЛАВИАТУРЫ ==========

# Главное меню (Reply кнопки)
def get_main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="⭐ Записаться на пробное"),
                KeyboardButton(text="📅 Расписание")
            ],
            [
                KeyboardButton(text="💰 Цены и абонементы"),
                KeyboardButton(text="👩‍🏫 Наши тренеры")
            ],
            [
                KeyboardButton(text="⭐ Отзывы"),
                KeyboardButton(text="📞 Контакты")
            ],
            [
                KeyboardButton(text="❓ Задать вопрос")
            ]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие..."
    )

# Inline клавиатура с выбором дня
def get_day_keyboard() -> InlineKeyboardMarkup:
    buttons = []
    for day in AVAILABLE_DAYS:
        buttons.append([InlineKeyboardButton(text=day, callback_data=f"day_{day}")])
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Inline клавиатура с выбором времени
def get_time_keyboard() -> InlineKeyboardMarkup:
    buttons = []
    for time_slot in AVAILABLE_TIMES:
        buttons.append([InlineKeyboardButton(text=time_slot, callback_data=f"time_{time_slot}")])
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_schedule")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Inline клавиатура подтверждения
def get_confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Да, записать", callback_data="confirm_yes")],
        [InlineKeyboardButton(text="❌ Нет, отмена", callback_data="confirm_no")]
    ])

# Inline клавиатура для отзывов
def get_feedback_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ 1", callback_data="rating_1"),
         InlineKeyboardButton(text="⭐⭐ 2", callback_data="rating_2"),
         InlineKeyboardButton(text="⭐⭐⭐ 3", callback_data="rating_3"),
         InlineKeyboardButton(text="⭐⭐⭐⭐ 4", callback_data="rating_4"),
         InlineKeyboardButton(text="⭐⭐⭐⭐⭐ 5", callback_data="rating_5")]
    ])

# ========== ТЕКСТЫ СООБЩЕНИЙ ==========

WELCOME_TEXT = f"""
🌟 *Добро пожаловать в {CLUB_NAME}!* 🌟

Художественная гимнастика для девочек 3–6 лет в городе {CLUB_CITY}

✨ *Почему выбирают нас:*
• Первое занятие — *бесплатно*
• Мягкий подход без слез и криков
• Тренеры — мастера спорта с опытом работы с малышами
• Удобное расписание и тёплая атмосфера

📍 *Адрес:* {CLUB_ADDRESS}

Нажми на кнопку *«Записаться на пробное»* — и мы подберём удобное время!
"""

SCHEDULE_TEXT = """
📅 *РАСПИСАНИЕ ЗАНЯТИЙ*

"""
for age, (days, time) in SCHEDULE.items():
    SCHEDULE_TEXT += f"\n👧 *{age}*\n   Дни: {days}\n   Время: {time}\n"

SCHEDULE_TEXT += f"""
📍 {CLUB_ADDRESS}

⬇️ Записаться можно через главное меню
"""

PRICES_TEXT = """
💰 *ЦЕНЫ И АБОНЕМЕНТЫ*

"""
for name, price in PRICES.items():
    PRICES_TEXT += f"• *{name}:* {price}\n"

PRICES_TEXT += """

🎁 *Акция:* Приведи подружку — скидка 20% на следующий абонемент!

Оплата наличными, картой или онлайн.
"""

TRAINERS_TEXT = """
👩‍🏫 *НАШИ ТРЕНЕРЫ*

✨ *Анна Васильева*
КМС, стаж 10 лет
🍬 Опыт работы с детьми 3–6 лет — 9 лет
💬 «Главное — любовь к спорту и радость в глазах ребёнка»

✨ *Елена Морозова*
Мастер спорта
🌸 Специалист по мягкой растяжке и осанке
💬 «Каждая девочка — маленькая звезда»

Обе тренера проходят регулярное повышение квалификации и любят свою работу ❤️
"""

REVIEWS_TEXT = """
⭐ *ОТЗЫВЫ НАШИХ МАМ*

🗣 *Анастасия, мама Софии 4 года:*
«Дочка всегда боялась спорта, а тут бежит на тренировку с улыбкой! Тренеры нежные, без криков. Первое занятие бесплатно — очень честно. Спасибо!»

🗣 *Екатерина, мама Варвары 5 лет:*
«Осанка стала лучше, появилась гибкость. И главное — дочка полюбила гимнастику. Очень рекомендуем Северную звезду!»

🗣 *Марина, мама Алисы 3,5 года:*
«Пришли просто попробовать. Теперь ждём каждую тренировку. Зал чистый, тренеры внимательные. Спасибо команде!»

✨ *Хотите оставить свой отзыв?* Нажмите кнопку «❓ Задать вопрос» и напишите нам!
"""

CONTACTS_TEXT = f"""
📞 *КОНТАКТЫ*

📍 *Адрес:* {CLUB_ADDRESS}
📱 *Телефон:* {CLUB_PHONE}
📸 *Instagram:* {CLUB_INSTAGRAM}
💬 *Telegram:* {CLUB_TELEGRAM}

🕐 *Администратор онлайн:* ежедневно 10:00–20:00

Напишите нам — ответим на все вопросы!
"""

# ========== ИНИЦИАЛИЗАЦИЯ БОТА ==========
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# Временное хранилище заявок (в продакшене используй БД)
bookings: Dict[int, dict] = {}

# ========== ОБРАБОТЧИКИ КОМАНД ==========

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        WELCOME_TEXT,
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    help_text = """
❓ *Помощь по боту*

Доступные команды:
/start — начать заново
/help — эта справка
/cancel — отменить запись

Главные кнопки:
⭐ Записаться на пробное — бесплатное занятие
📅 Расписание — посмотреть дни и время
💰 Цены — все абонементы
👩‍🏫 Тренеры — информация о педагогах
⭐ Отзывы — что говорят мамы
📞 Контакты — как с нами связаться
❓ Задать вопрос — написать администратору
"""
    await message.answer(help_text, parse_mode="Markdown")

@dp.message(Command("cancel"))
async def cmd_cancel(message: types.Message, state: FSMContext):
    await state.clear()
    if message.from_user.id in bookings:
        del bookings[message.from_user.id]
    await message.answer(
        "❌ Действие отменено. Возвращаемся в главное меню.",
        reply_markup=get_main_keyboard()
    )

# ========== ОБРАБОТЧИКИ КНОПОК ==========

@dp.message(F.text == "⭐ Записаться на пробное")
async def start_booking(message: types.Message, state: FSMContext):
    await state.set_state(BookingStates.waiting_for_child_name)
    await message.answer(
        "🌸 Давайте запишем вашу дочку на *бесплатное пробное занятие*!\n\n"
        "Как зовут вашу девочку? (напишите имя)",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )

@dp.message(BookingStates.waiting_for_child_name)
async def get_child_name(message: types.Message, state: FSMContext):
    await state.update_data(child_name=message.text.strip())
    await state.set_state(BookingStates.waiting_for_child_age)
    await message.answer(
        f"Какая красота! ✨\n\nСколько лет {message.text.strip()}? (напишите цифру: 3, 4, 5 или 6)",
        parse_mode="Markdown"
    )

@dp.message(BookingStates.waiting_for_child_age)
async def get_child_age(message: types.Message, state: FSMContext):
    age = message.text.strip()
    if not age.isdigit() or int(age) < 3 or int(age) > 6:
        await message.answer("Пожалуйста, напишите возраст от 3 до 6 лет (цифрой)")
        return
    
    await state.update_data(child_age=int(age))
    await state.set_state(BookingStates.waiting_for_phone)
    await message.answer(
        "Отлично! 📞\n\nОставьте, пожалуйста, ваш номер телефона, чтобы мы могли подтвердить запись.\n"
        "(Пример: +7 999 123-45-67 или 89111234567)"
    )

@dp.message(BookingStates.waiting_for_phone)
async def get_phone(message: types.Message, state: FSMContext):
    phone = message.text.strip()
    # Простая валидация телефона
    import re
    phone_clean = re.sub(r'[\s\-\(\)\+]', '', phone)
    if len(phone_clean) < 10 or not phone_clean.isdigit():
        await message.answer("Пожалуйста, введите корректный номер телефона")
        return
    
    await state.update_data(phone=phone)
    await state.set_state(BookingStates.waiting_for_day)
    await message.answer(
        "📅 Выберите удобный день для пробного занятия:",
        reply_markup=get_day_keyboard()
    )

@dp.callback_query(lambda c: c.data and c.data.startswith("day_"), StateFilter(BookingStates.waiting_for_day))
async def select_day(callback: types.CallbackQuery, state: FSMContext):
    day = callback.data.replace("day_", "")
    await state.update_data(selected_day=day)
    await state.set_state(BookingStates.waiting_for_time)
    await callback.message.edit_text(
        f"Вы выбрали: *{day}*\n\nТеперь выберите удобное время:",
        parse_mode="Markdown",
        reply_markup=get_time_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data and c.data.startswith("time_"), StateFilter(BookingStates.waiting_for_time))
async def select_time(callback: types.CallbackQuery, state: FSMContext):
    time_slot = callback.data.replace("time_", "")
    await state.update_data(selected_time=time_slot)
    
    data = await state.get_data()
    
    confirm_text = f"""
📝 *Проверьте данные записи:*

👧 *Имя девочки:* {data.get('child_name')}
🎂 *Возраст:* {data.get('child_age')} года/лет
📞 *Телефон:* {data.get('phone')}
📅 *День:* {data.get('selected_day')}
⏰ *Время:* {time_slot}

Пробное занятие — *БЕСПЛАТНО* 🎁

Подтверждаете запись?
"""
    await callback.message.edit_text(
        confirm_text,
        parse_mode="Markdown",
        reply_markup=get_confirm_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "confirm_yes")
async def confirm_booking(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    
    # Сохраняем заявку
    booking_data = {
        "user_id": callback.from_user.id,
        "username": callback.from_user.username,
        "first_name": callback.from_user.first_name,
        "child_name": data.get('child_name'),
        "child_age": data.get('child_age'),
        "phone": data.get('phone'),
        "day": data.get('selected_day'),
        "time": data.get('selected_time'),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    bookings[callback.from_user.id] = booking_data
    
    # Отправляем подтверждение пользователю
    await callback.message.edit_text(
        f"✅ *Запись подтверждена!*\n\n"
        f"Ждём вас {data.get('selected_day')} в {data.get('selected_time')} по адресу:\n"
        f"📍 {CLUB_ADDRESS}\n\n"
        f"✨ Что взять с собой: удобную спортивную форму, носочки, воду.\n\n"
        f"Если не сможете прийти — напишите нам заранее по телефону {CLUB_PHONE}\n\n"
        f"До встречи в «{CLUB_NAME}»! 🌟",
        parse_mode="Markdown"
    )
    
    # Отправляем уведомление администратору (опционально)
    # await bot.send_message(ADMIN_ID, f"Новая запись!\n{booking_data}")
    
    await state.clear()
    await callback.message.answer(
        "Возвращаемся в главное меню 👇",
        reply_markup=get_main_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "confirm_no")
async def cancel_booking(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "❌ Запись отменена. Если передумаете — нажмите «Записаться на пробное» снова."
    )
    await callback.message.answer(
        "Главное меню:",
        reply_markup=get_main_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "back_to_main")
async def back_to_main(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.delete()
    await callback.message.answer(
        "Главное меню:",
        reply_markup=get_main_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "back_to_schedule")
async def back_to_schedule(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(BookingStates.waiting_for_day)
    await callback.message.edit_text(
        "📅 Выберите удобный день для пробного занятия:",
        reply_markup=get_day_keyboard()
    )
    await callback.answer()

# ========== ОБРАБОТЧИКИ ДРУГИХ КНОПОК ==========

@dp.message(F.text == "📅 Расписание")
async def show_schedule(message: types.Message):
    await message.answer(SCHEDULE_TEXT, parse_mode="Markdown")

@dp.message(F.text == "💰 Цены и абонементы")
async def show_prices(message: types.Message):
    await message.answer(PRICES_TEXT, parse_mode="Markdown")

@dp.message(F.text == "👩‍🏫 Наши тренеры")
async def show_trainers(message: types.Message):
    await message.answer(TRAINERS_TEXT, parse_mode="Markdown")

@dp.message(F.text == "⭐ Отзывы")
async def show_reviews(message: types.Message):
    await message.answer(REVIEWS_TEXT, parse_mode="Markdown")

@dp.message(F.text == "📞 Контакты")
async def show_contacts(message: types.Message):
    await message.answer(CONTACTS_TEXT, parse_mode="Markdown")

@dp.message(F.text == "❓ Задать вопрос")
async def ask_question(message: types.Message, state: FSMContext):
    await state.set_state(FeedbackStates.waiting_for_feedback)
    await message.answer(
        "💬 Напишите ваш вопрос или отзыв, и наш администратор ответит вам в ближайшее время.\n\n"
        "Чтобы отменить — нажмите /cancel",
        reply_markup=ReplyKeyboardRemove()
    )

@dp.message(FeedbackStates.waiting_for_feedback)
async def handle_feedback(message: types.Message, state: FSMContext):
    feedback_text = message.text
    
    # Здесь можно отправить уведомление администратору
    # await bot.send_message(ADMIN_ID, f"Новый вопрос от @{message.from_user.username}:\n{feedback_text}")
    
    await message.answer(
        "✅ Спасибо за ваше сообщение! Мы свяжемся с вами в ближайшее время.\n\n"
        "А пока — возвращаемся в главное меню 👇",
        reply_markup=get_main_keyboard()
    )
    await state.clear()

# ========== ЗАПУСК БОТА ==========

async def main():
    logger.info("Бот 'Северная Звезда' запускается...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())