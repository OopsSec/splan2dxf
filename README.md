# sPlan to DXF

[Русский](README.ru.md) · [Deutsch](docs/QUICKSTART.de.md) · [Help](SUPPORT.md#english)

**splan2dxf** exports each sheet of an ABACOM sPlan 8 (`.spl8`) or [sPlan 7](docs/SPLAN7.md#english) (`.spl7`, beta) schematic as a separate, editable DXF drawing in millimetres.

## Quick start

[**Convert a drawing in your browser**](https://oopssec.github.io/splan2dxf/#convert). Choose a file and download the result. For multiple sheets or embedded images, you get a ZIP. Extract it in full and keep the BMP files beside the DXF.

Your drawing stays on your device. The browser and offline HTML viewer accept projects [up to 16 MiB and 100 sheets](docs/LIMITS.md#english).

[**Download the Windows x64 ZIP**](https://github.com/OopsSec/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip). The EXE is **unsigned**. Before running it, [check the ZIP's SHA-256](docs/SIGNING.md#english) against [the checksum from the same release](https://github.com/OopsSec/splan2dxf/releases/latest/download/SHA256SUMS.txt).

Extract the archive and drop a file or folder onto `SPlan8ToDXF.exe`. The drawings appear beside the source files. Open `SPlanViewer.html` to view drawings offline.

## Check the scale

Convert [indicator.spl8](https://oopssec.github.io/splan2dxf/indicator.spl8) or open the [reference DXF](https://oopssec.github.io/splan2dxf/indicator.dxf). The centres of terminals XT1 and XT2 in the [A4 sample](https://oopssec.github.io/splan2dxf/spl8-viewer/#a4) should be **102 mm** apart. In AutoCAD, use `_DIST` in model space to [measure the distance](https://oopssec.github.io/splan2dxf/splan-to-dxf/#dist).

After moving a component in CAD, check the connections at its pins. The wires can stay in their original positions.

<details>
<summary>AutoCAD, KOMPAS-3D and DXF checks</summary>

To make a DWG copy, open the DXF in [AutoCAD](https://oopssec.github.io/splan2dxf/splan-to-dxf/#autocad) and choose **Save As**.

A separate [AutoCAD 2024 Core Console test](docs/AUTOCAD.md#english) measured 34 mm between terminal centres in [demo.dxf](https://oopssec.github.io/splan2dxf/demo.dxf). Moving R1 by 5 mm left a 5 mm gap at the wire. The edited resistor value was still present after reopening the DWG.

In [KOMPAS-3D](https://oopssec.github.io/splan2dxf/splan-to-kompas/), open the DXF as an FRW fragment or insert it into a CDW drawing. Import of our samples into KOMPAS is still unverified. If the drawing already has a title block, the viewer can export a [copy without the frame](https://oopssec.github.io/splan2dxf/splan-to-kompas/#trial). Removing the `SP_FRAME` layer also removes any parts list on that layer.

[Check a DXF](https://oopssec.github.io/splan2dxf/splan-to-dxf/#inspect) · [Test results by CAD application](docs/COMPATIBILITY.md#english) · [Tool comparison](docs/COMPARISON.md#english)

</details>

<details>
<summary>Printing, PDF and ESKD frames</summary>

For a [1:1 print](https://oopssec.github.io/splan2dxf/splan-to-pdf/), select **Original** and print at 100%. Fitting the A4 sample to 5 mm margins with no extra binding allowance reduces the distance between XT1 and XT2 to **97.14 mm** on paper.

The [A4 sample](https://oopssec.github.io/splan2dxf/spl8-viewer/#frame) shows the [ESKD frame check](docs/VIEWER.md#english). It checks selected frame and title block lines on A0–A4 sheets.

</details>

<details>
<summary>Sheet selection, drawing comparison and parts lists</summary>

In the [viewer](https://oopssec.github.io/splan2dxf/spl8-viewer/), use **Choose sheets** to set the export order for DXF, XLSX, CSV or PDF.

[Compare the first two sheets](https://oopssec.github.io/splan2dxf/compare-splan/#compare) and select R1 in the [parts list](https://oopssec.github.io/splan2dxf/splan-to-excel/#sheets) on sheet 2. The drawing highlights the 470 Ω resistor.

![Sheet 2. R1 is 470 Ω in both the circuit and the parts list.](docs/overview.svg)

</details>

<details>
<summary>Classroom materials</summary>

For offline use, extract the entire [lab ZIP](https://oopssec.github.io/splan2dxf/splan-lab-en.zip) and open `START.html` in a desktop browser. It includes a viewer, a DXF checker and a printable worksheet.

[Three-minute lab](https://oopssec.github.io/splan2dxf/splan-lab/) · [Two phone exercises and a QR worksheet](https://oopssec.github.io/splan2dxf/splan-lab/#worksheet) · [A4 layout](https://oopssec.github.io/splan2dxf/splan-lab/#eskd)

</details>

<details>
<summary>Scoop installation, build and tests</summary>

On Windows, you can [install with Scoop](docs/SCOOP.md#english). To test the source and export sheet 3 followed by sheet 1, run these commands from the repository root.

```sh
go test ./...
go build -buildvcs=false -trimpath -o splan2dxf .
./splan2dxf --quiet --sheets 3,1 -o out examples/variants.spl8
```

[Build](docs/BUILD.md#english) · [CLI](docs/CLI.md#english) · [Tests](verification/README.md) · [Format notes](docs/FORMAT.md#english) · [Changes](docs/CHANGELOG.md) · [MIT](LICENSE) · [Notices](docs/NOTICES.txt)

</details>

<details>
<summary>Report a test result</summary>

Include your software version and what you saw on the sample. No work files or screenshots needed.

- For [KOMPAS-3D import](https://github.com/OopsSec/splan2dxf/issues/36), include the file format (FRW or CDW), the XT1–XT2 centre distance and any differences from the PDF.
- [Revised A4 frame in AutoCAD](https://github.com/OopsSec/splan2dxf/issues/39) · [Selecting R1 with a mouse in demo.dxf](https://github.com/OopsSec/splan2dxf/issues/7) · [Other CAD tests](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml)
- [Ruler and PDF search on mobile](https://github.com/OopsSec/splan2dxf/issues/17) · [Parts list in Safari on iPhone or iPad](https://github.com/OopsSec/splan2dxf/issues/13)

</details>

## Project listings and testing

- [QElectroTech](https://github.com/qelectrotech/qelectrotech-source-mirror/pull/2403) credits OopsSec for reporting missing objects near the bottom of a sheet. See the [test cases and results](docs/COMPARISON.md#qelectrotech).
- [Awesome WebAssembly Applications](https://github.com/mcuking/Awesome-WebAssembly-Applications#online-productive-tools) describes the in-browser Go converter and supported sPlan versions.
- [Scoop Directory](https://github.com/rasa/scoop-directory/blob/master/by-bucket.md#back_OopsSec_splan2dxf) lists the Windows package and its Scoop bucket.

[Contributing](.github/CONTRIBUTING.md#english) · [Roadmap](docs/ROADMAP.md#english) · [Suggest a feature](https://github.com/OopsSec/splan2dxf/discussions/categories/ideas)
