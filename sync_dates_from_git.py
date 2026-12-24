import glob, json, os, re, subprocess
from bs4 import BeautifulSoup

def git_date(path, first=True):
    cmd = ["git", "log", "--format=%as"]
    if first:
        cmd += ["--diff-filter=A", "--reverse"]
    cmd += ["--", path]
    try:
        out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip().splitlines()
        if out:
            return out[0]
        # fallback: самый старый или самый новый коммит файла
        out = subprocess.check_output(["git", "log", "--format=%as", "--", path], text=True, stderr=subprocess.DEVNULL).strip().splitlines()
        if out:
            return out[-1] if first else out[0]
    except Exception:
        pass
    return ""

def update_file(path, pub, mod, is_en=False):
    if not os.path.exists(path):
        return False
    with open(path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    # 1. Schema.org JSON-LD
    ld = soup.find("script", type="application/ld+json")
    if ld and ld.string:
        try:
            data = json.loads(ld.string)
            if isinstance(data, dict):
                data["datePublished"] = pub
                data["dateModified"] = mod
                ld.string = json.dumps(data, ensure_ascii=False, indent=2)
        except Exception:
            pass

    # 2. Видимая строка автора под обложкой
    meta = soup.find("div", class_="article-meta-bar")
    if meta:
        about_href = "../about.html"
        if is_en:
            meta.clear()
            meta.append(BeautifulSoup(
                f'Author: <a href="{about_href}" style="color: #00f2fe; text-decoration: none;">Crypto AI Hub (PrometeiCoin)</a>'
                f' &bull; Published: {pub} &bull; Updated: {mod}',
                "html.parser"
            ))
        else:
            html_str = str(meta)
            html_str = re.sub(r"(Опубликовано:\s*)\d{4}-\d{2}-\d{2}", rf"\g<1>{pub}", html_str)
            html_str = re.sub(r"(Обновлено:\s*)\d{4}-\d{2}-\d{2}", rf"\g<1>{mod}", html_str)
            meta.replace_with(BeautifulSoup(html_str, "html.parser"))

    with open(path, "w", encoding="utf-8") as f:
        f.write(str(soup))
    return True

ru_files = sorted(glob.glob(os.path.join("guides", "*.html")))
for ru_path in ru_files:
    name = os.path.basename(ru_path)
    en_path = os.path.join("en", "guides", name)
    pub = git_date(ru_path, first=True)
    mod = git_date(ru_path, first=False)
    if not pub:
        continue
    if mod < pub:
        mod = pub
    r = update_file(ru_path, pub, mod, is_en=False)
    e = update_file(en_path, pub, mod, is_en=True)
    print(f"{name}: pub={pub}, mod={mod} | RU={r}, EN={e}")