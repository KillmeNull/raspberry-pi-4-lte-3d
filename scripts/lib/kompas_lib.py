"""Общие функции для построения моделей в КОМПАС-3D через COM (API5 + API7)."""
import atexit
import math
import os
from pathlib import Path

import pythoncom
from win32com.client import Dispatch, gencache

from .project_paths import CAD, CAD_DRAWINGS, PARTS
from .output import save_document

API5_ID = "{0422828C-F174-495E-AC5D-D31014DBBE87}"
API7_ID = "{69AC2981-37C0-4379-84FD-5DD2F3C0A520}"

# константы API5
pTop_Part = -1
o3d_planeXOY = 1      # вертикальная; эскиз (x, высота), выдавливание идёт в +Z модели (= -y)
o3d_planeXOZ = 2
o3d_planeYOZ = 3
o3d_sketch = 5
o3d_planeOffset = 14
o3d_polyline, o3d_baseEvolution = 53, 45
o3d_baseExtrusion, o3d_bossExtrusion, o3d_cutExtrusion = 24, 25, 26
dtNormal, dtReverse = 0, 1
etBlind, etThroughAll = 0, 1
# константы API7
ksDocumentPart, ksDocumentAssembly = 4, 5
ksHideMessageYes, ksShowMessage = 1, 0
kdDoNotSaveChanges = 0


def connect():
    """Подключается к запущенному КОМПАСу или запускает его."""
    api5 = gencache.EnsureModule(API5_ID, 0, 1, 0)
    api7 = gencache.EnsureModule(API7_ID, 0, 1, 0)
    kompas = api5.KompasObject(
        Dispatch("Kompas.Application.5")._oleobj_.QueryInterface(
            api5.KompasObject.CLSID, pythoncom.IID_IDispatch))
    app = api7.IApplication(
        Dispatch("Kompas.Application.7")._oleobj_.QueryInterface(
            api7.IApplication.CLSID, pythoncom.IID_IDispatch))
    app.Visible = True
    return kompas, app, api7


def open_assembly(app, path):
    """Убеждается, что активна именно запрошенная сборка."""
    doc = app.Documents.Open(path, True, False)
    if doc is None or Path(app.ActiveDocument.PathName).resolve() != Path(path).resolve():
        raise RuntimeError(f"Не удалось открыть сборку: {path}")


def to_model(x, y, h):
    """Переводит рабочие координаты (x, y в плане, h - высота) в оси КОМПАСа.

    В КОМПАСе вертикаль - ось Y, а ось Y эскиза на плоскости ZX смотрит в -Z.
    """
    return x, h, -y


def rgb(r, g, b):
    """Цвет в формате КОМПАСа (0xBBGGRR)."""
    return (b << 16) | (g << 8) | r


def _close_unchanged(doc):
    if doc.Changed:
        raise RuntimeError(f"Сохраните или закройте документ с изменениями: {doc.PathName}")
    doc.Close(kdDoNotSaveChanges)


def close_if_open(app, path):
    """Закрывает файл перед перестроением, если в нём нет несохранённых правок."""
    docs = app.Documents
    for i in range(docs.Count - 1, -1, -1):
        d = docs.Item(i)
        if d is not None and os.path.normcase(d.PathName) == os.path.normcase(path):
            _close_unchanged(d)


def close_saved(kompas, app):
    """Закрывает сохранённые документы проекта и оставляет пустую деталь.

    Открытые чертежи и сборки держат в памяти загруженные детали: без этого сборка, открытая
    заново, берёт старую версию детали, а не файл с диска. Пустая деталь нужна, чтобы КОМПАС,
    запущенный скриптом, не закрылся вместе с последним документом.
    Заодно до конца скрипта на вопросы КОМПАСа («Перестроить чертёж?» и т.п.) отвечается «Да»,
    иначе окно с вопросом останавливает скрипт.
    """
    folders = {CAD, PARTS, CAD_DRAWINGS}
    atexit.register(setattr, app, "HideMessage", app.HideMessage)
    app.HideMessage = ksHideMessageYes
    new_part(kompas)
    docs = app.Documents
    for i in range(docs.Count - 1, -1, -1):
        d = docs.Item(i)
        if d is None or not d.PathName:
            continue
        path = Path(d.PathName)
        if path.suffix.lower() in {".a3d", ".m3d", ".cdw"} and path.parent.resolve() in folders:
            _close_unchanged(d)


def new_part(kompas):
    doc = kompas.Document3D()
    if not doc.Create(False, True):
        raise RuntimeError("Не удалось создать документ детали")
    return doc, doc.GetPart(pTop_Part)


def offset_plane(part, height):
    """Горизонтальная плоскость на заданной высоте над базовой."""
    pl = part.NewEntity(o3d_planeOffset)
    pd = pl.GetDefinition()
    pd.SetPlane(part.GetDefaultEntity(o3d_planeXOZ))
    pd.direction = True
    pd.offset = height
    if not pl.Create():
        raise RuntimeError("Смещённая плоскость не построилась")
    return pl


def _sketch(part, draw, plane=None):
    """Создаёт эскиз на горизонтальной плоскости (по умолчанию базовая ZX)."""
    sk = part.NewEntity(o3d_sketch)
    sd = sk.GetDefinition()
    sd.SetPlane(plane or part.GetDefaultEntity(o3d_planeXOZ))
    sk.Create()
    draw(sd.BeginEdit())
    sd.EndEdit()
    return sk


def extrude(part, draw, height, down=False, base=False, plane=None, color=None, new_body=False):
    """Выдавливает контур из горизонтальной плоскости: вверх или вниз.

    new_body=True строит отдельное тело. Так грани, лежащие в одной плоскости с гранями
    соседнего тела, не склеиваются с ними и сохраняют свой цвет и границу.
    """
    sk = _sketch(part, draw, plane)
    ent = part.NewEntity(o3d_baseExtrusion if base or new_body else o3d_bossExtrusion)
    d = ent.GetDefinition()
    d.directionType = dtReverse if down else dtNormal
    d.SetSideParam(not down, etBlind, height, 0, False)
    d.SetSketch(sk)
    if not ent.Create():
        raise RuntimeError("Выдавливание не построилось")
    if color is not None:
        ent.SetAdvancedColor(color, 0.5, 0.6, 0.8, 0.8, 1.0, 0.5)
        ent.Update()
    return ent


def cut_through(part, draw):
    """Вырезает контур насквозь в обе стороны от горизонтальной плоскости."""
    sk = _sketch(part, draw)
    ent = part.NewEntity(o3d_cutExtrusion)
    d = ent.GetDefinition()
    d.directionType = 2  # в обе стороны
    d.SetSideParam(True, etThroughAll, 0, 0, False)
    d.SetSideParam(False, etThroughAll, 0, 0, False)
    d.SetSketch(sk)
    if not ent.Create():
        raise RuntimeError("Вырез не построился")
    return ent


def rounded_rect(x0, y0, w, h, r):
    """Возвращает функцию, рисующую прямоугольник со скруглёнными углами."""
    def draw(d2):
        x1, y1 = x0 + w, y0 + h
        d2.ksLineSeg(x0 + r, y0, x1 - r, y0, 1)
        d2.ksLineSeg(x1, y0 + r, x1, y1 - r, 1)
        d2.ksLineSeg(x1 - r, y1, x0 + r, y1, 1)
        d2.ksLineSeg(x0, y1 - r, x0, y0 + r, 1)
        d2.ksArcByAngle(x1 - r, y0 + r, r, 270, 360, 1, 1)
        d2.ksArcByAngle(x1 - r, y1 - r, r, 0, 90, 1, 1)
        d2.ksArcByAngle(x0 + r, y1 - r, r, 90, 180, 1, 1)
        d2.ksArcByAngle(x0 + r, y0 + r, r, 180, 270, 1, 1)
    return draw


def _offset(part, base, distance, direction):
    pl = part.NewEntity(o3d_planeOffset)
    pd = pl.GetDefinition()
    pd.SetPlane(part.GetDefaultEntity(base))
    pd.direction = direction
    pd.offset = distance
    if not pl.Create():
        raise RuntimeError("Смещённая плоскость не построилась")
    return pl


def plane_y(part, y0):
    """Вертикальная плоскость y = y0. Эскиз на ней: (x, h); прямое направление - в сторону -y."""
    if y0 == 0:
        return part.GetDefaultEntity(o3d_planeXOY)
    return _offset(part, o3d_planeXOY, abs(y0), y0 < 0)


def plane_x(part, x0):
    """Вертикальная плоскость x = x0. Эскиз на ней: (y, -h); прямое направление - в сторону -x."""
    if x0 == 0:
        return part.GetDefaultEntity(o3d_planeYOZ)
    return _offset(part, o3d_planeYOZ, abs(x0), x0 < 0)


def _span(d, forward, backward):
    if forward and backward:
        d.directionType = 2
        d.SetSideParam(True, etBlind, forward, 0, False)
        d.SetSideParam(False, etBlind, backward, 0, False)
    elif forward:
        d.directionType = dtNormal
        d.SetSideParam(True, etBlind, forward, 0, False)
    else:
        d.directionType = dtReverse
        d.SetSideParam(False, etBlind, backward, 0, False)


def extrude_span(part, draw, plane, forward=0.0, backward=0.0, color=None):
    """Новое тело: выдавливание от плоскости на forward в прямом направлении и backward в обратном."""
    sk = _sketch(part, draw, plane)
    ent = part.NewEntity(o3d_baseExtrusion)
    d = ent.GetDefinition()
    _span(d, forward, backward)
    d.SetSketch(sk)
    if not ent.Create():
        raise RuntimeError("Выдавливание не построилось")
    if color is not None:
        ent.SetAdvancedColor(color, 0.5, 0.6, 0.8, 0.8, 1.0, 0.5)
        ent.Update()
    return ent


def cut_span(part, draw, plane, forward=0.0, backward=0.0, color=None):
    """Вырез от плоскости; forward/backward - в тех же направлениях, что у extrude_span.

    color - цвет граней, которые образует вырез (иначе они получают цвет детали).
    """
    sk = _sketch(part, draw, plane)
    ent = part.NewEntity(o3d_cutExtrusion)
    d = ent.GetDefinition()
    _span(d, backward, forward)   # у выреза прямое направление противоположно выдавливанию
    d.SetSketch(sk)
    if not ent.Create():
        raise RuntimeError("Вырез не построился")
    if color is not None:
        ent.SetAdvancedColor(color, 0.5, 0.6, 0.8, 0.8, 1.0, 0.5)
        ent.Update()
    return ent


def tube(part, points, diameter, radius, color=None):
    """Новое тело: круглый профиль, протянутый по 3D-ломаной с плавными изгибами.

    points - (x, y, h) в рабочих координатах; первый отрезок должен идти вертикально вверх
    (профиль строится на горизонтальной плоскости в начальной точке); radius - радиус изгибов.
    """
    path = part.NewEntity(o3d_polyline)
    pd = path.GetDefinition()
    for i, p in enumerate(points):
        pd.AddVertex(*to_model(*p), 0 if i in (0, len(points) - 1) else radius)
    if not path.Create():
        raise RuntimeError("Траектория не построилась")
    x, y, h = points[0]
    plane = _offset(part, o3d_planeXOZ, abs(h), h > 0) if h else part.GetDefaultEntity(o3d_planeXOZ)
    sk = _sketch(part, circles([(x, y)], diameter), plane)
    ent = part.NewEntity(o3d_baseEvolution)
    d = ent.GetDefinition()
    d.SetSketch(sk)
    d.PathPartArray().Add(path)
    if not ent.Create():
        raise RuntimeError("Кинематическая операция не построилась")
    if color is not None:
        ent.SetAdvancedColor(color, 0.5, 0.6, 0.8, 0.8, 1.0, 0.5)
        ent.Update()
    return ent


def stadium(cu, cv, w, h):
    """Прямоугольник w x h с полностью скруглёнными короткими сторонами (профиль USB-C)."""
    def draw(d2):
        r = h / 2
        u0, u1 = cu - w / 2 + r, cu + w / 2 - r
        d2.ksLineSeg(u0, cv - r, u1, cv - r, 1)
        d2.ksLineSeg(u1, cv + r, u0, cv + r, 1)
        d2.ksArcByAngle(u1, cv, r, -90, 90, 1, 1)
        d2.ksArcByAngle(u0, cv, r, 90, 270, 1, 1)
    return draw


def rect(x0, y0, x1, y1):
    return polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def circles(centers, diameter):
    def draw(d2):
        for x, y in centers:
            d2.ksCircle(x, y, diameter / 2, 1)
    return draw


def polygon(points, fillets=None):
    """Возвращает функцию, рисующую замкнутый многоугольник по списку вершин.

    fillets - словарь {вершина (x, y): радиус скругления} для нужных углов.
    """
    fillets = fillets or {}

    def draw(d2):
        n = len(points)
        starts, ends = [], []  # где у каждой вершины кончается входящая и начинается исходящая сторона
        for i, p in enumerate(points):
            r = fillets.get(p, 0)
            if not r:
                starts.append(p)
                ends.append(p)
                continue
            a, b = points[i - 1], points[(i + 1) % n]
            ux, uy = a[0] - p[0], a[1] - p[1]
            vx, vy = b[0] - p[0], b[1] - p[1]
            ul, vl = math.hypot(ux, uy), math.hypot(vx, vy)
            ux, uy, vx, vy = ux / ul, uy / ul, vx / vl, vy / vl
            half = math.acos(ux * vx + uy * vy) / 2
            t = r / math.tan(half)
            t1 = (p[0] + ux * t, p[1] + uy * t)
            t2 = (p[0] + vx * t, p[1] + vy * t)
            bx, by = ux + vx, uy + vy
            bl = math.hypot(bx, by)
            c = (p[0] + bx / bl * r / math.sin(half), p[1] + by / bl * r / math.sin(half))
            # поворот налево (выпуклый угол при обходе против часовой) - дуга против часовой
            turn = (p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0])
            d2.ksArcByPoint(c[0], c[1], r, t1[0], t1[1], t2[0], t2[1], 1 if turn > 0 else -1, 1)
            ends.append(t1)
            starts.append(t2)
        for i in range(n):
            (xa, ya), (xb, yb) = starts[i], ends[(i + 1) % n]
            d2.ksLineSeg(xa, ya, xb, yb, 1)
    return draw


def hexagon(across_flats):
    def draw(d2):
        r = across_flats / math.sqrt(3)
        pts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
               for a in range(0, 360, 60)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
            d2.ksLineSeg(xa, ya, xb, yb, 1)
    return draw


def finish_part(app, doc, part, path, name, color):
    """Задаёт имя и цвет, сохраняет деталь и возвращает её объём и центр масс."""
    part.name = name
    part.SetAdvancedColor(color, 0.5, 0.6, 0.8, 0.8, 1.0, 0.5)
    part.Update()
    doc.RebuildDocument()
    save_document(path, doc.SaveAs)
    mp = part.CalcMassInertiaProperties(1)
    return {"v": mp.v, "c": (mp.xc, mp.yc, mp.zc)}
