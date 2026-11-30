import os
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
BINANCE_REF_URL = "https://www.binance.com/register?ref=SHARA10"

RU_WIDGET_HTML = f"""
<section class="calc-card" id="fear-greed-tool" style="background: #1e2026; border: 1px solid #2b3139; border-radius: 12px; padding: 28px; margin-top: 30px; box-shadow: 0 4px 20px rgba(0,0,0,0.25);">
    <div style="color: #00f2fe; font-size: 0.85rem; font-weight: bold; text-transform: uppercase; margin-bottom: 8px;">📊 Настроения рынка (Live API)</div>
    <h2 style="color: #fff; margin: 0 0 10px 0; font-size: 1.5rem;">3. Индекс страха и жадности + AI-стратегия DCA</h2>
    <p style="color: #b7bdc6; margin: 0 0 22px 0; font-size: 0.95rem; line-height: 1.6;">
        Отслеживает эмоции толпы в реальном времени (от 0 — экстремальный страх до 100 — экстремальная жадность) и подсказывает, как корректировать регулярные покупки (DCA) без паники и FOMO.
    </p>

    <div style="background: #14161a; border: 1px solid #2b3139; border-radius: 10px; padding: 22px; margin-bottom: 20px;">
        <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 15px; margin-bottom: 16px;">
            <div>
                <div style="color: #848e9c; font-size: 0.85rem; margin-bottom: 4px;">Текущее значение индекса:</div>
                <div style="display: flex; align-items: baseline; gap: 12px;">
                    <span id="fng-value" style="font-size: 2.6rem; font-weight: 800; color: #f3ba2f;">--</span>
                    <span id="fng-label" style="font-size: 1.15rem; font-weight: 700; color: #fff;">Загрузка данных...</span>
                </div>
            </div>
            <div style="display: flex; gap: 16px; background: #1e2026; padding: 12px 18px; border-radius: 8px; border: 1px solid #2b3139;">
                <div>
                    <div style="color: #848e9c; font-size: 0.75rem;">Вчера</div>
                    <div id="fng-yesterday" style="color: #eaeaea; font-weight: 700; font-size: 1.05rem;">--</div>
                </div>
                <div style="width: 1px; background: #2b3139;"></div>
                <div>
                    <div style="color: #848e9c; font-size: 0.75rem;">7 дней назад</div>
                    <div id="fng-week" style="color: #eaeaea; font-weight: 700; font-size: 1.05rem;">--</div>
                </div>
            </div>
        </div>

        <div style="width: 100%; height: 12px; background: linear-gradient(90deg, #ea3943 0%, #ea8c00 28%, #f3ba2f 50%, #93c47d 75%, #16c784 100%); border-radius: 6px; position: relative; margin: 14px 0 8px 0;">
            <div id="fng-pointer" style="position: absolute; top: -5px; left: 50%; width: 6px; height: 22px; background: #fff; border: 2px solid #0b0e11; border-radius: 3px; transform: translateX(-50%); transition: left 0.6s ease;"></div>
        </div>
        <div style="display: flex; justify-content: space-between; font-size: 0.75rem; color: #848e9c;">
            <span>0 • Экстремальный страх</span>
            <span>50 • Нейтрально</span>
            <span>100 • Экстремальная жадность</span>
        </div>
    </div>

    <div id="fng-ai-box" style="background: linear-gradient(135deg, rgba(0, 242, 254, 0.08), rgba(243, 186, 47, 0.06)); border-left: 4px solid #00f2fe; border-radius: 8px; padding: 18px 20px;">
        <div style="color: #00f2fe; font-weight: 700; font-size: 0.95rem; margin-bottom: 6px;">🤖 AI-рекомендация по стратегии DCA:</div>
        <p id="fng-ai-advice" style="color: #eaeaea; margin: 0 0 12px 0; font-size: 0.95rem; line-height: 1.6;">Анализируем текущую фазу рынка...</p>
        <div style="display: flex; flex-wrap: wrap; gap: 14px; align-items: center; font-size: 0.9rem;">
            <a href="guides/ai-dca-strategy.html" style="color: #00f2fe; text-decoration: none; font-weight: 600;">📖 Гайд по стратегии DCA &rarr;</a>
            <a href="{BINANCE_REF_URL}" target="_blank" rel="noopener noreferrer" style="color: #f3ba2f; text-decoration: none; font-weight: 600;">⚡ Настроить Автоинвестирование на Binance &rarr;</a>
        </div>
    </div>
</section>

<script>
document.addEventListener('DOMContentLoaded', async () => {{
    const valEl = document.getElementById('fng-value');
    const lblEl = document.getElementById('fng-label');
    const yestEl = document.getElementById('fng-yesterday');
    const weekEl = document.getElementById('fng-week');
    const ptrEl = document.getElementById('fng-pointer');
    const advEl = document.getElementById('fng-ai-advice');

    const translateStatus = (v) => {{
        if (v <= 24) return {{ text: 'Экстремальный страх', color: '#ea3943', advice: 'Рынок в зоне паники. Исторически это лучшая фаза для планового накопления фундаментальных монет (BTC, ETH) по стратегии DCA. Можно увеличить стандартный шаг покупки на 20–30%, но не заходить на весь депозит сразу.' }};
        if (v <= 46) return {{ text: 'Страх', color: '#ea8c00', advice: 'Инвесторы настроены осторожно. Оптимальное время для спокойных регулярных покупок по расписанию (DCA) без эмоционального давления толпы.' }};
        if (v <= 54) return {{ text: 'Нейтрально', color: '#f3ba2f', advice: 'Баланс сил на рынке. Придерживайтесь базового плана DCA: покупайте фиксированную сумму строго по графику, не пытаясь угадать локальное движение.' }};
        if (v <= 75) return {{ text: 'Жадность', color: '#93c47d', advice: 'На рынке растёт оптимизм. Соблюдайте дисциплину: не увеличивайте объём покупок на зелёных свечах и рассмотрите перевод части прибыли в стейкинг Binance Earn.' }};
        return {{ text: 'Экстремальная жадность', color: '#16c784', advice: 'Высокий риск перегрева и FOMO. Постарайтесь не делать импульсивных крупных покупок — лучше сократить шаг DCA или зафиксировать часть прибыли по заранее заданным целям.' }};
    }};

    try {{
        const res = await fetch('https://api.alternative.me/fng/?limit=7');
        const json = await res.json();
        if (json && json.data && json.data.length > 0) {{
            const today = parseInt(json.data[0].value, 10);
            const yesterday = json.data[1] ? parseInt(json.data[1].value, 10) : today;
            const weekAgo = json.data[6] ? parseInt(json.data[6].value, 10) : yesterday;
            const info = translateStatus(today);

            valEl.textContent = today;
            valEl.style.color = info.color;
            lblEl.textContent = info.text;
            lblEl.style.color = info.color;
            yestEl.textContent = yesterday + ' / 100';
            weekEl.textContent = weekAgo + ' / 100';
            ptrEl.style.left = Math.min(100, Math.max(0, today)) + '%';
            advEl.textContent = info.advice;
        }}
    }} catch (e) {{
        lblEl.textContent = 'Временно недоступно';
        advEl.textContent = 'Не удалось загрузить данные API. Придерживайтесь плановой стратегии усреднения (DCA) с фиксированным шагом.';
    }}
}});
</script>
"""

EN_WIDGET_HTML = f"""
<section class="calc-card" id="fear-greed-tool" style="background: #1e2026; border: 1px solid #2b3139; border-radius: 12px; padding: 28px; margin-top: 30px; box-shadow: 0 4px 20px rgba(0,0,0,0.25);">
    <div style="color: #00f2fe; font-size: 0.85rem; font-weight: bold; text-transform: uppercase; margin-bottom: 8px;">📊 Market Sentiment (Live API)</div>
    <h2 style="color: #fff; margin: 0 0 10px 0; font-size: 1.5rem;">3. Live Crypto Fear &amp; Greed Index + AI DCA Strategy</h2>
    <p style="color: #b7bdc6; margin: 0 0 22px 0; font-size: 0.95rem; line-height: 1.6;">
        Tracks real-time crypto market sentiment (0 = Extreme Fear to 100 = Extreme Greed) and provides an actionable Dollar-Cost Averaging (DCA) hint without FOMO or panic.
    </p>

    <div style="background: #14161a; border: 1px solid #2b3139; border-radius: 10px; padding: 22px; margin-bottom: 20px;">
        <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 15px; margin-bottom: 16px;">
            <div>
                <div style="color: #848e9c; font-size: 0.85rem; margin-bottom: 4px;">Current Index Score:</div>
                <div style="display: flex; align-items: baseline; gap: 12px;">
                    <span id="fng-value" style="font-size: 2.6rem; font-weight: 800; color: #f3ba2f;">--</span>
                    <span id="fng-label" style="font-size: 1.15rem; font-weight: 700; color: #fff;">Loading live data...</span>
                </div>
            </div>
            <div style="display: flex; gap: 16px; background: #1e2026; padding: 12px 18px; border-radius: 8px; border: 1px solid #2b3139;">
                <div>
                    <div style="color: #848e9c; font-size: 0.75rem;">Yesterday</div>
                    <div id="fng-yesterday" style="color: #eaeaea; font-weight: 700; font-size: 1.05rem;">--</div>
                </div>
                <div style="width: 1px; background: #2b3139;"></div>
                <div>
                    <div style="color: #848e9c; font-size: 0.75rem;">7 Days Ago</div>
                    <div id="fng-week" style="color: #eaeaea; font-weight: 700; font-size: 1.05rem;">--</div>
                </div>
            </div>
        </div>

        <div style="width: 100%; height: 12px; background: linear-gradient(90deg, #ea3943 0%, #ea8c00 28%, #f3ba2f 50%, #93c47d 75%, #16c784 100%); border-radius: 6px; position: relative; margin: 14px 0 8px 0;">
            <div id="fng-pointer" style="position: absolute; top: -5px; left: 50%; width: 6px; height: 22px; background: #fff; border: 2px solid #0b0e11; border-radius: 3px; transform: translateX(-50%); transition: left 0.6s ease;"></div>
        </div>
        <div style="display: flex; justify-content: space-between; font-size: 0.75rem; color: #848e9c;">
            <span>0 • Extreme Fear</span>
            <span>50 • Neutral</span>
            <span>100 • Extreme Greed</span>
        </div>
    </div>

    <div id="fng-ai-box" style="background: linear-gradient(135deg, rgba(0, 242, 254, 0.08), rgba(243, 186, 47, 0.06)); border-left: 4px solid #00f2fe; border-radius: 8px; padding: 18px 20px;">
        <div style="color: #00f2fe; font-weight: 700; font-size: 0.95rem; margin-bottom: 6px;">🤖 AI DCA Strategy Suggestion:</div>
        <p id="fng-ai-advice" style="color: #eaeaea; margin: 0 0 12px 0; font-size: 0.95rem; line-height: 1.6;">Analyzing current market sentiment...</p>
        <div style="display: flex; flex-wrap: wrap; gap: 14px; align-items: center; font-size: 0.9rem;">
            <a href="guides/ai-dca-strategy.html" style="color: #00f2fe; text-decoration: none; font-weight: 600;">📖 Read AI DCA Strategy Guide &rarr;</a>
            <a href="{BINANCE_REF_URL}" target="_blank" rel="noopener noreferrer" style="color: #f3ba2f; text-decoration: none; font-weight: 600;">⚡ Automate DCA on Binance Auto-Invest &rarr;</a>
        </div>
    </div>
</section>

<script>
document.addEventListener('DOMContentLoaded', async () => {{
    const valEl = document.getElementById('fng-value');
    const lblEl = document.getElementById('fng-label');
    const yestEl = document.getElementById('fng-yesterday');
    const weekEl = document.getElementById('fng-week');
    const ptrEl = document.getElementById('fng-pointer');
    const advEl = document.getElementById('fng-ai-advice');

    const getStatus = (v) => {{
        if (v <= 24) return {{ text: 'Extreme Fear', color: '#ea3943', advice: 'Market is in panic territory. Historically, Extreme Fear offers strong asymmetric zones for scheduled DCA accumulation in BTC and ETH. Consider increasing your regular DCA tranche by 20–30% while keeping spare liquidity.' }};
        if (v <= 46) return {{ text: 'Fear', color: '#ea8c00', advice: 'Investors are cautious. Good environment for steady, disciplined DCA entries without chasing hype.' }};
        if (v <= 54) return {{ text: 'Neutral', color: '#f3ba2f', advice: 'Sentiment is balanced. Stick to your standard fixed-amount DCA schedule without trying to time short-term swings.' }};
        if (v <= 75) return {{ text: 'Greed', color: '#93c47d', advice: 'Optimism is rising. Stay disciplined: avoid increasing order sizes on green candles and consider routing idle assets into Binance Earn.' }};
        return {{ text: 'Extreme Greed', color: '#16c784', advice: 'High FOMO risk. Avoid large impulsive buys—consider scaling back your DCA tranche size or taking partial profits at preset targets.' }};
    }};

    try {{
        const res = await fetch('https://api.alternative.me/fng/?limit=7');
        const json = await res.json();
        if (json && json.data && json.data.length > 0) {{
            const today = parseInt(json.data[0].value, 10);
            const yesterday = json.data[1] ? parseInt(json.data[1].value, 10) : today;
            const weekAgo = json.data[6] ? parseInt(json.data[6].value, 10) : yesterday;
            const info = getStatus(today);

            valEl.textContent = today;
            valEl.style.color = info.color;
            lblEl.textContent = info.text;
            lblEl.style.color = info.color;
            yestEl.textContent = yesterday + ' / 100';
            weekEl.textContent = weekAgo + ' / 100';
            ptrEl.style.left = Math.min(100, Math.max(0, today)) + '%';
            advEl.textContent = info.advice;
        }}
    }} catch (e) {{
        lblEl.textContent = 'Temporarily unavailable';
        advEl.textContent = 'Unable to reach live API. Stick to your scheduled fixed-tranche DCA plan.';
    }}
}});
</script>
"""
def inject_widget(filepath, widget_html, new_title, new_desc):
    if not os.path.exists(filepath):
        logging.warning(f"⚠️ Файл не найден: {filepath}")
        return
    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    if soup.find(id="fear-greed-tool"):
        logging.info(f"ℹ️ Виджет уже есть в {filepath}")
        return

    if soup.title:
        soup.title.string = new_title
    desc_tag = soup.find("meta", attrs={"name": "description"})
    if desc_tag:
        desc_tag["content"] = new_desc

    promo = soup.find("div", class_="promo-banner-footer")
    widget_soup = BeautifulSoup(widget_html, "html.parser")
    if promo:
        promo.insert_before(widget_soup)
    elif soup.find("main"):
        soup.find("main").append(widget_soup)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(str(soup))
    logging.info(f"✅ Виджет добавлен в {os.path.relpath(filepath, PROJECT_DIR)}")


if __name__ == "__main__":
    inject_widget(
        os.path.join(PROJECT_DIR, "calculator.html"),
        RU_WIDGET_HTML,
        "Крипто-калькуляторы: Binance Earn, Риск-менеджмент и Индекс страха и жадности — Crypto AI Hub",
        "Бесплатные онлайн крипто-калькуляторы: расчёт сложного процента Binance Earn, риск-менеджмента сделки и живой Индекс страха и жадности (Fear & Greed Index) с AI-подсказкой по DCA."
    )
    inject_widget(
        os.path.join(PROJECT_DIR, "en", "calculator.html"),
        EN_WIDGET_HTML,
        "Crypto Calculators: Binance Earn, Risk Management & Live Fear and Greed Index — Crypto AI Hub",
        "Free interactive crypto calculators: Binance Earn compound interest, position risk management, and Live Crypto Fear & Greed Index with AI DCA strategy hints."
    )
