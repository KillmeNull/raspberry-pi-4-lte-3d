"""Сохранение документов КОМПАСа и проверка результатов экспорта."""
import errno
import filecmp
import os
from pathlib import Path
import shutil
import tempfile
from zipfile import ZipFile


def _validate(path):
    if not path.is_file() or not path.stat().st_size:
        raise RuntimeError(f"Файл не создан или пуст: {path}")

    ext = path.suffix.lower()
    if ext in {".a3d", ".m3d", ".cdw"}:
        with ZipFile(path) as archive:
            if "Contents" not in archive.namelist() or archive.testzip():
                raise RuntimeError(f"Повреждён документ КОМПАСа: {path}")
    elif ext in {".png", ".jpg"}:
        from PIL import Image

        with Image.open(path) as image:
            if image.format != {".png": "PNG", ".jpg": "JPEG"}[ext]:
                raise RuntimeError(f"Неверный формат изображения: {path}")
            image.verify()
        with Image.open(path) as image:
            image.load()
    elif ext in {".pdf", ".step"}:
        start, end = (b"%PDF-", b"%%EOF") if ext == ".pdf" else (b"ISO-10303-21;", b"END-ISO-10303-21;")
        with path.open("rb") as stream:
            header = stream.read(len(start))
            stream.seek(max(0, path.stat().st_size - 1024))
            if header != start or not stream.read().rstrip().endswith(end):
                raise RuntimeError(f"Незавершённый экспорт: {path}")


def _write(path, writer):
    # API7 SaveAs может не возвращать значение. В любом случае проверяем сам файл.
    previous = path.stat().st_mtime_ns if path.exists() else None
    result = writer(str(path))
    if result is not None and not result:
        raise RuntimeError(f"Ошибка сохранения: {path}")
    _validate(path)
    if result is None and previous is not None and path.stat().st_mtime_ns == previous:
        raise RuntimeError(f"Программа не обновила файл: {path}")


def export_file(destination, writer):
    """Готовый экспорт заменяет предыдущую версию только после проверки."""
    dest = Path(destination)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="pi4-export-") as folder:
        staged = Path(folder).resolve() / dest.name
        _write(staged, writer)
        try:
            os.replace(staged, dest)
        except OSError as error:
            if error.errno != errno.EXDEV:
                raise
            # В Windows папка TEMP и проект могут быть на разных дисках.
            save_document(dest, lambda path: shutil.copy2(staged, path))


def save_document(destination, writer):
    """Сохраняет по рабочему пути ради связей КОМПАСа. При ошибке возвращает оригинал."""
    dest = Path(destination)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        _write(dest, writer)
        return

    # При блокировке файла КОМПАСом оставляем резервную копию для восстановления.
    folder = Path(tempfile.mkdtemp(prefix="pi4-backup-")).resolve()
    backup = folder / dest.name
    keep_backup = False
    try:
        shutil.copy2(dest, backup)
        try:
            _write(dest, writer)
        except BaseException:
            try:
                if not dest.is_file() or not filecmp.cmp(backup, dest, shallow=False):
                    shutil.copy2(backup, dest)
            except OSError as error:
                keep_backup = True
                raise RuntimeError(f"Не удалось восстановить {dest}. Исходный файл сохранён в {backup}") from error
            raise
    finally:
        if not keep_backup:
            backup.unlink(missing_ok=True)
            folder.rmdir()
