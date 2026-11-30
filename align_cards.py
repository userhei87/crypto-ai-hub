import os
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


def align_page(filepath):
    if not os.path.exists(filepath):
        logging.warning(f"⚠️ Файл не найден: {filepath}")
        return

    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    fng_card = soup.find("section", id="fear-greed-tool")
    if not fng_card:
        return

    # 1. Выравниваем внешние отступы и flex-структуру первой карточки под соседние
    fng_card["style"] = (
        "background: #1e2026; border: 1px solid #2b3139; border-radius: 12px; "
        "padding: 28px; margin: 0; box-shadow: 0 4px 20px rgba(0,0,0,0.25); "
        "display: flex; flex-direction: column; height: 100%; box-sizing: border-box;"
    )

    # 2. Прижимаем нижний AI-блок к низу карточки, чтобы он стоял вровень с результатами 2-й и 3-й карточек
    ai_box = fng_card.find("div", id="fng-ai-box")
    if ai_box:
        old_style = ai_box.get("style", "")
        if "margin-top: auto" not in old_style:
            ai_box["style"] = old_style.rstrip(";") + "; margin-top: auto;"

    # 3. Выравниваем родительскую сетку и все карточки в ней по единой высоте
    grid = fng_card.parent
    if grid:
        grid_style = grid.get("style", "")
        if "align-items: stretch" not in grid_style:
            grid["style"] = (grid_style.rstrip(";") + "; align-items: stretch;").lstrip("; ")

        for child in grid.find_all(["section", "div"], recursive=False):
            c_style = child.get("style", "")
            if "box-sizing: border-box" not in c_style:
                child["style"] = (c_style.rstrip(";") + "; display: flex; flex-direction: column; height: 100%; box-sizing: border-box; margin: 0;").lstrip("; ")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(str(soup))
    logging.info(f"✅ Симметрия выровнена: {os.path.relpath(filepath, PROJECT_DIR)}")


if __name__ == "__main__":
    align_page(os.path.join(PROJECT_DIR, "calculator.html"))
    align_page(os.path.join(PROJECT_DIR, "en", "calculator.html"))
