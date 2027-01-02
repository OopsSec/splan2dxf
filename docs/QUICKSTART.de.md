# sPlan 7 und 8 unter Windows in DXF umwandeln

[A4-Beispiel im Browser öffnen](https://oopssec.github.io/splan2dxf/de/spl8-oeffnen/#a4) · [Windows-Version herunterladen und prüfen](#windows-version-herunterladen-und-prüfen) · [Hinweise zur deutschen Anleitung](https://github.com/OopsSec/splan2dxf/issues/3)

**[Von sPlan zu KOMPAS-3D](https://oopssec.github.io/splan2dxf/de/splan-in-kompas/)** · Erstellen Sie in KOMPAS ein FRW-Fragment oder lesen Sie die DXF-Datei in eine CDW-Zeichnung ein. Beim [A4-Test](https://oopssec.github.io/splan2dxf/de/splan-in-kompas/#trial) können Sie die DXF mit oder ohne Rahmen wählen. Bitte nennen Sie in [Thema #36](https://github.com/OopsSec/splan2dxf/issues/36) die KOMPAS-Version, das Format und den Abstand zwischen XT1 und XT2.

**Offline ansehen** · Entpacken Sie das ZIP-Archiv, öffnen Sie `SPlanViewer.html` in einem aktuellen Browser und ziehen Sie eine `.spl8`- oder `.spl7`-Datei auf die Seite. Die HTML-Datei funktioniert auch ohne EXE. Das Limit beträgt 16 MiB und 100 Blätter.

**[ESKD-Rahmen prüfen](https://oopssec.github.io/splan2dxf/de/spl8-oeffnen/#frame)** · Öffnen Sie unter der Zeichnung **ESKD-Rahmen** und wählen Sie Form 1 oder für Folgeblätter Form 2a. Der Viewer prüft ausgewählte Linien auf A0–A4. Klicken Sie auf eine Angabe in mm, um die erste Lücke zu sehen. Bei Verkleinerung zeigt das Lineal auch die geschätzte Länge auf dem Papier. Prüfen Sie Schriften, Einträge und Ausdruck separat.

**Blatt wechseln** · Wählen Sie das vorherige Blatt in der Auswahlliste, um zum selben Ausschnitt und Zoom zurückzukehren. Nach dem Vergleich bleibt auch der Suchtreffer markiert. **Einpassen** zeigt das ganze Blatt. Beim Laden einer neuen Datei werden alle Ansichten zurückgesetzt.

**[Blätter auswählen](PRACTICE.md#deutsch)** · Klicken Sie auf **Blätter wählen**, dann auf **Leeren**. Markieren Sie die Blätter in der gewünschten Reihenfolge und klicken Sie auf **Übernehmen**. Die Auswahl gilt für DXF, Excel, CSV und PDF. Mit `DXFCheck.html` können Sie Einheiten und Objektzahlen zweier Text-DXF-Dateien offline vergleichen.

**Bauteil suchen** · Geben Sie `R1` ein und aktivieren Sie **Exakt**, um `R10` und `R11` auszuschließen. Mit **Aa** unterscheiden Sie `mA` und `MA`. Sind Kennzeichen und Wert am Bauteil jeweils als einzelne Beschriftung sichtbar, zeigt die Suche nach dem einen die andere Angabe neben dem Zähler an. Tragen zwei Bauteile auf einem Blatt das Kennzeichen `R1`, klicken Sie in der **Stückliste** auf eines davon. Mit ↑ und ↓ neben dem Zähler wechseln Sie zwischen beiden. Wie in Excel gelten `R1` und ` r1 ` als doppelte Kennzeichen. Die ursprüngliche Schreibweise bleibt erhalten. Mit **Stückliste** kehren Sie zur ursprünglichen Zeile zurück.

**[Stückliste als Excel oder CSV](https://oopssec.github.io/splan2dxf/de/splan-stueckliste/)** · Auf der Excel-Seite können Sie die Liste sofort speichern. Der Viewer erstellt die Zeichnung erst beim Öffnen des Plans. Auch nach einem Abbruch bleibt die Liste verfügbar. Im Viewer öffnen Sie die Liste über **Stückliste**. Klicken Sie im [Beispiel](https://oopssec.github.io/splan2dxf/de/splan-stueckliste/#sheets) auf R1 von Blatt 2. Der Viewer markiert R1 über dem Widerstand mit 470 Ω. Mit **Stückliste** kehren Sie zur Zeile zurück. Über die Blattnummer sehen Sie den ganzen Schaltplan. Im Viewer können Sie ein Kennzeichen in einer Gruppe einzeln anklicken. Wiederholungen sind je Blatt in Dateireihenfolge nummeriert. Die Suche ändert nur die Vorschau. Das Excel-Tabellenblatt **Bauteile** und die CSV-Datei enthalten alle Einträge der gewählten Blätter. Unter **Anzahl** sind Bauteile mit gleichem Buchstabenpräfix und identischem Wert pro Blatt zusammengefasst. Prüfen Sie leere Mengenfelder, Gehäuse und Bestückungsvarianten vor der Bestellung.

**[Zwei Versionen vergleichen](https://oopssec.github.io/splan2dxf/de/splan-vergleichen/#compare)** · Öffnen Sie die erste Zeichnung, wählen Sie **Vergleichen** und ziehen Sie die zweite Datei ins Fenster. Die Pfeile springen zu entfernten und hinzugefügten Objekten. Mit A und B sehen Sie die Originalansichten. Der PDF-Bericht ist nicht maßstäblich. Mit **Ordner öffnen** können Sie in unterstützten Browsern nach Dateinamen und Unterordnern suchen.

**[sPlan als PDF speichern](https://oopssec.github.io/splan2dxf/de/splan-als-pdf/)** · Behalten Sie für 1:1 das Originalformat bei oder wählen Sie A4, A3 oder Letter mit Rand. Stellen Sie im Druckdialog 100 % ohne zusätzliche Ränder ein.

**sPlan 7 (Beta)** · Prüfen Sie Beschriftungen und Linienenden. Wählen Sie bei Bedarf über der Zeichnung Windows-1252 für westeuropäische Zeichen oder Windows-1251 für Kyrillisch. Öffnen Sie PowerShell im entpackten Programmordner. Für eine westeuropäisch kodierte Datei verwenden Sie zum Beispiel `.\SPlan8ToDXF.exe --encoding 1252 "C:\Projekte\Plan.spl7"`. Ersetzen Sie den Beispielpfad durch den Pfad zu Ihrer Zeichnung.

Sie möchten eine Zeichnung nur ansehen? [SPL7 oder SPL8 im Browser öffnen](https://oopssec.github.io/splan2dxf/de/spl8-oeffnen/). Für den [DXF-Export im Browser](https://oopssec.github.io/splan2dxf/de/) brauchen Sie ebenfalls keine Installation. Die Zeichnung bleibt auf Ihrem Gerät.

**Textsuche ausprobieren** · Klicken Sie im Viewer auf **Beispielschaltung öffnen** und geben Sie im Feld **Text suchen** die Zahl `330` ein. Die Anzeige `1 / 1` bedeutet, dass die Beispielschaltung genau einen Treffer enthält.

[3-Minuten-Übung](https://oopssec.github.io/splan2dxf/de/splan-uebung/) · [Text im PDF suchen](https://oopssec.github.io/splan2dxf/de/splan-als-pdf/#search)

## Windows-Version herunterladen und prüfen

Wer Scoop verwendet, kann das [Paket aus dem Projekt-Repository installieren](SCOOP.md#english).

Funktioniert ein älterer Link nicht mehr? Speichern Sie die [neue Adresse des Viewers](https://oopssec.github.io/splan2dxf/de/spl8-oeffnen/) und drucken Sie das [Arbeitsblatt mit dem neuen QR-Code](https://oopssec.github.io/splan2dxf/de/splan-uebung/#worksheet) aus. Wenn Sie den Scoop-Bucket schon vor dem Umzug hinzugefügt haben, [prüfen Sie die Paketquelle](SCOOP.md#existing-bucket).

1. Laden Sie [SPlan8ToDXF_Win64.zip](https://github.com/OopsSec/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip) und [SHA256SUMS.txt](https://github.com/OopsSec/splan2dxf/releases/latest/download/SHA256SUMS.txt) aus derselben Veröffentlichung herunter. Die EXE für Windows x64 ist **nicht digital signiert**.
2. Öffnen Sie PowerShell im Downloadordner und berechnen Sie die Prüfsumme.

   ```powershell
   (Get-FileHash .\SPlan8ToDXF_Win64.zip -Algorithm SHA256).Hash
   ```

3. Vergleichen Sie den Wert mit der Zeile für das ZIP in `SHA256SUMS.txt`. Groß- und Kleinschreibung spielen keine Rolle. Bei einer Abweichung führen Sie die EXE nicht aus.
4. Klicken Sie mit der rechten Maustaste auf die ZIP-Datei und wählen Sie **Alle extrahieren**. Öffnen Sie den entpackten Ordner.

## Erste Zeichnung umwandeln

Laden Sie [demo.spl8](https://raw.githubusercontent.com/OopsSec/splan2dxf/main/examples/demo.spl8) herunter und ziehen Sie die Datei auf **SPlan8ToDXF.exe**. Alternativ öffnen Sie die Dateiauswahl per Doppelklick auf die EXE.

Unter deutschem Windows erscheint das Programm auf Englisch. Nur unter russischsprachigem Windows ist Russisch voreingestellt. Mit `--lang en` oder `--lang ru` wählen Sie die Sprache für einen Start.

Öffnen Sie die erzeugte `demo.dxf` neben der Quelldatei in Ihrem CAD-Programm. Ändern Sie probeweise die Beschriftung **330 Ω**. Messen Sie im Modellbereich den Abstand zwischen den Mittelpunkten der Anschlüsse **+5 В** und **GND**. Er sollte **34 mm** betragen.

## Mehrere Blätter und Bilder weitergeben

Für jedes Blatt entsteht eine eigene Datei, etwa `Plan_001.dxf` und `Plan_002.dxf`. Lassen Sie die zugehörigen `SP_*.bmp` im selben Ordner wie die DXF-Dateien.

Für ein gemeinsames Archiv öffnen Sie PowerShell im entpackten Programmordner und setzen den Pfad zu Ihrer Zeichnung ein.

```powershell
.\SPlan8ToDXF.exe --zip "C:\Projekte\Plan.spl8"
```

Die Datei `Plan.zip` enthält alle Blätter und die benötigten Bilder. Entpacken Sie das Archiv vollständig in einen eigenen Ordner, bevor Sie die DXF-Dateien öffnen.

Für **LibreCAD** können Sie ab splan2dxf 1.3.0 vor dem Dateipfad `--librecad` einfügen. Damit erhält der Text den Stil `lc_opengost-ar`.
