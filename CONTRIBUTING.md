# Contributing · Участие в разработке

[English](#english) · [Русский](#русский)

## English

Issues, small test cases, documentation improvements and pull requests are welcome in English or Russian. Please follow the [code of conduct](CODE_OF_CONDUCT.md).

### Report a conversion problem

1. Search [existing issues](https://github.com/aleksandrgapeev824/splan2dxf/issues). If the symptoms differ, open a [new report](https://github.com/aleksandrgapeev824/splan2dxf/issues/new/choose).
2. Include the converter version, operating system, exact sPlan version and the viewer used to open the DXF. Give the expected and actual results. Copy the sheet number and byte offset from any error.
3. If possible, create a new one-element example that you own. Remove author information, paths, hidden labels and embedded images. A screenshot of a tiny fragment often suffices. GitHub issues are public.

For a potentially sensitive finding, see [SECURITY.md](SECURITY.md). Use the feature template to describe unsupported elements and how you would like to edit them in CAD.

### Send a patch

- Fork the project, branch from `main` and keep the patch focused. Discuss changes to export defaults in an issue first.
- Add a regression test covering the old failure. New UI messages need both translations in `locale.go`. Keep drawing content independent of the interface language.
- Run `gofmt` on changed Go files, then `go vet ./...` and `go test ./...`. For format changes run the [DXF checks](verification/README.md). [Build instructions](docs/BUILD.md) and [format notes](docs/FORMAT.md) cover the rest.
- Review staged changes for private data. Leave generated drawings, logs, executables and ZIPs out of your pull request. If editing Windows resources, include the regenerated resource object.
- Mention what you tested, what you could not test and any visible differences. Maintainers handle releases. Contributions are submitted under the project's [MIT license](LICENSE).

Good first contributions include a small synthetic regression case, a correction to a translation, or a reproducible report about font placement or line endings in a particular viewer.

## Русский

Принимаем отчёты об ошибках, минимальные примеры, исправления документации и запросы на слияние на русском и английском. Просьба соблюдать [правила общения](CODE_OF_CONDUCT.md).

### Как сообщить об ошибке

1. Проверьте [открытые и закрытые обращения](https://github.com/aleksandrgapeev824/splan2dxf/issues). Если случай отличается, [создайте новое](https://github.com/aleksandrgapeev824/splan2dxf/issues/new/choose).
2. Укажите версию конвертера, ОС, точную версию sPlan и программу просмотра DXF. Опишите ожидаемый и фактический результат. Если есть ошибка, скопируйте номер листа и смещение записи.
3. По возможности создайте свой пример с одним проблемным элементом. Удалите данные автора, пути, скрытые подписи и встроенные изображения. Часто достаточно снимка небольшого фрагмента. Все обращения видны публично.

Для чувствительных сообщений предусмотрен [отдельный порядок](SECURITY.md). При запросе функции укажите, какого элемента не хватает и как вы хотите редактировать его в САПР.

### Как предложить исправление

- Создайте форк и отдельную ветку от `main`. Посвятите запрос на слияние одной задаче. Изменение настроек экспорта по умолчанию сначала обсудите в Issue.
- Добавьте тест, воспроизводящий проблему. Для каждого нового сообщения в `locale.go` нужны оба перевода. Язык интерфейса не должен влиять на содержимое чертежа.
- Примените `gofmt` к изменённым файлам Go, выполните `go vet ./...` и `go test ./...`. Для изменений формата запустите [проверку DXF](verification/README.md). Пригодятся [инструкция по сборке](docs/BUILD.md#русский) и [описание формата](docs/FORMAT.md#русский).
- Проверьте, что в коммит не попали личные данные, чертежи, журналы, EXE и архивы. Если правили ресурсы Windows, приложите обновлённый объект ресурсов.
- В описании укажите, что проверили и что осталось проверить. Отметьте видимые изменения. Выпуски готовят сопровождающие проекта. Вклад принимается по [лицензии MIT](LICENSE).

Для первого вклада можно добавить небольшой синтетический тест, уточнить перевод или показать воспроизводимую проблему со шрифтом либо окончанием линии в конкретной САПР.
