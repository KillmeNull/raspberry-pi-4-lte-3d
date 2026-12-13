"""Сравнивает фото из local/фото с рендерами и сохраняет результат в local/картинки.

Запуск:  python scripts\\tools\\compare_photos.py   (после render_views.py)
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image, ImageChops, ImageDraw, ImageFont

from lib.project_paths import LOCAL_IMAGES, PHOTOS, RENDERS
from lib.output import export_file

# (подпись, файл фото, рамка обрезки фото в долях кадра, файл рендера)
PAIRS = [
    ("Вид сверху", "7.jpg", (0.05, 0.07, 0.92, 0.91), "рендер_сверху.png"),
    ("Со стороны антенн и HDMI", "5.jpg", (0.14, 0.04, 0.95, 0.83), "рендер_угол_SMA_HDMI.png"),
    ("Со стороны антенн и GPIO", "6.jpg", (0.08, 0.03, 0.89, 0.82), "рендер_угол_SMA_GPIO.png"),
    ("Сверху со стороны HDMI", "8.jpg", (0.07, 0.06, 0.98, 0.94), "рендер_сверху_спереди.png"),
    ("С торца, где антенны", "4.jpg", (0.14, 0.06, 0.86, 0.76), "рендер_торец_SMA.png"),
]

CELL_W, CELL_H, PAD, HEAD = 1100, 800, 30, 90
BG, INK, MUTED = (245, 246, 248), (25, 28, 33), (110, 116, 125)


def font(size, bold=False):
    for name in (("arialbd.ttf", "segoeuib.ttf") if bold else ("arial.ttf", "segoeui.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def trim_white(im, margin=60):
    """Обрезает белые поля рендера."""
    diff = ImageChops.difference(im, Image.new("RGB", im.size, "white"))
    box = diff.getbbox()
    if not box:
        return im
    x0, y0, x1, y1 = box
    return im.crop((max(0, x0 - margin), max(0, y0 - margin),
                    min(im.width, x1 + margin), min(im.height, y1 + margin)))


def fit(im, color):
    """Вписывает картинку в ячейку, не искажая пропорции."""
    cell = Image.new("RGB", (CELL_W, CELL_H), color)
    im = im.copy()
    im.thumbnail((CELL_W, CELL_H), Image.LANCZOS)
    cell.paste(im, ((CELL_W - im.width) // 2, (CELL_H - im.height) // 2))
    return cell


def pair_image(title, photo_file, crop, render_file):
    photo = Image.open(os.path.join(PHOTOS, photo_file)).convert("RGB")
    w, h = photo.size
    photo = photo.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    render = trim_white(Image.open(RENDERS / render_file).convert("RGB"))
    out = Image.new("RGB", (2 * CELL_W + 3 * PAD, CELL_H + HEAD + PAD), BG)
    draw = ImageDraw.Draw(out)
    draw.text((PAD, 22), title, font=font(44, bold=True), fill=INK)
    for i, (label, cell) in enumerate((("фото", fit(photo, (20, 20, 20))),
                                       ("модель в КОМПАС-3D", fit(render, "white")))):
        x = PAD + i * (CELL_W + PAD)
        out.paste(cell, (x, HEAD))
        text_w = draw.textlength(label, font=font(30))
        draw.text((x + CELL_W - text_w, 34), label, font=font(30), fill=MUTED)
    return out


def main():
    LOCAL_IMAGES.mkdir(parents=True, exist_ok=True)
    rows = []
    for index, (title, photo_file, crop, render_file) in enumerate(PAIRS, 1):
        row = pair_image(title, photo_file, crop, render_file)
        export_file(LOCAL_IMAGES / f"сравнение_{index}.jpg", lambda path: row.save(path, quality=92))
        rows.append(row)
    sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)), BG)
    y = 0
    for row in rows:
        sheet.paste(row, (0, y))
        y += row.height
    export_file(LOCAL_IMAGES / "сравнение_все.jpg", lambda path: sheet.save(path, quality=90))
    print("готово:", len(rows), sheet.size)


if __name__ == "__main__":
    main()
