import os
import requests
from bs4 import BeautifulSoup

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
GUIDES_DIR = os.path.join(ROOT_DIR, "guides")

# Эталонные партнёрские ссылки проекта
EXPECTED_BINANCE_URL = "https://www.binance.com/register?ref=SHARA10"
EXPECTED_FIREFAUCET_URL = "https://firefaucet.win/ref/Faust2021"
EXPECTED_VIEFAUCET_URL = "https://viefaucet.com?r=689a30c473bd65014088c45a"
EXPECTED_LEDGER_URL = "https://shop.ledger.com/?r=841ff5d56498"
EXPECTED_BYBIT_URL = "https://www.bybit.com/invite?ref=0AQXDYA&medium=referral&utm_campaign=evergreen&share_to=link"
EXPECTED_COINTRACKING_URL = "https://cointracking.info?ref=F556072"

checked_urls = {}

def check_url(url):
    """Проверяет внешнюю ссылку один раз и сохраняет результат в кэш."""
    if url.startswith("#") or not url.startswith("http"):
        return True
    if url in checked_urls:
        return checked_urls[url]

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
        }
        response = requests.head(url, timeout=7, headers=headers, allow_redirects=True)
        if response.status_code >= 400:
            response = requests.get(url, timeout=7, headers=headers, allow_redirects=True)
        # Код 403 часто отдаёт защита Cloudflare у криптокранов, для браузера ссылка рабочая
        if response.status_code == 403 and ("firefaucet" in url or "viefaucet" in url):
            checked_urls[url] = True
            return True
        is_ok = response.status_code < 400
        checked_urls[url] = is_ok
        return is_ok
    except Exception:
        checked_urls[url] = False
        return False

def check_file_links(file_path):
    """Сканирует HTML-файл на битые ссылки и проверяет реферальные коды."""
    if not os.path.exists(file_path):
        return
    
    with open(file_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
    
    rel_path = os.path.relpath(file_path, ROOT_DIR)
    print(f"\n🔍 Сканирование файла: {rel_path}")
    
    broken_count = 0
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"].strip()
        
        # 1. Проверка внутренних относительных ссылок хаба
        if not href.startswith("http") and not href.startswith("#") and not href.startswith("mailto:"):
            clean_href = href.split("#")[0].split("?")[0]
            
            if clean_href == "" or clean_href == "/":
                target_path = os.path.join(ROOT_DIR, "index.html")
            elif clean_href.startswith("/"):
                rel_target = clean_href.lstrip("/")
                if rel_target.endswith("/"):
                    target_path = os.path.join(ROOT_DIR, rel_target, "index.html")
                else:
                    target_path = os.path.join(ROOT_DIR, rel_target)
            else:
                base_dir = os.path.dirname(file_path)
                if clean_href.endswith("/"):
                    target_path = os.path.join(base_dir, clean_href, "index.html")
                else:
                    target_path = os.path.join(base_dir, clean_href)
                
            if not os.path.exists(target_path):
                print(f"❌ Битая внутренняя ссылка: '{href}' (Файл не найден: {target_path})")
                broken_count += 1
                
        # 2. Проверка внешних ссылок и точного совпадения реферальных URL
        elif href.startswith("http"):
            if "binance.com" in href.lower() and "/activity/word-of-the-day/" not in href.lower() and href != EXPECTED_BINANCE_URL:
                print(f"⚠️ Неверная ссылка Binance: '{href}' (Ожидается: {EXPECTED_BINANCE_URL})")
                broken_count += 1
            elif "firefaucet.win" in href.lower() and href != EXPECTED_FIREFAUCET_URL:
                print(f"⚠️ Неверная ссылка Fire Faucet: '{href}' (Ожидается: {EXPECTED_FIREFAUCET_URL})")
                broken_count += 1
            elif "viefaucet.com" in href.lower() and href != EXPECTED_VIEFAUCET_URL:
                print(f"⚠️ Неверная ссылка Vie Faucet: '{href}' (Ожидается: {EXPECTED_VIEFAUCET_URL})")
                broken_count += 1
            elif "shop.ledger.com" in href.lower() and href != EXPECTED_LEDGER_URL:
                print(f"⚠️ Неверная ссылка Ledger: '{href}' (Ожидается: {EXPECTED_LEDGER_URL})")
                broken_count += 1
            elif "bybit.com" in href.lower() and href != EXPECTED_BYBIT_URL:
                print(f"⚠️ Неверная ссылка Bybit: '{href}' (Ожидается: {EXPECTED_BYBIT_URL})")
                broken_count += 1
            elif "cointracking.info" in href.lower() and href != EXPECTED_COINTRACKING_URL:
                print(f"⚠️ Неверная ссылка CoinTracking: '{href}' (Ожидается: {EXPECTED_COINTRACKING_URL})")
                broken_count += 1    

            if not check_url(href):
                print(f"❌ Битая внешняя ссылка: '{href}' (Сервер недоступен или вернул ошибку)")
                broken_count += 1
                
    if broken_count == 0:
        print("✅ Все ссылки и реферальные коды в файле исправны!")

def main():
    print("=" * 65)
    print("   CRYPTO-AI HUB — ПОЛНАЯ ПРОВЕРКА ССЫЛОК (RU + EN)")
    print("=" * 65)
    
    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for file in sorted(files):
            if file.endswith(".html"):
                check_file_links(os.path.join(root, file))
                
    print("\n🏁 Полная проверка всех страниц завершена.")

if __name__ == "__main__":
    main()
