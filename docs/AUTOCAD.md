# AutoCAD 2024 Core Console · [demo.dxf](../examples/demo.dxf)

[English](#english) · [Русский](#русский) · [#2](https://github.com/aleksandrgapeev824/splan2dxf/issues/2) · [Compatibility / Совместимость](COMPATIBILITY.md)

Windows 11 (10.0.26300), AutoCAD 2024 Core Console (U.61.0.0, `accoreconsole.exe` 24.3.61.0.0, zh-CN).

SHA-256 (`demo.dxf`) `6ae158596f8c72b2afb287f665c770ec1d1d36e64dbe7630b0e7219e36f96e98`

## English

[Report by magixx259, PR #4](https://github.com/aleksandrgapeev824/splan2dxf/pull/4). AutoCAD stores [PICKSTYLE](https://help.autodesk.com/cloudhelp/2024/ENU/AutoCAD-Core/files/GUID-0F1D2321-E474-48AA-9179-98F17CCCA239.htm) in the registry. Record its original value before step 3 and restore it after the test.

1. Open a copy of the DXF with `/i`. In model space, `DIST` between the circle centres at (14, 54) for `+5 В` and (14, 20) for `GND` returned **34 mm** (`INSUNITS=4`).
2. Plot model extents at 1:1 with `DWG To PDF.pc3`. The PDF showed `+5 В`, `Ключ`, `Красный` and `330 Ω` legibly.
3. Change the TEXT value at handle `112` to `220 Ω` with `entmod`. Set `PICKSTYLE=1`. Use `MOVE` with the Group option to move `GROUP_0008E5` from (0, 0) to (5, 0). The outline, fill, R1 and value moved together. The left wire still ended at (74, 54), leaving a **5 mm gap** to the new edge at x = 79. Check connections after moving a symbol.
4. Plot again, save as a separate 2018 DWG and reopen. The second PDF showed the gap and `220 Ω`. The reopened DWG retained the edit and group positions. A read-only `AUDIT` found no errors.

This check covers only this sample. It used command-line group selection. Desktop display, mouse selection and physical print scale were not tested.

## Русский

[Отчёт magixx259, PR № 4](https://github.com/aleksandrgapeev824/splan2dxf/pull/4). AutoCAD хранит значение [PICKSTYLE](https://help.autodesk.com/cloudhelp/2024/ENU/AutoCAD-Core/files/GUID-0F1D2321-E474-48AA-9179-98F17CCCA239.htm) в реестре. До шага 3 запишите текущее значение и верните его после проверки.

1. Откройте копию DXF с ключом `/i`. В пространстве модели команда `DIST` показала **34 мм** между центрами окружностей `+5 В` (14, 54) и `GND` (14, 20) при `INSUNITS=4`.
2. Выведите модель по границам объектов в масштабе 1:1 через `DWG To PDF.pc3`. В PDF хорошо читаются `+5 В`, `Ключ`, `Красный` и `330 Ω`.
3. С помощью `entmod` замените значение объекта TEXT с дескриптором `112` на `220 Ω`. Установите `PICKSTYLE=1`. Командой `MOVE` выберите группу `GROUP_0008E5` по имени и переместите её из (0, 0) в (5, 0). Контур, заливка, R1 и номинал переместились вместе. Конец левого провода остался в точке (74, 54). До новой границы при x = 79 образовался **разрыв 5 мм**. После перемещения символа проверьте соединения.
4. Повторите вывод в PDF, сохраните чертёж в отдельном файле DWG 2018 и откройте его заново. Во втором PDF видны разрыв и `220 Ω`. В DWG сохранились новый номинал и положение объектов группы. Команда `AUDIT` в режиме проверки не выявила ошибок.

Проверен только этот пример. Группу выбирали из командной строки. Отображение в настольной версии, выбор мышью и масштаб на бумаге не проверялись.
