import os

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
PUB_ID = "pub-2783527979763001"
ADSENSE_TAG = (
    '    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-'
    + PUB_ID
    + '"\n     crossorigin="anonymous"></script>\n'
)

updated = 0
skipped = 0

for root, dirs, files in os.walk(PROJECT_DIR):
    dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", "news_images")]
    for fname in files:
        if not fname.endswith(".html"):
            continue
        fpath = os.path.join(root, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()
        if PUB_ID in content:
            skipped += 1
            continue
        if "</head>" not in content:
            print(f"⚠️ Нет </head> в {fpath}")
            continue
        new_content = content.replace("</head>", f"{ADSENSE_TAG}</head>", 1)
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(new_content)
        updated += 1

ads_txt_path = os.path.join(PROJECT_DIR, "ads.txt")
with open(ads_txt_path, "w", encoding="utf-8") as f:
    f.write(f"google.com, {PUB_ID}, DIRECT, f08c47fec0942fa0\n")

print(f"✅ Код AdSense добавлен в {updated} HTML-файлов (пропущено: {skipped}).")
print(f"✅ Создан файл: {ads_txt_path}")