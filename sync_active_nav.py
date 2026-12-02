import os
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


def set_active_in_soup(soup, rel_path):
    nav = soup.find("nav", class_="nav-links")
    if not nav:
        return False

    # Снимаем старый класс active со всех ссылок в меню
    for a in nav.find_all("a"):
        classes = [c for c in a.get("class", []) if c != "active"]
        if classes:
            a["class"] = classes
        elif "class" in a.attrs:
            del a["class"]

    norm = rel_path.replace("\\", "/")
    is_en = norm.startswith("en/")
    sub = norm[3:] if is_en else norm

    target_match = None
    highlight_tools = False

    if sub == "index.html":
        target_match = "/en/" if is_en else "/"
    elif sub.startswith("guides/"):
        target_match = "#guides-section"
    elif sub in ("prompts.html", "calculator.html"):
        target_match = sub
        highlight_tools = True
    elif sub in ("wotd.html", "news.html", "partners.html", "disclaimer.html"):
        target_match = sub

    if highlight_tools:
        dropdown = nav.find("div", class_="dropdown")
        if dropdown:
            tools_btn = dropdown.find("a", class_="nav-link")
            if tools_btn:
                tools_btn["class"] = tools_btn.get("class", []) + ["active"]

    if target_match:
        for a in nav.find_all("a", href=True):
            href = a["href"].strip()
            if target_match in ("/", "/en/"):
                if href == target_match:
                    a["class"] = a.get("class", []) + ["active"]
            elif href.endswith(target_match):
                a["class"] = a.get("class", []) + ["active"]

    return True


def main():
    count = 0
    for root, dirs, files in os.walk(PROJECT_DIR):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for fname in sorted(files):
            if not fname.endswith(".html"):
                continue
            full_path = os.path.join(root, fname)
            rel_path = os.path.relpath(full_path, PROJECT_DIR)
            with open(full_path, "r", encoding="utf-8") as f:
                soup = BeautifulSoup(f.read(), "html.parser")
            if set_active_in_soup(soup, rel_path):
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(str(soup))
                count += 1
    logging.info(f"✅ Подсветка активного пункта меню добавлена в {count} файлов!")


if __name__ == "__main__":
    main()
