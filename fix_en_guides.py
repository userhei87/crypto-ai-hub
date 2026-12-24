import glob, os
from bs4 import BeautifulSoup

files = glob.glob(os.path.join("en", "guides", "*.html"))
fixed = 0

for path in files:
    with open(path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    meta = soup.find("div", class_="article-meta-bar")
    if not meta:
        continue

    meta["style"] = (
        "color: var(--text-muted, #9aa4b2); font-size: 0.9rem; "
        "margin: -16px 0 24px 0; text-align: left;"
    )
    link = meta.find("a")
    if link:
        link["style"] = "color: #00f2fe; text-decoration: none;"

    with open(path, "w", encoding="utf-8") as f:
        f.write(str(soup))
    fixed += 1

print(f"Готово! Обновлено EN-файлов: {fixed} из {len(files)}")