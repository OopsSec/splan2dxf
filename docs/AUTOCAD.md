# AutoCAD 2024 Core Console · DXF

[English](#english) · [Русский](#русский) · [#2](https://github.com/aleksandrgapeev824/splan2dxf/issues/2) · [Compatibility / Совместимость](COMPATIBILITY.md)

Windows 11 (10.0.26300), AutoCAD 2024 Core Console (U.61.0.0, `accoreconsole.exe` 24.3.61.0.0, zh-CN).

| DXF | SHA-256 |
| --- | --- |
| [demo.dxf](../examples/demo.dxf) | `6ae158596f8c72b2afb287f665c770ec1d1d36e64dbe7630b0e7219e36f96e98` |
| [indicator.dxf](../examples/indicator.dxf) | `ec65df1f155c9d4ca11c4f66086146ee82343fc78d37663439002236faef00d5` |

## English

### [demo.dxf · 34 mm](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-dxf/#demo)

[Report by magixx259, PR #4](https://github.com/aleksandrgapeev824/splan2dxf/pull/4). AutoCAD stores [PICKSTYLE](https://help.autodesk.com/cloudhelp/2024/ENU/AutoCAD-Core/files/GUID-0F1D2321-E474-48AA-9179-98F17CCCA239.htm) in the registry. Record its original value before step 3 and restore it after the test.

1. Open a copy of the DXF with `/i`. In model space, `DIST` between the circle centres at (14, 54) for `+5 В` and (14, 20) for `GND` returned **34 mm** (`INSUNITS=4`).
2. Plot model extents at 1:1 with `DWG To PDF.pc3`. The PDF showed `+5 В`, `Ключ`, `Красный` and `330 Ω` legibly.
3. Change the TEXT value at handle `112` to `220 Ω` with `entmod`. Set `PICKSTYLE=1`. Use `MOVE` with the Group option to move `GROUP_0008E5` from (0, 0) to (5, 0). The outline, fill, R1 and value moved together. The left wire still ended at (74, 54), leaving a **5 mm gap** to the new edge at x = 79. Check connections after moving a symbol.
4. Plot again, save as a separate 2018 DWG and reopen. The second PDF showed the gap and `220 Ω`. The reopened DWG retained the edit and group positions. A read-only `AUDIT` found no errors.

[Before and after plots by magixx259][followup]. The two crops show the same area. Look at the left end of R1 after the move.

### [indicator.dxf · A4, 102 mm](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-dxf/#indicator)

In the [follow-up check][followup], `DIST` between XT1 (circle `164`, centre 36, 255) and XT2 (circle `168`, centre 36, 153) returned **102 mm**. The contributor compared 162 model entities, 11 group names and the text at all 66 TEXT handles with ezdxf. The distance in their 1:1 vector PDF was approximately **102.02 mm**.

Our [independent test][test] reads fresh DXF exports, checks both distances, moves R1 in a temporary DXF and compares the 66 labels with the reference SVG. The PDF measurement comes from the contributor. [Mouse selection][mouse] and physical print scale remain untested.

## Русский

### [demo.dxf · 34 мм](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-dxf/#demo)

[Отчёт magixx259, PR № 4](https://github.com/aleksandrgapeev824/splan2dxf/pull/4). AutoCAD хранит значение [PICKSTYLE](https://help.autodesk.com/cloudhelp/2024/ENU/AutoCAD-Core/files/GUID-0F1D2321-E474-48AA-9179-98F17CCCA239.htm) в реестре. До шага 3 запишите текущее значение и верните его после проверки.

1. Откройте копию DXF с ключом `/i`. В пространстве модели команда `DIST` показала **34 мм** между центрами окружностей `+5 В` (14, 54) и `GND` (14, 20) при `INSUNITS=4`.
2. Выведите модель по границам объектов в масштабе 1:1 через `DWG To PDF.pc3`. В PDF хорошо читаются `+5 В`, `Ключ`, `Красный` и `330 Ω`.
3. С помощью `entmod` замените значение объекта TEXT с дескриптором `112` на `220 Ω`. Установите `PICKSTYLE=1`. Командой `MOVE` выберите группу `GROUP_0008E5` по имени и переместите её из (0, 0) в (5, 0). Контур, заливка, R1 и номинал переместились вместе. Конец левого провода остался в точке (74, 54). До новой границы при x = 79 образовался **разрыв 5 мм**. После перемещения символа проверьте соединения.
4. Повторите вывод в PDF, сохраните чертёж в отдельном файле DWG 2018 и откройте его заново. Во втором PDF видны разрыв и `220 Ω`. В DWG сохранились новый номинал и положение объектов группы. Команда `AUDIT` в режиме проверки не выявила ошибок.

На [фрагментах PDF от magixx259][followup] показан один и тот же участок до и после сдвига. Слева от R1 виден разрыв.

### [indicator.dxf · А4, 102 мм](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-dxf/#indicator)

При [повторной проверке][followup] команда `DIST` показала **102 мм** между XT1 (окружность `164`, центр 36, 255) и XT2 (окружность `168`, центр 36, 153). Автор отчёта сверил с ezdxf число объектов модели (162), имена 11 групп и содержимое всех 66 объектов TEXT по их дескрипторам. В векторном PDF при масштабе 1:1 он измерил около **102,02 мм**.

Наш [независимый тест][test] проверяет оба расстояния в заново созданных DXF, перемещает R1 во временной копии и сравнивает 66 надписей с эталонным SVG. Замер в PDF приведён по отчёту автора. [Выбор группы мышью][mouse] и масштаб на бумаге ещё не проверены.

[followup]: https://github.com/aleksandrgapeev824/splan2dxf/pull/4#issuecomment-8211195077
[test]: ../verification/verify.py
[mouse]: https://github.com/aleksandrgapeev824/splan2dxf/issues/7
