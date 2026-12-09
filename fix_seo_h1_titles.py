import glob
import os
import re
from bs4 import BeautifulSoup

BRAND_SUFFIXES = [" — Crypto AI Hub", " | Crypto AI Hub", " - Crypto AI Hub"]

def strip_brand(text):
    t = text.strip()
    for suf in BRAND_SUFFIXES:
        if t.endswith(suf):
            return t[:-len(suf)].strip()
    return t

def shorten_title(title_text, max_len=65):
    t = title_text.strip()
    if len(t) <= max_len:
        return t
    core = strip_brand(t)
    if len(core) <= max_len:
        return core
    if ":" in core:
        before_colon = core.split(":", 1)[0].strip()
        if 22 <= len(before_colon) <= max_len:
            return before_colon
    words = core.split()
    out = ""
    for w in words:
        cand = f"{out} {w}".strip()
        if len(cand) <= max_len - 1:
            out = cand
        else:
            break
    return (out.rstrip(",;:-—") + "…") if out else core[:max_len]

def is_title_heading(h_text, full_title):
    hl = h_text.strip().lower()
    skip_starts = (
        "главное из гайда", "key takeaways", "введение", "introduction",
        "шаг 1", "step 1", "понимание", "understanding", "1."
    )
    if hl.startswith(skip_starts):
        return False
    h_words = set(re.findall(r"\w+", hl))
    t_words = set(re.findall(r"\w+", full_title.lower()))
    if not h_words or not t_words:
        return False
    overlap = len(h_words & t_words) / max(1, min(len(h_words), len(t_words)))
    return overlap >= 0.5

def fix_guides():
    h1_fixed = 0
    title_fixed = 0
    for folder in [".", "en", "guides", os.path.join("en", "guides")]:
        if not os.path.isdir(folder):
            continue
        for path in sorted(glob.glob(os.path.join(folder, "*.html"))):
            if os.path.basename(path).startswith("google"):
                continue
            with open(path, "r", encoding="utf-8") as f:
                raw = f.read()
            soup = BeautifulSoup(raw, "html.parser")
            changed = False

            title_tag = soup.find("title")
            orig_title = title_tag.get_text(strip=True) if title_tag else ""
            full_topic = strip_brand(orig_title)

            if not soup.find("h1"):
                art = soup.find("div", class_="article-text")
                if art:
                    first_h = art.find(["h1", "h2", "h3"])
                    if first_h and first_h.name == "h2" and is_title_heading(first_h.get_text(), full_topic):
                        first_h.name = "h1"
                        changed = True
                        h1_fixed += 1
                    elif full_topic:
                        new_h1 = soup.new_tag("h1")
                        new_h1["style"] = "color: #fff; font-size: 1.9rem; line-height: 1.3; margin: 0 0 22px 0;"
                        new_h1.string = full_topic
                        art.insert(0, new_h1)
                        changed = True
                        h1_fixed += 1

            if title_tag and len(orig_title) > 65:
                short_t = shorten_title(orig_title, 65)
                if short_t != orig_title:
                    title_tag.string = short_t
                    changed = True
                    title_fixed += 1

            if changed:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(str(soup))

    print(f"Гайды обновлены: добавлено/исправлено H1 = {h1_fixed}, сокращено <title> = {title_fixed}")
def patch_scripts():
    helper = (
        "def make_seo_title(topic, max_len=65):\n"
        "    full = f\"{topic} — Crypto AI Hub\"\n"
        "    if len(full) <= max_len:\n"
        "        return full\n"
        "    if len(topic) <= max_len:\n"
        "        return topic\n"
        "    if \":\" in topic:\n"
        "        part = topic.split(\":\", 1)[0].strip()\n"
        "        if 22 <= len(part) <= max_len:\n"
        "            return part\n"
        "    return topic[:max_len - 1].rsplit(\" \", 1)[0].rstrip(\",;:-—\") + \"…\"\n\n"
    )

    if os.path.isfile("writer.py"):
        with open("writer.py", "r", encoding="utf-8") as f:
            w = f.read()
        w_changed = False
        if "def make_seo_title(" not in w:
            w = w.replace("def clean_and_fix_html(", helper + "def clean_and_fix_html(", 1)
            w = w.replace("<title>{safe_topic} — Crypto AI Hub</title>", "<title>{make_seo_title(safe_topic)}</title>")
            w_changed = True
        if "<h1" not in w and "{article_content}" in w:
            w = w.replace(
                "{article_content}",
                "<h1 style=\"color: #fff; font-size: 1.9rem; line-height: 1.3; margin: 0 0 22px 0;\">{TOPIC}</h1>\n                {article_content}"
            )
            w_changed = True
        if w_changed:
            with open("writer.py", "w", encoding="utf-8") as f:
                f.write(w)
            print("writer.py успешно обновлён.")

    if os.path.isfile("updater.py"):
        with open("updater.py", "r", encoding="utf-8") as f:
            u = f.read()
        u_changed = False
        if "def make_seo_title(" not in u:
            u = u.replace("def fix_article_links(", helper + "def fix_article_links(", 1)
            u = u.replace("<title>{safe_topic} — Crypto AI Hub</title>", "<title>{make_seo_title(safe_topic)}</title>")
            u_changed = True
        if "if '<h1' not in clean_text.lower():" not in u and "clean_text = fix_article_links(article_content)" in u:
            u = u.replace(
                "clean_text = fix_article_links(article_content)",
                "clean_text = fix_article_links(article_content)\n    if '<h1' not in clean_text.lower():\n        clean_text = f'<h1 style=\"color: #fff; font-size: 1.9rem; line-height: 1.3; margin: 0 0 22px 0;\">{safe_topic}</h1>\\n' + clean_text"
            )
            u_changed = True
        if u_changed:
            with open("updater.py", "w", encoding="utf-8") as f:
                f.write(u)
            print("updater.py успешно обновлён.")

if __name__ == "__main__":
    fix_guides()
    patch_scripts()