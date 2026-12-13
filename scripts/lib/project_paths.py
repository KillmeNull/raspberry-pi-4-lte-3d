"""Пути к файлам проекта независимо от текущей рабочей папки."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Имена и взаимное расположение этих папок записаны в документах КОМПАСа.
CAD = ROOT / "cad"
PARTS = CAD / "детали"
CAD_DRAWINGS = CAD / "чертежи"

EXPORT = ROOT / "export"
DRAWING_EXPORTS = EXPORT / "drawings"
DOC_IMAGES = ROOT / "docs" / "images"
RENDERS = DOC_IMAGES / "renders"
DRAWING_IMAGES = DOC_IMAGES / "drawings"

LOCAL = ROOT / "local"
PHOTOS = LOCAL / "фото"
LOCAL_IMAGES = LOCAL / "картинки"

# В COM передаём строки с абсолютными путями.
ASSEMBLY = str(CAD / "Стек Pi4 + плата расширения.a3d")
HAT_ASSEMBLY = str(PARTS / "Плата расширения в сборе.a3d")
STEP = EXPORT / "raspberry-pi-4-lte.step"
