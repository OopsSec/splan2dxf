# sPlan to DXF

[**Open a drawing**](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/) · [**Download for Windows x64**](https://github.com/aleksandrgapeev824/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip) · [Русский](README.ru.md) · [Deutsch](docs/QUICKSTART.de.md)

**splan2dxf** converts ABACOM sPlan 8 (`.spl8`) and supported sPlan 7 (`.spl7`, beta) schematics directly to editable AutoCAD DXF. Drawings stay on your device.

<a href="https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#sheets"><img src="docs/overview.svg" width="840" alt="Open the three-sheet example. Compare the 330, 470 and 680 ohm versions of the same circuit."></a>

## Quick start

| I want to… | How |
| --- | --- |
| [Convert a drawing](https://aleksandrgapeev824.github.io/splan2dxf/) | Choose a file. Extract the entire ZIP if the drawing has multiple sheets or BMP images. |
| [Export a selection](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#sheets) | Enter `3,1` in **Sheets**. Save the selected DXFs, a component CSV or a [PDF](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-pdf/). |
| Work offline | Extract the Windows ZIP. Drop files or folders on `SPlan8ToDXF.exe`, or open `SPlanViewer.html` in a browser. |
| [Check a DXF](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-dxf/#inspect) | Compare object counts before and after a CAD save. `DXFCheck.html` does this offline. Check geometry separately. |

**Try the [two-minute lab](docs/PRACTICE.md#english).** Measure XT1 to XT2 on the [A4 circuit](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#a4). Expect **102 mm**. In CAD, check that the labels are editable and move with their symbols.

[Limits](docs/LIMITS.md#english) · [SPL7 encodings](docs/SPLAN7.md#english) · [CLI](docs/CLI.md#english) · [CAD compatibility](docs/COMPATIBILITY.md#english) · [Other tools](docs/COMPARISON.md#english)

<details>
<summary><strong>Build, test and contribute</strong></summary>

```sh
go test ./...
go build -trimpath -o splan2dxf .
./splan2dxf --quiet --sheets 3,1 -o out examples/variants.spl8
```

[Build](docs/BUILD.md#english) · [Tests](verification/README.md) · [Format notes](docs/FORMAT.md#english) · [Contributing](.github/CONTRIBUTING.md#english) · [Changes](docs/CHANGELOG.md) · [MIT](LICENSE) · [Notices](docs/NOTICES.txt)

</details>

[Report a CAD result](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=compatibility.yml) · [Suggest a feature](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/ideas) · [Get help](SUPPORT.md#english)
