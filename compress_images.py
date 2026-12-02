import os
from PIL import Image

FOLDERS = ["guides", "news_images", "images"]
MAX_WIDTH = 1024

for folder in FOLDERS:
    if not os.path.exists(folder):
        continue
    for fname in os.listdir(folder):
        if not fname.lower().endswith(".png"):
            continue
        path = os.path.join(folder, fname)
        old_size = os.path.getsize(path) / 1024
        if old_size < 350:
            continue

        with Image.open(path) as img:
            if img.width > MAX_WIDTH:
                ratio = MAX_WIDTH / img.width
                new_h = int(img.height * ratio)
                img = img.resize((MAX_WIDTH, new_h), Image.Resampling.LANCZOS)
            # Конвертируем в адаптивную 256-цветную палитру (визуально неотличимо, вес в 4-5 раз меньше)
            compressed = img.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
            compressed.save(path, optimize=True)

        new_size = os.path.getsize(path) / 1024
        print(f"✅ {fname}: {old_size:.0f} KB -> {new_size:.0f} KB")
