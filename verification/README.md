# DXF verification · Проверка DXF

## English

Run the Go unit tests from the repository root with `go test ./...`. They exercise the reader, DXF writer, file handling and command line. The optional end-to-end test below runs the compiled converter and reads the results with ezdxf. Python 3.10 or later is needed only for this check.

```sh
go build -o splan2dxf .
python -m pip install -r verification/requirements.txt
python verification/verify.py ./splan2dxf
```

On Windows use `go build -o splan2dxf.exe .` and `python verification/verify.py .\splan2dxf.exe`. You can also pass the path to an existing executable. The test supplies `--quiet` automatically.

The script generates 19 synthetic projects in a temporary directory, runs a batch conversion and reopens all 22 output sheets. It checks the DXF audit, units, paper size, viewport scale, selected coordinates and colors, group membership, Unicode, visibility, image references and source offsets. Another 17 malformed projects must fail individually with exit code 1, unchanged inputs and no partial outputs. The directory is removed automatically.

These tests check the generated records and values. They do not establish visual equivalence in every CAD application or support for every sPlan feature.

## Русский

Запустите модульные тесты из корня репозитория командой `go test ./...`. Они проверяют чтение схемы, запись DXF, работу с файлами и командную строку. Для дополнительной проверки готовой программы нужен Python 3.10 или новее и библиотека ezdxf.

```powershell
go build -o splan2dxf.exe .
python -m pip install -r verification/requirements.txt
python verification/verify.py .\splan2dxf.exe
```

В Linux и macOS используйте команды из английского раздела. Можно передать путь к уже собранной программе. Скрипт сам добавит параметр `--quiet`.

Скрипт создаёт во временной папке 19 тестовых проектов, запускает пакетную конвертацию и открывает все 22 листов DXF. Проверка охватывает структуру DXF, единицы измерения, формат листа, масштаб видового экрана, контрольные координаты и цвета, группы, текст, видимость, ссылки на BMP и адреса исходных записей. Ещё 17 файлов с ошибками программа должна отклонить по отдельности с кодом 1. Исходники должны остаться без изменений, а частичные результаты не должны появиться. После проверки временная папка удаляется.

Тесты проверяют записи и их значения. Внешний вид схемы в конкретной САПР и поддержку других возможностей sPlan нужно проверять отдельно.
