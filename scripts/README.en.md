# Rebuild the model

[Русский](README.md) · **English** · [Model and drawings](../README.en.md)

Building the model requires Windows, Python and an editable installation of KOMPAS-3D with COM API5 and API7. The original setup used Python 3.13 and KOMPAS-3D v25 Home with Russian view names.

> [!WARNING]
> Save your work and close the project documents in KOMPAS before running these commands. Use a separate working copy. The scripts attach to the running application, temporarily answer prompts and replace generated files. A successful rebuild overwrites manual edits.

## Setup

Run PowerShell from the repository root. You can open the supplied STEP and PDFs without installing Python.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\scripts\requirements.txt
```

## Full rebuild

[build_stack.py](build_stack.py) stores dimensions in millimetres. See the [measurement guide](../docs/MEASUREMENTS.md#coordinates) for the coordinate system. Run one command at a time. If KOMPAS leaves a modified document open, review and close it before continuing.

```powershell
.\.venv\Scripts\python.exe .\scripts\build_stack.py
.\.venv\Scripts\python.exe .\scripts\drawings.py
.\.venv\Scripts\python.exe .\scripts\export_step.py
.\.venv\Scripts\python.exe .\scripts\tools\render_docs.py
.\.venv\Scripts\python.exe .\scripts\tools\coordinate_diagram.py
```

| Command | Output |
|---|---|
| [build_stack.py](build_stack.py) | [Main assembly](../cad/), [seven parts and a subassembly](../cad/детали/) |
| [drawings.py](drawings.py) | [CDW](../cad/чертежи/), [PDF](../export/drawings/) and [PNG](../docs/images/drawings/) sheets |
| [export_step.py](export_step.py) | [STEP assembly](../export/raspberry-pi-4-lte.step) with 17 components |
| [tools/render_docs.py](tools/render_docs.py) | [14 views](../docs/images/renders/) of the assembly and boards |
| [tools/coordinate_diagram.py](tools/coordinate_diagram.py) | [Coordinate diagram](../docs/images/схема_координат.png) |

To update only the STEP file, build the model and run `export_step.py`. Update both measurement guides by hand if the dimensions change.

## Sheet 01

The [published PDF](../export/drawings/01%20Сборка.pdf) includes the height of the wire loop. Generate the corrected native CDW from the supplied assembly using this command.

```powershell
.\.venv\Scripts\python.exe .\scripts\drawings.py 01
```

Check note 4. The wire loop reaches 33.6 mm above the underside of the Pi, giving a total height of 35.1 mm including the microSD slot. The command also regenerates the PNG and PDF.

## Partial rebuilds

```powershell
.\.venv\Scripts\python.exe .\scripts\build_stack.py hat pi
.\.venv\Scripts\python.exe .\scripts\drawings.py 02 04
```

The first command rebuilds both boards in an existing assembly. Targets are `pi` (Raspberry Pi), `hat` (expansion board), `module` (modem), `sma` (antenna connector), `standoff` and `screws`. Run a full build without arguments when component positions change. The second command regenerates sheets 02 and 04 only.

## Supporting files

- [lib/](lib/) contains the KOMPAS helpers and [project paths](lib/project_paths.py). Keep the directory structure inside `cad/` intact for linked documents.
- [Output handling](lib/output.py) checks STEP, PDF and PNG files before replacement. Existing native documents are backed up in the system temporary directory. If a lock prevents recovery, the error gives the backup location. Recovery applies to each file individually.
- [render_views.py](tools/render_views.py) and [render_hat.py](tools/render_hat.py) capture the active model. Open the main assembly for the latter.
- [snapshot.py](tools/snapshot.py) saves views in `local/картинки/`. Try `python scripts/tools/snapshot.py test "#Сверху"`.
- [compare_photos.py](tools/compare_photos.py) matches renders to photos in `local/фото/`. Adjust `PAIRS` to match your files. Comparisons go to `local/картинки/`. Git ignores the entire `local/` directory.
