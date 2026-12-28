<div align="center">
  <img src="res/icon.svg" alt="splan2dxf" width="64">
  <h1>splan2dxf · sPlan to DXF converter and viewer</h1>
  <p>Convert ABACOM sPlan 8 <code>.spl8</code> and sPlan 7 <code>.spl7</code> (beta) schematics directly to editable AutoCAD DXF. Scale 1:1 in millimetres. No SVG step, account or upload.</p>
  <p><b><a href="https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/">View .spl7 or .spl8</a></b> · <b><a href="https://aleksandrgapeev824.github.io/splan2dxf/">Convert in your browser</a></b> · <b><a href="https://github.com/aleksandrgapeev824/splan2dxf/releases/latest">Download for Windows x64</a></b> · <a href="SUPPORT.md#english">Get help</a></p>
  <p><a href="https://aleksandrgapeev824.github.io/splan2dxf/ru/"><b>sPlan в DXF</b></a> · Откройте электрическую схему без установки sPlan и сохраните чертёж для Автокада. <a href="README.ru.md">Инструкция на русском</a></p>
  <p><a href="https://aleksandrgapeev824.github.io/splan2dxf/de/"><b>sPlan in DXF umwandeln</b></a> · Schaltpläne direkt im Browser öffnen und prüfen. <a href="docs/QUICKSTART.de.md">Windows-Anleitung</a></p>
</div>

| Version | Best for | Maximum per project |
| --- | --- | --- |
| Browser or offline HTML | View, browse and compare without installation | 16 MiB, 100 sheets |
| Windows x64 | Offline work, folders and batch conversion | 256 MiB, 10,000 sheets |

**[Check a DXF in your browser](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-dxf/#inspect)** · Count model entities, text, fills, groups and image references. Try `demo.dxf` to see why one viewer shows only 14 of its 26 objects. [Reader tests and source links](docs/DXF-TOOLS.md#english)

**[Compare two schematic revisions](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#compare)** · Try the 330 Ω → 470 Ω example. For your own drawings, open A, click **Compare** and drop B into the window. Use the arrows to inspect each change, switch between A and B, or print a comparison report. The original DXF stays separate. [How the comparison works](docs/VIEWER.md#english)

**To work offline**, extract [SPlan8ToDXF_Win64.zip](https://github.com/aleksandrgapeev824/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip). Open `SPlanViewer.html` in a modern browser and drop your drawing onto the page. The HTML file works on its own. Use **Open folder** in a compatible browser to filter by file name or subfolder. Use the Windows EXE to convert a whole batch.

**[Open the browser viewer](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/)** or [launch the example](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#demo). Search the sheet for `330`, zoom with the mouse wheel and drag to pan. Use the sheet selector to change pages. You can save a vector sheet as SVG. The preview uses the generated DXF geometry, with approximate text and stroke rendering. Large bitmaps use thumbnails. Missing images are marked with dashed boxes. Keep the full DXF bundle for CAD. [Viewer limits](docs/LIMITS.md#viewer)

[Try three sheets](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#sheets) · [Compare ABACOM, OpenLoch, QElectroTech and other tools](docs/COMPARISON.md#english)

Use Ctrl+F and search for `470` to jump to the second sheet. Click Fit, then Measure and select the centres of the +5 В and GND terminals. The paper distance is **34 mm**. Leave Sheets empty for the current sheet, enter `*` for all or `1,3` to select the first and third. Choose Print / PDF and save a PDF or select a printer. Verify the scale and print each paper format separately.

**Does sPlan export DXF directly?** [ABACOM support ruled it out for 7.0](https://forum.abacom-online.de/phpBB3/viewtopic.php?t=954). ABACOM lists JPG, PNG, BMP, EMF and SVG in the [sPlan 8.0 manual (p. 94)](https://www.abacom-online.de/PDF/sPlan80_UK.pdf#page=94). [Compare .spl8 → DXF, the SVG route and QElectroTech](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-dxf/) and see how to check text and scale in AutoCAD.

**Try an example.** Convert [demo.spl8](https://raw.githubusercontent.com/aleksandrgapeev824/splan2dxf/main/examples/demo.spl8) or open [demo.dxf](https://raw.githubusercontent.com/aleksandrgapeev824/splan2dxf/main/examples/demo.dxf) in a CAD editor. Select the **330 Ω** label and change its value. The [sample circuit](examples/README.md#english) has eight editable text labels.

<p align="center">
  <img src="examples/demo.svg" width="520" alt="DXF preview of a 5 V LED circuit with switch S1, resistor R1 and editable labels">
</p>

## Quick start

### In your browser

Open the [browser converter](https://aleksandrgapeev824.github.io/splan2dxf/) and select a `.spl8` or `.spl7` file. Conversion runs locally without uploading the drawing. A single sheet without images downloads as a DXF. For multiple sheets or embedded images, extract the entire ZIP before opening the DXFs. If the drawing exceeds the browser's memory or output limits, use the Windows version.

### On Windows

1. Download [SPlan8ToDXF_Win64.zip](https://github.com/aleksandrgapeev824/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip) and extract it. No installer, Python, sPlan or AutoCAD is required. If you use Scoop, you can [install from this project's own bucket](docs/SCOOP.md#english).
2. Drop drawings or a folder onto **SPlan8ToDXF.exe**. Alternatively, double-click it to choose files. Folder input is non-recursive.
3. Open the resulting DXF. If the drawing contains images, keep the generated `SP_*.bmp` files beside it.

| Input | Files created |
| --- | --- |
| `Board.spl8` | `Board.dxf` |
| Same drawing again | `Board (2).dxf` |
| Two-sheet `Panel.spl8` | `Panel_001.dxf`, `Panel_002.dxf` |

Existing files are preserved. A damaged second sheet stops that drawing before any sheets are saved. Other drawings in the batch can still succeed. The Windows executable is unsigned. To check a download, compare `Get-FileHash .\SPlan8ToDXF_Win64.zip` in PowerShell with the release’s `SHA256SUMS.txt`.

## What the DXF contains

| Source feature | DXF representation |
| --- | --- |
| Page size and coordinates | DXF 2010 (AC1024), millimetres, model at 1:1 |
| Wiring, symbols, junctions | Lines, polylines, splines, circles, hatches and markers |
| Text, identifiers and values | Editable UTF-8 TEXT with fitted Arial styles |
| Components and groups | GROUP objects, layers and source record metadata |
| Hidden labels and masks | Disabled SP_HIDDEN layer and WIPEOUT objects |
| Embedded raster images | IMAGE references with separate BMPs |

**Supported files.** The reader supports known uncompressed SPLAN80 and [SPLAN70 (beta)](docs/SPLAN7.md#english) layouts. Check accents, line ends and junctions. Save old `.spl` or unsupported files as separate copies in sPlan 8. Unknown layouts can fail with a location in the file. The output format is DXF. To create a DWG, open the DXF in a CAD editor that can save DWG.

Review fonts, special line endings, masks, arcs and ellipses before plotting. Some curves use their stored vertices. Electrical connectivity and component logic are outside the export. [Desktop file and resource limits](docs/LIMITS.md#english).

## Send a drawing to someone else

Use `SPlan8ToDXF.exe --zip "Board.spl8"` in Command Prompt. It creates `Board.zip` with numbered DXF sheets and only the images those sheets need. The recipient should extract the whole archive to a new folder before opening the sheets. The source file stays on your computer.

For drag and drop, make a shortcut to the EXE. In the shortcut's **Target** field, append a space and `--zip` after the closing quote. Drop drawings onto that shortcut for ZIP output or onto the EXE for individual DXFs.

[Compatibility notes and checks before printing](docs/COMPATIBILITY.md#english)

## Command line

In Windows Command Prompt, use `start /wait` to wait for the GUI executable. Put all options before input paths.

```bat
start "" /wait SPlan8ToDXF.exe --quiet --lang en -o "DXF" "My drawings"
echo %ERRORLEVEL%
```

- `--encoding auto` detects the code page for each sPlan 7 project. For Cyrillic try `SPlan8ToDXF.exe --encoding 1251 "Board.spl7"`. Use `1252` for Western European text. The viewer has the same options above the drawing. sPlan 8 always uses Unicode.
- `--lang en` and `--lang ru` override language detection for this run. The default is Russian on Russian-language systems and English otherwise. Windows supplies the native button labels.
- `--librecad` selects the LibreCAD `lc_opengost-ar` text style and standard line pattern names. In the browser, tick the LibreCAD option before choosing a file. [Test results](docs/COMPATIBILITY.md#english)
- `--zip` creates one archive per project. Existing archives are kept.
- `--quiet` disables dialogs and reports every output path and every error. `-o` selects the output folder. `--help` and `--version` work without input.
- Exit status is 0 for success or cancelling the picker, 1 for a conversion or file error and 2 for invalid arguments.

## Build and test

Go 1.23 or newer is required. The converter has no third-party Go modules. See [build instructions](docs/BUILD.md) for cross-compilation, Windows resources, ZIP packaging and releases.

```sh
go test ./...
go vet ./...
go build -trimpath -o splan2dxf .
./splan2dxf --quiet -o output drawing.spl8
```

The [optional DXF check](verification/README.md) generates 46 example projects locally and validates the output with ezdxf. It uses no personal drawings.

## Support and compatibility

- [Troubleshooting](SUPPORT.md#english) covers missing files, images, rejected drawings and scale. Ask a question in [Q&A](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/q-a) or suggest a workflow in [Ideas](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/ideas).
- [Share a CAD compatibility result](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=compatibility.yml), including successful tests. Tell us which viewer and version you used.
- [Report a bug](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=bug.yml) if conversion fails or an element looks wrong. Include the sPlan version and describe the affected element.

English and Russian are welcome. Reports and discussions are public. Keep private drawings and personal information out of them.

[First contributions](https://github.com/aleksandrgapeev824/splan2dxf/contribute) · [Share the converter](docs/SHARE.md#english) · [Contribution guide](CONTRIBUTING.md) · [Format notes](docs/FORMAT.md) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md)

[MIT license](LICENSE) · [Third-party notices](NOTICES.txt). Independent project, unaffiliated with the makers of sPlan or AutoCAD.
