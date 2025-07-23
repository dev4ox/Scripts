#!/usr/bin/env python3
import argparse, time, json, requests
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# ─── ПУТЬ ДИРЕКТОРИИ ────────────────────────────────────────────────────────
DOWNLOAD_DIR = Path(r"C:\Users\dev4ox\Music\download\vk")
# ────────────────────────────────────────────────────────────────────────────

def load_netscape_cookies(cookie_file, driver):
    """Импорт cookies.txt (Netscape) в сессию Selenium."""
    with open(cookie_file, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('#') or not line.strip():
                continue
            domain, flag, path, secure, expiry, name, value = line.strip().split('\t')
            # Selenium ожидает без ведущей точки в домене
            cookie = {
                'name': name,
                'value': value,
                'domain': domain.lstrip('.'),
                'path': path,
                'secure': (secure.upper() == 'TRUE'),
                'expiry': int(expiry),
            }
            try:
                driver.add_cookie(cookie)
            except Exception:
                pass

def scroll_down(driver):
    """Скроллим страницу до конца, чтобы всё подгрузилось."""
    last_h = driver.execute_script("return document.body.scrollHeight")
    while True:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)
        new_h = driver.execute_script("return document.body.scrollHeight")
        if new_h == last_h:
            break
        last_h = new_h

def main():
    parser = argparse.ArgumentParser(description="Скачать VK-плейлист через эмуляцию браузера")
    parser.add_argument('url', help="Ссылка на плейлист VK (формат https://vk.com/audios{owner}?z=audio_playlist{owner}_{pid})")
    parser.add_argument('-c','--cookies', required=True, help="Путь к cookies.txt (Netscape)")
    parser.add_argument('-ua','--user-agent', default=None, help="User-Agent (тот же, что в браузере)")
    parser.add_argument('-v','--verbose', action='store_true', help="Подробный вывод")
    args = parser.parse_args()

    # Настраиваем headless Chrome
    opts = Options()
    opts.headless = True
    if args.user_agent:
        opts.add_argument(f"user-agent={args.user_agent}")
    driver = webdriver.Chrome(options=opts)
    driver.get("https://vk.com/")  # без этого cookies не применятся

    load_netscape_cookies(args.cookies, driver)
    driver.get(args.url)
    scroll_down(driver)

    # Находим все элементы трека
    els = driver.find_elements(By.CSS_SELECTOR, "div[data-audio]")
    print(f"Найдено треков: {len(els)}")

    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    for idx, el in enumerate(els, 1):
        raw = el.get_attribute("data-audio")
        data = json.loads(raw)
        # В data[2] обычно URL, data[3] — тип, data[4] — битрейт, data[5] — title
        url_mp3 = data[2]
        title = data[5].replace('/', '_').strip()
        filename = DOWNLOAD_DIR / f"{idx:03d} {title}.mp3"
        if filename.exists():
            if args.verbose: print(f"{filename.name} — уже есть, пропускаем")
            continue

        print(f"[{idx}/{len(els)}] Скачиваю «{title}»…")
        resp = requests.get(url_mp3, stream=True)
        total = int(resp.headers.get('content-length', 0))
        with open(filename, 'wb') as f:
            downloaded = 0
            for chunk in resp.iter_content(1024*16):
                if not chunk: break
                f.write(chunk)
                downloaded += len(chunk)
                pct = downloaded / total * 100 if total else 0
                print(f"\r  {pct:5.1f}% ", end='', flush=True)
        print(" ✓")

    driver.quit()
    print("Готово!")

if __name__ == "__main__":
    main()
