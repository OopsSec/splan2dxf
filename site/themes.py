"""Appearance controls shared by every public page and both portable tools."""
from base64 import b64encode
from pathlib import Path


LABELS = {
    "ru": dict(settings_label="Настройки", appearance="Оформление", close="Закрыть",
               blue="Синий (по умолчанию)", graphite="Графит", classic="Классика", mint="Мята",
               note="Меняется только интерфейс. Цвета и шрифты чертежа сохраняются.",
               temporary="Браузер не сохранил выбор. Тема действует до закрытия страницы."),
    "en": dict(settings_label="Settings", appearance="Appearance", close="Close",
               blue="Blue (default)", graphite="Graphite", classic="Classic", mint="Mint",
               note="Only the interface changes. Drawing colours and fonts stay the same.",
               temporary="Your browser could not save this choice. It applies to this page only."),
    "de": dict(settings_label="Einstellungen", appearance="Darstellung", close="Schließen",
               blue="Blau (Standard)", graphite="Graphit", classic="Klassisch", mint="Minze",
               note="Nur die Oberfläche ändert sich. Farben und Schriften der Zeichnung bleiben erhalten.",
               temporary="Der Browser konnte die Auswahl nicht speichern. Sie gilt nur für diese Seite."),
}


def settings(lang):
    return Path("site/theme.html").read_text(encoding="utf-8").format(**LABELS[lang])


def icons():
    switch = Path("res/icon.svg").read_text(encoding="utf-8")
    return {"graphite": switch.replace("#0063be", "#bf371b"),
            "classic": Path("site/icon-classic.svg").read_text(encoding="utf-8")}


def icon_variants(prefix=None):
    def url(name, svg):
        if prefix is not None:
            return f"{prefix}icon-{name}.svg"
        return "data:image/svg+xml;base64," + b64encode(svg.encode()).decode("ascii")
    return " ".join(f'data-{name}="{url(name, svg)}"' for name, svg in icons().items())
