import os
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

def move_dca_above_promo(filepath):
    if not os.path.exists(filepath):
        logging.warning(f"⚠️ Файл не найден: {filepath}")
        return

    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    dca_section = soup.find(id="dca-breakeven-tool")
    # Ищем промо-блок по заголовку h3 внутри него
    promo_h3 = soup.find("h3", string=lambda t: t and ("Готовы применить" in t or "Ready to apply" in t))
    promo_banner = promo_h3.parent if promo_h3 else None

    if not dca_section or not promo_banner:
        logging.warning(f"⚠️ Не найден блок DCA ({bool(dca_section)}) или промо-баннер ({bool(promo_banner)}) в {filepath}")
        return

    dca_script = dca_section.find_next_sibling("script")

    # Переносим 4-й калькулятор и его скрипт строго перед промо-блоком Binance
    promo_banner.insert_before(dca_section)
    if dca_script and "dca-rows-container" in dca_script.text:
        promo_banner.insert_before(dca_script)

    promo_banner["style"] = "background: linear-gradient(135deg, #1e2026, #2b3139); border: 1px solid #f3ba2f; padding: 30px; border-radius: 12px; margin-top: 35px; text-align: center;"

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(str(soup))
    logging.info(f"✅ Порядок блоков обновлён в {os.path.relpath(filepath, PROJECT_DIR)}")

if __name__ == "__main__":
    move_dca_above_promo(os.path.join(PROJECT_DIR, "calculator.html"))
    move_dca_above_promo(os.path.join(PROJECT_DIR, "en", "calculator.html"))
