"""Общие функции для чертежей КОМПАС: лист, ассоциативный вид, размеры, позиционные выноски, таблица."""
from win32com.client import gencache

from . import kompas_lib as k
from .output import export_file, save_document

c2 = gencache.EnsureModule("{75C9F5D0-B5B8-4526-8681-9903C567D2ED}", 0, 1, 0).constants
H, V = c2.ksLinDHorizontal, c2.ksLinDVertical


class Sheet:
    """Лист чертежа A3 (альбомный) с основной надписью."""

    def __init__(self, title, note="Макет для проектирования корпуса", fmt=None):
        self.kompas, self.app, self.api7 = k.connect()
        self.doc = self.app.Documents.AddWithDefaultSettings(c2.ksDocumentDrawing, True)
        self.doc2d = self.api7.IKompasDocument2D(self.doc)
        sheet = self.doc.LayoutSheets.Item(0)
        sheet.Format.Format = c2.ksFormatA3 if fmt is None else fmt
        sheet.Format.VerticalOrientation = False
        sheet.Update()
        stamp = sheet.Stamp
        stamp.Text(1).Str = title
        stamp.Text(3).Str = note
        stamp.Update()
        self.views = self.doc2d.ViewsAndLayersManager.Views

    def view(self, part_path, projection, pos, scale, name):
        """Ассоциативный вид детали или сборки; pos - где на листе начало координат модели."""
        v = self.views.Add(c2.vt_Arbitrary)
        if v is None:
            raise RuntimeError(f"КОМПАС не создал вид «{name}». Проверьте, доступно ли редактирование чертежа.")
        v.X, v.Y = pos
        v.Scale = scale
        v.Name = name
        a = self.api7.IAssociationView(v)
        a.SourceFileName = part_path
        a.ProjectionName = projection
        a.HiddenLinesVisible = False
        v.Update()
        return View(self, v)

    def system_view(self):
        return View(self, self.views.ViewByNumber(0))

    def save(self, cdw, png=None, pdf=None):
        k.close_if_open(self.app, cdw)
        save_document(cdw, self.doc.SaveAs)
        doc5 = self.kompas.ActiveDocument2D()
        if png:
            rp = doc5.RasterFormatParam()
            rp.Init()
            rp.format = 3
            rp.colorType = 3
            rp.extResolution = 150
            export_file(png, lambda path: doc5.SaveAsToRasterFormat(path, rp))
        if pdf:
            export_file(pdf, self.doc.SaveAs)
        return cdw


class View:
    def __init__(self, sheet, view):
        self.sheet, self.v, self.api7 = sheet, view, sheet.api7
        self.symbols = self.api7.ISymbols2DContainer(view)

    def lin(self, p1, p2, p3, orient):
        d = self.symbols.LineDimensions.Add()
        d.X1, d.Y1 = p1
        d.X2, d.Y2 = p2
        d.X3, d.Y3 = p3
        d.Orientation = orient
        self.api7.IDimensionParams(d).TextBase = 0
        d.Update()
        return d

    def diam(self, center, radius, angle):
        d = self.symbols.DiametralDimensions.Add()
        d.Xc, d.Yc = center
        d.Radius, d.Angle = radius, angle
        d.Update()
        return d

    def position(self, number, target, shelf, direction_right=True):
        """Позиционная выноска: номер на полке в точке shelf, стрелка-точка на детали в target."""
        obj = self.symbols.Leaders.Add(c2.ksDrPosLeader)
        pl = self.api7.IPositionLeader(obj)
        pl.Positions.Str = str(number)
        br = self.api7.IBranchs(obj)
        br.X0, br.Y0 = shelf
        br.AddBranchByPoint(-1, target[0], target[1])
        obj.Update()
        return obj

    def table(self, pos, rows, widths, row_h=7.0, text_h=2.5, align=None):
        """Таблица из линий и текстов (так ширины колонок полностью под контролем).

        pos - левый верхний угол на листе; rows - строки (первая - заголовок);
        widths - ширины колонок, мм; align - выравнивание по колонкам ('l' или 'c').
        Рисовать в системном виде (масштаб 1).
        """
        draw = self.api7.IDrawingContainer(self.v)
        x0, y0 = pos
        total_w, total_h = sum(widths), row_h * len(rows)
        align = align or ["c"] * len(widths)

        def line(x1, y1, x2, y2, thick):
            seg = draw.LineSegments.Add()
            seg.X1, seg.Y1, seg.X2, seg.Y2 = x1, y1, x2, y2
            seg.Style = c2.ksCSNormal if thick else c2.ksCSThin
            seg.Update()

        for i in range(len(rows) + 1):
            y = y0 - i * row_h
            line(x0, y, x0 + total_w, y, i in (0, 1, len(rows)))
        x = x0
        for j in range(len(widths) + 1):
            line(x, y0, x, y0 - total_h, True)
            if j < len(widths):
                x += widths[j]
        for i, row in enumerate(rows):
            x = x0
            for j, value in enumerate(row):
                t = draw.DrawingTexts.Add()
                left = align[j] == "l"
                t.X = x + 1.2 if left else x + widths[j] / 2
                t.Y = y0 - (i + 1) * row_h + (row_h - text_h) / 2
                t.Allocation = c2.ksAlLeft if left else c2.ksAlCentre
                text = self.api7.IText(t)
                # Встроенный в PDF шрифт КОМПАСа может не содержать знак минуса U+2212.
                text.Str = str(value).replace("−", "-")
                line = self.api7.ITextLine(text.TextLine(0))
                for n in range(line.Count):      # строка может разбиться на несколько кусков
                    item = line.TextItem(n)
                    self.api7.ITextFont(item).Height = text_h
                    item.Update()
                t.Update()
                x += widths[j]
        return total_w, total_h


def spread(items, lo, hi, gap):
    """Раздвигает точки (позиции полок вдоль оси) так, чтобы между ними было не меньше gap."""
    order = sorted(range(len(items)), key=lambda i: items[i])
    pos = [items[i] for i in order]
    for i in range(1, len(pos)):
        pos[i] = max(pos[i], pos[i - 1] + gap)
    overflow = pos[-1] - hi if pos else 0
    if overflow > 0:
        pos = [p - overflow for p in pos]
        for i in range(len(pos) - 2, -1, -1):
            pos[i] = min(pos[i], pos[i + 1] - gap)
    out = [0.0] * len(items)
    for i, p in zip(order, pos):
        out[i] = max(p, lo)
    return out


def fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",").replace("-", "−")
