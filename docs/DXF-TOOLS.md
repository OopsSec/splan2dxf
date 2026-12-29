# DXF tools for sPlan drawings · Инструменты для проверки DXF из sPlan

[Checks / Результаты](#checks) · [English](#english) · [Русский](#русский) · [Demo DXF / Пример DXF](../examples/demo.dxf) · [sPlan readers / Программы для sPlan](COMPARISON.md)

## English

Start with the [original sheet](../examples/demo.spl8) and its [DXF](../examples/demo.dxf). These tools work with DXF, symbols or 3D models. None of the workflows below requires sending your schematic to another service.

| Project | What to look for |
| --- | --- |
| [JSCAD sample files][samples] | [Floor plan][floor] and [splines][splines] exercise readers on other kinds of geometry. Use a circuit with known labels and terminal spacing to test sPlan conversion. The README specifies MIT unless otherwise stated. |
| [Asaye/autocad-dxf][asaye] and [gdsestimating/dxf-parser][gds] | Two JavaScript readers. Match objects by handle, then compare type, layer and text. Check which entities each reader understands before diagnosing a missing fill. Both packages declare MIT. |
| [DXF Floorplan Converter][jdrf] · [source][prototype] | Filters layers and blocks, exports custom JSON and draws SVG. The [entity registry][builders] handles MTEXT but has no TEXT reader. Labels can disappear in this preview even when the DXF contains them. No license file was found in the reviewed tree. |
| [JumpStart 3D][jump] | [Discussion #250][discussion] describes an earlier limitation. The [drawing exporter][body] now offers projected views, scale and units and reports skipped bodies. Its [sketch exporter][sketch] turns text into polylines. For a schematic, check that the value can be edited as text. The [community fork][notice] uses AGPL-3.0-only. |
| [KulmanLab][kul] | Its [guide to units][units] suggests measuring a known feature. If the terminal spacing is about 1.34 instead of 34, check inches versus millimetres before rescaling. The public repository contains the Astro website and guides. Its README says MIT. |
| [QCAD][qcad] and [Bollos00’s component library][boll] | QCAD is a desktop 2D CAD tool. The library provides [electronic][electronic] and [logic][logic] symbols for QCAD and LibreCAD. Use them as a reference for inserting symbols. In our demo the parts are DXF GROUPs, which can be selected together in readers with group support. QCAD core and the symbol library use GPLv3. |

**A missing-label example.** We opened the local copy of the [floor plan prototype][prototype] in Chromium 159.0.8154.112 with networking disabled. The demo’s HTML, CSS and JavaScript matched the repository at `40a34cc`. We selected [demo.dxf](../examples/demo.dxf), left all 15 layers and non-block objects enabled, then downloaded the JSON. Both the SVG preview and JSON contained 6 lines, 4 polylines and 4 circles. The [fallback handler][fallback] skipped 8 TEXT, 2 HATCH and 2 SOLID objects. That explains the 14 visible objects out of 26 in model space. The original DXF stayed intact.

Browse GitHub topics [dxf][topic], [dxf-files][files] and [dxf-editor][editor] for other readers, drawings and editors. These are directories. A listing gives no indication that a tool reads SPL7 or SPL8.

## Русский

Скачайте [лист sPlan](../examples/demo.spl8) и [готовый DXF](../examples/demo.dxf). Для проверки подойдёт открытый пример. Отправлять свою схему сторонним сервисам не нужно.

| Проект | Что полезно при проверке |
| --- | --- |
| [Примеры JSCAD][samples] | [План этажа][floor] и [сплайны][splines] помогают проверить, как программа читает разную геометрию. Для проверки конвертации схемы нужны ещё известные подписи и расстояние между клеммами. В README указана лицензия MIT с оговоркой об отдельных файлах. |
| [Asaye/autocad-dxf][asaye] и [gdsestimating/dxf-parser][gds] | Два модуля JavaScript для чтения DXF. Сопоставляйте объекты по идентификатору (handle), затем сверяйте тип, слой и текст. Если пропала заливка, проверьте, умеет ли программа читать такие объекты. Оба пакета указывают MIT. |
| [DXF Floorplan Converter][jdrf] · [исходный код][prototype] | Позволяет выбрать слои и блоки, выгрузить данные в собственном формате JSON и просмотреть SVG. В [списке обработчиков][builders] есть MTEXT, но нет TEXT. Из-за этого подписи могут исчезнуть при просмотре, хотя сохранились в DXF. В изученной версии файл лицензии не найден. |
| [JumpStart 3D][jump] | В [обсуждении № 250][discussion] описано прежнее ограничение. Теперь [экспорт чертежа][body] позволяет выбрать проекции, масштаб и единицы, а также сообщает, какие тела пропущены. При [экспорте эскизов][sketch] буквы становятся полилиниями. На электрической схеме полезно проверить, можно ли изменить номинал как текст. [Версия сообщества][notice] распространяется под AGPL-3.0-only. |
| [KulmanLab][kul] | В [инструкции по масштабу][units] рекомендуют измерить известный отрезок. Если между клеммами получилось около 1,34 вместо 34, проверьте, в дюймах или миллиметрах показан размер, прежде чем менять масштаб. В открытом репозитории размещены сайт на Astro и документация. В README указана MIT. |
| [QCAD][qcad] и [библиотека компонентов Bollos00][boll] | QCAD позволяет редактировать двумерные чертежи. В библиотеке есть [электронные][electronic] и [логические][logic] элементы для вставки в QCAD и LibreCAD. В нашем примере детали объединены через DXF GROUP. Их можно выделять целиком в САПР с поддержкой групп. Ядро QCAD и библиотека используют GPLv3. |

**Почему в просмотрщике пропали подписи.** Открыли локальную копию [прототипа для планов этажей][prototype] в Chromium 159.0.8154.112 с отключённой сетью. HTML, CSS и JavaScript демо совпали с файлами версии `40a34cc`. Выбрали [demo.dxf](../examples/demo.dxf), оставили включёнными все 15 слоёв и объекты вне блоков, затем скачали JSON. В SVG и JSON получили по 6 отрезков, 4 полилинии и 4 окружности. [Обработчик неизвестных типов][fallback] пропустил 8 объектов TEXT, 2 HATCH и 2 SOLID. Поэтому видны лишь 14 из 26 объектов пространства модели. В исходном DXF остались все 26.

В каталогах GitHub [dxf][topic], [dxf-files][files] и [dxf-editor][editor] собраны программы, чертежи и редакторы. Поддержку SPL7 и SPL8 нужно проверять отдельно у каждого проекта.

[samples]: https://github.com/jscad/sample-files
[floor]: https://github.com/jscad/sample-files/blob/master/dxf/dxf-parser/floorplan.dxf
[splines]: https://github.com/jscad/sample-files/blob/master/dxf/dxf-parser/splines.dxf
[asaye]: https://github.com/Asaye/autocad-dxf
[gds]: https://github.com/gdsestimating/dxf-parser
[jdrf]: https://jdrfelectromag.github.io/dxf-converter-ui-prototype/
[prototype]: https://github.com/skawaguchi/dxf-converter-ui-prototype/tree/40a34cc7442819e83d0fddd4da83d6c0ef9658ad
[builders]: https://github.com/skawaguchi/dxf-converter-ui-prototype/blob/40a34cc7442819e83d0fddd4da83d6c0ef9658ad/src/dxf-converter/builders/builderFactory.js
[fallback]: https://github.com/skawaguchi/dxf-converter-ui-prototype/blob/40a34cc7442819e83d0fddd4da83d6c0ef9658ad/src/dxf-converter/builders/debug.js
[jump]: https://github.com/MaxSikorski/jumpstart-3d
[discussion]: https://github.com/MaxSikorski/jumpstart-3d/discussions/250
[body]: https://github.com/MaxSikorski/jumpstart-3d/blob/798d6d9faea418ec739527ee93fe3c42c6401918/src/bodydrawing.js
[sketch]: https://github.com/MaxSikorski/jumpstart-3d/blob/798d6d9faea418ec739527ee93fe3c42c6401918/src/dxf.js
[notice]: https://github.com/MaxSikorski/jumpstart-3d/blob/798d6d9faea418ec739527ee93fe3c42c6401918/NOTICE.md
[kul]: https://github.com/volodymyr4509/kulmanlab
[units]: https://github.com/volodymyr4509/kulmanlab/blob/0f361e65ea3e6733b00b5dceb063aebe0a6fd970/src/content/blog/en/dxf-wrong-size-units-scale.md
[qcad]: https://github.com/qcad/qcad
[boll]: https://github.com/Bollos00/DXF-ElectronicComponentsLibrary
[electronic]: https://github.com/Bollos00/DXF-ElectronicComponentsLibrary/tree/4a48b4c899a0b27cd22d64b5929e65c2f75460ff/electronic
[logic]: https://github.com/Bollos00/DXF-ElectronicComponentsLibrary/tree/4a48b4c899a0b27cd22d64b5929e65c2f75460ff/digital
[topic]: https://github.com/topics/dxf
[files]: https://github.com/topics/dxf-files
[editor]: https://github.com/topics/dxf-editor

## Checks

[Check a DXF](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-dxf/#inspect) · [Проверить DXF](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-dxf/#inspect) · [DXF prüfen](https://aleksandrgapeev824.github.io/splan2dxf/de/splan-in-dxf/#inspect)

### A4 · 1.7.0

[Indicator](../examples/indicator.dxf) · [Source](../examples/indicator.spl8) · [Run the check](../verification/interop.py)

All three JavaScript readers returned all 66 labels. `autocad-dxf` and `dxf` read 162 model entities each. `dxf-parser` read 158, omitting the four filled junction dots (`HATCH` on `SP_DOT`). Check the two vertical rails in the [PDF](../examples/indicator.pdf) if your viewer omits these connections.

На листе А4 все три модуля прочитали 66 надписей. Из 162 объектов `dxf-parser` пропустил четыре точки соединения проводников. Если на вертикальных шинах нет точек, сверьте их с PDF и проверьте слой `SP_DOT`. Два других модуля прочитали все объекты.

### Reference set / Контрольная выборка

**splan2dxf 1.7.0.** We generated 24 sheets from [21 synthetic projects](../verification/fixtures.py). We used ezdxf as a reference and compared each reader's model-space entities by handle, type, layer and TEXT content. All 24 files passed `ezdxf.audit()` without errors or fixes. The reference includes 86 TEXT records. Two readers trim surrounding spaces in one label. Counts do not test rendering.

Из 21 синтетического проекта получили 24 листа. Сверяли объекты модели по идентификатору, типу, слою и тексту. Аудит ezdxf прошёл на всех листах без ошибок и исправлений. В выборке 86 надписей. Два модуля обрезали крайние пробелы в одной надписи. Проверку внешнего вида в конкретной САПР нужно проводить отдельно.

| Reader / Модуль | Model / Модель | Skipped records / Пропуски | Trimmed labels / Обрезаны пробелы |
| --- | ---: | --- | ---: |
| [ezdxf 1.4.5](https://github.com/mozman/ezdxf) | 158 / 158 | — | 0 |
| [autocad-dxf 1.5.0][asaye] | 158 / 158 | — | 1 |
| [dxf 5.3.1](https://github.com/skymakerolof/dxf) | 149 / 158 | 7 WIPEOUT, 2 IMAGE | 0 |
| [dxf-parser 1.1.2][gds] | 141 / 158 | 7 WIPEOUT, 2 IMAGE, 8 HATCH | 1 |

**Separate demo.** All three JavaScript readers found 8 TEXT labels and 34 mm between the terminal centres. Only 24 of the 26 model entities appeared in dxf-parser. The other two entries are HATCH fills. The SVG produced by `dxf.toSVG()` had zero `<text>` elements even though the parser read the labels. The Asaye test also checked the three groups, their 18 members and reverse references.

**Отдельный пример.** Все три JS-модуля прочитали 8 надписей и подтвердили 34 мм между центрами клемм. В dxf-parser видны 24 из 26 объектов, пропущены две заливки HATCH. В SVG от `dxf.toSVG()` нет элементов `<text>`, хотя сам модуль прочитал надписи. Через Asaye дополнительно проверили три группы, 18 участников и обратные ссылки.

**JSCAD controls / Контрольные файлы JSCAD.** Model space only, excluding paper-space viewports. Указаны объекты пространства модели без видовых экранов на листах.

| File | ezdxf | autocad-dxf | dxf | dxf-parser |
| --- | ---: | ---: | ---: | ---: |
| [floorplan.dxf][floor] | 967 | 967 | 961 | 948 |
| [splines.dxf][splines] | 2 | 2 | 2 | 2 |

For the first drawing `dxf` skipped six LEADER records and `dxf-parser` also missed 13 HATCH records. The local floorplan prototype produced no objects from the two SPLINE records in the second file.

На первом чертеже `dxf` пропустил шесть выносок LEADER, а `dxf-parser` ещё и 13 штриховок HATCH. В локальной копии прототипа DXF Floorplan Converter из двух сплайнов второго файла не отобразился ни один.

[Repeat the demo and synthetic tests / Повторить проверки примера и 24 листов](../verification/README.md#interop). External drawings and third-party programs are not bundled. Сторонние чертежи и программы в комплект не входят.
