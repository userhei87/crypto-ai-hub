import os
import re
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


def fix_page(filepath):
    if not os.path.exists(filepath):
        logging.warning(f"⚠️ Файл не найден: {filepath}")
        return

    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    # 1. Выравниваем парные строки с инпутами по нижнему краю (чтобы инпуты стояли в 1 ряд)
    for row in soup.find_all(["div"], style=True):
        st = row.get("style", "")
        if "grid-template-columns" in st and ("1fr 1fr" in st or "repeat(2" in st):
            st = re.sub(r"align-items:\s*[^;]+;?", "", st)
            row["style"] = st.rstrip(";") + "; align-items: end;"
        elif "display: flex" in st and len(row.find_all("input")) >= 2:
            st = re.sub(r"align-items:\s*[^;]+;?", "", st)
            row["style"] = st.rstrip(";") + "; align-items: flex-end;"

    # 2. Убираем лишнее растягивание карточек и поднимаем блоки результатов выше (сразу под форму)
    fng_card = soup.find("section", id="fear-greed-tool")
    if fng_card and fng_card.parent:
        grid = fng_card.parent
        grid_st = grid.get("style", "")
        grid["style"] = re.sub(r"align-items:\s*[^;]+;?", "", grid_st).rstrip(";") + "; align-items: start;"

        for card in grid.find_all(["section", "div"], recursive=False):
            c_st = card.get("style", "")
            c_st = re.sub(r"height:\s*100%;?", "", c_st)
            card["style"] = c_st.strip()

            # Находим нижний блок результатов в каждой карточке и прижимаем его к форме (margin-top: 22px)
            for box in card.find_all("div", style=True):
                b_st = box.get("style", "")
                if "margin-top: auto" in b_st:
                    box["style"] = b_st.replace("margin-top: auto", "margin-top: 22px")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(str(soup))
    logging.info(f"✅ Формы выровнены и нижние блоки подняты: {os.path.relpath(filepath, PROJECT_DIR)}")


if __name__ == "__main__":
    fix_page(os.path.join(PROJECT_DIR, "calculator.html"))
    fix_page(os.path.join(PROJECT_DIR, "en", "calculator.html"))
