import os
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

RU_BUILDER_HTML = """
<section id="ai-prompt-builder" style="background: #1e2026; border: 1px solid #2b3139; border-radius: 12px; padding: 28px; margin-bottom: 35px; box-shadow: 0 4px 20px rgba(0,0,0,0.25);">
    <div style="color: #00f2fe; font-size: 0.85rem; font-weight: bold; text-transform: uppercase; margin-bottom: 8px;">⚡ Интерактивный инструмент (Live)</div>
    <h2 style="color: #fff; margin: 0 0 10px 0; font-size: 1.55rem;">Конструктор AI-промптов для анализа крипторынка</h2>
    <p style="color: #b7bdc6; margin: 0 0 22px 0; font-size: 0.95rem; line-height: 1.6;">
        Выберите монету, таймфрейм и задачу — конструктор соберёт структурированный промпт для ChatGPT, Gemini или локальной модели Qwen (Ollama). Скопируйте его в 1 клик и вставьте свои данные с графиков Binance.
    </p>

    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; margin-bottom: 18px;">
        <div>
            <label for="pb-coin" style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">1. Монета / Тикер:</label>
            <input type="text" id="pb-coin" value="BTC/USDT" placeholder="Например: SOL/USDT" style="width: 100%; padding: 10px 12px; background: #14161a; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 0.95rem; box-sizing: border-box;">
        </div>
        <div>
            <label for="pb-tf" style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">2. Таймфрейм графика:</label>
            <select id="pb-tf" style="width: 100%; padding: 10px 12px; background: #14161a; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 0.95rem; box-sizing: border-box;">
                <option value="15m (скальпинг / внутри дня)">15m (внутри дня)</option>
                <option value="1H (краткосрочный тренд)">1H (краткосрочный)</option>
                <option value="4H (свинг-трейдинг)" selected>4H (свинг-трейдинг)</option>
                <option value="1D (среднесрочный / DCA)">1D (дневной график)</option>
            </select>
        </div>
        <div>
            <label for="pb-goal" style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">3. Задача для нейросети:</label>
            <select id="pb-goal" style="width: 100%; padding: 10px 12px; background: #14161a; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 0.95rem; box-sizing: border-box;">
                <option value="ta" selected>Поиск уровней, тренда и точек входа</option>
                <option value="dca">План безопасного усреднения (DCA)</option>
                <option value="whales">Анализ аномальных объёмов и китов</option>
                <option value="dyor">Глубокий аудит проекта (DYOR)</option>
            </select>
        </div>
        <div>
            <label for="pb-risk" style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">4. Профиль риска:</label>
            <select id="pb-risk" style="width: 100%; padding: 10px 12px; background: #14161a; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 0.95rem; box-sizing: border-box;">
                <option value="Консервативный (только спот, риск до 1% на сделку)" selected>Консервативный (Спот, риск 1%)</option>
                <option value="Сбалансированный (спот / низкое плечо до 3x, риск до 2%)">Сбалансированный (риск 2%)</option>
                <option value="Агрессивный (поиск импульсов с жёстким Stop-Loss)">Агрессивный (импульсный)</option>
            </select>
        </div>
    </div>

    <div style="background: #14161a; border: 1px solid #2b3139; border-radius: 8px; padding: 16px; margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <span style="color: #f3ba2f; font-size: 0.85rem; font-weight: 700;">Готовый системный промпт:</span>
            <button type="button" id="pb-copy-btn" style="background: #00f2fe; color: #0b0e11; border: none; padding: 8px 16px; border-radius: 6px; font-weight: 700; font-size: 0.85rem; cursor: pointer;">📋 Скопировать промпт</button>
        </div>
        <textarea id="pb-output" rows="7" readonly style="width: 100%; background: #0b0e11; border: 1px solid #2b3139; border-radius: 6px; color: #eaeaea; font-family: monospace; font-size: 0.9rem; line-height: 1.5; padding: 12px; resize: vertical; box-sizing: border-box;"></textarea>
    </div>
</section>

<script>
document.addEventListener('DOMContentLoaded', () => {
    const coinEl = document.getElementById('pb-coin');
    const tfEl = document.getElementById('pb-tf');
    const goalEl = document.getElementById('pb-goal');
    const riskEl = document.getElementById('pb-risk');
    const outEl = document.getElementById('pb-output');
    const copyBtn = document.getElementById('pb-copy-btn');
    if (!coinEl || !outEl || !copyBtn) return;

    const templates = {
        ta: (c, tf, r) => `Выступи в роли старшего криптоаналитика. Проанализируй торговую пару ${c} на таймфрейме ${tf}.\nПрофиль риска: ${r}.\n\nЗадача:\n1. Определи текущий тренд, ключевые зоны поддержки и сопротивления.\n2. Оцени, есть ли подтверждение движения по объёмам или дивергенция индикаторов.\n3. Предложи 2 сценария (базовый и альтернативный) с конкретными уровнями входа, Stop-Loss и Take-Profit.\n4. Укажи главные риски отмены сценария. Без воды и общих фраз.\n\nМои текущие данные с графика Binance:\n[Вставьте сюда текущую цену, уровни или скриншот графика]`,
        dca: (c, tf, r) => `Выступи в роли риск-менеджера криптопортфеля. Составь пошаговый план усреднения позиции (DCA) для актива ${c} с опорой на таймфрейм ${tf}.\nПрофиль риска: ${r}.\n\nЗадача:\n1. Разбей выделенный депозит на 3–4 лимитных ордера лесенкой от сильных зон спроса.\n2. Рассчитай вес каждого шага (например, 20% / 30% / 50%) для снижения средней цены входа.\n3. Определи зону отмены идеи, где докупки нужно остановить.\n\nМои вводные (сумма депозита и текущая цена входа):\n[Укажите бюджет в USDT и текущую цену]`,
        whales: (c, tf, r) => `Выступи в роли специалиста по анализу рыночной микроструктуры и объёмов. Оцени активность крупных игроков по монете ${c} на таймфрейме ${tf}.\nПрофиль риска: ${r}.\n\nЗадача:\n1. Определи, указывают ли последние всплески объёма на скрытый набор позиции (аккумуляцию) или на распределение перед сливом.\n2. Проверь признаки ложного пробоя и выноса стопов за ключевыми уровнями.\n3. Дай чёткий вердикт: стоит ли ждать ретеста или пропускать движение.\n\nДанные по объёмам и стакану с Binance:\n[Вставьте данные об объёмах за 24ч или скриншот]`,
        dyor: (c, tf, r) => `Выступи в роли независимого Web3-аудитора. Проведи жёсткий фундаментальный аудит (DYOR) криптопроекта ${c} перед покупкой.\nПрофиль риска: ${r}.\n\nЗадача:\n1. Оцени токеномику: долю команды и фондов, ближайшие разлоки (vesting) и инфляционное давление.\n2. Назови 3 главных «красных флага» и скрытых риска проекта.\n3. Сравни реальную полезность токена с конкурентами в секторе.\n4. Вынеси итоговую оценку привлекательности для спотового портфеля.\n\nИнформация о проекте:\n[Вставьте описание токеномики или выжимку из Whitepaper]`
    };

    const updatePrompt = () => {
        const coin = (coinEl.value || 'BTC/USDT').trim().toUpperCase();
        const tf = tfEl.value;
        const goal = goalEl.value;
        const risk = riskEl.value;
        outEl.value = templates[goal](coin, tf, risk);
    };

    [coinEl, tfEl, goalEl, riskEl].forEach(el => {
        el.addEventListener('input', updatePrompt);
        el.addEventListener('change', updatePrompt);
    });

    copyBtn.addEventListener('click', async () => {
        try {
            await navigator.clipboard.writeText(outEl.value);
        } catch (err) {
            outEl.select();
            document.execCommand('copy');
        }
        const orig = copyBtn.textContent;
        copyBtn.textContent = '✅ Скопировано!';
        copyBtn.style.background = '#16c784';
        setTimeout(() => {
            copyBtn.textContent = orig;
            copyBtn.style.background = '#00f2fe';
        }, 1800);
    });

    updatePrompt();
});
</script>
"""
EN_BUILDER_HTML = """
<section id="ai-prompt-builder" style="background: #1e2026; border: 1px solid #2b3139; border-radius: 12px; padding: 28px; margin-bottom: 35px; box-shadow: 0 4px 20px rgba(0,0,0,0.25);">
    <div style="color: #00f2fe; font-size: 0.85rem; font-weight: bold; text-transform: uppercase; margin-bottom: 8px;">⚡ Interactive Tool (Live)</div>
    <h2 style="color: #fff; margin: 0 0 10px 0; font-size: 1.55rem;">AI Prompt Builder for Crypto Market Analysis</h2>
    <p style="color: #b7bdc6; margin: 0 0 22px 0; font-size: 0.95rem; line-height: 1.6;">
        Select a coin, timeframe, and analysis goal—the builder instantly assembles a structured system prompt for ChatGPT, Gemini, or local Qwen (Ollama). Copy in 1 click and paste your Binance chart data.
    </p>

    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; margin-bottom: 18px;">
        <div>
            <label for="pb-coin" style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">1. Coin / Ticker:</label>
            <input type="text" id="pb-coin" value="BTC/USDT" placeholder="e.g. SOL/USDT" style="width: 100%; padding: 10px 12px; background: #14161a; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 0.95rem; box-sizing: border-box;">
        </div>
        <div>
            <label for="pb-tf" style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">2. Chart Timeframe:</label>
            <select id="pb-tf" style="width: 100%; padding: 10px 12px; background: #14161a; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 0.95rem; box-sizing: border-box;">
                <option value="15m (intraday / scalping)">15m (Intraday)</option>
                <option value="1H (short-term trend)">1H (Short-term)</option>
                <option value="4H (swing trading)" selected>4H (Swing Trading)</option>
                <option value="1D (mid-term / DCA)">1D (Daily Chart)</option>
            </select>
        </div>
        <div>
            <label for="pb-goal" style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">3. AI Analysis Goal:</label>
            <select id="pb-goal" style="width: 100%; padding: 10px 12px; background: #14161a; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 0.95rem; box-sizing: border-box;">
                <option value="ta" selected>Key Levels, Trend &amp; Entry Zones</option>
                <option value="dca">Safe Dollar-Cost Averaging (DCA) Plan</option>
                <option value="whales">Abnormal Volume &amp; Whale Activity Audit</option>
                <option value="dyor">Deep Fundamental Project Audit (DYOR)</option>
            </select>
        </div>
        <div>
            <label for="pb-risk" style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">4. Risk Profile:</label>
            <select id="pb-risk" style="width: 100%; padding: 10px 12px; background: #14161a; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 0.95rem; box-sizing: border-box;">
                <option value="Conservative (Spot only, max 1% risk per trade)" selected>Conservative (Spot, 1% Risk)</option>
                <option value="Balanced (Spot / low leverage up to 3x, max 2% risk)">Balanced (2% Risk)</option>
                <option value="Aggressive (momentum setups with strict Stop-Loss)">Aggressive (Momentum)</option>
            </select>
        </div>
    </div>

    <div style="background: #14161a; border: 1px solid #2b3139; border-radius: 8px; padding: 16px; margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <span style="color: #f3ba2f; font-size: 0.85rem; font-weight: 700;">Generated System Prompt:</span>
            <button type="button" id="pb-copy-btn" style="background: #00f2fe; color: #0b0e11; border: none; padding: 8px 16px; border-radius: 6px; font-weight: 700; font-size: 0.85rem; cursor: pointer;">📋 Copy Prompt</button>
        </div>
        <textarea id="pb-output" rows="7" readonly style="width: 100%; background: #0b0e11; border: 1px solid #2b3139; border-radius: 6px; color: #eaeaea; font-family: monospace; font-size: 0.9rem; line-height: 1.5; padding: 12px; resize: vertical; box-sizing: border-box;"></textarea>
    </div>
</section>

<script>
document.addEventListener('DOMContentLoaded', () => {
    const coinEl = document.getElementById('pb-coin');
    const tfEl = document.getElementById('pb-tf');
    const goalEl = document.getElementById('pb-goal');
    const riskEl = document.getElementById('pb-risk');
    const outEl = document.getElementById('pb-output');
    const copyBtn = document.getElementById('pb-copy-btn');
    if (!coinEl || !outEl || !copyBtn) return;

    const templates = {
        ta: (c, tf, r) => `Act as a senior crypto market analyst. Analyze the trading pair ${c} on the ${tf} timeframe.\nRisk Profile: ${r}.\n\nTasks:\n1. Identify the primary trend, key support zones, and resistance levels.\n2. Evaluate whether volume confirms the move or if indicators show divergence.\n3. Propose 2 scenarios (primary and alternative) with clear entry zones, Stop-Loss, and Take-Profit targets.\n4. List key invalidation risks. Be concise and avoid generic fluff.\n\nMy current Binance chart data:\n[Paste current price, key levels, or chart screenshot here]`,
        dca: (c, tf, r) => `Act as a crypto portfolio risk manager. Build a step-by-step Dollar-Cost Averaging (DCA) accumulation plan for ${c} based on the ${tf} timeframe.\nRisk Profile: ${r}.\n\nTasks:\n1. Split the allocated capital into 3–4 laddered limit orders near high-probability demand zones.\n2. Assign tranche weights (e.g., 20% / 30% / 50%) to optimize the average entry price.\n3. Define a clear invalidation level where further DCA buys should be paused.\n\nMy inputs (total budget and current entry price):\n[Insert USDT budget and current price]`,
        whales: (c, tf, r) => `Act as a market microstructure and volume specialist. Evaluate institutional and whale activity for ${c} on the ${tf} timeframe.\nRisk Profile: ${r}.\n\nTasks:\n1. Determine whether recent volume spikes indicate stealth accumulation or distribution before a drop.\n2. Check for signs of liquidity sweeps or fakeouts above/below key levels.\n3. Give a clear verdict: wait for a retest or skip the setup.\n\nBinance volume and order book data:\n[Paste 24h volume metrics or order book snapshot]`,
        dyor: (c, tf, r) => `Act as an independent Web3 security and fundamental auditor. Conduct a strict DYOR audit of the crypto project ${c} before purchase.\nRisk Profile: ${r}.\n\nTasks:\n1. Evaluate tokenomics: team/VC allocation, upcoming vesting unlocks, and inflation pressure.\n2. Highlight the top 3 red flags and hidden risks.\n3. Compare real token utility against direct sector competitors.\n4. Provide an overall spot-portfolio suitability score.\n\nProject details:\n[Paste tokenomics summary or Whitepaper excerpt]`
    };

    const updatePrompt = () => {
        const coin = (coinEl.value || 'BTC/USDT').trim().toUpperCase();
        const tf = tfEl.value;
        const goal = goalEl.value;
        const risk = riskEl.value;
        outEl.value = templates[goal](coin, tf, risk);
    };

    [coinEl, tfEl, goalEl, riskEl].forEach(el => {
        el.addEventListener('input', updatePrompt);
        el.addEventListener('change', updatePrompt);
    });

    copyBtn.addEventListener('click', async () => {
        try {
            await navigator.clipboard.writeText(outEl.value);
        } catch (err) {
            outEl.select();
            document.execCommand('copy');
        }
        const orig = copyBtn.textContent;
        copyBtn.textContent = '✅ Copied!';
        copyBtn.style.background = '#16c784';
        setTimeout(() => {
            copyBtn.textContent = orig;
            copyBtn.style.background = '#00f2fe';
        }, 1800);
    });

    updatePrompt();
});
</script>
"""
def inject_builder(filepath, html_block, new_title, new_desc):
    if not os.path.exists(filepath):
        logging.warning(f"⚠️ Файл не найден: {filepath}")
        return
    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    if soup.find(id="ai-prompt-builder"):
        logging.info(f"ℹ️ Конструктор промптов уже есть в {filepath}")
        return

    if soup.title:
        soup.title.string = new_title
    desc_tag = soup.find("meta", attrs={"name": "description"})
    if desc_tag:
        desc_tag["content"] = new_desc

    main_tag = soup.find("main")
    first_h2 = next((h for h in main_tag.find_all("h2") if h.get_text(strip=True).startswith("1.")), None) if main_tag else None
    block_soup = BeautifulSoup(html_block, "html.parser")

    if first_h2:
        # Поднимаемся до карточки первого промпта и вставляем конструктор строго перед ней
        target = first_h2.parent if first_h2.parent and first_h2.parent.name in ("div", "section", "article") else first_h2
        target.insert_before(block_soup)
    elif main_tag:
        main_tag.append(block_soup)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(str(soup))
    logging.info(f"✅ Конструктор AI-промптов добавлен в {os.path.relpath(filepath, PROJECT_DIR)}")

if __name__ == "__main__":
    inject_builder(
        os.path.join(PROJECT_DIR, "prompts.html"),
        RU_BUILDER_HTML,
        "Конструктор и Библиотека ИИ-промптов для криптотрейдинга — Crypto AI Hub",
        "Интерактивный конструктор и библиотека готовых системных промптов для ChatGPT, Gemini и локальной Ollama (Qwen): технический анализ, DCA, поиск китов и аудит альткоинов."
    )
    inject_builder(
        os.path.join(PROJECT_DIR, "en", "prompts.html"),
        EN_BUILDER_HTML,
        "AI Prompt Builder & Library for Crypto Trading — Crypto AI Hub",
        "Interactive AI Prompt Builder and ready-to-use system templates for ChatGPT, Gemini, and local Ollama (Qwen): technical analysis, DCA plans, whale tracking, and DYOR."
    )
