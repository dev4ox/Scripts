#!/usr/bin/env python3
#pip install webdriver-manager

import platform
from pathlib import Path
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager

def install_chrome_driver():
    print("[•] Установка ChromeDriver...")
    path = ChromeDriverManager().install()
    print(f"[✓] ChromeDriver установлен по пути: {path}")

def install_edge_driver():
    print("[•] Установка EdgeDriver...")
    path = EdgeChromiumDriverManager().install()
    print(f"[✓] EdgeDriver установлен по пути: {path}")

def main():
    print("Установка WebDriver для Windows")
    if platform.system() != "Windows":
        print("[!] Этот скрипт предназначен для Windows.")
        return

    # Попробуем установить ChromeDriver в первую очередь
    try:
        install_chrome_driver()
    except Exception as e:
        print(f"[!] Не удалось установить ChromeDriver: {e}")
        print("[•] Пробуем установить EdgeDriver...")
        try:
            install_edge_driver()
        except Exception as ee:
            print(f"[X] Не удалось установить ни один драйвер: {ee}")
            return

    print("\nГотово! WebDriver установлен.")

if __name__ == "__main__":
    main()
