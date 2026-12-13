# Как перестроить модель

**Русский** · [English](README.en.md) · [Готовая модель и чертежи](../README.md)

Для построения нужны Windows, Python и КОМПАС-3D с правом редактирования и интерфейсами COM API5 и API7. Исходная среда — Python 3.13 и КОМПАС-3D v25 Home с русскими названиями видов.

> [!WARNING]
> Сохраните работу и закройте документы проекта в КОМПАСе. Запускайте скрипты в отдельной копии. Они подключаются к запущенной программе, временно включают автоматические ответы и заменяют сгенерированные документы. Успешное перестроение заменит ручные правки.

## Подготовка

Запускайте команды PowerShell из корня проекта. Для просмотра готового STEP и PDF эти шаги не нужны.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\scripts\requirements.txt
```

## Полная сборка

Размеры в [build_stack.py](build_stack.py) заданы в миллиметрах. Сверьте их с [таблицами замеров](../docs/ЗАМЕРЫ.md#как-читать-размеры). Выполняйте команды по одной. Если КОМПАС оставил открытый документ с правками, проверьте и закройте его перед следующим шагом.

```powershell
.\.venv\Scripts\python.exe .\scripts\build_stack.py
.\.venv\Scripts\python.exe .\scripts\drawings.py
.\.venv\Scripts\python.exe .\scripts\export_step.py
.\.venv\Scripts\python.exe .\scripts\tools\render_docs.py
.\.venv\Scripts\python.exe .\scripts\tools\coordinate_diagram.py
```

| Команда | Что создаёт |
|---|---|
| [build_stack.py](build_stack.py) | [Главную сборку](../cad/), [семь деталей и подсборку](../cad/детали/) |
| [drawings.py](drawings.py) | [CDW](../cad/чертежи/), [PDF](../export/drawings/) и [PNG](../docs/images/drawings/) |
| [export_step.py](export_step.py) | [Файл STEP](../export/raspberry-pi-4-lte.step) с 17 компонентами |
| [tools/render_docs.py](tools/render_docs.py) | [14 видов](../docs/images/renders/) сборки и плат |
| [tools/coordinate_diagram.py](tools/coordinate_diagram.py) | [Схему координат](../docs/images/схема_координат.png) |

Для нового STEP достаточно перестроить модель и выполнить `export_step.py`. Если размеры изменились, обновите русские и английские таблицы вручную.

## Лист 01

Готовый [PDF](../export/drawings/01%20Сборка.pdf) учитывает петлю проводов вентилятора. Исправленный CDW нужно сгенерировать в КОМПАСе. Существующей сборки для этого достаточно.

```powershell
.\.venv\Scripts\python.exe .\scripts\drawings.py 01
```

Проверьте примечание 4. Верх проводов находится на высоте 33,6 мм от низа платы Raspberry Pi. Полная высота с учётом слота microSD равна 35,1 мм. Команда также обновляет PDF и PNG.

## Выборочное перестроение

```powershell
.\.venv\Scripts\python.exe .\scripts\build_stack.py hat pi
.\.venv\Scripts\python.exe .\scripts\drawings.py 02 04
```

Первая команда обновляет две платы в существующей сборке. Доступны `pi` (Raspberry Pi), `hat` (плата расширения), `module` (модем), `sma` (антенный разъём), `standoff` (стойка) и `screws` (винты). Если изменилось положение деталей, выполните полную сборку без аргументов. Вторая команда обновляет только листы 02 и 04.

## Вспомогательные файлы

- [lib/](lib/) содержит функции для КОМПАСа и [пути проекта](lib/project_paths.py). Сохраняйте структуру папки `cad/`, поскольку от неё зависят ссылки между документами.
- [Модуль сохранения](lib/output.py) проверяет STEP, PDF и PNG до замены. Для существующих документов КОМПАСа он делает резервную копию в системной временной папке. Если файл заблокирован и восстановление не удалось, путь к копии будет указан в ошибке. Защита действует на каждый файл по отдельности.
- [render_views.py](tools/render_views.py) и [render_hat.py](tools/render_hat.py) снимают виды активной модели. Для второго скрипта откройте главную сборку.
- [snapshot.py](tools/snapshot.py) сохраняет отдельные виды в `local/картинки/`. Пример запуска — `python scripts/tools/snapshot.py test "#Сверху"`.
- [compare_photos.py](tools/compare_photos.py) сопоставляет рендеры с фотографиями из `local/фото/`. Настройте список `PAIRS` под свои снимки. Результаты сохраняются в `local/картинки/`. Содержимое `local/` исключено из Git.
