import os
import re

DATA = {
    "ai-crypto-agents-guide.html": (
        """<h2>Главное из гайда (Key Takeaways)</h2>
<ul>
<li><strong>Автономный анализ:</strong> ИИ-агент сам собирает новости, ончейн-данные и котировки, избавляя от ручного мониторинга десятков вкладок.</li>
<li><strong>Безопасность прежде всего:</strong> подключайте биржевые API только в режиме <em>read-only</em> без прав на торговлю и вывод средств.</li>
<li><strong>Обязательное тестирование:</strong> перед использованием сигналов на реальном счёте проверьте логику агента на истории и демо-режиме.</li>
<li><strong>Контроль рисков:</strong> нейросеть может галлюцинировать и ошибаться при смене рыночной фазы, поэтому финальное решение всегда за вами.</li>
</ul>""",
        """<h2>Key Takeaways</h2>
<ul>
<li><strong>Autonomous research:</strong> An AI agent collects news, on-chain metrics, and market prices automatically without manual tab-switching.</li>
<li><strong>Security first:</strong> Connect exchange APIs strictly in <em>read-only</em> mode with trading and withdrawal permissions disabled.</li>
<li><strong>Test before live use:</strong> Validate your agent's logic on historical data and paper trading before risking real capital.</li>
<li><strong>Human oversight:</strong> AI models can hallucinate or misfire during regime shifts, so final trade decisions must remain yours.</li>
</ul>"""
    ),
    "ai-phishing-protection.html": (
        """<h2>Главное из гайда (Key Takeaways)</h2>
<ul>
<li><strong>Новые ИИ-угрозы:</strong> мошенники в Web3 активно используют дипфейки, клонирование голоса и идеальные копии известных сайтов.</li>
<li><strong>Разделяйте кошельки:</strong> держите основной капитал на холодном кошельке, а для новых сайтов и dApps используйте отдельный «расходный» адрес.</li>
<li><strong>Проверяйте подписи:</strong> перед подтверждением транзакции читайте, какие именно разрешения (approvals) запрашивает смарт-контракт.</li>
<li><strong>План при взломе:</strong> при подозрении на компрометацию немедленно отзовите разрешения и переведите остаток средств на новый чистый кошелёк.</li>
</ul>""",
        """<h2>Key Takeaways</h2>
<ul>
<li><strong>Evolving AI threats:</strong> Web3 scammers now use deepfakes, voice cloning, and pixel-perfect phishing clones of trusted platforms.</li>
<li><strong>Isolate your funds:</strong> Keep long-term holdings in cold storage and use a separate burner wallet for new dApps and mints.</li>
<li><strong>Verify every signature:</strong> Always inspect transaction simulations and token approval permissions before signing.</li>
<li><strong>Incident response:</strong> If compromised, immediately revoke active approvals and move remaining assets to a fresh wallet with a new seed phrase.</li>
</ul>"""
    ),
    "crypto-prompt-engineering-guide.html": (
        """<h2>Главное из гайда (Key Takeaways)</h2>
<ul>
<li><strong>Приватность локальных LLM:</strong> запуск моделей на своём ПК позволяет разбирать портфель и стратегии без отправки данных в облако.</li>
<li><strong>Формула сильного промпта:</strong> задавайте ИИ конкретную роль, таймфрейм, актив, жёсткий формат вывода и запрет на выдумывание цифр.</li>
<li><strong>15 рабочих сценариев:</strong> шаблоны закрывают разбор новостей, оценку токеномики, поиск технических факторов и аудит сделок.</li>
<li><strong>Перепроверка фактов:</strong> воспринимайте ИИ как второго пилота — любые цены, уровни и выводы нужно сверять с живым графиком.</li>
</ul>""",
        """<h2>Key Takeaways</h2>
<ul>
<li><strong>Local LLM privacy:</strong> Running models locally lets you analyze portfolios and trade logs without exposing sensitive data to cloud servers.</li>
<li><strong>Structured prompting:</strong> Always define the AI's role, timeframe, asset, output format, and a strict rule against fabricating numbers.</li>
<li><strong>15 ready-to-use templates:</strong> Cover news synthesis, tokenomics checks, technical factor reviews, and trade journaling.</li>
<li><strong>Verify everything:</strong> Treat AI as a research copilot—always cross-check prices, levels, and conclusions against live charts.</li>
</ul>"""
    ),
    "hardware-vs-software-wallet.html": (
        """<h2>Главное из гайда (Key Takeaways)</h2>
<ul>
<li><strong>Программный кошелёк:</strong> удобен для ежедневных переводов, DeFi и небольших сумм, но уязвим на устройстве с выходом в интернет.</li>
<li><strong>Аппаратный кошелёк:</strong> изолирует приватные ключи в защищённом чипе — каждая транзакция подтверждается физически на устройстве.</li>
<li><strong>Гибридная стратегия:</strong> лучший подход в 2026 году — хранить основные сбережения на холодном носителе, а на горячем держать только рабочий баланс.</li>
<li><strong>Железное правило сид-фразы:</strong> записывайте мнемонику только на физический носитель и никогда не вводите её на сайтах или в облаке.</li>
</ul>""",
        """<h2>Key Takeaways</h2>
<ul>
<li><strong>Software wallets:</strong> Fast and convenient for daily DeFi and small balances, but private keys live on an internet-connected device.</li>
<li><strong>Hardware wallets:</strong> Keep private keys offline inside a secure element, requiring physical confirmation on the device for every transaction.</li>
<li><strong>Hybrid strategy:</strong> The smartest setup in 2026 is storing long-term capital in cold storage while keeping only spending funds in a hot wallet.</li>
<li><strong>Seed phrase rule:</strong> Store your recovery phrase strictly offline on paper or metal—never type it into websites or cloud notes.</li>
</ul>"""
    ),
}

base = os.path.dirname(os.path.abspath(__file__))

for fname, (ru_block, en_block) in DATA.items():
    for folder, block in [("guides", ru_block), (os.path.join("en", "guides"), en_block)]:
        path = os.path.join(base, folder, fname)
        if not os.path.exists(path):
            continue
        html = open(path, encoding="utf-8").read()
        if "Key Takeaways" in html or "Ключевые выводы" in html:
            print(f"Пропущен (уже есть): {path}")
            continue
        new_html, count = re.subn(r"(</h1>)", r"\1\n" + block, html, count=1)
        if count:
            open(path, "w", encoding="utf-8").write(new_html)
            print(f"✅ Обновлён: {path}")
        else:
            print(f"⚠️ Не найден <h1> в {path}")