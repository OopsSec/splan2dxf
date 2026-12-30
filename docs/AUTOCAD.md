# AutoCAD 2024 Core Console · DXF

[English](#english) · [Русский](#русский) · [#2](https://github.com/OopsSec/splan2dxf/issues/2) · [Compatibility / Совместимость](COMPATIBILITY.md)

Windows 11 (10.0.26300), AutoCAD 2024 Core Console (U.61.0.0, `accoreconsole.exe` 24.3.61.0.0, zh-CN).

| DXF · revision / версия | SHA-256 |
| --- | --- |
| [demo.dxf](../examples/demo.dxf) | `6ae158596f8c72b2afb287f665c770ec1d1d36e64dbe7630b0e7219e36f96e98` |
| [indicator.dxf · AutoCAD report / отчёт AutoCAD][reported-a4] | `ec65df1f155c9d4ca11c4f66086146ee82343fc78d37663439002236faef00d5` |
| [indicator.dxf · v1.13.2][revised-a4] | `f2da0fef731553320f6a08febf89b0e10ca3425807d7cce70b5c3e83e6e89bde` |

[reported-a4]: https://github.com/OopsSec/splan2dxf/blob/bb59b9e2d69cd4f95726edcc360f70a27bde2fe9/examples/indicator.dxf
[revised-a4]: https://github.com/OopsSec/splan2dxf/blob/3f0cea0f822456b36cb297f8cda4465c9faf0816/examples/indicator.dxf

## English

### [demo.dxf · 34 mm](https://oopssec.github.io/splan2dxf/splan-to-dxf/#demo)

[Report by magixx259, PR #4](https://github.com/OopsSec/splan2dxf/pull/4). AutoCAD stores [PICKSTYLE](https://help.autodesk.com/cloudhelp/2024/ENU/AutoCAD-Core/files/GUID-0F1D2321-E474-48AA-9179-98F17CCCA239.htm) in the registry. Record its original value before step 3 and restore it after the test.

1. Open a copy of the DXF with `/i`. In model space, `DIST` between the circle centres at (14, 54) for `+5 В` and (14, 20) for `GND` returned **34 mm** (`INSUNITS=4`).
2. Plot model extents at 1:1 with `DWG To PDF.pc3`. The PDF showed `+5 В`, `Ключ`, `Красный` and `330 Ω` legibly.
3. Change the TEXT value at handle `112` to `220 Ω` with `entmod`. Set `PICKSTYLE=1`. Use `MOVE` with the Group option to move `GROUP_0008E5` from (0, 0) to (5, 0). The outline, fill, R1 and value moved together. The left wire still ended at (74, 54), leaving a **5 mm gap** to the new edge at x = 79. Check connections after moving a symbol.
4. Plot again, save as a separate 2018 DWG and reopen. The second PDF showed the gap and `220 Ω`. The reopened DWG retained the edit and group positions. A read-only `AUDIT` found no errors.

[Before and after plots by magixx259][followup]. The two crops show the same area. Look at the left end of R1 after the move.

### [indicator.dxf · A4, 102 mm](https://oopssec.github.io/splan2dxf/splan-to-dxf/#indicator)

**Which A4 file?** The [reported drawing][reported-a4] predates the [revised example][revised-a4] linked above. After excluding [six generated header values](ROADMAP.md#baseline), the revisions differ in two document numbers and ten frame lineweights. Both DXFs have the same terminal centres. The revised file still needs a separate AutoCAD run.

In the [follow-up check][followup], `DIST` between XT1 (circle `164`, centre 36, 255) and XT2 (circle `168`, centre 36, 153) returned **102 mm**. The contributor compared 162 model entities, 11 group names and the text at all 66 TEXT handles with ezdxf.

Our [independent test][test] reads fresh DXF exports, checks both distances, moves R1 in a temporary DXF and compares the 66 labels with the reference SVG. [Mouse selection][mouse] and physical print scale remain untested.

#### Measuring the PDF

[magixx259 shared the plot settings and coordinates][plot] for this check.

1. After `REGENALL`, choose model-space Extents (`_E` in `-PLOT`). The reported bounds were (7.988, 4.999) to (205.008, 292.001) mm. Centre the plot with `DWG To PDF.pc3`, ISO full bleed A4 portrait, millimetres, fixed scale `1=1`.
2. In the vector PDF, find the two 3 mm terminal outlines and take the centre of each bounding box. On the contributor’s 595 × 842 pt page, these were (97.74, 119.18) and (97.74, 408.38) pt from the top left. The calculation gives 289.20 × 25.4 / 72 ≈ **102.023 mm**. We checked the arithmetic from the report. We did not have the AutoCAD PDF.
3. Our [saved Chromium PDF](../examples/indicator.pdf) measures **102.042 mm** with the [same centre method][measure]. A4 with 5 mm margins and no extra binding allowance gives a different target of **97.14 mm** (102 × 200 / 210). For 1:1, choose Original in the viewer and 100% in the print dialog. Keep model, PDF and paper measurements separate.

## Русский

### [demo.dxf · 34 мм](https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#demo)

[Отчёт magixx259, PR № 4](https://github.com/OopsSec/splan2dxf/pull/4). AutoCAD хранит значение [PICKSTYLE](https://help.autodesk.com/cloudhelp/2024/ENU/AutoCAD-Core/files/GUID-0F1D2321-E474-48AA-9179-98F17CCCA239.htm) в реестре. До шага 3 запишите текущее значение и верните его после проверки.

1. Откройте копию DXF с ключом `/i`. В пространстве модели команда `DIST` показала **34 мм** между центрами окружностей `+5 В` (14, 54) и `GND` (14, 20) при `INSUNITS=4`.
2. Выведите модель по границам объектов в масштабе 1:1 через `DWG To PDF.pc3`. В PDF хорошо читаются `+5 В`, `Ключ`, `Красный` и `330 Ω`.
3. С помощью `entmod` замените значение объекта TEXT с дескриптором `112` на `220 Ω`. Установите `PICKSTYLE=1`. Командой `MOVE` выберите группу `GROUP_0008E5` по имени и переместите её из (0, 0) в (5, 0). Контур, заливка, R1 и номинал переместились вместе. Конец левого провода остался в точке (74, 54). До новой границы при x = 79 образовался **разрыв 5 мм**. После перемещения символа проверьте соединения.
4. Повторите вывод в PDF, сохраните чертёж в отдельном файле DWG 2018 и откройте его заново. Во втором PDF видны разрыв и `220 Ω`. В DWG сохранились новый номинал и положение объектов группы. Команда `AUDIT` в режиме проверки не выявила ошибок.

На [фрагментах PDF от magixx259][followup] показан один и тот же участок до и после сдвига. Слева от R1 виден разрыв.

### [indicator.dxf · А4, 102 мм](https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#indicator)

**Какой А4 проверяли?** В отчёте использован [прежний чертёж][reported-a4]. По ссылке в заголовке открывается [обновлённый пример][revised-a4]. Если исключить [шесть служебных полей заголовка](ROADMAP.md#baseline), отличаются два обозначения документа и толщина десяти линий рамки. Центры клемм в обоих DXF совпадают. Для обновлённого файла нужна отдельная проверка в AutoCAD.

При [повторной проверке][followup] команда `DIST` показала **102 мм** между XT1 (окружность `164`, центр 36, 255) и XT2 (окружность `168`, центр 36, 153). Автор отчёта сверил с ezdxf число объектов модели (162), имена 11 групп и содержимое всех 66 объектов TEXT по их дескрипторам.

Наш [независимый тест][test] проверяет оба расстояния в заново созданных DXF, перемещает R1 во временной копии и сравнивает 66 надписей с эталонным SVG. [Выбор группы мышью][mouse] и масштаб на бумаге ещё не проверены.

#### Как измерить расстояние в PDF

[magixx259 описал настройки печати и координаты][plot]. По ним можно сверить расчёт.

1. После `REGENALL` выберите границы объектов модели (Extents, `_E` в `-PLOT`). В отчёте они проходят от (7.988, 4.999) до (205.008, 292.001) мм. Укажите `DWG To PDF.pc3`, ISO full bleed A4, книжную ориентацию, миллиметры, центрирование и фиксированный масштаб `1=1`.
2. Найдите в векторном PDF два контура клемм диаметром 3 мм. Возьмите центр описывающего прямоугольника каждого контура. На странице автора размером 595 × 842 пт центры находятся в точках (97.74, 119.18) и (97.74, 408.38) пт от левого верхнего угла. Получается 289,20 × 25,4 / 72 ≈ **102,023 мм**. Мы проверили расчёт по координатам из отчёта. Самого PDF из AutoCAD у нас нет.
3. В [нашем PDF из Chromium](../examples/indicator.pdf) [замер по центрам][measure] даёт **102,042 мм**. Для А4 с полями 5 мм и нулевым отступом под подшивку расчётное расстояние уже **97,14 мм** (102 × 200 / 210). Для печати 1:1 оставьте исходный формат в просмотрщике и 100 % в окне печати. Указывайте замеры в модели, в PDF и на бумаге отдельно.

[measure]: ../verification/README.md#xt1-xt2
[plot]: https://github.com/OopsSec/splan2dxf/pull/4#issuecomment-8211926914
[followup]: https://github.com/OopsSec/splan2dxf/pull/4#issuecomment-8211195077
[test]: ../verification/verify.py
[mouse]: https://github.com/OopsSec/splan2dxf/issues/7
