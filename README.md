# sPlan to DXF

[Русский — sPlan в DXF](README.ru.md) · [Deutsch — sPlan in DXF](docs/QUICKSTART.de.md)

Open an ABACOM sPlan schematic and save it as an editable AutoCAD DXF. **splan2dxf** reads `.spl8` and `.spl7` (beta) directly. Files stay on your device.

[Convert a drawing](https://aleksandrgapeev824.github.io/splan2dxf/) · [Open the viewer](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/) · [Download for Windows x64](https://github.com/aleksandrgapeev824/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip)

## Quick start

- **Browser** — choose a file, then download the DXF or ZIP. You can [compare revisions](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#compare), search across sheets, measure distances and [print to PDF](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-pdf/) at 1:1 or on A4, A3 or Letter.
- **Windows** — extract the ZIP. Drop files or a folder onto `SPlan8ToDXF.exe`. Each sheet gets its own DXF next to the source. Existing files are kept. Open `SPlanViewer.html` to view drawings offline.

The viewer accepts up to 16 MiB and 100 sheets per project. The EXE accepts up to 256 MiB and 10,000 sheets. [Other limits](docs/LIMITS.md#english) · [sPlan 7 encodings](docs/SPLAN7.md#english)

## Check the result

[![Three independently switched indicators](examples/circuit.svg)](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#a4)

[Open the A4 example](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#a4) · [SPL8](https://aleksandrgapeev824.github.io/splan2dxf/indicator.spl8) · [DXF](https://aleksandrgapeev824.github.io/splan2dxf/indicator.dxf) · [PDF](examples/indicator.pdf)

Measure between the centres of XT1 and XT2. The distance is **102 mm**. Select R1 to move the symbol with its labels. The DXF contains drawing objects, layers and groups. Electrical connectivity is outside the export.

Before plotting, compare text, fills and line ends with the original. Keep any BMP files beside the DXF. [Compare DXF counts](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-dxf/#inspect) · [Compatibility](docs/COMPATIBILITY.md#english) · [Other tools](docs/COMPARISON.md#english)

## Development

```sh
go test ./...
go build -trimpath -o splan2dxf .
./splan2dxf --quiet -o out examples/indicator.spl8
```

[Build](docs/BUILD.md#english) · [CLI](docs/CLI.md#english) · [Tests](verification/README.md) · [Format](docs/FORMAT.md#english) · [Changes](CHANGELOG.md)

[Report a bug](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=bug.yml) · [Suggest a feature](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/ideas) · [Contribute](CONTRIBUTING.md) · [Help](SUPPORT.md#english)

[MIT](LICENSE) · [Notices](NOTICES.txt). Independent of ABACOM and Autodesk.
