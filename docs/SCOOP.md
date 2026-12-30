# Scoop · Windows x64

[English](#english) · [Русский](#русский)

## English

### Install

For the portable ZIP, see [Quick start](../README.md#quick-start). If you already use [Scoop](https://scoop.sh/) and have Git installed, run these commands in PowerShell. The first command adds this project's repository as a package source. The second installs the version pinned in [the manifest](../bucket/splan2dxf.json).

```powershell
scoop bucket add splan2dxf https://github.com/OopsSec/splan2dxf.git
scoop install splan2dxf/splan2dxf
```

Open **sPlan 8 to DXF** from the Start menu to choose files, or run `splan2dxf "Board.spl8"` in the drawing's folder. Each sheet becomes a DXF beside the original. Keep any generated BMP files with the DXF.

For offline viewing, run `scoop prefix splan2dxf`, open the printed folder and double-click `SPlanViewer.html`. Drop a `.spl8` or `.spl7` (beta) file into the browser window.

The Windows executable is unsigned. Scoop checks the archive against the SHA-256 in the manifest. If verification fails, stop and [report the mismatch](https://github.com/OopsSec/splan2dxf/issues).

### Existing bucket

Run `scoop bucket list`. If the source for `splan2dxf` already points to `OopsSec/splan2dxf`, no change is needed. If you added this project before the account rename, open its bucket folder in PowerShell (normally `$HOME\scoop\buckets\splan2dxf`) and run `git remote get-url origin`. Only change the URL if it points to the former project repository. Leave custom forks alone.

```powershell
git remote set-url origin https://github.com/OopsSec/splan2dxf.git
git remote get-url origin
scoop update splan2dxf
```

### Update the manifest (maintainers only)

1. After publishing a [stable release](https://github.com/OopsSec/splan2dxf/releases), download its `SPlan8ToDXF_Win64.zip` and `SHA256SUMS.txt`. Compare `Get-FileHash .\SPlan8ToDXF_Win64.zip -Algorithm SHA256` with the ZIP entry in that file. Stop on a mismatch. The internal `SHA256.txt` covers only the EXE.
2. In [the manifest](../bucket/splan2dxf.json), set `version` to `X.Y.Z`, update the `64bit` URL to the release under `/releases/download/vX.Y.Z/` and set `hash` to the verified ZIP digest. Keep the URL pinned to the tag.
3. Validate against [Scoop's schema](https://github.com/ScoopInstaller/Scoop/blob/master/schema.json). On a clean Windows x64 test account, run `scoop install .\bucket\splan2dxf.json` from the repository root. Check `splan2dxf --quiet --version`, the Start menu shortcut and conversion of a sample. Review the manifest change separately from the release. The [Windows check](../.github/workflows/scoop.yml) installs the published package in a fresh Scoop directory. It checks the cached ZIP against the release checksum, the shortcut target, the offline viewer file and five DXF exports through the installed command.

## Русский

### Установка

Запуск из ZIP описан в разделе [«Быстрый старт»](../README.ru.md#быстрый-старт). Если у вас уже установлены [Scoop](https://scoop.sh/) и Git, выполните команды в PowerShell. Первая добавляет репозиторий проекта как источник пакетов. Вторая устанавливает версию из [манифеста](../bucket/splan2dxf.json).

```powershell
scoop bucket add splan2dxf https://github.com/OopsSec/splan2dxf.git
scoop install splan2dxf/splan2dxf
```

Чтобы выбрать файлы, откройте **sPlan 8 to DXF** в меню «Пуск». Можно также выполнить `splan2dxf "Board.spl8"` в папке с чертежом. Для каждого листа рядом с исходником появится отдельный DXF. Если программа создала файлы BMP, храните их вместе с DXF.

Для просмотра без интернета выполните `scoop prefix splan2dxf`. Откройте папку, которую покажет команда, и дважды щёлкните по `SPlanViewer.html`. Перетащите файл `.spl8` или `.spl7` (бета) в окно браузера.

У программы для Windows нет цифровой подписи. Scoop сверяет SHA-256 архива со значением в манифесте. Если проверка не прошла, остановите установку и [сообщите о расхождении](https://github.com/OopsSec/splan2dxf/issues).

### Обновление источника

Выполните `scoop bucket list`. Если у `splan2dxf` уже указан `OopsSec/splan2dxf`, менять ничего не нужно. Если вы добавили источник до переименования, откройте в PowerShell его папку (обычно `$HOME\scoop\buckets\splan2dxf`) и выполните `git remote get-url origin`. Следующие команды подходят только для прежнего адреса этого проекта. Если вы используете собственный форк, сохраните его адрес.

```powershell
git remote set-url origin https://github.com/OopsSec/splan2dxf.git
git remote get-url origin
scoop update splan2dxf
```

### Обновление манифеста (только для сопровождающих проекта)

1. После публикации [стабильного релиза](https://github.com/OopsSec/splan2dxf/releases) скачайте из него `SPlan8ToDXF_Win64.zip` и `SHA256SUMS.txt`. Сравните результат `Get-FileHash .\SPlan8ToDXF_Win64.zip -Algorithm SHA256` со строкой ZIP в этом файле. При расхождении остановитесь. Внутренний `SHA256.txt` содержит сумму только для EXE.
2. В [манифесте](../bucket/splan2dxf.json) укажите `version` в формате `X.Y.Z`. В разделе `64bit` обновите ссылку на архив из `/releases/download/vX.Y.Z/` и запишите проверенную сумму ZIP в `hash`. Ссылка должна указывать на конкретный тег.
3. Проверьте манифест по [схеме Scoop](https://github.com/ScoopInstaller/Scoop/blob/master/schema.json). В чистой тестовой учётной записи Windows x64 из корня репозитория выполните `scoop install .\bucket\splan2dxf.json`. Проверьте `splan2dxf --quiet --version`, ярлык в меню «Пуск» и конвертацию примера. Проверяйте изменения манифеста отдельно от выпуска программы. [Тест на Windows](../.github/workflows/scoop.yml) устанавливает опубликованный пакет в чистую папку Scoop. Он сверяет ZIP из кеша с контрольной суммой релиза, проверяет путь ярлыка, наличие автономного просмотрщика и экспорт пяти листов DXF через установленную команду.
