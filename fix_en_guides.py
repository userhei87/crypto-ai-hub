import glob, json, os
from bs4 import BeautifulSoup

files = glob.glob(os.path.join("en", "guides", "*.html"))
fixed = 0

for path in files:
    with open(path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    changed = False

    # 1. Удаляем только верхний баннер (promo-banner-footer не трогаем)
    for banner in soup.find_all("div", class_="promo-banner-inline"):
        banner.decompose()
        changed = True

    # 2. Добавляем строку автора под обложку, если её ещё нет
    cover = soup.find("div", class_="article-cover")
    if cover and not soup.find("div", class_="article-meta-bar"):
        date_pub = date_mod = ""
        ld = soup.find("script", type="application/ld+json")
        if ld and ld.string:
            try:
                data = json.loads(ld.string)
                date_pub = data.get("datePublished", "")
                date_mod = data.get("dateModified", "")
            except Exception:
                pass

        meta_html = (
            '<div class="article-meta-bar" style="color: var(--text-muted, #9aa4b2); '
            'font-size: 0.9rem; margin: -16px 0 24px 0;">'
            'Author: <a href="../about.html" style="color: #f3ba2f; text-decoration: none;">Crypto AI Hub (PrometeiCoin)</a>'
            + (f' &bull; Published: {date_pub}' if date_pub else '')
            + (f' &bull; Updated: {date_mod}' if date_mod else '')
            + '</div>'
        )
        cover.insert_after(BeautifulSoup(meta_html, "html.parser"))
        changed = True

    if changed:
        with open(path, "w", encoding="utf-8") as f:
            f.write(str(soup))
        fixed += 1

print(f"Готово! Обновлено EN-файлов: {fixed} из {len(files)}")