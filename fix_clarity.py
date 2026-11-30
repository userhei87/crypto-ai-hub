import os

count = 0
for root, dirs, files in os.walk("."):
    dirs[:] = [d for d in dirs if not d.startswith(".")]
    for fname in files:
        if not fname.endswith(".html"):
            continue
        path = os.path.join(root, fname)
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        if "//clarity.ms" in text:
            new_text = text.replace("//clarity.ms", "//www.clarity.ms")
            with open(path, "w", encoding="utf-8") as f:
                f.write(new_text)
            count += 1

print(f"✅ Исправлено файлов: {count}")
