# calculator.py

import requests

# Примерные цены на Авито (в рублях)
avito_prices = {
    "Hyundai Sonata": 1700000,
    "Kia K5": 1300000,
    "Hyundai Elantra": 1100000
}

def get_usd_to_rub_rate() -> float:
    """Получить текущий курс USD→RUB с BestChange"""
    try:
        response = requests.get("https://www.bestchange.ru/dollar-to-russian-ruble.html", timeout=10)
        text = response.text
        # Ищем первое значение курса (примерно)
        start = text.find("USD / RUB")  # или можно искать по .content_list
        rate_str = text[start:start + 100].split("₽")[0].split()[-1].replace(",", ".")
        return float(rate_str)
    except Exception:
        return 90.0  # fallback курс

def calculate_customs_duty(engine_volume, year):
    """Простая формула пошлины"""
    if year >= 2020:
        duty = 250000
    elif 2017 <= year < 2020:
        duty = 200000
    else:
        duty = 170000

    if engine_volume > 2.0:
        duty += 30000
    elif engine_volume < 1.5:
        duty -= 20000

    return duty

def calculate_final_cost(car: dict) -> dict:
    usd_to_rub = get_usd_to_rub_rate()

    base_price_rub = car["price_usd"] * usd_to_rub
    delivery = 150000
    customs = calculate_customs_duty(car["engine_volume"], car["year"])
    broker_fee = 0.03 * (base_price_rub + delivery + customs)
    total_cost = base_price_rub + delivery + customs + broker_fee

    market_price = avito_prices.get(car["model"], 0)
    profit = market_price - total_cost

    return {
        "usd_to_rub": round(usd_to_rub, 2),
        "price_rub": round(base_price_rub),
        "delivery": delivery,
        "customs": customs,
        "broker_fee": round(broker_fee),
        "total_cost": round(total_cost),
        "market_price": market_price,
        "profit": round(profit)
    }