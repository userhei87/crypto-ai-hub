import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

GA_ID = "G-2Q1HZY6FQ5"
CLARITY_ID = "zkt9547qee"

ANALYTICS_SNIPPET = f"""    <!-- Google tag (gtag.js) -->
    <script async src="https://googletagmanager.com/gtag/js?id={GA_ID}"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());
      gtag('config', '{GA_ID}');
    </script>
    <!-- Microsoft Clarity -->
    <script type="text/javascript">
      (function(c,l,a,r,i,t,y){{
        c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
      }})(window, document, "clarity", "script", "{CLARITY_ID}");
    </script>
</head>"""


def inject_to_all_html():
    updated_count = 0
    for root, dirs, files in os.walk(PROJECT_DIR):
        # Пропускаем скрытые системные папки вроде .git
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for fname in sorted(files):
            if not fname.endswith(".html"):
                continue
            filepath = os.path.join(root, fname)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            # Защита от повторной вставки
            if GA_ID in content and CLARITY_ID in content:
                continue

            if "</head>" in content:
                new_content = content.replace("</head>", ANALYTICS_SNIPPET, 1)
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(new_content)
                updated_count += 1
                logging.info(f"✅ Аналитика добавлена: {os.path.relpath(filepath, PROJECT_DIR)}")

    logging.info(f"🎉 Готово! Обновлено HTML-файлов: {updated_count}")


if __name__ == "__main__":
    inject_to_all_html()
