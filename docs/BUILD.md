# Build and test · Сборка и проверка

## English

Run commands from the repository root. The module requires Go 1.23 or later. Both CI workflows use [Go 1.27.5](../.github/go-version) with `GOTOOLCHAIN=local` and Python 3.12. To reproduce a published ZIP, build from its tag with the Go version listed there. The native converter uses the Go standard library. Python builds the distribution archive and runs the optional independent DXF checks.

### Console build and tests

```sh
go vet ./...
go test -count=1 -cover ./...
go build -buildvcs=false -trimpath -o ./splan2dxf .
./splan2dxf --quiet --lang en --version
./splan2dxf --quiet -o output drawing.spl8
```

The `-buildvcs=false` option skips Git metadata, so the same command works in a source archive even when a parent directory contains an inaccessible Git checkout.

Replace `drawing.spl8` with a file or folder. Put flags before the input paths. On Windows use `go build -buildvcs=false -trimpath -o splan2dxf.exe .` and run `.\splan2dxf.exe`.

In a Python virtual environment, run the [synthetic verification suite](../verification/README.md). It generates its own inputs, reopens the DXFs with ezdxf and checks error handling.

```sh
python -m pip install -r verification/requirements.txt
python verification/verify.py ./splan2dxf
```

### Windows x64 package

[Local Authenticode signing](SIGNING.md#english) is optional. The default package is unsigned.

Run `python scripts/package.py` on Windows or Linux. The script sets `GOOS=windows`, `GOARCH=amd64`, `GOAMD64=v1`, `CGO_ENABLED=0`, clears `GOFLAGS` and runs the equivalent of this command.

```sh
go build -buildvcs=false -trimpath "-ldflags=-H=windowsgui -s -w" -o SPlan8ToDXF.exe .
```

The script checks the version and embedded resources, verifies the ZIP contents, and writes `SPlan8ToDXF.exe`, `SPlanViewer.html`, `DXFCheck.html`, `SPlan8ToDXF_Win64.zip` and `SHA256SUMS.txt` to `dist/`. The external checksum covers the archive. The enclosed `SHA256.txt` covers the executable. Test the extracted GUI build on Windows from PowerShell, using a fresh destination directory.

```powershell
Expand-Archive -LiteralPath dist/SPlan8ToDXF_Win64.zip -DestinationPath build
python verification/verify.py ./build/SPlan8ToDXF.exe
```

### Resources, contributions and releases

The repository includes `app_windows_amd64.syso`. To reproduce it on Ubuntu with `cpp` and `binutils-mingw-w64-x86-64` installed, run the following check.

```sh
(
  cd res || exit 1
  tmp=$(mktemp)
  trap 'rm -f "$tmp"' EXIT
  x86_64-w64-mingw32-windres --preprocessor=cpp -O coff -i app.rc -o "$tmp" &&
    cmp "$tmp" ../app_windows_amd64.syso
)
```

After intentional changes to the icon, manifest or resource script, regenerate the tracked file from `res/` with the same `windres` command using `-o ../app_windows_amd64.syso`. Include both the sources and the rebuilt resource in the pull request. Format changed Go files with `gofmt -w`, check that `gofmt -l .` prints nothing, add a synthetic regression case and run the tests. Keep private drawings and local exports out of commits.

For a release, update `VERSION` and the version constant in [main.go](../internal/converter/main.go) to `X.Y.Z`. Update both string and numeric versions in `res/app.rc` and the application identity in `res/app.manifest`. Numeric and manifest versions use a fourth zero. Rebuild the resource and review [release notes](RELEASE.md).

After Linux and Windows pass, [CI](../.github/workflows/ci.yml) publishes a new release on a push to `main` when the tip changes `VERSION` relative to its first parent. An initial commit can also publish. A matching `vX.Y.Z` tag push or a manual run on `main` can trigger publication independently. Pull requests only run tests. Existing releases are preserved. A branch run fails if the tag already exists without a release.

## Русский

Выполняйте команды из корня репозитория. Минимальная версия Go в модуле — 1.23. В обоих сценариях CI используются [Go 1.27.5](../.github/go-version) с `GOTOOLCHAIN=local` и Python 3.12. Чтобы воспроизвести опубликованный ZIP, соберите исходники из тега релиза на указанной там версии Go. Для самой программы достаточно стандартной библиотеки Go. Python нужен для упаковки и дополнительной проверки DXF.

### Консольная сборка и тесты

```sh
go vet ./...
go test -count=1 -cover ./...
go build -buildvcs=false -trimpath -o ./splan2dxf .
./splan2dxf --quiet --lang ru --version
./splan2dxf --quiet -o output drawing.spl8
```

Параметр `-buildvcs=false` отключает запись сведений из Git. Это позволяет собрать программу из архива исходников, даже если Git не может прочитать репозиторий в родительской папке.

Замените `drawing.spl8` на путь к файлу или папке. Указывайте ключи перед путями. В Windows соберите консольную версию командой `go build -buildvcs=false -trimpath -o splan2dxf.exe .` и запускайте её через `.\splan2dxf.exe`.

В виртуальном окружении Python запустите [дополнительные тесты](../verification/README.md). Скрипт создаёт тестовые схемы, открывает полученные DXF через ezdxf и проверяет обработку ошибок.

```sh
python -m pip install -r verification/requirements.txt
python verification/verify.py ./splan2dxf
```

### Архив для Windows x64

[Локальная подпись EXE](SIGNING.md#русский) доступна отдельно. По умолчанию сборка выпускается без подписи.

В Windows или Linux выполните `python scripts/package.py`. Скрипт задаёт `GOOS=windows`, `GOARCH=amd64`, `GOAMD64=v1`, `CGO_ENABLED=0`, очищает `GOFLAGS` и собирает графическую версию со следующими параметрами.

```sh
go build -buildvcs=false -trimpath "-ldflags=-H=windowsgui -s -w" -o SPlan8ToDXF.exe .
```

Скрипт проверяет версию, встроенные ресурсы и содержимое архива. В папке `dist/` появятся `SPlan8ToDXF.exe`, `SPlanViewer.html`, `DXFCheck.html`, `SPlan8ToDXF_Win64.zip` и `SHA256SUMS.txt`. Внешняя контрольная сумма относится к ZIP, а `SHA256.txt` внутри архива — к EXE. Для проверки в Windows откройте PowerShell и распакуйте архив в новую папку.

```powershell
Expand-Archive -LiteralPath dist/SPlan8ToDXF_Win64.zip -DestinationPath build
python verification/verify.py ./build/SPlan8ToDXF.exe
```

### Ресурсы, изменения и релизы

В репозитории уже есть файл `app_windows_amd64.syso`. Для проверки в Ubuntu установите `cpp` и `binutils-mingw-w64-x86-64`, затем соберите ресурсы во временный файл и сравните с сохранённой версией.

```sh
(
  cd res || exit 1
  tmp=$(mktemp)
  trap 'rm -f "$tmp"' EXIT
  x86_64-w64-mingw32-windres --preprocessor=cpp -O coff -i app.rc -o "$tmp" &&
    cmp "$tmp" ../app_windows_amd64.syso
)
```

Если меняли значок, манифест или описание ресурсов, повторите команду `windres` из папки `res/` с параметром `-o ../app_windows_amd64.syso`. Включите в pull request исходники и пересобранный ресурс. Обработайте изменённые файлы Go командой `gofmt -w` и убедитесь, что `gofmt -l .` ничего не выводит. Добавьте синтетический пример для проверки изменения и запустите тесты. Не включайте в коммиты личные схемы и локальные результаты конвертации.

Для выпуска обновите `VERSION` и константу версии в [main.go](../internal/converter/main.go) до `X.Y.Z`. В `res/app.rc` измените обе строковые и обе числовые версии, в `res/app.manifest` — версию приложения. В числовых полях и манифесте четвёртая часть версии равна нулю. Пересоберите ресурс и проверьте [описание релиза](RELEASE.md).

После успешных тестов в Linux и Windows [CI](../.github/workflows/ci.yml) публикует релиз при отправке в `main`, если последний коммит изменил `VERSION` по сравнению с первым родительским коммитом. Первая публикация возможна и при начальном коммите. Отправка тега `vX.Y.Z`, совпадающего с версией, или ручной запуск на `main` также позволяют выпустить релиз. Для pull request запускаются только тесты. Существующие релизы сохраняются. Если тег уже есть, а релиз отсутствует, публикация из ветки завершится ошибкой.
