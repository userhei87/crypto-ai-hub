import os
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


def fix_labels_in_file(filepath):
    if not os.path.exists(filepath):
        return
    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    # Находим все контейнеры парных полей (где 2 колонки и внутри есть input)
    for row in soup.find_all("div", style=True):
        st = row.get("style", "")
        if ("1fr 1fr" in st or "repeat(2" in st) and len(row.find_all("input")) >= 2:
            for col in row.find_all("div", recursive=False):
                c_st = col.get("style", "")
                if "flex-direction: column" not in c_st:
                    col["style"] = (c_st.rstrip(";") + "; display: flex; flex-direction: column; justify-content: space-between;").lstrip("; ")
                lbl = col.find("label")
                if lbl:
                    l_st = lbl.get("style", "")
                    if "margin-top: auto" not in l_st:
                        lbl["style"] = (l_st.rstrip(";") + "; margin-bottom: 6px;").lstrip("; ")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(str(soup))
    logging.info(f"✅ Поля ввода выровнены по одной линии: {os.path.relpath(filepath, PROJECT_DIR)}")


if __name__ == "__main__":
    fix_labels_in_file(os.path.join(PROJECT_DIR, "calculator.html"))
    fix_labels_in_file(os.path.join(PROJECT_DIR, "en", "calculator.html"))
