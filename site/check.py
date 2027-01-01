"""Labels and troubleshooting notes for the DXF inventory in the web guide."""

from html import escape


SAMPLES = {
    "demo": ("try-dxf", 26, 8, 3, "+5 В – GND", 34),
    "indicator": ("try-indicator", 162, 66, 11, "XT1 – XT2", 102),
}


def sample_buttons(text):
    # Only the bundled drawings have known counts and reference distances.
    buttons = []
    for name, (button, model, labels, groups, terminals, mm) in SAMPLES.items():
        expected = text["expected"].format(model=model, text=labels, groups=groups)
        manual = text["measure_in_cad"].format(terminals=terminals, mm=mm)
        filename, _, detail = text["sample_" + name].partition(" · ")
        buttons.append(
            f'<button type="button" id="{button}" aria-pressed="false" data-sample="{name}" '
            f'data-model="{model}" data-text="{labels}" data-groups="{groups}" '
            f'data-expected="{escape(expected)}" data-manual="{escape(manual)}">'
            f'<span id="{name}">{escape(filename)}</span> <small>{escape(detail)}</small></button>'
        )
    return (f'<div id="dxf-samples" role="group" aria-label="{escape(text["samples"])}" '
            f'data-ok="{escape(text["counts_ok"])}" data-mismatch="{escape(text["counts_mismatch"])}" '
            f'data-unit-mismatch="{escape(text["unit_mismatch"])}">'
            + "".join(buttons) + "</div>")


CHECK = {
    "ru": dict(
        samples="Примеры DXF", sample_demo="demo.dxf · 34 мм", sample_indicator="indicator.dxf · А4 · 102 мм",
        expected="По эталону объектов модели — {model}, надписей — {text}, групп — {groups}. Единицы вставки — мм.",
        measure_in_cad="В САПР проверьте расстояние между центрами клемм {terminals}. Должно быть {mm} мм.",
        counts_ok="Количество объектов и единицы вставки в исходнике совпали с эталоном.",
        counts_mismatch="В исходнике есть расхождения с образцом.",
        unit_mismatch="Количество объектов совпало, но в исходнике не указаны миллиметры.",
        inspect_link="Проверить готовый DXF", challenge="Что сохранилось в DXF?",
        inspect_help="Выберите текстовый DXF и сравните его с копией из САПР. Файлы остаются на устройстве.",
        compare_dxf="Сравнить с копией", new_original="Сменить исходник",
        type_changes="Изменения по типам объектов",
        dxf_changed="Слева исходник, справа копия. Замечания относятся к копии.",
        dxf_same="Счётчики по проверенным типам совпадают. Выше указано, что удалось сопоставить.",
        wipeouts="В файле есть маски WIPEOUT. Если линии просвечивают сквозь обозначения, откройте исходный DXF в другой САПР перед сохранением.",
        local_file="Выбрать DXF",
        model="Объекты модели", text_count="TEXT и MTEXT", hatch="Заливки HATCH",
        mask="Маски WIPEOUT", solid="Фигуры SOLID", inserts="Блоки INSERT", copy_stats="Скопировать сводку", copied_stats="Скопировано",
        groups="Группы GROUP", images="Ссылки IMAGE", units="Единицы вставки",
        no_labels="Отдельных TEXT и MTEXT нет. Если надписи превратились в линии, попробуйте заново преобразовать исходную схему без SVG.",
        blocks="Есть вставки блоков. Проверьте текст и атрибуты внутри блоков отдельно.",
        rasters="Есть ссылки на изображения. Для экспорта из splan2dxf держите BMP рядом с DXF.",
        unit_warning="Проверьте единицы чертежа. Перед масштабированием измерьте известный отрезок.",
        scope_note="Учтены объекты модели вне блоков и все записи GROUP. Листы печати исключены. Геометрию проверьте в САПР.",
        insights="Почему в просмотрщике пропала заливка?",
        proof="В demo.dxf есть 26 объектов модели, в том числе две заливки HATCH. Библиотека dxf-parser 1.1.2 прочитала только 24 объекта. Обе заливки видны в данных ezdxf и autocad-dxf. Если объекты есть в файле, проверьте видимость слоёв и откройте оригинал во второй САПР.",
        units_tip="Если вместо 34 мм получилось 863,6 мм, проверьте, не приняла ли САПР миллиметры за дюймы. При расхождении в 1000 раз проверьте метры и миллиметры. Перед повторным сохранением сделайте копию.",
        cutting="Для резки по контуру отдельно проверьте замкнутость, дубли линий и размеры в модели. Конвертер не строит траектории станка.",
        readers="Результаты проверки DXF", support7="Ответ о sPlan 7", support8="Ответ о sPlan 8",
        errors=dict(content=dict(pairs="Сопоставлено", changes="Изменено", mm="мм", moved="Максимальный сдвиг",
            char="Первое отличие на позиции", height="Высота", angle="Поворот", align="Изменилось выравнивание.",
            first="Показаны первые 12 изменений.", unmatched="Без однозначной пары, исходник → копия",
            skipped="Вне проверки содержимого, исходник → копия",
            openPath="открыта", closedPath="замкнута", vertices="Вершин",
            junction="Точка соединения", fill="Контур заливки", centreShift="Сдвиг центра", radius="Радиус",
            scope="В плоскости XY сравниваем TEXT, LINE, CIRCLE, прямые LWPOLYLINE без ширины и вершины SOLID. Для круглых точек HATCH из двух полуокружностей на SP_DOT сверяем центр и радиус. На SP_FILL сверяем один замкнутый контур HATCH из 3–128 прямых отрезков. Цвет не сравниваем. Пропускаем невидимые объекты и слой SP_HIDDEN. Другие заливки, дуги, шрифты, блоки и печать проверьте в САПР.",
            units="Сравнение координат и текста пропущено. Укажите одинаковые единицы в обоих DXF.",
            limit="Слишком много данных для сравнения содержимого. Доступны только счётчики."),
            showing="Показаны данные исходного файла", large="Файл больше 32 МиБ. Проверьте его в настольной САПР.", busy="Читаем DXF…",
                    invalid="Структура DXF не распознана. Проверьте, что файл скачан целиком и распакован.",
                    binary="Нужен текстовый DXF. Сохраните копию в формате ASCII DXF.",
                    extension="Выберите .dxf. Если скачан ZIP, сначала распакуйте его.",
                    unknown="Не заданы", failed="Не удалось прочитать файл. Повторите попытку в современном браузере."),
    ),
    "en": dict(
        samples="DXF examples", sample_demo="demo.dxf · 34 mm", sample_indicator="indicator.dxf · A4 · 102 mm",
        expected="Expect {model} model entities, {text} labels and {groups} groups, with insertion units set to mm.",
        measure_in_cad="In CAD, measure between terminal centres {terminals}. The target is {mm} mm.",
        counts_ok="The original matches the reference counts and insertion units.",
        counts_mismatch="The original differs from the reference.",
        unit_mismatch="The counts match, but the original does not specify millimetres as the insertion units.",
        inspect_link="Check a DXF file", challenge="What survived the DXF export?",
        inspect_help="Choose the original text DXF, then the copy saved by your CAD program. Both files stay on your device.",
        compare_dxf="Compare with a copy", new_original="Change original",
        type_changes="Changes by entity type",
        dxf_changed="Original on the left, copy on the right. Notes refer to the copy.",
        dxf_same="Counts for the checked types match. See coverage above.",
        wipeouts="This file uses WIPEOUT masks. If lines show through symbols, check the original DXF in another CAD application before saving.",
        local_file="Choose DXF",
        model="Model entities", text_count="TEXT and MTEXT", hatch="HATCH fills",
        mask="WIPEOUT masks", solid="SOLID entities", inserts="INSERT blocks", copy_stats="Copy counts", copied_stats="Copied",
        groups="GROUP records", images="IMAGE references", units="Insertion units",
        no_labels="No standalone TEXT or MTEXT. If labels turned into outlines, try converting the original schematic directly without SVG.",
        blocks="Block references found. Check labels and attributes in the blocks separately.",
        rasters="This drawing references images. Keep the BMP files from splan2dxf next to the DXF.",
        unit_warning="Millimetres are unspecified or another unit is set. Measure a known distance before rescaling.",
        scope_note="Counts top-level model entities and GROUP records in the whole file. Excludes block contents and paper-space entities. Check geometry in a CAD program.",
        insights="Why is a fill missing in my viewer?",
        proof="Our demo.dxf contains 26 model entities including two HATCH fills. The dxf-parser 1.1.2 library returned only 24 entities. Both ezdxf and autocad-dxf found the two fills. If records are present, check layer visibility and open the original in another CAD viewer.",
        units_tip="If 34 mm becomes 863.6 mm, check whether the importer treated millimetres as inches. A factor of 1,000 suggests metres versus millimetres. Save a copy before editing.",
        cutting="For cutting, check for open contours, duplicate lines and incorrect dimensions in model space. This converter does not generate toolpaths.",
        readers="DXF reader tests", support7="sPlan 7 support reply", support8="sPlan 8 support reply",
        errors=dict(content=dict(pairs="Matched", changes="Changed", mm="mm", moved="Maximum shift",
            char="First difference at character", height="Height", angle="Rotation", align="Alignment changed.",
            first="Showing the first 12 changes.", unmatched="Unmatched, original → copy",
            skipped="Outside content check, original → copy",
            openPath="open", closedPath="closed", vertices="Vertices",
            junction="Junction dot", fill="Fill boundary", centreShift="Centre shift", radius="Radius",
            scope="Checks flat TEXT, LINE, CIRCLE, straight zero-width LWPOLYLINE paths and SOLID vertices. For HATCH dots made of two semicircles on SP_DOT, checks centre and radius. On SP_FILL, checks a single closed HATCH boundary of 3–128 straight segments. Colour is not checked. Skips SP_HIDDEN and invisible objects. Check other fills, curves, fonts, blocks and print layout in CAD.",
            units="Text and coordinates skipped. Set the same units in both DXFs.",
            limit="Content comparison limit reached. Only counts are available."),
            showing="Showing the original file", large="Over 32 MiB. Check this file in a desktop CAD application.", busy="Reading DXF…",
                    invalid="Unrecognised DXF structure. Check that the download is complete and extracted.",
                    binary="Text DXF required. Save a copy as ASCII DXF.",
                    extension="Choose a .dxf file. Extract ZIP archives first.",
                    unknown="Unset", failed="Could not read the file. Retry in a current browser."),
    ),
    "de": dict(
        samples="DXF-Beispiele", sample_demo="demo.dxf · 34 mm", sample_indicator="indicator.dxf · A4 · 102 mm",
        expected="Erwartet werden {model} Modellobjekte, {text} Texte und {groups} Gruppen mit Millimeter als Einfügeeinheit.",
        measure_in_cad="Messen Sie im CAD-Programm den Abstand zwischen den Klemmenmitten {terminals}. Sollwert {mm} mm.",
        counts_ok="Objektzahlen und Einfügeeinheit im Original stimmen mit der Vorlage überein.",
        counts_mismatch="Die Werte im Original weichen vom Soll ab.",
        unit_mismatch="Die Objektzahlen stimmen, aber im Original ist die Einfügeeinheit nicht auf Millimeter eingestellt.",
        inspect_link="DXF-Datei prüfen", challenge="Was ist in der DXF-Datei enthalten?",
        inspect_help="Wählen Sie das Original und die CAD-Kopie im Text-DXF-Format aus. Beide Dateien bleiben auf Ihrem Gerät.",
        compare_dxf="Mit Kopie vergleichen", new_original="Original wechseln",
        type_changes="Änderungen nach Objekttyp",
        dxf_changed="Links das Original, rechts die Kopie. Hinweise beziehen sich auf die Kopie.",
        dxf_same="Die Anzahlen je geprüftem Objekttyp stimmen überein. Umfang der Prüfung siehe oben.",
        wipeouts="Die Datei enthält WIPEOUT-Masken. Scheinen Linien durch Symbole, prüfen Sie die ursprüngliche DXF vor dem Speichern in einem anderen CAD-Programm.",
        local_file="DXF auswählen",
        model="Modellobjekte", text_count="TEXT und MTEXT", hatch="HATCH-Füllungen",
        mask="WIPEOUT-Masken", solid="SOLID-Objekte", inserts="INSERT-Blöcke", copy_stats="Anzahlen kopieren", copied_stats="Kopiert",
        groups="GROUP-Einträge", images="IMAGE-Verweise", units="Einfügeeinheit",
        no_labels="Keine eigenständigen TEXT- oder MTEXT-Objekte. Falls Texte als Linien vorliegen, wandeln Sie die Originaldatei direkt ohne SVG um.",
        blocks="Blockreferenzen vorhanden. Prüfen Sie Texte und Attribute in den Blöcken separat.",
        rasters="Die Zeichnung verweist auf Bilder. Lassen Sie die BMP-Dateien aus splan2dxf neben der DXF-Datei.",
        unit_warning="Millimeter sind nicht angegeben. Messen Sie vor dem Skalieren eine bekannte Strecke nach.",
        scope_note="Gezählt werden Modellobjekte und alle GROUP-Einträge. Blockinhalte und Papierbereich bleiben außen vor. Prüfen Sie die Geometrie im CAD-Programm.",
        insights="Warum fehlt eine Füllung im Viewer?",
        proof="Die Datei demo.dxf enthält 26 Modellobjekte, darunter zwei HATCH-Füllungen. Die Bibliothek dxf-parser 1.1.2 lieferte nur 24 Objekte. ezdxf und autocad-dxf erkannten beide Füllungen. Sind die Einträge vorhanden, prüfen Sie die Sichtbarkeit der Layer und öffnen Sie das Original in einem zweiten CAD-Programm.",
        units_tip="Werden aus 34 mm plötzlich 863,6 mm, wurden Millimeter beim Import möglicherweise als Zoll interpretiert. Prüfen Sie bei Faktor 1000 die Einstellung für Meter und Millimeter. Arbeiten Sie an einer Kopie.",
        cutting="Prüfen Sie vor dem Schneiden geschlossene Konturen, doppelte Linien und Maße im Modellbereich. Der Konverter erzeugt keine Werkzeugwege.",
        readers="DXF-Lesetests", support7="Antwort zu sPlan 7", support8="Antwort zu sPlan 8",
        errors=dict(content=dict(pairs="Zugeordnet", changes="Geändert", mm="mm", moved="Maximale Verschiebung",
            char="Erster Unterschied an Zeichen", height="Höhe", angle="Drehung", align="Ausrichtung geändert.",
            first="Die ersten 12 Änderungen werden angezeigt.", unmatched="Ohne eindeutige Zuordnung, Original → Kopie",
            skipped="Inhalt nicht geprüft, Original → Kopie",
            openPath="offen", closedPath="geschlossen", vertices="Eckpunkte",
            junction="Verbindungspunkt", fill="Füllkontur", centreShift="Mittelpunktversatz", radius="Radius",
            scope="Geprüft werden TEXT, LINE, CIRCLE, gerade LWPOLYLINE ohne Breite und SOLID-Eckpunkte in der XY-Ebene. Bei HATCH-Punkten aus zwei Halbkreisen auf SP_DOT werden Mittelpunkt und Radius verglichen. Auf SP_FILL wird eine geschlossene HATCH-Kontur aus 3–128 geraden Segmenten geprüft. Die Farbe wird nicht verglichen. SP_HIDDEN und unsichtbare Objekte werden übersprungen. Andere Füllungen, Bögen, Schriften, Blöcke und Druckbild im CAD prüfen.",
            units="Text und Koordinaten übersprungen. In beiden DXF-Dateien dieselben Einheiten einstellen.",
            limit="Zu viele Daten für den Inhaltsvergleich. Nur Anzahlen verfügbar."),
            showing="Angezeigt wird das Original", large="Über 32 MiB. Prüfen Sie die Datei im CAD-Programm.", busy="DXF wird gelesen…",
                    invalid="DXF-Struktur nicht erkannt. Prüfen Sie, ob die Datei vollständig heruntergeladen und entpackt wurde.",
                    binary="Text-DXF erforderlich. Speichern Sie eine Kopie als ASCII-DXF.",
                    extension="Wählen Sie eine .dxf-Datei. Entpacken Sie ZIP-Archive zuerst.",
                    unknown="Offen", failed="Datei konnte nicht gelesen werden. Versuchen Sie es mit einem aktuellen Browser erneut."),
    ),
}
