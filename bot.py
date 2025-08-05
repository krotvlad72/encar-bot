# bot.py (aiogram v3)
import asyncio
import json
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import BOT_TOKEN, MANAGER_CONTACT
from parser import parse_encar_list
from calculator import calculate_final_cost

# --- Инициализация ---
logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

SUBSCRIBERS_FILE = "subscribers.json"

# --- Утилиты ---
def load_subscribers():
    try:
        with open(SUBSCRIBERS_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_subscribers(subs):
    with open(SUBSCRIBERS_FILE, "w") as f:
        json.dump(subs, f)

# --- Команды ---
@dp.message(F.text == "/start")
async def start_cmd(message: types.Message):
    await message.answer("👋 Привет! Я бот, который ищет выгодные авто с Encar.\nОтправь /subscribe чтобы получать лучшие предложения каждые 15 минут.")

@dp.message(F.text == "/subscribe")
async def subscribe(message: types.Message):
    subs = load_subscribers()
    if message.chat.id not in subs:
        subs.append(message.chat.id)
        save_subscribers(subs)
        await message.answer("✅ Вы подписались на авторассылку. Буду присылать лучшие варианты.")
    else:
        await message.answer("Вы уже подписаны ✅")

@dp.message(F.text == "/unsubscribe")
async def unsubscribe(message: types.Message):
    subs = load_subscribers()
    if message.chat.id in subs:
        subs.remove(message.chat.id)
        save_subscribers(subs)
        await message.answer("❌ Подписка отменена.")
    else:
        await message.answer("Вы не были подписаны.")

@dp.callback_query(F.data == "contact_manager")
async def send_contact(callback: types.CallbackQuery):
    await callback.message.answer(f"📱 Контакт менеджера: {MANAGER_CONTACT}")
    await callback.answer()

# --- Авторассылка ---
async def auto_notify_loop():
    await asyncio.sleep(5)  # подождать запуск бота
    while True:
        logging.info("[⏳] Запускается автоанализ Encar...")
        cars = parse_encar_list(limit=10)  # например, берём 10 последних машин
        results = []
        for car in cars:
            try:
                calc = calculate_final_cost(car)
                if calc["profit"] >= 200000 and car["year"] >= 2018 and car["mileage_km"] <= 100000:
                    results.append((car, calc))
            except:
                continue
        top_results = results[:2]
        subs = load_subscribers()

        for car, calc in top_results:
            text = (
                f"📊 *{car['model']}* ({car['year']})\n"
                f"Пробег: {car['mileage_km']} км\n"
                f"Цена: ${car['price_usd']} (~{calc['price_rub']} ₽)\n\n"
                f"🚚 Доставка: {calc['delivery']} ₽\n"
                f"🧾 Растаможка: {calc['customs']} ₽\n"
                f"📋 Брокер (3%): {calc['broker_fee']} ₽\n"
                f"💰 *Итоговая стоимость: {calc['total_cost']} ₽*\n"
                f"📈 Средняя цена на Авито: {calc['market_price']} ₽\n"
                f"🟢 *Прибыль: {calc['profit']} ₽*"
            )

            markup = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📞 Менеджер", callback_data="contact_manager")]
            ])
            for chat_id in subs:
                try:
                    await bot.send_message(chat_id, text, parse_mode="Markdown", reply_markup=markup)
                except Exception as e:
                    logging.warning(f"Не удалось отправить сообщение пользователю {chat_id}: {e}")

        logging.info("[✅] Авторассылка завершена. Ожидание 15 минут...")
        await asyncio.sleep(900)  # 15 минут

# --- Запуск ---
async def main():
    asyncio.create_task(auto_notify_loop())
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
