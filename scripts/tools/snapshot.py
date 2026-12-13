"""Сохраняет снимки активной модели КОМПАСа в local/картинки.

Запуск:  python scripts\\tools\\snapshot.py имя [#Изометрия #Спереди ...]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import kompas_lib as k
from lib.output import export_file
from lib.project_paths import LOCAL_IMAGES


def main():
    prefix = sys.argv[1]
    views = sys.argv[2:] or ["#Изометрия", "#Спереди"]
    LOCAL_IMAGES.mkdir(parents=True, exist_ok=True)
    kompas, app, api7 = k.connect()
    doc = kompas.ActiveDocument3D()
    projections = doc.GetViewProjectionCollection()
    for view in views:
        projections.GetByName(view).SetCurrent()
        param = doc.RasterFormatParam()
        param.Init()
        param.format = 3  # PNG
        param.colorType = 3  # цветная, иначе получается оттенки серого
        path = LOCAL_IMAGES / f"{prefix}_{view.lstrip('#').lower()}.png"
        if path.resolve().parent != LOCAL_IMAGES.resolve():
            raise ValueError("Укажите имя снимка без пути.")
        export_file(path, lambda out: doc.SaveAsToRasterFormat(out, param))
        print(path)
    projections.GetByName("#Изометрия").SetCurrent()


if __name__ == "__main__":
    main()
