# Windows Authenticode

[English](#english) · [Русский](#русский)

## English

The Windows executable in [v1.11.0](https://github.com/aleksandrgapeev824/splan2dxf/releases/tag/v1.11.0) is **unsigned**. To check a download, compare the first command’s result with `SHA256SUMS.txt` from the same release. Run the second command in the extracted folder. Expect `NotSigned` for this release.

```powershell
Get-FileHash .\SPlan8ToDXF_Win64.zip -Algorithm SHA256
Get-AuthenticodeSignature .\SPlan8ToDXF.exe | Format-List Status, StatusMessage, SignerCertificate, TimeStamperCertificate
```

A matching checksum confirms that the bytes match the reference. A trusted signature also identifies the publisher. [SmartScreen](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation) may still warn about new downloads. The [browser converter](https://aleksandrgapeev824.github.io/splan2dxf/) works without the EXE.

### For maintainers

- For a free open-source option, review the [SignPath Foundation terms](https://signpath.org/terms) and [apply](https://signpath.org/apply). Approval and a separate integration with the reviewed build are required. The Foundation would appear as publisher.
- To display your own organisation as publisher, check availability with a trusted Windows Code Signing issuer. The local build below requires a current certificate in `CurrentUser\My`, its signing provider (e.g. a hardware token) and Windows SDK [SignTool](https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool).

Use a clean, reviewed checkout and follow the [build and test instructions](BUILD.md#english). Run the [PowerShell commands](#powershell) from its root. Enter the full path to the SDK tool, the selected 40-digit hex thumbprint and your issuer's RFC 3161 timestamp URL. Approve the operation locally. Keep private keys, PINs and passwords out of chat, command lines and Git.

The optional build signs and verifies the new EXE before packing it in `dist\signed`. SignTool warnings stop packaging. On failure, discard any previous output. Confirm `Valid`, the expected publisher and a timestamp on the extracted EXE. Check both hashes and run the Windows tests on the exact package to distribute. The default CI still publishes unsigned builds. Switch the release workflow to the verified signed archive and update the links, signing notices and Scoop hash before issuing a signed version.

## Русский

В [версии 1.11.0](https://github.com/aleksandrgapeev824/splan2dxf/releases/tag/v1.11.0) **EXE без цифровой подписи**. Сравните результат первой команды с `SHA256SUMS.txt` из той же версии. Вторую команду выполните в распакованной папке. Для этой версии ожидается `NotSigned`.

```powershell
Get-FileHash .\SPlan8ToDXF_Win64.zip -Algorithm SHA256
Get-AuthenticodeSignature .\SPlan8ToDXF.exe | Format-List Status, StatusMessage, SignerCertificate, TimeStamperCertificate
```

Контрольная сумма позволяет сверить содержимое файла. Доверенная подпись также подтверждает издателя. [SmartScreen](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation) может предупреждать и о новых подписанных программах. [Конвертер в браузере](https://aleksandrgapeev824.github.io/splan2dxf/ru/) работает без EXE.

### Для разработчиков

- Бесплатный вариант для открытых проектов — изучить [условия SignPath Foundation](https://signpath.org/terms) и [подать заявку](https://signpath.org/apply). После одобрения потребуется отдельная интеграция с проверенной сборкой. Издателем будет указан фонд.
- Для подписи от имени организации уточните у удостоверяющего центра доступность сертификата Windows Code Signing. Для локальной сборки нужны действующий сертификат в хранилище `CurrentUser\My`, доступ к его ключу через провайдера, например драйвер токена, и [SignTool](https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool) из Windows SDK.

Проверьте код в чистой копии проекта и выполните [тесты](BUILD.md#русский). Запустите команды ниже из корня проекта. Укажите полный путь к SignTool, отпечаток выбранного сертификата из 40 шестнадцатеричных символов и адрес службы меток времени RFC 3161, рекомендованный вашим удостоверяющим центром. Подтвердите операцию на своём устройстве. Храните закрытый ключ, PIN и пароли вне чата, командной строки и Git.

Скрипт подписывает и проверяет новый EXE до упаковки в `dist\signed`. При предупреждении SignTool сборка останавливается. В этом случае в папке могут остаться файлы прошлой сборки. У распакованного EXE проверьте статус `Valid`, издателя и метку времени. Сверьте обе контрольные суммы и протестируйте на Windows именно тот архив, который будете распространять. Обычная сборка GitHub пока выпускает EXE без подписи. Перед первым подписанным релизом переключите публикацию на проверенный архив, обновите ссылки, сведения о подписи и хеш в Scoop.

## PowerShell

```powershell
Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert |
    Where-Object HasPrivateKey |
    Select-Object Subject, Thumbprint, NotAfter
$tool = Read-Host 'Full path to Windows SDK signtool.exe'
$thumbprint = Read-Host 'Certificate thumbprint'
$tsa = Read-Host 'RFC 3161 timestamp URL'
python scripts/package.py --signtool "$tool" --sign-thumbprint "$thumbprint" --timestamp-url "$tsa"
if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
$folder = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
Expand-Archive -LiteralPath .\dist\signed\SPlan8ToDXF_Win64.zip -DestinationPath $folder
$exe = Join-Path $folder 'SPlan8ToDXF.exe'
Get-AuthenticodeSignature $exe | Format-List Status, StatusMessage, SignerCertificate, TimeStamperCertificate
Get-FileHash $exe -Algorithm SHA256
Get-Content (Join-Path $folder 'SHA256.txt')
Get-FileHash .\dist\signed\SPlan8ToDXF_Win64.zip -Algorithm SHA256
Get-Content .\dist\signed\SHA256SUMS.txt
```
