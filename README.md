# sPlan to DXF

[Русский](README.ru.md) · [Deutsch](docs/QUICKSTART.de.md) · [Help](SUPPORT.md#english)

**splan2dxf** converts ABACOM sPlan schematics into editable DXF drawings for AutoCAD. It reads sPlan 8 (`.spl8`) and [sPlan 7](docs/SPLAN7.md#english) (`.spl7`, beta). Your drawings stay on your device.

## Quick start

[**Convert your drawing in the browser**](https://oopssec.github.io/splan2dxf/) · [**Try the A4 sample**](https://oopssec.github.io/splan2dxf/spl8-viewer/#a4)

[Download the Windows x64 ZIP](https://github.com/OopsSec/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip). The EXE is **unsigned**. Before running it, [check the ZIP's SHA-256](docs/SIGNING.md#english) against [the checksum from the same release](https://github.com/OopsSec/splan2dxf/releases/latest/download/SHA256SUMS.txt).

Unpack the Windows ZIP and drop a file or folder onto `SPlan8ToDXF.exe`. Each sheet gets a DXF beside the original file. Open `SPlanViewer.html` to view drawings offline.

**[How do I move a drawing from sPlan to AutoCAD?](https://oopssec.github.io/splan2dxf/splan-to-dxf/#autocad)** Open the DXF, then use `_DIST` in model space. The centres of XT1 and XT2 in the [A4 sample](https://oopssec.github.io/splan2dxf/indicator.dxf) should be 102 mm apart. For DWG, choose Save As in AutoCAD. [Check your measurement](https://oopssec.github.io/splan2dxf/splan-to-dxf/#dist).

In an [AutoCAD 2024 Core Console test](docs/AUTOCAD.md#english), the terminals in [demo.dxf](https://oopssec.github.io/splan2dxf/demo.dxf) measured **34 mm** apart. The edited resistor value survived a DWG round trip. Moving R1 left a gap to the wire. [Help check the revised A4 frame in AutoCAD](https://github.com/OopsSec/splan2dxf/issues/39).

**[How do I transfer a drawing from sPlan to KOMPAS-3D?](https://oopssec.github.io/splan2dxf/splan-to-kompas/)** Import the DXF as a graphic document in KOMPAS to create an FRW fragment or work in a CDW drawing. If the drawing already has a title block, the web viewer can save a separate copy without SP_FRAME. Check whether that layer also contains your parts list.

**Help test KOMPAS import.** [Try the full or frameless A4 example](https://oopssec.github.io/splan2dxf/splan-to-kompas/#trial). Reply in [issue #36](https://github.com/OopsSec/splan2dxf/issues/36) with the KOMPAS version, FRW or CDW, the distance between the centres of XT1 and XT2 and any differences from the PDF.

<a href="https://oopssec.github.io/splan2dxf/compare-splan/#compare"><img src="docs/overview.svg" width="840" alt="Sheet 2 is selected. R1 is 470 Ω in both the circuit and the parts list. Compare sheets 1 and 2."></a>

Click the diagram to compare sheets 1 and 2. In the [parts list](https://oopssec.github.io/splan2dxf/splan-to-excel/#sheets), click **R1** on sheet 2 to locate the **470 Ω** resistor.

**For the classroom.** [Download the offline lab (ZIP)](https://oopssec.github.io/splan2dxf/splan-lab-en.zip), extract it in full and open `START.html` in a desktop browser. The pack includes a viewer, a DXF checker and a printable worksheet. For a phone exercise, [copy the two online tasks for your class](https://oopssec.github.io/splan2dxf/splan-lab/#worksheet).

## Before you print

In the [A4 example](https://oopssec.github.io/splan2dxf/spl8-viewer/#frame), measure between the centres of XT1 and XT2. The model distance is **102 mm**. Fitting the sheet to A4 with 5 mm margins reduces it to about **97.14 mm** on paper. For a [full-size PDF](https://oopssec.github.io/splan2dxf/splan-to-pdf/), choose **Original** and print at 100%.

The [ESKD frame check](docs/VIEWER.md#english) covers selected lines of the frame and title block on A0–A4 sheets. Check connections after moving a symbol in CAD. Its wires can stay behind.

<details>
<summary>Viewer, classroom exercises and CAD compatibility</summary>

- [Open a drawing](https://oopssec.github.io/splan2dxf/spl8-viewer/) and use **Choose sheets** to set the export order for DXF, XLSX, CSV or PDF.
- Extract downloaded ZIPs in full. Keep BMP images beside the DXF.
- [Check a DXF](https://oopssec.github.io/splan2dxf/splan-to-dxf/#inspect) or look up [results by CAD application](docs/COMPATIBILITY.md#english).
- [Try the three-minute lab](https://oopssec.github.io/splan2dxf/splan-lab/), [print the worksheet](https://oopssec.github.io/splan2dxf/splan-lab/#worksheet) or [inspect the A4 layout](https://oopssec.github.io/splan2dxf/splan-lab/#eskd).
- The browser and offline HTML viewer accept up to 16 MiB and 100 sheets per project. [All limits](docs/LIMITS.md#english) · [Other tools](docs/COMPARISON.md#english)
- [Install with Scoop](docs/SCOOP.md#english)

</details>

<details>
<summary>Build and test the command-line converter</summary>

Run from the repository root to export sheet 3 followed by sheet 1.

```sh
go test ./...
go build -buildvcs=false -trimpath -o splan2dxf .
./splan2dxf --quiet --sheets 3,1 -o out examples/variants.spl8
```

[Build](docs/BUILD.md#english) · [CLI](docs/CLI.md#english) · [Tests](verification/README.md) · [Format notes](docs/FORMAT.md#english) · [Changes](docs/CHANGELOG.md) · [MIT](LICENSE) · [Notices](docs/NOTICES.txt)

</details>

## Contribute

Reply in the matching thread with your software version and what you saw on the public sample. No work files or screenshots needed.

- **Desktop** — [KOMPAS import](https://github.com/OopsSec/splan2dxf/issues/36), [A4 frame in AutoCAD](https://github.com/OopsSec/splan2dxf/issues/39) or [selecting R1 with a mouse in demo.dxf](https://github.com/OopsSec/splan2dxf/issues/7). Use [the CAD form](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml) for a different test.
- **Mobile** — [ruler and PDF search](https://github.com/OopsSec/splan2dxf/issues/17) or [parts list in Safari on iPhone or iPad](https://github.com/OopsSec/splan2dxf/issues/13).

[Contributing](.github/CONTRIBUTING.md#english) · [Roadmap](docs/ROADMAP.md#english) · [Suggest a feature](https://github.com/OopsSec/splan2dxf/discussions/categories/ideas)
