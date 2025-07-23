import re
import time
import sys
import os

from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from telethon import TelegramClient
import asyncio

# Чтобы импортировать ключи из ../key/keys.py
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from key import keys

API_ID = keys.API_ID
API_HASH = keys.API_HASH

FIREFOX_PROGRAM_PATH = r"C:\Program Files\Mozilla Firefox\firefox.exe"
FIREFOX_PROFILE_PATH = r"C:\Users\dev4ox\AppData\Roaming\Mozilla\Firefox\Profiles\9n0szd76.default-release"
GECKODRIVER_PATH = r"C:\PortableApps\geckodriver.exe"

# Список ссылок во «ВКонтакте»
vk_urls = [
    "https://vk.com/wall-217342001_1125",
    "https://vk.com/wall-217342001_1661",
    "https://vk.com/wall-217342001_1669",
    # "https://vk.com/wall-120267020_10898",
    # "https://vk.com/wall-120267020_11023",
    # "https://vk.com/wall-120267020_11030",
    # "https://vk.com/wall-120267020_11033",
    # "https://vk.com/wall-120267020_11057",
    # "https://vk.com/wall-120267020_11068",
    # "https://vk.com/wall-120267020_11213",
    # "https://vk.com/wall-120267020_11448",
    # "https://vk.com/wall-120267020_11450",
    # "https://vk.com/wall-120267020_11464",
    # "https://vk.com/wall-120267020_11467",
    # "https://vk.com/wall-120267020_11503",
    # "https://vk.com/wall-120267020_11606",
    # "https://vk.com/wall-120267020_11635",
    # "https://vk.com/wall-120267020_11667",
    # "https://vk.com/wall-120267020_13140",
    # "https://vk.com/wall-120267020_13139",
    # "https://vk.com/wall-120267020_13155",
    # "https://vk.com/wall-120267020_13181",
    # "https://vk.com/wall-224755522_4",
    # "https://vk.com/wall-224755522_6",
    # "https://vk.com/wall-224755522_9",
    # "https://vk.com/wall-224755522_13",
    # "https://vk.com/wall-224755522_15",
    # "https://vk.com/wall-224755522_19",
    # "https://vk.com/wall-224755522_22",
    # "https://vk.com/wall-224755522_23",
    # "https://vk.com/wall-224755522_24",
    # "https://vk.com/wall-228174806_254",
    # "https://vk.com/wall-228174806_266",
    # "https://vk.com/wall-157753425_9316",
    # "https://vk.com/wall-224739118_584",
    # "https://vk.com/wall-219423364_541",
    # "https://vk.com/wall-161089058_6684",
    # "https://vk.com/wall-143513944_14114",
    # "https://vk.com/wall-217987920_5999",
    # "https://vk.com/wall-136891792_24173",
    # "https://vk.com/wall-11614232_30591",
    # … при необходимости добавьте ещё
]

# Список ссылок в Telegram
tg_urls = [
    "https://t.me/donbass_granty/2805",
    "https://t.me/donbass_granty/3054",
    "https://t.me/donbass_granty/4368",
    "https://t.me/rso_dnr/2662",
    "https://t.me/rso_dnr/2718",
    "https://t.me/rso_dnr/3018",
    "https://t.me/rso_dnr/3085",
    "https://t.me/rso_dnr/3089",
    "https://t.me/rso_dnr/3099",
    "https://t.me/rso_dnr/3104",
    "https://t.me/rso_dnr/3105",
    "https://t.me/rso_dnr/3111",
    "https://t.me/rso_dnr/3122",
    "https://t.me/rso_dnr/3235",
    "https://t.me/rso_dnr/3264",
    "https://t.me/rso_dnr/3453",
    "https://t.me/rso_dnr/3501",
    "https://t.me/rso_dnr/3504",
    "https://t.me/rso_dnr/3527",
    "https://t.me/rso_dnr/3555",
    "https://t.me/rso_dnr/3671",
    "https://t.me/rso_dnr/3719",
    "https://t.me/rso_dnr/3738",
    "https://t.me/rso_dnr/3796",
    "https://t.me/rso_dnr/3847",
    "https://t.me/rso_dnr/3865",
    "https://t.me/rso_dnr/4782",
    "https://t.me/rso_dnr/4799",
    "https://t.me/rso_dnr/4823",
    "https://t.me/rso_dnr/5596",
    "https://t.me/rso_dnr/5600",
    "https://t.me/rso_dnr/5601",
    "https://t.me/rso_dnr/5658",
    "https://t.me/TOP_RSO/3",
    "https://t.me/TOP_RSO/10",
    "https://t.me/TOP_RSO/15",
    "https://t.me/TOP_RSO/17",
    "https://t.me/TOP_RSO/22",
    "https://t.me/TOP_RSO/23",
    "https://t.me/TOP_RSO/24",
    "https://t.me/TOP_RSO/46",
    "https://t.me/TOP_RSO/51",
    "https://t.me/TOP_RSO/55",
    "https://t.me/TOP_RSO/56",
    "https://t.me/TOP_RSO/57",
    "https://t.me/TOP_RSO/60",
    "https://t.me/TOP_RSO/69",
    "https://t.me/TOP_RSO/71",
    "https://t.me/TOP_RSO/79",
    "https://t.me/spo_don/384",
    "https://t.me/spo_burning_heart/1747",
    "https://t.me/spomamaodobryaet/1327",
    "https://t.me/mediki_donro/555",
    "https://t.me/sansaraRSO/53",
    "https://t.me/SPO_Monolit_DonNASA/682",
    "https://t.me/SPO_Monolit_DonNASA/687",
    # … при необходимости добавьте ещё
]


# —— Функция для сбора просмотров VK ——
def get_vk_views(driver, url):
    """
    Открывает VK-пост, скроллит к дате, ховерит и парсит число просмотров.
    """
    driver.get(url)
    wait = WebDriverWait(driver, 10)

    # 1. Ждём элемент даты
    date_link = wait.until(EC.presence_of_element_located((
        By.CSS_SELECTOR,
        'a[data-testid="post_date_block_preview"]'
    )))

    # 2. Скроллим его в центр экрана (чтобы hover не вылетал за границы)
    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center', inline: 'center'});",
        date_link
    )
    time.sleep(0.3)

    # 3. Делаем hover
    ActionChains(driver).move_to_element(date_link).perform()

    # 4. Извлекаем ID тултипа и ждём его появления
    tooltip_id = date_link.get_attribute("aria-describedby")
    if not tooltip_id:
        raise RuntimeError("aria-describedby не найден на элементе даты")

    tooltip = wait.until(EC.visibility_of_element_located((By.ID, tooltip_id)))
    text = tooltip.text  # e.g. "29 мая 2024, 12:18\n59 просмотров"

    # 5. Парсим число просмотров
    m = re.search(r"([\d\s]+)\s*просмотров", text)
    if not m:
        raise RuntimeError(f"Не удалось распарсить просмотры из: {text!r}")
    return int(m.group(1).replace(" ", ""))

async def get_tg_views(client, url):
    """
    Через Telethon берёт объект сообщения по URL и возвращает msg.views
    """
    m = re.match(r"https?://t\.me/([^/]+)/(\d+)", url)
    if not m:
        return None
    channel, msg_id = m.group(1), int(m.group(2))
    entity = await client.get_entity(channel)
    msg = await client.get_messages(entity, ids=msg_id)
    return msg.views


def main():
    # --- Настройка Selenium + Firefox ---
    opts = Options()
    opts.headless = True
    opts.binary_location = FIREFOX_PROGRAM_PATH
    opts.profile = webdriver.FirefoxProfile(FIREFOX_PROFILE_PATH)
    service = Service(executable_path=GECKODRIVER_PATH)
    driver = webdriver.Firefox(service=service, options=opts)

    # Собираем просмотры VK
    vk_results = {}
    for url in vk_urls:
        try:
            vk_results[url] = get_vk_views(driver, url)
        except Exception as e:
            vk_results[url] = f"Error: {e}"

    driver.quit()

    # # --- Подключаем Telethon для Telegram ---
    # client = TelegramClient('session', API_ID, API_HASH)
    # client.start()
    #
    # tg_results = {}
    # for url in tg_urls:
    #     try:
    #         tg_results[url] = asyncio.get_event_loop().run_until_complete(
    #             get_tg_views(client, url)
    #         )
    #     except Exception as e:
    #         tg_results[url] = f"Error: {e}"
    #
    # client.disconnect()

    # --- Выводим и суммируем результаты ---
    print("VK views:")
    total_vk = 0
    for u, v in vk_results.items():
        print(u, "→", v)
        if isinstance(v, int):
            total_vk += v

    print(f"Total VK views: {total_vk}\n")

    # print("Telegram views:")
    # total_tg = 0
    # for u, v in tg_results.items():
    #     print(u, "→", v)
    #     if isinstance(v, int):
    #         total_tg += v
    #
    # print(f"Total Telegram views: {total_tg}")


if __name__ == "__main__":
    main()