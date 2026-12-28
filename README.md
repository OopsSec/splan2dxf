<div align="center">
  <img src="res/icon.svg" alt="splan2dxf" width="86">
  <h1>splan2dxf</h1>
  <p>Convert sPlan 8 schematics to editable AutoCAD DXF drawings.</p>
  <p><b>English</b> · <a href="README.ru.md">Русский</a></p>
  <p><a href="https://github.com/aleksandrgapeev824/splan2dxf/releases/latest">Download for Windows x64</a> · <a href="CONTRIBUTING.md">Contribute</a> · <a href="https://github.com/aleksandrgapeev824/splan2dxf/issues/new/choose">Report a problem or suggest a feature</a></p>
</div>

Drop a `.spl8` file onto the executable. Each sheet becomes a DXF next to the source. The converter runs offline and needs no installer, Python, sPlan or AutoCAD.

## Quick start

1. Download **SPlan8ToDXF_Win64.zip** from [Releases](https://github.com/aleksandrgapeev824/splan2dxf/releases/latest). Extract it before running.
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

**Scope.** The reader supports known uncompressed SPLAN80 layouts. Older `.spl` and `.spl7` files require conversion to sPlan 8 first. Unknown layouts can fail with a location in the file. Review fonts, special line endings, masks, arcs and ellipses before plotting. Some curves use their stored vertices. Electrical connectivity and component intelligence are outside the export. This project creates DXF only. [File and resource limits](docs/LIMITS.md#english).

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

- `--lang en` and `--lang ru` override language detection for this run. The default is Russian on Russian-language systems and English otherwise. Windows supplies the native button labels.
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

## Help improve compatibility

Feedback in English or Russian is welcome. Tell us the sPlan version, CAD viewer and which element looks wrong. A small, original sample showing a single issue is especially useful. Please keep private diagrams and personal information out of public reports.

[Contribution guide](CONTRIBUTING.md) · [Format notes](docs/FORMAT.md) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md)

[MIT license](LICENSE) · [Third-party notices](NOTICES.txt). Independent project, unaffiliated with the makers of sPlan or AutoCAD.
