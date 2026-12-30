# Browser converter · Веб-конвертер

[English](https://aleksandrgapeev824.github.io/splan2dxf/) · [Русский](https://aleksandrgapeev824.github.io/splan2dxf/ru/) · [Deutsch](https://aleksandrgapeev824.github.io/splan2dxf/de/)

[Automated Chromium checks / Проверки в Chromium](../verification/README.md#browser)

## English

The site also builds `DXFCheck.html`. Run `python verification/offline_check.py build/pages/DXFCheck.html` to test two-file comparison without a network.

`python3 site/build.py --offline dist/SPlanViewer.html` builds just the portable viewer. The normal site build and the Windows package also include it. It embeds the same WebAssembly, worker and demo files. No HTTP server is required to open this file. Check it via `file://` with networking disabled. The Node smoke test verifies the embedded binaries and script/style hashes.

From the project root, use Go 1.25.5, Python 3.12 and Node 24. No package installation is needed.

~~~sh
python3 site/build.py
node site/smoke.mjs
node site/ui-test.mjs
python3 -m http.server 8000 --bind 127.0.0.1 --directory build/pages
~~~

Open [localhost](http://127.0.0.1:8000/), try the sample, download the DXF and open it in your CAD editor. Check one invalid file, a second run and the language links. The smoke test checks the rendered metadata, demo entities, multi-sheet archive and rejection paths. Regenerate the sharing image with `inkscape site/social.svg --export-filename=site/social.png`.

The page uses a fresh Web Worker for each drawing. It downloads the Go runtime and WebAssembly on demand. The example buttons and the fixed #demo and #sheets links load bundled examples. The app has no upload endpoint or analytics. GitHub Pages serves the static files. The browser processes one file up to 16 MiB and 100 sheets, with separate 32 MiB budgets for estimated decoded data and output. Additional complexity checks apply. A ZIP contains numbered sheets and their BMP assets.

The `#compare` link opens two sheets from the bundled example. `diff.js` matches only the SVG vocabulary from [preview.go](../internal/converter/preview.go). Update both when adding a preview primitive. `compare.js` handles the second file and the review report. `folder.js` keeps a filtered list of user-selected files in the current tab. No file path can be passed through a URL.

Use `view.py` for the viewer and `pdf_text.py` for the print guide. Both use `view-shell.html`. Open `/splan-to-pdf/#a4` to test the print dialog and check the 102 mm spacing in the example. The viewer opens a local SVG built from the emitted DXF entities. It supports named sheets, project-wide search, zoom, measurements and printing selected sheets. The overlay never enters the SVG or PDF. For a manual check, visit /spl8-viewer/, run the sample, search for 330, zoom, reset and download the SVG. The downloaded sheet must not include the search highlight. Rebuild the viewer card with `inkscape site/viewer-card.svg -o site/viewer-card.png`.

Use translations.py for the converter and guides.py for the export guides. Detailed diagnostics use the Go messages in [locale.go](../internal/converter/locale.go). German uses English diagnostics. The build copies an explicit allowlist to build/pages. On the main repository, the deployment workflow compares the three converter pages, three viewer pages and three export guides with their previous public versions. After a successful deployment it can notify [IndexNow](https://www.indexnow.org/documentation) about changed URLs only. The verification key is public and scoped to the project path. Preview builds do not submit URLs.

## Русский

При сборке сайта создаётся и `DXFCheck.html`. Команда `python verification/offline_check.py build/pages/DXFCheck.html` проверяет сравнение двух файлов без интернета.

Ссылка `#compare` сравнивает два листа встроенного примера. Модуль `diff.js` понимает только SVG из [preview.go](../internal/converter/preview.go). При добавлении нового графического объекта обновите оба файла. За вторую схему и отчёт отвечает `compare.js`. Список файлов из выбранной пользователем папки хранится в текущей вкладке в `folder.js`. Передать путь к локальному файлу через URL нельзя.

`python3 site/build.py --offline dist/SPlanViewer.html` собирает автономный просмотрщик. Этот же файл входит в обычную сборку сайта и в архив Windows. Внутри находятся WebAssembly, обработчик и примеры. Откройте файл через `file://` без сети и веб-сервера. Тест Node сверяет встроенные данные и контрольные суммы сценария и стилей.

Запустите команды выше из корня проекта с Go 1.25.5, Python 3.12 и Node 24. На [локальном сайте](http://127.0.0.1:8000/ru/) проверьте пример, скачивание DXF, ошибочный файл, повторную конвертацию и переключение языка. Автотест сверяет метаданные страниц, объекты DXF, архив двух листов и обработку ошибок.

Модуль WebAssembly загружается при первом запуске. Для каждой схемы создаётся отдельный обработчик в браузере. На сервере размещены статические файлы. У конвертера нет функции отправки схем и встроенной аналитики. Лимиты для одного файла составляют 16 МиБ и 100 листов. Для оценки распакованных данных и размера результата действуют отдельные ограничения по 32 МиБ. Есть дополнительная проверка сложности листа. Несколько листов и связанные BMP упаковываются в ZIP.

Инструкция по печати находится в `pdf_text.py`. Откройте `/ru/splan-v-pdf/#a4` и проверьте расстояние между XT1 и XT2 в PDF. При масштабе 1:1 оно составляет 102 мм, на А4 с полями 5 мм получится около 97,14 мм.

Откройте /ru/otkryt-spl8/ и запустите пример. Найдите 330, увеличьте масштаб, верните весь лист и скачайте SVG. Подсветка не должна попадать в файл. Тексты просмотрщика хранятся в view.py. Ссылка с #sheets открывает три варианта. Для печати всех листов введите *. Поиск и линейка не должны попадать в PDF.

Тексты конвертера хранятся в translations.py, руководств в guides.py, диагностики в [locale.go](../internal/converter/locale.go). На немецкой странице технические сообщения выводятся по-английски. В публикацию попадают только файлы из списка в build.py. После публикации основной ветки IndexNow получает адреса только новых и изменённых страниц.

## Google Search Console

The [URL-prefix property](https://search.google.com/search-console/welcome) for this site is https://aleksandrgapeev824.github.io/splan2dxf/ including the trailing slash. Choose the [HTML tag](https://support.google.com/webmasters/answer/9008080) for your own property. In [Actions variables](https://github.com/aleksandrgapeev824/splan2dxf/settings/variables/actions), set GOOGLE_SITE_VERIFICATION to just its public content value. Run the [Pages workflow](https://github.com/aleksandrgapeev824/splan2dxf/actions/workflows/pages.yml) on main and check the project homepage before clicking Verify. Keep the variable set. Submit the [sitemap](https://aleksandrgapeev824.github.io/splan2dxf/sitemap.xml) in Search Console. IndexNow runs separately.

Для [Google Search Console](https://search.google.com/search-console/welcome) выберите ресурс с префиксом URL https://aleksandrgapeev824.github.io/splan2dxf/ с завершающим слешем. Из своего HTML-тега скопируйте только открытое значение content в [переменную репозитория](https://github.com/aleksandrgapeev824/splan2dxf/settings/variables/actions) GOOGLE_SITE_VERIFICATION. Запустите [публикацию Pages](https://github.com/aleksandrgapeev824/splan2dxf/actions/workflows/pages.yml) из main. После появления тега на главной странице подтвердите права и отправьте [карту сайта](https://aleksandrgapeev824.github.io/splan2dxf/sitemap.xml). Сохраните переменную для повторных проверок. Уведомление IndexNow не заменяет подтверждение в Google.
