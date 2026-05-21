import asyncio
from aiogram import Bot
import os

BOT_TOKEN = "8609857801:AAF7_0Vg1DQaiQq673kM32guEZW4B-HwSvY"
PHOTO_PATH = "avatar.jpg"

async def set_bot_avatar():
    bot = Bot(token=BOT_TOKEN)
    
    if not os.path.exists(PHOTO_PATH):
        print(f"❌ Файл {PHOTO_PATH} не найден!")
        print("📌 Положите фото в папку ~/Desktop/severnaya_bot/")
        print("📌 Назовите файл avatar.jpg")
        return
    
    try:
        with open(PHOTO_PATH, "rb") as photo_file:
            await bot.set_my_photo(photo=photo_file)
        print("✅ Аватар успешно обновлён!")
        print("📌 Закройте и откройте Telegram заново, чтобы увидеть изменения")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(set_bot_avatar())
