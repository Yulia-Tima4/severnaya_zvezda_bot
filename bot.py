import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove,
    InlineKeyboardMarkup, InlineKeyboardButton
)

BOT_TOKEN = "8609857801:AAF7_0Vg1DQaiQq673kM32guEZW4B-HwSvY"
ADMIN_ID = 506518210

CLUB_NAME = "Северная Звезда"
CLUB_PHONE = "89214208588"
CLUB_VK_URL = "https://vk.com/severnayazvezdaptz"

ADDRESSES = {
    "Березовая аллея 23": "Березовая аллея 23 (Академический лицей)",
    "ул. Ключевая 10": "ул. Ключевая 10 (ФОК Газпром)",
    "Ровио 3": "Ровио 3 (V-Маркет)"
}

logging.basicConfig(level=logging.INFO)

class BookingStates(StatesGroup):
    waiting_for_child_name = State()
    waiting_for_child_age = State()
    waiting_for_address = State()
    waiting_for_phone = State()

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

def get_phone_keyboard():
    """Клавиатура с кнопкой для отправки контакта"""
    button = KeyboardButton(text="📱 Отправить мой номер телефона", request_contact=True)
    return ReplyKeyboardMarkup(
        keyboard=[[button]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

def get_address_keyboard():
    buttons = []
    for key in ADDRESSES.keys():
        buttons.append([InlineKeyboardButton(text=key, callback_data=f"addr_{key}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

async def notify_admin(booking_data: dict):
    address_key = booking_data.get('address_key', 'Не выбран')
    full_address = ADDRESSES.get(address_key, address_key)
    
    message_text = (
        f"🆕 НОВАЯ ЗАЯВКА!\n\n"
        f"👧 Имя: {booking_data.get('child_name')}\n"
        f"🎂 Возраст: {booking_data.get('child_age')}\n"
        f"📍 Адрес: {full_address}\n"
        f"📞 Телефон: {booking_data.get('phone')}\n"
        f"👤 От кого: @{booking_data.get('username') or 'нет username'}\n"
    )
    try:
        await bot.send_message(ADMIN_ID, message_text)
        print(f"✅ Уведомление отправлено админу {ADMIN_ID}")
    except Exception as e:
        print(f"❌ Ошибка отправки: {e}")

@dp.message(Command("cancel"))
async def cmd_cancel(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❌ Действие отменено. Возвращаемся в главное меню.",
        reply_markup=get_main_keyboard()
    )

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Добро пожаловать в спортивный клуб \"Северная Звезда\"!\n\n"
        "Художественная гимнастика для девочек от 3 до 7+ лет\n\n"
        "🌸 Пробное занятие бесплатно!\n"
        "👇 Нажми на кнопку, чтобы записаться!",
        reply_markup=get_main_keyboard()
    )

@dp.message(F.text == "⭐ Записаться на пробное")
async def start_booking(message: types.Message, state: FSMContext):
    await state.clear()
    await state.set_state(BookingStates.waiting_for_child_name)
    await message.answer("🌸 Как зовут вашу девочку?", reply_markup=ReplyKeyboardRemove())

@dp.message(BookingStates.waiting_for_child_name)
async def get_child_name(message: types.Message, state: FSMContext):
    await state.update_data(child_name=message.text)
    await state.set_state(BookingStates.waiting_for_child_age)
    await message.answer(f"Сколько лет {message.text}? (от 3 до 7)")

@dp.message(BookingStates.waiting_for_child_age)
async def get_child_age(message: types.Message, state: FSMContext):
    age = message.text.strip()
    if not age.isdigit() or int(age) < 3 or int(age) > 7:
        await message.answer("Пожалуйста, напишите возраст от 3 до 7 лет цифрой")
        return
    await state.update_data(child_age=age)
    await state.set_state(BookingStates.waiting_for_address)
    await message.answer("📍 Выберите удобный адрес для занятий:", reply_markup=get_address_keyboard())

@dp.callback_query(F.data.startswith("addr_"), BookingStates.waiting_for_address)
async def get_address(callback: types.CallbackQuery, state: FSMContext):
    address_key = callback.data.replace("addr_", "")
    full_address = ADDRESSES.get(address_key, address_key)
    
    await state.update_data(address_key=address_key, full_address=full_address)
    await state.set_state(BookingStates.waiting_for_phone)
    
    await callback.message.edit_text(
        f"✅ Вы выбрали: {full_address}\n\n"
        f"📱 Нажмите на кнопку ниже, чтобы отправить ваш номер телефона.\n"
        f"Это займёт всего 1 секунду!"
    )
    await callback.message.answer(
        "👇 Отправьте ваш номер телефона:",
        reply_markup=get_phone_keyboard()
    )
    await callback.answer()

@dp.message(F.contact, BookingStates.waiting_for_phone)
async def get_phone_contact(message: types.Message, state: FSMContext):
    """Обработчик, когда пользователь нажал кнопку 'Поделиться контактом'"""
    contact = message.contact
    phone = contact.phone_number
    
    user_data = await state.get_data()
    
    booking_data = {
        "child_name": user_data.get('child_name'),
        "child_age": user_data.get('child_age'),
        "address_key": user_data.get('address_key'),
        "phone": phone,
        "username": message.from_user.username
    }
    
    await notify_admin(booking_data)
    
    await message.answer(
        f"✅ Запись подтверждена!\n\n"
        f"👧 {user_data.get('child_name')}, {user_data.get('child_age')} лет\n"
        f"📍 {user_data.get('full_address')}\n"
        f"📞 {phone}\n\n"
        f"✨ Мы свяжемся с вами для подтверждения записи.\n"
        f"Первое занятие — БЕСПЛАТНО! 🎁",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.clear()
    await message.answer("Главное меню:", reply_markup=get_main_keyboard())

@dp.message(BookingStates.waiting_for_phone)
async def get_phone_manual(message: types.Message, state: FSMContext):
    """Если пользователь ввёл номер вручную (запасной вариант)"""
    phone = message.text.strip()
    
    if len(phone) < 10:
        await message.answer("Пожалуйста, введите корректный номер телефона\n\nИли нажмите на кнопку «Отправить мой номер телефона»")
        return
    
    user_data = await state.get_data()
    
    booking_data = {
        "child_name": user_data.get('child_name'),
        "child_age": user_data.get('child_age'),
        "address_key": user_data.get('address_key'),
        "phone": phone,
        "username": message.from_user.username
    }
    
    await notify_admin(booking_data)
    
    await message.answer(
        f"✅ Запись подтверждена!\n\n"
        f"👧 {user_data.get('child_name')}, {user_data.get('child_age')} лет\n"
        f"📍 {user_data.get('full_address')}\n"
        f"📞 {phone}\n\n"
        f"✨ Мы свяжемся с вами для подтверждения записи.\n"
        f"Первое занятие — БЕСПЛАТНО! 🎁",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.clear()
    await message.answer("Главное меню:", reply_markup=get_main_keyboard())

@dp.message(F.text == "📅 Расписание")
async def show_schedule(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "📅 *РАСПИСАНИЕ ЗАНЯТИЙ*\n\n"
        "👧 *3–4 года*: Пн / Ср / Пт — 16:00–17:00\n"
        "👧 *4–5 лет*: Вт / Чт — 17:15–18:15\n"
        "👧 *5–6 лет*: Пн / Чт — 18:30–19:30\n"
        "👧 *6–7+ лет*: Вт / Пт — 19:00–20:00\n\n"
        "📍 Адреса можно посмотреть в разделе «📞 Контакты»",
        parse_mode="Markdown"
    )

@dp.message(F.text == "💰 Цены")
async def show_prices(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "💰 *ЦЕНЫ НА АБОНЕМЕНТЫ*\n\n"
        "🌸 *Пробное занятие* — 0 ₽\n"
        "💪 *Абонемент на 8 занятий* — 2 900 ₽\n"
        "🌟 *Безлимит на месяц* — 4 900 ₽\n"
        "✨ *Разовое занятие* — 700 ₽\n\n"
        "🎁 *Акция:* Приведи подружку — скидка 20% на следующий абонемент!",
        parse_mode="Markdown"
    )

@dp.message(F.text == "👩‍🏫 Тренеры")
async def show_trainers(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👩‍🏫 *НАШИ ТРЕНЕРЫ*\n\n"
        "✨ *Лукина Ирина Романовна*\n"
        "• Мастер спорта, стаж 20 лет\n\n"
        "✨ *Назарова Наталья Александровна*\n"
        "• Мастер спорта, стаж 30 лет\n"
        "• Тренер-постановщик сборной Карелии",
        parse_mode="Markdown"
    )

@dp.message(F.text == "⭐ Отзывы")
async def show_reviews(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "⭐ *ОТЗЫВЫ*\n\n"
        "🗣 Анастасия: «Дочка бежит на тренировку с улыбкой!»\n\n"
        "🗣 Екатерина: «Осанка стала лучше, очень нравится!»\n\n"
        "🗣 Марина: «Ходим второй месяц. Ребёнок в восторге!»",
        parse_mode="Markdown"
    )

@dp.message(F.text == "📞 Контакты")
async def show_contacts(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"📞 *КОНТАКТЫ*\n\n"
        f"📱 Телефон: `{CLUB_PHONE}`\n"
        f"💬 VK: [vk.com/severnayazvezdaptz]({CLUB_VK_URL})\n\n"
        f"📍 *Наши адреса:*\n"
        f"• Березовая аллея 23 (Академический лицей)\n"
        f"• ул. Ключевая 10 (ФОК Газпром)\n"
        f"• Ровио 3 (V-Маркет)\n\n"
        f"🕐 09:00–21:00",
        parse_mode="Markdown",
        disable_web_page_preview=True
    )

async def main():
    print("🤖 Бот 'Северная Звезда' запущен!")
    print("📨 Уведомления для админа 506518210")
    print("📱 Добавлена кнопка 'Поделиться контактом'")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
