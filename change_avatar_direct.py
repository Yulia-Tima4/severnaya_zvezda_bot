import requests

BOT_TOKEN = "8609857801:AAF7_0Vg1DQaiQq673kM32guEZW4B-HwSvY"
PHOTO_PATH = "avatar.jpg"

# Читаем файл
with open(PHOTO_PATH, "rb") as f:
    files = {"photo": f}
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/setMyPhoto"
    response = requests.post(url, files=files)

if response.json().get("ok"):
    print("✅ Аватар успешно обновлён через прямой API!")
    print("📌 Закройте и откройте Telegram заново")
else:
    print(f"❌ Ошибка: {response.json()}")
