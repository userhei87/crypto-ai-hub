import os
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


def reorder_page(filepath):
    if not os.path.exists(filepath):
        logging.warning(f"⚠️ Файл не найден: {filepath}")
        return

    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    fng_section = soup.find("section", id="fear-greed-tool")
    if not fng_section:
        logging.warning(f"⚠️ Блок #fear-greed-tool не найден в {filepath}")
        return

    # Находим все карточки калькуляторов (или заголовки h2) внутри main
    main_tag = soup.find("main")
    h2_list = main_tag.find_all("h2") if main_tag else []

    # Ищем первый заголовок (бывший "1. Калькулятор Binance Earn" / "1. Binance Earn...")
    first_calc_h2 = next((h for h in h2_list if h.get_text(strip=True).startswith("1.")), None)
    if first_calc_h2:
        # Поднимаемся до родительского блока-карточки первого калькулятора
        first_card = first_calc_h2.find_parent(["section", "div"], class_=lambda c: c and ("calc" in c or "card" in c))
        if not first_card:
            first_card = first_calc_h2.parent

        # Вырезаем блок страха и жадности снизу и ставим строго перед первым калькулятором
        fng_section.extract()
        fng_section["style"] = fng_section.get("style", "").replace("margin-top: 30px;", "margin-bottom: 30px;")
        first_card.insert_before(fng_section)

    # Перенумеровываем все h2 внутри main: 1., 2., 3.
    updated_h2 = main_tag.find_all("h2") if main_tag else []
    idx = 1
    for h in updated_h2:
        text = h.get_text(strip=True)
        if any(text.startswith(f"{n}.") for n in (1, 2, 3)):
            clean_title = text.split(".", 1)[1].strip()
            h.string = f"{idx}. {clean_title}"
            idx += 1

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(str(soup))
    logging.info(f"✅ Порядок и нумерация обновлены: {os.path.relpath(filepath, PROJECT_DIR)}")


if __name__ == "__main__":
    reorder_page(os.path.join(PROJECT_DIR, "calculator.html"))
    reorder_page(os.path.join(PROJECT_DIR, "en", "calculator.html"))
