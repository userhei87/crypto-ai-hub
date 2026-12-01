import os
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

NEW_MENU_JS = """
document.addEventListener('DOMContentLoaded', () => {
    const toggle = document.querySelector('button.menu-toggle');
    const nav = document.querySelector('.nav-links');
    if (!toggle || !nav) return;

    const isEn = document.documentElement.lang === 'en' || window.location.pathname.includes('/en/');
    const labelOpen = isEn ? '✕ Menu' : '✕ Меню';
    const labelClosed = isEn ? 'Menu' : 'Меню';

    const closeMenu = () => {
        if (nav.classList.contains('open')) {
            nav.classList.remove('open');
            toggle.textContent = labelClosed;
        }
    };

    toggle.addEventListener('click', (e) => {
        e.stopPropagation();
        nav.classList.toggle('open');
        toggle.textContent = nav.classList.contains('open') ? labelOpen : labelClosed;
    });

    document.addEventListener('click', (e) => {
        if (!nav.contains(e.target) && !toggle.contains(e.target)) {
            closeMenu();
        }
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') closeMenu();
    });
});
"""


def update_all_html():
    updated = 0
    for root, dirs, files in os.walk(PROJECT_DIR):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for fname in sorted(files):
            if not fname.endswith(".html"):
                continue
            path = os.path.join(root, fname)
            with open(path, "r", encoding="utf-8") as f:
                soup = BeautifulSoup(f.read(), "html.parser")

            old_script = soup.find("script", id="mobile-menu-script")
            if old_script:
                old_script.string = NEW_MENU_JS
            elif soup.body:
                new_tag = soup.new_tag("script", id="mobile-menu-script")
                new_tag.string = NEW_MENU_JS
                soup.body.append(new_tag)

            with open(path, "w", encoding="utf-8") as f:
                f.write(str(soup))
            updated += 1

    logging.info(f"✅ Закрытие меню по клику вне области добавлено в {updated} файлов!")


if __name__ == "__main__":
    update_all_html()
