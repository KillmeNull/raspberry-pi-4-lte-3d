"""Виды активной модели КОМПАСа с заданных ракурсов в docs/images/renders.

Запуск:  python scripts\\tools\\render_views.py
Ракурс задаётся направлением от модели к камере в рабочих координатах:
x - от SMA к USB, y - от HDMI к GPIO, h - вверх.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import kompas_lib as k
from lib.output import export_file
from lib.project_paths import RENDERS

VIEWS = {
    "угол_SMA_HDMI": (-0.45, -0.75, 0.50),
    "угол_SMA_GPIO": (-0.70, 0.55, 0.45),
    "угол_USB_HDMI": (0.60, -0.65, 0.50),
    "угол_USB_GPIO": (0.60, 0.60, 0.50),
    "сверху_спереди": (0.0, -0.60, 0.80),
    "торец_SMA": (-0.97, 0.0, 0.25),
    "торец_USB": (0.97, 0.0, 0.25),
    "сверху": (0.0, -0.001, 1.0),
}


def _norm(v):
    length = math.sqrt(sum(c * c for c in v))
    return tuple(c / length for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def set_view(doc, name, direction):
    """Ставит вид: direction - от модели к камере (рабочие координаты), верх экрана - вверх."""
    d = _norm(k.to_model(*direction))
    right = _norm(_cross((0.0, 1.0, 0.0), d))
    up = _cross(d, right)
    views = doc.GetViewProjectionCollection()
    if views.GetByName(name) is not None:
        views.DetachByName(name)
    # ориентацию нужно задать ДО добавления в коллекцию, иначе вид не переключается
    view = views.NewViewProjection()
    view.name = name
    placement = view.GetPlacement()
    placement.SetAxes(*right, *up)
    view.SetPlacement(placement)
    views.Add(view)
    view.SetCurrent()


def render(views=VIEWS, prefix="рендер", kompas=None):
    """Сохраняет виды активной модели в docs/images/renders."""
    RENDERS.mkdir(parents=True, exist_ok=True)
    if kompas is None:
        kompas, app, api7 = k.connect()
    doc = kompas.ActiveDocument3D()
    saved = (doc.hideAllPlanes, doc.hideAllAxis, doc.hideAllPlaces, doc.hideAllCurves, doc.perspective)
    doc.hideAllPlanes = doc.hideAllAxis = doc.hideAllPlaces = doc.hideAllCurves = True
    doc.perspective = True
    try:
        for name, direction in views.items():
            set_view(doc, name, direction)
            param = doc.RasterFormatParam()
            param.Init()
            param.format = 3        # PNG
            param.colorType = 3     # цветная
            param.extResolution = 300
            param.extScale = 3
            path = RENDERS / f"{prefix}_{name}.png"
            export_file(path, lambda out: doc.SaveAsToRasterFormat(out, param))
            print(path)
    finally:
        doc.hideAllPlanes, doc.hideAllAxis, doc.hideAllPlaces, doc.hideAllCurves, doc.perspective = saved
        projections = doc.GetViewProjectionCollection()
        projections.GetByName("#Изометрия").SetCurrent()
        for name in views:
            if projections.GetByName(name) is not None:
                projections.DetachByName(name)


if __name__ == "__main__":
    render()
