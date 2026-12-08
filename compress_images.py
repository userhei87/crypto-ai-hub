import io
import os
from PIL import Image

FOLDERS = [".", "guides", "news_images", "images"]
MAX_WIDTH = 1200
MIN_SIZE_KB = 220

for folder in FOLDERS:
    if not os.path.exists(folder):
        continue
    for fname in os.listdir(folder):
        if not fname.lower().endswith(".png"):
            continue
        if folder == "." and fname != "hero-bg.png":
            continue
        path = os.path.join(folder, fname)
        old_bytes = os.path.getsize(path)
        if old_bytes / 1024 < MIN_SIZE_KB:
            continue

        with Image.open(path) as img:
            if img.width > MAX_WIDTH:
                ratio = MAX_WIDTH / img.width
                new_h = int(img.height * ratio)
                img = img.resize((MAX_WIDTH, new_h), Image.Resampling.LANCZOS)
            compressed = img.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
            buf = io.BytesIO()
            compressed.save(buf, format="PNG", optimize=True)

        new_data = buf.getvalue()
        if len(new_data) < old_bytes:
            with open(path, "wb") as f:
                f.write(new_data)
            print(f"✅ {path}: {old_bytes/1024:.0f} KB -> {len(new_data)/1024:.0f} KB")
        else:
            print(f"⏭️ {path}: уже оптимален ({old_bytes/1024:.0f} KB)")