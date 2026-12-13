"""Чертежи КОМПАС: листы 01-05.

Запуск:  python scripts\\drawings.py            все листы
         python scripts\\drawings.py 02 04      выбранные
CDW сохраняются в cad/чертежи, PDF в export/drawings, PNG в docs/images/drawings.
"""
import os
import sys

import build_stack as m
from lib import drawing_lib as dl
from lib.drawing_lib import H, V, fmt
from lib.project_paths import CAD_DRAWINGS, DRAWING_EXPORTS, DRAWING_IMAGES

PI_PART = os.path.join(m.PARTS, "Плата Raspberry Pi 4.m3d")
WIDTHS = [9, 56, 28, 28, 27, 22]
HEAD = ["№", "Деталь", "x, мм", "y, мм", "Размер, мм", "Высота, мм"]
ALIGN = ["c", "l", "c", "c", "c", "c"]


def rng(a, b):
    return f"{fmt(a)} … {fmt(b)}"


def save(sheet, name):
    sheet.save(
        str(CAD_DRAWINGS / f"{name}.cdw"),
        png=str(DRAWING_IMAGES / f"{name}.png"),
        pdf=str(DRAWING_EXPORTS / f"{name}.pdf"),
    )
    print("сохранено:", name)


def leaders(view, items, top_y, bottom_y, split, xlo, xhi, gap=7.5, flip=False):
    """Выноски: items - (номер, (x, y) в координатах вида). Детали выше split - полки сверху."""
    up = [(n, p) for n, p in items if (p[1] > split) != flip]
    down = [(n, p) for n, p in items if (p[1] > split) == flip]
    for group, shelf_y in ((up, top_y), (down, bottom_y)):
        xs = dl.spread([p[0] for _, p in group], xlo, xhi, gap)
        for (n, p), sx in zip(group, xs):
            view.position(n, p, (sx, shelf_y))


def table_with_note(sheet, rows, note, pos=(238, 287)):
    sv = sheet.system_view()
    w, h = sv.table(pos, [HEAD] + rows, WIDTHS, align=ALIGN)
    sv.table((pos[0], pos[1] - h - 2), [[note]], [w], row_h=6, text_h=2.5, align=["l"])


# ---------- лист 02: Raspberry Pi 4 ----------
def sheet_02():
    s = dl.Sheet("Raspberry Pi 4 Model B", "Расположение компонентов")
    v = s.view(PI_PART, "#Сверху", (52, 140), 2.0, "Вид сверху")
    c = {name: (x0, y0, x1, y1, h) for name, x0, y0, x1, y1, h, _ in m.PI_CONNECTORS}
    hs = m.HS_H
    rows, items = [], []

    def add(name, x0, y0, x1, y1, size, h, target=None):
        n = len(rows) + 1
        rows.append([n, name, rng(x0, x1), rng(y0, y1), size, h])
        items.append((n, target or ((x0 + x1) / 2, (y0 + y1) / 2)))

    add("USB-C питания", 6.7, -1.2, 15.7, 6.2, "9 × 7,4", "3,2")
    add("micro-HDMI 0", 22.75, -1.2, 29.25, 6.3, "6,5 × 7,5", "3")
    add("micro-HDMI 1", 36.25, -1.2, 42.75, 6.3, "6,5 × 7,5", "3")
    x0, y0, x1, y1, h = c["Аудио 3.5 мм"]
    add("Аудиогнездо (шайба ⌀6)", x0, -m.PI_JACK_OUT, x1, y1, "7 × 12,6", fmt(h))
    for name, label in (("Камера CSI", "Разъём камеры CSI"), ("Дисплей DSI", "Разъём дисплея DSI"),
                        ("GPIO 2x20", "GPIO 2 × 20"), ("PoE 2x2", "PoE 2 × 2")):
        x0, y0, x1, y1, h = c[name]
        add(label, x0, y0, x1, y1, f"{fmt(x1 - x0)} × {fmt(y1 - y0)}", fmt(h))
    for label, yc in (("USB 2.0 × 2", 9.0), ("USB 3.0 × 2", 27.0)):
        add(label, 70.5, yc - 6.6, m.PI_L + m.PORTS_OUT, yc + 6.6, "17,5 × 13,2", "16")
    add("Ethernet", 66.7, 37.75, m.PI_L + m.PORTS_OUT, 53.75, "21,3 × 16", "13,5")
    for name, label in (("Процессор", "Процессор + радиатор"), ("Память RAM", "Память + радиатор"),
                        ("Контроллер USB VL805", "VL805 + радиатор"), ("Ethernet PHY", "Ethernet PHY + радиатор")):
        x0, y0, x1, y1, h = c[name]
        add(label, x0, y0, x1, y1, f"{fmt(x1 - x0)} × {fmt(y1 - y0)}", f"{fmt(h)} + {fmt(hs)}")
    x0, y0, x1, y1, h = c["Модуль Wi-Fi"]
    add("Модуль Wi-Fi", x0, y0, x1, y1, f"{fmt(x1 - x0)} × {fmt(y1 - y0)}", fmt(h))
    x0, y0, x1, y1, d = m.SD_SLOT
    add("microSD (снизу, с картой)", x0, y0, x1, y1, f"{fmt(x1 - x0)} × {fmt(y1 - y0)}", f"−{fmt(d)}",
        target=(x0 + 1.0, (y0 + y1) / 2))
    leaders(v, items, top_y=m.PI_W + 12, bottom_y=-14, split=m.PI_W / 2, xlo=-6, xhi=86)
    # крепёжные отверстия (по официальному чертежу): ⌀2,7, сетка 58 × 49, 3,5 от краёв
    (hx0, hy0), (hx1, hy1) = m.HOLES[0], m.HOLES[3]
    v.lin((0, 0), (hx0, hy0), (0, -24), H)
    v.lin((hx0, hy0), (hx1, hy0), (0, -24), H)
    v.lin((0, 0), (hx0, hy0), (-10, 0), V)
    v.lin((hx0, hy0), (hx0, hy1), (-10, 0), V)
    v.diam((hx1, hy0), m.HOLE_D / 2, 300.0)
    table_with_note(s, rows, "Плата 85 × 56, R3; 4 крепёжных отверстия ⌀2,7 (площадка ⌀6) по сетке "
                             "58 × 49. Высота — над верхом платы Pi.")
    save(s, "02 Raspberry Pi 4")


# ---------- лист 03: плата расширения, контур и вырезы ----------
def sheet_03():
    s = dl.Sheet("Плата расширения 4G", "Контур и вырезы")
    v = s.view(os.path.join(m.PARTS, "Плата расширения.m3d"), "#Сверху", (130, 100), 2.0, "Вид сверху")
    L, W = m.HAT_L, m.HAT_W
    gx0, gx1, gy = m.NOTCH_X0, m.NOTCH_X0 + m.NOTCH_L, W - m.NOTCH_W
    sy0, sy1 = m.SMA_NOTCH_Y0, m.SMA_NOTCH_Y0 + m.SMA_NOTCH_L
    # габариты
    v.lin((0, 0), (L, 0), (0, -14), H)
    v.lin((L, 0), (L, W), (L + 14, 0), V)
    # выемка под GPIO
    v.lin((0, W), (gx0, gy), (0, W + 8), H)
    v.lin((gx0, gy), (gx1, gy), (0, W + 14), H)
    v.lin((gx1, gy), (gx1, W), (gx1 - 6, 0), V)
    # выемка между SMA
    v.lin((0, sy0), (m.SMA_NOTCH_W, sy0), (0, sy0 - 4), H)
    v.lin((0, sy0), (0, sy1), (-16, 0), V)
    v.lin((0, 0), (0, sy0), (-24, 0), V)
    # крепёжные отверстия
    (hx0, hy0), (hx1, hy1) = m.HOLES[0], m.HOLES[3]
    v.lin((0, hy1), (hx0, hy1), (0, W + 30), H)
    v.lin((hx0, hy1), (hx1, hy1), (0, W + 22), H)
    v.lin((hx1, hy1), (L - m.HOLES[0][0], hy1), (0, W + 22), H)
    v.lin((hx0, hy0), (hx0, hy1), (-32, 0), V)
    # вырезы перед SIM
    for x0 in m.SIM_XS:
        v.lin((0, 0) if x0 == m.SIM_XS[0] else (m.SIM_XS[0] + m.SIM_W, m.SIM_NOTCH),
              (x0, m.SIM_NOTCH), (0, -6), H)
        v.lin((x0, m.SIM_NOTCH), (x0 + m.SIM_W, m.SIM_NOTCH), (0, -6), H)
    # вырез над вентилятором и вырез под провода
    cx, cy = m.FAN_CUT_C
    v.lin((0, 0), (cx, cy), (0, -22), H)
    v.lin((L, 0), (cx, cy), (L + 24, 0), V)
    wx0, wy0, wx1, wy1 = m.WIRE_CUT
    v.lin((wx0, wy0), (wx1, wy0), (0, -6), H)
    v.lin((L, 0), (wx1, wy0), (L + 6, 0), V)
    v.lin((wx1, wy0), (wx1, wy1), (L + 6, 0), V)
    v.diam((hx1, hy0), m.HOLE_D / 2, 225.0)
    v.diam(m.FAN_CUT_C, m.FAN_CUT_D / 2, 45.0)
    edge = m.SIM_W + 2 * m.SIM_NOTCH
    note = [[f"Внешние углы R3. Вырезы перед слотами SIM: глубина {fmt(m.SIM_NOTCH)}, боковые стороны "
             f"под 45° (у края {fmt(edge)})."],
            ["6 отверстий ⌀2,7: 4 под стойки (как у Raspberry Pi) и 2 свободных у торца с USB."]]
    s.system_view().table((25, 40), note, [180], row_h=6, text_h=2.5, align=["l"])
    save(s, "03 Плата расширения - контур")


# ---------- лист 04: плата расширения, детали сверху ----------
def sheet_04():
    s = dl.Sheet("Плата расширения 4G", "Детали сверху")
    v = s.view(m.HAT_ASSEMBLY, "#Сверху", (62, 140), 2.0, "Вид сверху")
    rows, items = [], []

    def add(name, box, size, h, target=None):
        x0, y0, x1, y1 = box
        n = len(rows) + 1
        rows.append([n, name, rng(x0, x1), rng(y0, y1), size, h])
        items.append((n, target or ((x0 + x1) / 2, (y0 + y1) / 2)))

    sx1, sy1 = m.SLOT_X1, m.SLOT_Y1
    add("Слот Mini PCIe", (sx1 - m.SLOT_W, sy1 - m.SLOT_L, sx1, sy1), "6 × 30", "10",
        target=(sx1 - 1.0, sy1 - 3.0))
    add("Модуль Quectel EP06-E", (m.MOD_X0, sy1 - m.SLOT_L, sx1 - m.SLOT_W, sy1),
        f"{fmt(m.MOD_VISIBLE)} × 30", "6 … 10")
    for i, (px, py) in enumerate(m.MOD_POSTS, 1):          # стойки под дальним концом модуля
        cx, cy = m.MOD_X0 + px, sy1 - m.SLOT_L + py
        add(f"Стойка модуля {i}", (cx - 2.5, cy - 2.5, cx + 2.5, cy + 2.5), "⌀5", "6 (до модуля)")
    for i, x0 in enumerate(m.SIM_XS, 1):
        add(f"Слот SIM {i}", (x0, m.SIM_NOTCH, x0 + m.SIM_W, m.SIM_NOTCH + m.SIM_L), "12,4 × 13,5", "1,5")
    add("USB-C TYPEC", (m.HAT_L + m.TYPEC_OUT - m.TYPEC_D, m.TYPEC_Y0, m.HAT_L + m.TYPEC_OUT,
                        m.TYPEC_Y0 + m.TYPEC_W), "7,35 × 9,5", "3,2")
    add("USB-C PWR_ONLY", (m.PWR_X_CENTER - m.PWR_W / 2, m.HAT_W - m.TYPEC_D,
                           m.PWR_X_CENTER + m.PWR_W / 2, m.HAT_W), "8,94 × 7,35", "3,2")
    add("Аудиогнездо (шайба ⌀5)", (m.JACK_X - m.JACK_W / 2, -m.JACK_BARREL_OUT, m.JACK_X + m.JACK_W / 2,
                                    m.JACK_L), "6 × 12", "5")
    for name, x0, y0, x1, y1 in m.BUTTONS:
        add(name.replace("Кнопка ", "Кнопка "), (x0, y0, x1, y1), "3,5 × 6", "2,1")
    add("Разъём вентилятора JST XH", m.FAN_JST, "7,5 × 5,75", "10")
    for i, y in enumerate(m.SMA_CENTERS_Y, 1):
        add(f"Разъём SMA {i}", (-m.SMA_OUT, y - m.SMA_SIDE / 2, 0, y + m.SMA_SIDE / 2),
            "10 × 6,5", "ось +0,75", target=(-6.0, y))
    leaders(v, items, top_y=m.HAT_W + 12, bottom_y=-14, split=m.HAT_W / 2, xlo=-12, xhi=78)
    table_with_note(s, rows, "x, y — от краёв платы (контур и вырезы — лист 03); высота — над верхом "
                             "платы расширения.")
    save(s, "04 Плата расширения - детали сверху")


# ---------- лист 05: плата расширения, детали снизу ----------
def sheet_05():
    s = dl.Sheet("Плата расширения 4G", "Детали снизу")
    v = s.view(m.HAT_ASSEMBLY, "#Снизу", (62, 258), 2.0, "Вид снизу")   # вид снизу: (x, -y)
    rows, items = [], []

    def add(name, box, size, h, target=None):
        x0, y0, x1, y1 = box
        n = len(rows) + 1
        rows.append([n, name, rng(x0, x1), rng(y0, y1), size, h])
        tx, ty = target or ((x0 + x1) / 2, (y0 + y1) / 2)
        items.append((n, (tx, -ty)))

    fx, fy = m.FAN_X0, m.FAN_Y0
    add("Вентилятор 30 мм", (fx, fy, fx + m.FAN_SIDE, fy + m.FAN_SIDE), "30 × 30", fmt(m.FAN_T),
        target=(fx + 3.0, fy + 3.0))
    ly = fy + m.FAN_SIDE / 2
    for name, lx in m.LED_CENTERS:
        add(name, (lx - 2.5, ly - 2.5, lx + 2.5, ly + 2.5), "5 × 5", fmt(m.LED_H))
    add("Стабилизатор", m.REG, "10 × 9,5", fmt(m.REG_H))
    wb, wr = m.WIRE_Y_BLACK, m.WIRE_Y_RED          # оси проводов под платой
    add("Провода вентилятора", (fx + m.FAN_SIDE, wb, (m.WIRE_CUT[0] + m.WIRE_CUT[2]) / 2, wr), "⌀1,2",
        "вплотную", target=(60.0, (wb + wr) / 2))
    leaders(v, items, top_y=12, bottom_y=-(m.HAT_W + 12), split=-m.HAT_W / 2, xlo=-12, xhi=84)
    table_with_note(s, rows, "Вид снизу (зеркально виду сверху). x, y — от краёв платы; высота — вниз "
                             "от низа платы расширения.")
    save(s, "05 Плата расширения - детали снизу")


# ---------- лист 01: сборка ----------
def sheet_01():
    s = dl.Sheet("Стек: Raspberry Pi 4 + плата 4G", "Сборка, габариты и высоты")
    sc = 1.5
    top = s.view(m.ASSEMBLY, "#Сверху", (48, 192), sc, "Вид сверху")      # (x, y)
    front = s.view(m.ASSEMBLY, "#Спереди", (48, 112), sc, "Вид спереди")  # (x, h)
    end = s.view(m.ASSEMBLY, "#Справа", (262, 112), sc, "Вид справа")     # (y, h)
    hat0 = m.PCB_T + m.STANDOFF_L
    hat1 = hat0 + m.PCB_T
    mod0, mod1 = hat1 + m.MOD_BOTTOM, hat1 + m.SLOT_H
    wire_top = hat1 + m.FAN_JST_TOTAL + m.WIRE_RISE
    bottom = -m.SD_SLOT[4]
    xr = m.PI_L + m.PORTS_OUT
    # вид спереди: высоты от низа платы Pi, у торца с USB
    for off, h in zip((6, 13, 20, 27), (hat0, hat1, mod0, mod1)):
        front.lin((xr, 0), (xr, h), (xr + off, 0), V)
    front.lin((-m.SMA_OUT, 0), (-m.SMA_OUT, m.PCB_T), (-m.SMA_OUT - 6, 0), V)
    # вид сверху: габарит по длине и ширине
    top.lin((-m.SMA_OUT, 11.0), (xr, 9.0), (0, -9), H)
    top.lin((xr, 0), (xr, m.HAT_W), (xr + 7, 0), V)
    # вид справа: ось SMA, низ вентилятора, верх радиатора процессора
    sma_h = hat0 - m.SMA_DROP + m.SMA_SIDE / 2
    fan_bottom = hat0 - m.FAN_T
    hs_top = m.PCB_T + 2.4 + m.HS_H
    ye = m.HAT_W
    end.lin((ye, 0), (ye, sma_h), (ye + 6, 0), V)
    end.lin((ye, 0), (ye, fan_bottom), (ye + 13, 0), V)
    end.lin((ye, 0), (ye, hs_top), (ye + 20, 0), V)
    # вид справа, слева у винтов: длина стоек и высота «головка нижнего винта - головка верхнего»
    yh = m.HOLES[0][1]
    end.lin((yh, m.PCB_T), (yh, hat0), (-8, 0), V)
    end.lin((yh, -m.HEAD_H), (yh, hat1 + m.HEAD_H), (-16, 0), V)
    sv = s.system_view()
    total = hat1 + 2 * m.HEAD_H
    note = [[f"1. Высоты — от низа платы Raspberry Pi; длина стоек ({fmt(m.STANDOFF_L)}) и высота «головка винта — "
             f"головка винта» ({fmt(total)}) — сами по себе."],
            [f"2. Вид спереди: низ и верх платы расширения ({fmt(hat0)} и {fmt(hat1)}), низ и верх модуля "
             f"({fmt(mod0)} и {fmt(mod1)})."],
            [f"3. Вид справа: ось SMA ({fmt(sma_h)}), низ вентилятора ({fmt(fan_bottom)}), верх радиатора процессора "
             f"({fmt(hs_top)}) — зазор до вентилятора {fmt(fan_bottom - hs_top)}."],
            [f"4. Габарит с выступами {fmt(xr + m.SMA_OUT)} × {fmt(m.HAT_W + m.PI_JACK_OUT)} × "
             f"{fmt(wire_top - bottom)} мм. По высоте от {fmt(bottom)} (слот microSD) "
             f"до {fmt(wire_top)} (петля проводов вентилятора)."]]
    sv.table((25, 62), note, [200], row_h=6, text_h=2.5, align=["l"])
    save(s, "01 Сборка")


SHEETS = {"01": sheet_01, "02": sheet_02, "03": sheet_03, "04": sheet_04, "05": sheet_05}


if __name__ == "__main__":
    kompas, app, _ = dl.k.connect()
    dl.k.close_saved(kompas, app)        # иначе виды возьмут из памяти старые версии деталей
    for key in sys.argv[1:] or list(SHEETS):
        SHEETS[key]()
