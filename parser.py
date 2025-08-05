from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import time


def parse_encar_list(limit=10):
    """
    Парсит список автомобилей с Encar (пример: Hyundai Sonata)
    Возвращает список до `limit` словарей с информацией о каждом авто
    """
    url = "https://www.encar.com/dc/dc_carsearchlist.do?carType=for&searchType=model&searchKey=SONATA"

    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    driver.get(url)
    time.sleep(5)  # дожидаемся полной загрузки страницы

    results = []
    car_cards = driver.find_elements(By.CSS_SELECTOR, ".list_result > ul > li")

    for card in car_cards[:limit]:
        try:
            title = card.find_element(By.CSS_SELECTOR, ".tit.ellipsis").text
            year_mileage = card.find_element(By.CSS_SELECTOR, ".etc").text  # формат: "2020 | 45,000km"
            price_text = card.find_element(By.CSS_SELECTOR, ".price").text  # формат: "$10,500"

            year = int(year_mileage.split("|")[0].strip())
            mileage_str = year_mileage.split("|")[1].strip().replace(",", "").replace("km", "")
            mileage_km = int(mileage_str)
            price_usd = int(price_text.replace("$", "").replace(",", ""))

            # Примерная логика определения объёма двигателя (заглушка)
            engine_volume = 2.0 if "2.0" in title else 1.6

            results.append({
                "model": title,
                "year": year,
                "mileage_km": mileage_km,
                "price_usd": price_usd,
                "engine_volume": engine_volume,
                "condition": "good"
            })
        except Exception:
            continue

    driver.quit()
    return results