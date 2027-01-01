# Contributing · Участие в разработке

[English](#english) · [Русский](#русский)

## English

Issues, small test cases, documentation improvements and pull requests are welcome in English or Russian. Please follow the [code of conduct](CODE_OF_CONDUCT.md).

### Help without writing code

See [support and feedback](../SUPPORT.md#english) for quick checks, community discussions and bug reports. You can also use the forms for [questions](https://github.com/OopsSec/splan2dxf/issues/new?template=question.yml) and [specific feature requests](https://github.com/OopsSec/splan2dxf/issues/new?template=feature.yml).

Check for an existing test first. A comment with one observation can be enough, including a successful result.

- CAD users can check [FRW or CDW import in KOMPAS](https://github.com/OopsSec/splan2dxf/issues/36), [the A4 frame in AutoCAD](https://github.com/OopsSec/splan2dxf/issues/39) or [group selection in a desktop editor](https://github.com/OopsSec/splan2dxf/issues/7). Use the [CAD form](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml) for other results.
- Phone users can check [measurements and PDF search](https://github.com/OopsSec/splan2dxf/issues/17) or [the Safari parts list on iOS or iPadOS](https://github.com/OopsSec/splan2dxf/issues/13).
- [Feedback on the German guide](https://github.com/OopsSec/splan2dxf/issues/3) is welcome in German. Please quote the label or line you would change.

When reporting a bug, explain how to reproduce it. Include the converter version, error message, sheet number and byte offset if available. A short description is enough. If an example would help, make a new drawing with a single element and check that you can publish it. Remove author details, paths, hidden labels and embedded images. Issues are public. Follow [SECURITY.md](SECURITY.md#english) for sensitive findings.

[Starter tasks](https://github.com/OopsSec/splan2dxf/contribute) · [Build and test the browser app](../site/README.md#english)

### Send a patch

- Fork the project, branch from `main` and keep the patch focused. Discuss changes to export defaults in an issue first.
- Add a regression test covering the old failure. New UI messages need both translations in [locale.go](../internal/converter/locale.go). Keep drawing content independent of the interface language.
- Run `gofmt` on changed Go files, then `go vet ./...` and `go test ./...`. For format changes run the [DXF checks](../verification/README.md). [Build instructions](../docs/BUILD.md) and [format notes](../docs/FORMAT.md) cover the rest.
- Review staged changes for private data. Leave generated drawings, logs, executables and ZIPs out of your pull request. If editing Windows resources, include the regenerated resource object.
- Mention what you tested, what you could not test and any visible differences. Maintainers handle releases. Contributions are submitted under the project's [MIT license](../LICENSE).

Good first contributions include a small synthetic regression case, a correction to a translation, or a reproducible report about font placement or line endings in a particular viewer.

## Русский

Принимаем отчёты об ошибках, минимальные примеры, исправления документации и запросы на слияние на русском и английском. Просьба соблюдать [правила общения](CODE_OF_CONDUCT.md).

### Как помочь без программирования

В [разделе помощи](../SUPPORT.md#русский) есть быстрые проверки, ссылки на обсуждения и форма для ошибок. Также можно заполнить форму [вопроса](https://github.com/OopsSec/splan2dxf/issues/new?template=question.yml) или [предложения конкретной функции](https://github.com/OopsSec/splan2dxf/issues/new?template=feature.yml).

Сначала поищите подходящую тему. Достаточно комментария с одним наблюдением. Успешные результаты тоже полезны.

- В САПР проверьте [перенос в FRW или CDW в КОМПАС](https://github.com/OopsSec/splan2dxf/issues/36), [рамку А4 в AutoCAD](https://github.com/OopsSec/splan2dxf/issues/39) или [выбор группы мышью](https://github.com/OopsSec/splan2dxf/issues/7). Для других результатов есть [форма отчёта](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml).
- На телефоне можно проверить [замер и поиск в PDF](https://github.com/OopsSec/splan2dxf/issues/17) или [перечень элементов в Safari на iPhone и iPad](https://github.com/OopsSec/splan2dxf/issues/13).
- [Замечания к немецкой инструкции](https://github.com/OopsSec/splan2dxf/issues/3) можно оставить по-немецки. Процитируйте строку или подпись, которую предлагаете исправить.

Объясните, как повторить ошибку. Укажите версию конвертера, текст сообщения, номер листа и позицию в файле, если они известны. Достаточно описания. Если хотите показать пример, создайте свою схему с одним элементом. Удалите данные автора, пути, скрытые подписи и встроенные изображения. Обращения видны всем. О проблемах безопасности сообщайте [по отдельной инструкции](SECURITY.md#русский).

[Задачи для начала](https://github.com/OopsSec/splan2dxf/contribute) · [Сборка и проверка сайта](../site/README.md#русский)

### Как предложить исправление

- Создайте форк и отдельную ветку от `main`. Посвятите запрос на слияние одной задаче. Изменение настроек экспорта по умолчанию сначала обсудите в Issue.
- Добавьте тест, воспроизводящий проблему. Для каждого нового сообщения в [locale.go](../internal/converter/locale.go) нужны оба перевода. Язык интерфейса не должен влиять на содержимое чертежа.
- Примените `gofmt` к изменённым файлам Go, выполните `go vet ./...` и `go test ./...`. Для изменений формата запустите [проверку DXF](../verification/README.md). Пригодятся [инструкция по сборке](../docs/BUILD.md#русский) и [описание формата](../docs/FORMAT.md#русский).
- Проверьте, что в коммит не попали личные данные, чертежи, журналы, EXE и архивы. Если правили ресурсы Windows, приложите обновлённый объект ресурсов.
- В описании укажите, что проверили и что осталось проверить. Отметьте видимые изменения. Выпуски готовят сопровождающие проекта. Вклад принимается по [лицензии MIT](../LICENSE).

Для первого вклада можно добавить небольшой синтетический тест, уточнить перевод или показать воспроизводимую проблему со шрифтом либо окончанием линии в конкретной САПР.
