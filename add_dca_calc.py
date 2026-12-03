import os
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

RU_DCA_HTML = """
<section class="calc-card" id="dca-breakeven-tool" style="background: #1e2026; border: 1px solid #2b3139; border-radius: 12px; padding: 28px; margin-top: 30px; box-shadow: 0 4px 20px rgba(0,0,0,0.25);">
    <div style="color: #00f2fe; font-size: 0.85rem; font-weight: bold; text-transform: uppercase; margin-bottom: 8px;">🧮 Усреднение позиции (DCA)</div>
    <h2 style="color: #fff; margin: 0 0 10px 0; font-size: 1.5rem;">4. Калькулятор усреднения цены (DCA) и точки безубыточности</h2>
    <p style="color: #b7bdc6; margin: 0 0 22px 0; font-size: 0.95rem; line-height: 1.6;">
        Рассчитайте реальную среднюю цену покупки монеты после нескольких докупок на просадках и точную цену продажи для выхода в ноль с учётом комиссии спотового рынка Binance (0.1% или 0.09% со скидкой по коду SHARA10).
    </p>

    <div id="dca-rows-container" style="display: flex; flex-direction: column; gap: 12px; margin-bottom: 16px;">
        <div class="dca-row" style="display: grid; grid-template-columns: 1fr 1fr auto; gap: 12px; align-items: end; background: #14161a; padding: 14px; border-radius: 8px; border: 1px solid #2b3139;">
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Покупка #1 — Цена монеты (USDT)</label>
                <input type="number" class="dca-price" value="65000" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Сумма покупки (USDT)</label>
                <input type="number" class="dca-amount" value="200" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <div style="width: 38px;"></div>
        </div>

        <div class="dca-row" style="display: grid; grid-template-columns: 1fr 1fr auto; gap: 12px; align-items: end; background: #14161a; padding: 14px; border-radius: 8px; border: 1px solid #2b3139;">
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Покупка #2 — Цена монеты (USDT)</label>
                <input type="number" class="dca-price" value="58000" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Сумма покупки (USDT)</label>
                <input type="number" class="dca-amount" value="300" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <button type="button" class="dca-remove-btn" title="Удалить" style="height: 42px; width: 38px; background: #2b3139; border: none; border-radius: 6px; color: #ea3943; font-weight: bold; cursor: pointer;">✕</button>
        </div>
    </div>

    <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px; margin-bottom: 22px;">
        <button type="button" id="dca-add-btn" style="background: transparent; border: 1px dashed #00f2fe; color: #00f2fe; padding: 10px 18px; border-radius: 6px; font-weight: 600; cursor: pointer;">+ Добавить ордер докупки</button>
        <div style="display: flex; align-items: center; gap: 10px;">
            <label for="dca-fee" style="color: #848e9c; font-size: 0.85rem;">Комиссия биржи (%):</label>
            <select id="dca-fee" style="padding: 8px 12px; background: #14161a; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 0.9rem;">
                <option value="0.09" selected>0.09% (Binance со скидкой SHARA10)</option>
                <option value="0.1">0.10% (Стандартная спотовая)</option>
                <option value="0.075">0.075% (Оплата комиссий в BNB)</option>
            </select>
        </div>
    </div>

    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; background: #14161a; border: 1px solid #2b3139; border-radius: 10px; padding: 20px;">
        <div>
            <div style="color: #848e9c; font-size: 0.8rem; margin-bottom: 4px;">Средняя цена входа:</div>
            <div id="dca-avg-price" style="color: #f3ba2f; font-size: 1.45rem; font-weight: 800;">$0.00</div>
        </div>
        <div>
            <div style="color: #848e9c; font-size: 0.8rem; margin-bottom: 4px;">Точка безубыточности (с комиссией):</div>
            <div id="dca-breakeven" style="color: #00f2fe; font-size: 1.45rem; font-weight: 800;">$0.00</div>
        </div>
        <div>
            <div style="color: #848e9c; font-size: 0.8rem; margin-bottom: 4px;">Всего вложено:</div>
            <div id="dca-total-usdt" style="color: #fff; font-size: 1.25rem; font-weight: 700;">0.00 USDT</div>
        </div>
        <div>
            <div style="color: #848e9c; font-size: 0.8rem; margin-bottom: 4px;">Итого монет на балансе:</div>
            <div id="dca-total-coins" style="color: #16c784; font-size: 1.25rem; font-weight: 700;">0.000000</div>
        </div>
    </div>
</section>

<script>
document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('dca-rows-container');
    const addBtn = document.getElementById('dca-add-btn');
    const feeSelect = document.getElementById('dca-fee');
    if (!container || !addBtn) return;

    const formatPrice = (val) => {
        if (!val || isNaN(val)) return '$0.00';
        return '$' + (val < 1 ? val.toFixed(6) : val.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
    };

    const recalcDCA = () => {
        let totalUsdt = 0;
        let totalCoins = 0;
        const feePct = parseFloat(feeSelect.value) / 100;

        container.querySelectorAll('.dca-row').forEach((row, idx) => {
            const lbl = row.querySelector('label');
            if (lbl) lbl.textContent = `Покупка #${idx + 1} — Цена монеты (USDT)`;
            const price = parseFloat(row.querySelector('.dca-price').value);
            const amount = parseFloat(row.querySelector('.dca-amount').value);
            if (price > 0 && amount > 0) {
                totalUsdt += amount;
                totalCoins += (amount * (1 - feePct)) / price;
            }
        });

        const avgPrice = totalCoins > 0 ? totalUsdt / totalCoins : 0;
        const breakevenPrice = totalCoins > 0 ? totalUsdt / (totalCoins * (1 - feePct)) : 0;

        document.getElementById('dca-avg-price').textContent = formatPrice(avgPrice);
        document.getElementById('dca-breakeven').textContent = formatPrice(breakevenPrice);
        document.getElementById('dca-total-usdt').textContent = totalUsdt.toFixed(2) + ' USDT';
        document.getElementById('dca-total-coins').textContent = totalCoins.toFixed(6);
    };

    addBtn.addEventListener('click', () => {
        const count = container.querySelectorAll('.dca-row').length + 1;
        const div = document.createElement('div');
        div.className = 'dca-row';
        div.style.cssText = 'display: grid; grid-template-columns: 1fr 1fr auto; gap: 12px; align-items: end; background: #14161a; padding: 14px; border-radius: 8px; border: 1px solid #2b3139;';
        div.innerHTML = `
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Покупка #${count} — Цена монеты (USDT)</label>
                <input type="number" class="dca-price" placeholder="50000" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Сумма покупки (USDT)</label>
                <input type="number" class="dca-amount" placeholder="250" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <button type="button" class="dca-remove-btn" title="Удалить" style="height: 42px; width: 38px; background: #2b3139; border: none; border-radius: 6px; color: #ea3943; font-weight: bold; cursor: pointer;">✕</button>
        `;
        container.appendChild(div);
        recalcDCA();
    });

    container.addEventListener('input', recalcDCA);
    container.addEventListener('click', (e) => {
        if (e.target.classList.contains('dca-remove-btn')) {
            e.target.closest('.dca-row').remove();
            recalcDCA();
        }
    });
    feeSelect.addEventListener('change', recalcDCA);
    recalcDCA();
});
</script>
"""

EN_DCA_HTML = """
<section class="calc-card" id="dca-breakeven-tool" style="background: #1e2026; border: 1px solid #2b3139; border-radius: 12px; padding: 28px; margin-top: 30px; box-shadow: 0 4px 20px rgba(0,0,0,0.25);">
    <div style="color: #00f2fe; font-size: 0.85rem; font-weight: bold; text-transform: uppercase; margin-bottom: 8px;">🧮 Position Averaging (DCA)</div>
    <h2 style="color: #fff; margin: 0 0 10px 0; font-size: 1.5rem;">4. Crypto DCA Average Price &amp; Break-Even Calculator</h2>
    <p style="color: #b7bdc6; margin: 0 0 22px 0; font-size: 0.95rem; line-height: 1.6;">
        Calculate your true average entry price across multiple buy orders and find the exact break-even exit price including Binance spot trading fees (0.10% standard or 0.09% with code SHARA10).
    </p>

    <div id="dca-rows-container" style="display: flex; flex-direction: column; gap: 12px; margin-bottom: 16px;">
        <div class="dca-row" style="display: grid; grid-template-columns: 1fr 1fr auto; gap: 12px; align-items: end; background: #14161a; padding: 14px; border-radius: 8px; border: 1px solid #2b3139;">
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Order #1 — Coin Price (USDT)</label>
                <input type="number" class="dca-price" value="65000" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Investment Amount (USDT)</label>
                <input type="number" class="dca-amount" value="200" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <div style="width: 38px;"></div>
        </div>

        <div class="dca-row" style="display: grid; grid-template-columns: 1fr 1fr auto; gap: 12px; align-items: end; background: #14161a; padding: 14px; border-radius: 8px; border: 1px solid #2b3139;">
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Order #2 — Coin Price (USDT)</label>
                <input type="number" class="dca-price" value="58000" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Investment Amount (USDT)</label>
                <input type="number" class="dca-amount" value="300" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <button type="button" class="dca-remove-btn" title="Remove" style="height: 42px; width: 38px; background: #2b3139; border: none; border-radius: 6px; color: #ea3943; font-weight: bold; cursor: pointer;">✕</button>
        </div>
    </div>

    <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px; margin-bottom: 22px;">
        <button type="button" id="dca-add-btn" style="background: transparent; border: 1px dashed #00f2fe; color: #00f2fe; padding: 10px 18px; border-radius: 6px; font-weight: 600; cursor: pointer;">+ Add Buy Order</button>
        <div style="display: flex; align-items: center; gap: 10px;">
            <label for="dca-fee" style="color: #848e9c; font-size: 0.85rem;">Exchange Fee (%):</label>
            <select id="dca-fee" style="padding: 8px 12px; background: #14161a; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 0.9rem;">
                <option value="0.09" selected>0.09% (Binance with SHARA10 Discount)</option>
                <option value="0.1">0.10% (Standard Spot Fee)</option>
                <option value="0.075">0.075% (BNB Fee Deduction)</option>
            </select>
        </div>
    </div>

    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; background: #14161a; border: 1px solid #2b3139; border-radius: 10px; padding: 20px;">
        <div>
            <div style="color: #848e9c; font-size: 0.8rem; margin-bottom: 4px;">Average Entry Price:</div>
            <div id="dca-avg-price" style="color: #f3ba2f; font-size: 1.45rem; font-weight: 800;">$0.00</div>
        </div>
        <div>
            <div style="color: #848e9c; font-size: 0.8rem; margin-bottom: 4px;">Break-Even Price (incl. fees):</div>
            <div id="dca-breakeven" style="color: #00f2fe; font-size: 1.45rem; font-weight: 800;">$0.00</div>
        </div>
        <div>
            <div style="color: #848e9c; font-size: 0.8rem; margin-bottom: 4px;">Total Invested:</div>
            <div id="dca-total-usdt" style="color: #fff; font-size: 1.25rem; font-weight: 700;">0.00 USDT</div>
        </div>
        <div>
            <div style="color: #848e9c; font-size: 0.8rem; margin-bottom: 4px;">Total Coins Held:</div>
            <div id="dca-total-coins" style="color: #16c784; font-size: 1.25rem; font-weight: 700;">0.000000</div>
        </div>
    </div>
</section>

<script>
document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('dca-rows-container');
    const addBtn = document.getElementById('dca-add-btn');
    const feeSelect = document.getElementById('dca-fee');
    if (!container || !addBtn) return;

    const formatPrice = (val) => {
        if (!val || isNaN(val)) return '$0.00';
        return '$' + (val < 1 ? val.toFixed(6) : val.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
    };

    const recalcDCA = () => {
        let totalUsdt = 0;
        let totalCoins = 0;
        const feePct = parseFloat(feeSelect.value) / 100;

        container.querySelectorAll('.dca-row').forEach((row, idx) => {
            const lbl = row.querySelector('label');
            if (lbl) lbl.textContent = `Order #${idx + 1} — Coin Price (USDT)`;
            const price = parseFloat(row.querySelector('.dca-price').value);
            const amount = parseFloat(row.querySelector('.dca-amount').value);
            if (price > 0 && amount > 0) {
                totalUsdt += amount;
                totalCoins += (amount * (1 - feePct)) / price;
            }
        });

        const avgPrice = totalCoins > 0 ? totalUsdt / totalCoins : 0;
        const breakevenPrice = totalCoins > 0 ? totalUsdt / (totalCoins * (1 - feePct)) : 0;

        document.getElementById('dca-avg-price').textContent = formatPrice(avgPrice);
        document.getElementById('dca-breakeven').textContent = formatPrice(breakevenPrice);
        document.getElementById('dca-total-usdt').textContent = totalUsdt.toFixed(2) + ' USDT';
        document.getElementById('dca-total-coins').textContent = totalCoins.toFixed(6);
    };

    addBtn.addEventListener('click', () => {
        const count = container.querySelectorAll('.dca-row').length + 1;
        const div = document.createElement('div');
        div.className = 'dca-row';
        div.style.cssText = 'display: grid; grid-template-columns: 1fr 1fr auto; gap: 12px; align-items: end; background: #14161a; padding: 14px; border-radius: 8px; border: 1px solid #2b3139;';
        div.innerHTML = `
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Order #${count} — Coin Price (USDT)</label>
                <input type="number" class="dca-price" placeholder="50000" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <div>
                <label style="display: block; color: #848e9c; font-size: 0.8rem; margin-bottom: 6px;">Investment Amount (USDT)</label>
                <input type="number" class="dca-amount" placeholder="250" step="any" min="0" style="width: 100%; padding: 10px; background: #1e2026; border: 1px solid #2b3139; border-radius: 6px; color: #fff; font-size: 1rem; box-sizing: border-box;">
            </div>
            <button type="button" class="dca-remove-btn" title="Remove" style="height: 42px; width: 38px; background: #2b3139; border: none; border-radius: 6px; color: #ea3943; font-weight: bold; cursor: pointer;">✕</button>
        `;
        container.appendChild(div);
        recalcDCA();
    });

    container.addEventListener('input', recalcDCA);
    container.addEventListener('click', (e) => {
        if (e.target.classList.contains('dca-remove-btn')) {
            e.target.closest('.dca-row').remove();
            recalcDCA();
        }
    });
    feeSelect.addEventListener('change', recalcDCA);
    recalcDCA();
});
</script>
"""


def inject_dca(filepath, html_block, new_title, new_desc):
    if not os.path.exists(filepath):
        logging.warning(f"⚠️ Файл не найден: {filepath}")
        return
    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    if soup.find(id="dca-breakeven-tool"):
        logging.info(f"ℹ️ Калькулятор DCA уже есть в {filepath}")
        return

    if soup.title:
        soup.title.string = new_title
    desc_tag = soup.find("meta", attrs={"name": "description"})
    if desc_tag:
        desc_tag["content"] = new_desc

    promo = soup.find("div", class_="promo-banner-footer")
    block_soup = BeautifulSoup(html_block, "html.parser")
    if promo:
        promo.insert_before(block_soup)
    elif soup.find("main"):
        soup.find("main").append(block_soup)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(str(soup))
    logging.info(f"✅ Калькулятор DCA добавлен в {os.path.relpath(filepath, PROJECT_DIR)}")


if __name__ == "__main__":
    inject_dca(
        os.path.join(PROJECT_DIR, "calculator.html"),
        RU_DCA_HTML,
        "Крипто-калькуляторы: Индекс страха и жадности, Binance Earn, Риск-менеджмент и Усреднение DCA — Crypto AI Hub",
        "Бесплатные онлайн крипто-калькуляторы: живой Индекс страха и жадности, сложный процент Binance Earn, риск-менеджмент сделки и калькулятор усреднения цены DCA и точки безубыточности."
    )
    inject_dca(
        os.path.join(PROJECT_DIR, "en", "calculator.html"),
        EN_DCA_HTML,
        "Crypto Calculators: Fear & Greed Index, Binance Earn, Risk Management & DCA Average Price — Crypto AI Hub",
        "Free interactive crypto calculators: Live Crypto Fear & Greed Index, Binance Earn compound interest, position risk management, and DCA average price & break-even calculator."
    )
