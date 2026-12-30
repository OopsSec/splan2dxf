# sPlan to DXF

[**Convert**](https://aleksandrgapeev824.github.io/splan2dxf/) · [**Viewer**](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/) · [**Windows x64 ZIP**](https://github.com/aleksandrgapeev824/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip)

[Русский](README.ru.md) · [Deutsch](docs/QUICKSTART.de.md) · [Help](SUPPORT.md#english)

**splan2dxf** converts ABACOM sPlan 8 (`.spl8`) and sPlan 7 (`.spl7`, beta) schematics to editable AutoCAD DXF. Files stay on your device.

<a href="https://aleksandrgapeev824.github.io/splan2dxf/compare-splan/#compare"><img src="docs/overview.svg" width="840" alt="Compare the first two sheets. R1 changed from 330 to 470 ohms."></a>

## Quick start

**[In your browser](https://aleksandrgapeev824.github.io/splan2dxf/)**, choose a drawing and download the DXF. If you get a ZIP, extract the entire archive.

**On Windows**, extract the ZIP and drop files or folders onto `SPlan8ToDXF.exe`. Look for the DXF beside the original. Open `SPlanViewer.html` to view drawings offline. [Install with Scoop](docs/SCOOP.md#english).

**[Open the parts list](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-excel/#sheets)** and click R1 on sheet 2. The viewer highlights the reference above the 470 Ω resistor. Choose sheets in export order for Excel, CSV, DXF or [PDF](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-pdf/).

[Compare drawings](https://aleksandrgapeev824.github.io/splan2dxf/compare-splan/) · [Check a DXF](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-dxf/#inspect) · [Try the 3-minute lab](https://aleksandrgapeev824.github.io/splan2dxf/splan-lab/) · [Limits](docs/LIMITS.md#english)

**[Check an A4 frame](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#frame)**. Open **ESKD frame** below any A0–A4 schematic to check selected lines of the frame and title block. [Scope and limits](docs/VIEWER.md#english).

**Teaching a class?** [Print the one-page worksheet](https://aleksandrgapeev824.github.io/splan2dxf/splan-lab/#worksheet) and [explore the A4 drawing layout](https://aleksandrgapeev824.github.io/splan2dxf/splan-lab/#eskd). On a phone, [tell us whether the ruler stays put and the PDF is searchable](https://github.com/aleksandrgapeev824/splan2dxf/issues/17).

<details>
<summary><strong>Build, test and contribute</strong></summary>

```sh
go test ./...
go build -buildvcs=false -trimpath -o splan2dxf .
./splan2dxf --quiet --sheets 3,1 -o out examples/variants.spl8
```

[Build](docs/BUILD.md#english) · [Tests](verification/README.md) · [Format notes](docs/FORMAT.md#english) · [Contributing](.github/CONTRIBUTING.md#english) · [Changes](docs/CHANGELOG.md) · [MIT](LICENSE) · [Notices](docs/NOTICES.txt)

[SPL7 encodings](docs/SPLAN7.md#english) · [CLI](docs/CLI.md#english) · [CAD compatibility](docs/COMPATIBILITY.md#english) · [Other tools](docs/COMPARISON.md#english) · [EXE signing](docs/SIGNING.md#english)

</details>

[Roadmap](docs/ROADMAP.md#english) · [Report a CAD result](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=compatibility.yml) · [Suggest a feature](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/ideas)
