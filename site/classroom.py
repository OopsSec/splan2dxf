"""Publish a self-contained lab using exactly the same tools as the website."""
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from check import CHECK, SAMPLES
from lab_text import LAB_TEXT
from offline import digest, encoded, text
from routes import BASE, LAB
from themes import settings
from view import VIEW_TEXT
from viewer_assets import with_font


COPY = {
    "ru": dict(
        title="Практикум по sPlan", name="Фамилия, группа",
        start="Откройте просмотрщик и выберите «{a4_label}».",
        viewer="Открыть просмотрщик", checker="Проверить DXF",
        inspect="Проверьте экспорт",
        how="Сохраните DXF из просмотрщика. Откройте полученный файл в DXFCheck.html и запишите три числа. Сравните их с образцом indicator-reference.dxf. Геометрию проверьте отдельно.",
        more="Для самостоятельной работы откройте variants.spl8. На каком из трёх листов у R1 наибольшее сопротивление?",
        extra_label="Лист и номинал R1", extra_answer="Лист 3, 680 Ом",
        online="Задание с QR-кодом в интернете",
    ),
    "en": dict(
        title="sPlan lab", name="Name and group",
        start="In the viewer, choose “{a4_label}”.",
        viewer="Open viewer", checker="Check DXF",
        inspect="Check the export",
        how="Save the DXF from the viewer. Open your export in DXFCheck.html and record the counts. Compare them with indicator-reference.dxf. Check geometry separately.",
        more="For extra practice, open variants.spl8. On which of the three sheets does R1 have the highest resistance?",
        extra_label="Sheet and R1 value", extra_answer="Sheet 3, 680 Ω",
        online="Online exercise with QR code",
    ),
    "de": dict(
        title="sPlan-Übung", name="Name und Gruppe",
        start="Wählen Sie im Viewer „{a4_label}“.",
        viewer="Viewer öffnen", checker="DXF prüfen",
        inspect="Export prüfen",
        how="Speichern Sie die DXF-Datei im Viewer. Öffnen Sie die gespeicherte Datei in DXFCheck.html und notieren Sie die Werte. Vergleichen Sie diese mit indicator-reference.dxf. Prüfen Sie die Geometrie separat.",
        more="Zusatzaufgabe für variants.spl8. Auf welchem der drei Blätter hat R1 den größten Widerstand?",
        extra_label="Blatt und Wert von R1", extra_answer="Blatt 3, 680 Ω",
        online="Online-Übung mit QR-Code",
    ),
}

# Use an explicit list so no other files in the build directory can end up in a kit.
FILES = ("SPlanViewer.html", "DXFCheck.html", "indicator.spl8", "variants.spl8", "LICENSE", "NOTICES.txt")
# The viewer suggests indicator.dxf when saving. Keep reference files distinct.
REFERENCES = {"indicator-reference.dxf": "indicator.dxf", "indicator-reference.pdf": "indicator.pdf"}


def worksheet(lang):
    copy = COPY[lang].copy()
    copy["start"] = copy["start"].format(**VIEW_TEXT[lang])
    labels = {**LAB_TEXT[lang], **copy, **CHECK[lang]}
    css = with_font(text("site/site.css") + "\n" + text("site/classroom.css"))
    script = text("site/theme.js")
    template = text("site/classroom.html")
    _, entities, texts, groups, _, _ = SAMPLES["indicator"]
    return template.format(
        **{key: escape(value) for key, value in labels.items() if isinstance(value, str)},
        lang=lang, version=Path("VERSION").read_text().strip(), canonical=BASE + LAB[lang],
        css=css, digest=digest(css), circuit=encoded("examples/circuit.svg"),
        script=script, script_digest=digest(script), theme_menu=settings(lang),
        entities=entities, texts=texts, group_count=groups,
    ).encode("utf-8")


def make_kits(folder):
    for lang in LAB:
        with ZipFile(folder / f"splan-lab-{lang}.zip", "w") as archive:
            for name in ("START.html", *FILES, *REFERENCES):
                entry = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                data = worksheet(lang) if name == "START.html" else (folder / REFERENCES.get(name, name)).read_bytes()
                archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
