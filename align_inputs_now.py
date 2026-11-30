import os
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


def fix_inputs(filepath):
    if not os.path.exists(filepath):
        return
    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    fixed = 0
    for div in soup.find_all("div"):
        # Ищем строку, у которой ровно 2 дочерних div и в каждом по 1 input
        children = div.find_all("div", recursive=False)
        if len(children) == 2 and all(len(c.find_all("input")) == 1 for c in children):
            # Прижимаем оба столбца к нижнему краю родителя
            d_st = div.get("style", "")
            div["style"] = (d_st.rstrip(";") + "; align-items: end; align-items: flex-end;").lstrip("; ")

            # Внутри каждого столбца ставим flex-column, чтобы input всегда был в самом низу
            for col in children:
                c_st = col.get("style", "")
                col["style"] = (c_st.rstrip(";") + "; display: flex; flex-direction: column; justify-content: flex-end; height: 100%;").lstrip("; ")
            fixed += 1

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(str(soup))
    logging.info(f"✅ Выровнено парных рядов ({fixed} шт.) в {os.path.relpath(filepath, PROJECT_DIR)}")


if __name__ == "__main__":
    fix_inputs(os.path.join(PROJECT_DIR, "calculator.html"))
    fix_inputs(os.path.join(PROJECT_DIR, "en", "calculator.html"))
