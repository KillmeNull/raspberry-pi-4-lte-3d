"""Строит макет стека: винт -> плата Raspberry Pi 4 -> стойка -> плата расширения -> винт.

Запуск:
    python scripts\\build_stack.py              - все детали и сборка заново
    python scripts\\build_stack.py hat pi       - только указанные детали, сборка просто
                                                  перечитывается (быстрее)
Детали: pi, hat, module, sma, standoff, screws. Полная пересборка нужна, если меняются
положения деталей в сборке (высоты стоек, положение модуля или SMA и т.п.).
"""
import math
import os
import sys

from lib import kompas_lib as k
from lib.output import save_document
from lib.project_paths import ASSEMBLY, HAT_ASSEMBLY, PARTS

# ---------- размеры, мм ----------
TOTAL = 21.5            # измерено: от головки нижнего винта до головки верхнего
PCB_T = 1.5             # измерено: толщина платы (1.45-1.5)
STANDOFF_L = 16.6       # измерено: зазор между платами
HEAD_H = (TOTAL - 2 * PCB_T - STANDOFF_L) / 2   # высота головки винта, из остатка

PI_L, PI_W, PI_R = 85.0, 56.0, 3.0              # плата Pi 4 (официальный чертёж)
HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
HOLE_D = 2.7             # Pi - по официальному чертежу (площадка ⌀6); у платы расширения - ПРЕДПОЛОЖЕНИЕ, не измерено
HAT_L, HAT_W = 85.0, 56.0                       # измерено: габарит платы расширения
# измерено: выемка под GPIO на длинной стороне (y = HAT_W), отсчёт от края с SMA (x = 0)
NOTCH_X0, NOTCH_L, NOTCH_W = 6.6, 51.2, 6.6
# измерено: выемка между SMA на коротком крае x = 0, по центру ширины
# (от края до выемки намерено 15.3; из симметрии выходит 15.25)
SMA_NOTCH_L, SMA_NOTCH_W = 25.5, 6.6
SMA_NOTCH_Y0 = (HAT_W - SMA_NOTCH_L) / 2
HAT_R = 3.0                                     # скругление внешних углов, как у Pi
HAT_FILLETS = {c: HAT_R for c in ((0, 0), (HAT_L, 0), (HAT_L, HAT_W), (0, HAT_W))}
# Слоты SIM у длинного края со стороны HDMI (y = 0), измерено:
SIM_W, SIM_L = 12.4, 13.5       # вдоль платы и поперёк (в сторону вставки карты)
SIM_H = 3.0 - PCB_T             # верх SIM на 3.0 от низа платы расширения
SIM_X0 = 13.0                   # ближний к SMA слот - от края платы с SMA
SIM_GAP = 14.9                  # между слотами (по внешним сторонам намерено 40.0, выходит 39.7)
SIM_NOTCH = 2.0                 # вырез в крае платы перед каждым слотом, ПРИМЕРНО
SIM_XS = [SIM_X0, SIM_X0 + SIM_W + SIM_GAP]
HAT_OUTLINE = [
    (0, 0),
    # вырезы перед SIM: дно шириной со слот, боковые стороны скошены под 45 градусов к краю платы
    (SIM_XS[0] - SIM_NOTCH, 0), (SIM_XS[0], SIM_NOTCH),
    (SIM_XS[0] + SIM_W, SIM_NOTCH), (SIM_XS[0] + SIM_W + SIM_NOTCH, 0),
    (SIM_XS[1] - SIM_NOTCH, 0), (SIM_XS[1], SIM_NOTCH),
    (SIM_XS[1] + SIM_W, SIM_NOTCH), (SIM_XS[1] + SIM_W + SIM_NOTCH, 0),
    (HAT_L, 0), (HAT_L, HAT_W),
    (NOTCH_X0 + NOTCH_L, HAT_W), (NOTCH_X0 + NOTCH_L, HAT_W - NOTCH_W),
    (NOTCH_X0, HAT_W - NOTCH_W), (NOTCH_X0, HAT_W), (0, HAT_W),
    (0, SMA_NOTCH_Y0 + SMA_NOTCH_L), (SMA_NOTCH_W, SMA_NOTCH_Y0 + SMA_NOTCH_L),
    (SMA_NOTCH_W, SMA_NOTCH_Y0), (0, SMA_NOTCH_Y0),
]

STANDOFF_AF = 5.0       # шестигранник стойки "под ключ" (типовой для M2.5)
SCREW_D, SCREW_L, HEAD_D = 2.5, 5.0, 4.5

GREEN, BLACK = k.rgb(0, 130, 60), k.rgb(35, 35, 40)
BRASS, STEEL = k.rgb(205, 165, 60), k.rgb(190, 190, 195)


METAL, PLASTIC, LIGHT = k.rgb(200, 200, 205), k.rgb(30, 30, 30), k.rgb(225, 220, 205)
CHIP = k.rgb(42, 42, 48)

# Разъёмы Pi 4: (название, x0, y0, x1, y1, высота над платой, цвет).
# x - от края с microSD, y - от края с HDMI. Положения центров и высоты (Z) - из официального
# чертежа RP-008343-DS-1; габариты корпусов сняты с того же чертежа по масштабу (точность ~0.3 мм).
PORTS_OUT = 3.0         # выступ USB и Ethernet за торец платы: по чертежу и подтверждён замером
PI_CONNECTORS = [
    ("Аудио 3.5 мм", 54.0 - 3.5, 0.0, 54.0 + 3.5, 12.6, 6.0, PLASTIC),
    ("Камера CSI", 46.5 - 1.5, 11.5 - 11.2, 46.5 + 1.5, 11.5 + 11.2, 5.5, LIGHT),
    ("Дисплей DSI", 4.0 - 1.5, 28.0 - 11.2, 4.0 + 1.5, 28.0 + 11.2, 5.5, LIGHT),
    ("GPIO 2x20", 32.5 - 25.4, 52.5 - 2.54, 32.5 + 25.4, 52.5 + 2.54, 8.5, PLASTIC),
    ("PoE 2x2", 61.5 - 2.54, 46.36 - 2.54, 61.5 + 2.54, 46.36 + 2.54, 8.5, PLASTIC),
    ("Процессор", 29.25 - 7.5, 32.5 - 7.5, 29.25 + 7.5, 32.5 + 7.5, 2.4, METAL),
    # микросхемы под радиаторами (фото 22-28): контуры сняты с официального чертежа по масштабу,
    # высоты - ТИПОВЫЕ для таких корпусов, не измерены
    ("Память RAM", 39.0, 25.0, 50.5, 40.0, 1.0, CHIP),
    ("Контроллер USB VL805", 55.5, 20.0, 63.5, 28.1, 0.9, CHIP),
    ("Ethernet PHY", 55.5, 35.0, 61.4, 41.1, 0.9, CHIP),
    # модуль Wi-Fi/Bluetooth под металлическим экраном: контур с чертежа по масштабу (сходится с
    # фото 24), высота экрана - ТИПОВАЯ
    ("Модуль Wi-Fi", 6.65, 36.15, 17.3, 49.05, 1.3, METAL),
]
# microSD под платой (слот + выступающая карта): в чертеже не задан.
# Выступ карты за край 2.5 и положение по центру ширины - измерено; толщина - ПРИБЛИЗИТЕЛЬНО.
SD_SLOT = (-2.5, 28.0 - 6.0, 13.0, 28.0 + 6.0, 1.5)
# Круглая шайба аудиогнезда Pi за краем y = 0: диаметр = высоте корпуса гнезда (как у гнезда
# на плате расширения), выступ 2.4 - с чертежа по масштабу.
PI_JACK_X, PI_JACK_D, PI_JACK_OUT = 54.0, 6.0, 2.4


# ---------- радиаторы на Pi ----------
# Измерено: радиатор + процессор = 7.6 мм над платой; радиаторы повторяют контур микросхемы и все
# одинаковой высоты -> высота радиатора 7.6 - 2.4 (процессор по чертежу) = 5.2.
# Рёбра - УПРОЩЁННО по фото 22-28: основание 1.0, рёбра 0.8 с шагом ~2 мм вдоль платы;
# на процессоре и памяти рёбра дополнительно разрезаны поперёк (как на фото).
HS_H = 7.6 - 2.4
HS_BASE, HS_FIN, HS_PITCH, HS_GROOVE = 1.0, 0.8, 2.0, 1.0
COPPER = k.rgb(205, 125, 70)
# (название компонента из PI_CONNECTORS, цвет, сколько поперечных пропилов)
HEATSINKS = (("Процессор", BRASS, 2), ("Память RAM", BRASS, 2),
             ("Контроллер USB VL805", BRASS, 0), ("Ethernet PHY", COPPER, 0))


def heatsink(part, name, x0, y0, x1, y1, base_h, color, grooves):
    """Радиатор на микросхеме: гребёнка (основание + рёбра вдоль x) одним контуром."""
    width = y1 - y0
    n = max(2, round((width - HS_FIN) / HS_PITCH) + 1)
    pitch = (width - HS_FIN) / (n - 1)
    b, p, t = -base_h, -(base_h + HS_BASE), -(base_h + HS_H)     # эскиз на плоскости x: (y, -h)
    pts = [(y0, b), (y1, b)]
    for i in reversed(range(n)):
        left = y0 + i * pitch
        right = y1 if i == n - 1 else left + HS_FIN
        pts += [(right, t), (left, t)]
        if i > 0:
            prev_right = y0 + (i - 1) * pitch + HS_FIN
            pts += [(left, p), (prev_right, p)]
    named(k.extrude_span(part, k.polygon(pts), k.plane_x(part, x1), x1 - x0, 0, color),
          f"Радиатор - {name}")
    if grooves:
        top = base_h + HS_BASE
        def slots(d2):
            for j in range(1, grooves + 1):
                xc = x0 + (x1 - x0) * j / (grooves + 1)
                k.rect(xc - HS_GROOVE / 2, top, xc + HS_GROOVE / 2, base_h + HS_H + 1.0)(d2)
        k.cut_span(part, slots, k.plane_y(part, y0 - 1.0), 0, width + 2.0, color)


# ---------- детальные разъёмы ----------
# Внутренние размеры (отверстия, язычки) - типовые для таких разъёмов, не измерены.
USB3_BLUE, CAVITY = k.rgb(20, 105, 215), k.rgb(15, 15, 18)
USBC_OPEN_W, USBC_OPEN_H, USBC_DEPTH = 8.34, 2.56, 6.0     # отверстие USB-C и его глубина
USBC_TONGUE_W, USBC_TONGUE_T, USBC_TONGUE_IN = 6.7, 0.7, 0.9


def named(ent, name):
    ent.name = name
    ent.Update()


def usb_c(part, name, mouth_plane, inner_plane, profile_center, width, length, out, axis_sign):
    """USB-C со скруглёнными торцами, отверстием и язычком.

    mouth_plane - плоскость края платы; разъём уходит от неё на length - out вглубь платы и
    на out наружу. inner_plane - плоскость внутри отверстия, откуда начинается язычок.
    profile_center - центр профиля в координатах эскиза этой плоскости.
    axis_sign = +1, если "прямое направление" плоскости смотрит вглубь платы, иначе -1.
    """
    cu, cv = profile_center
    inside, outside = length - out, out
    fwd, back = (inside, outside) if axis_sign > 0 else (outside, inside)
    named(k.extrude_span(part, k.stadium(cu, cv, width, TYPEC_H), mouth_plane, fwd, back, METAL), name)
    depth_in = USBC_DEPTH - out                       # глубина отверстия от края платы
    fwd, back = (depth_in, out + 1.0) if axis_sign > 0 else (out + 1.0, depth_in)
    k.cut_span(part, k.stadium(cu, cv, USBC_OPEN_W, USBC_OPEN_H), mouth_plane, fwd, back, CAVITY)
    tongue = k.rect(cu - USBC_TONGUE_W / 2, cv - USBC_TONGUE_T / 2,
                    cu + USBC_TONGUE_W / 2, cv + USBC_TONGUE_T / 2)
    tongue_len = USBC_DEPTH - USBC_TONGUE_IN
    fwd, back = (tongue_len, 0) if axis_sign > 0 else (0, tongue_len)
    named(k.extrude_span(part, tongue, inner_plane, fwd, back, CAVITY), name + " - язычок")


def usb_a_block(part, name, y_center, tongue_color):
    """Сдвоенный USB-A: металлический корпус, два гнезда, язычки, тёмная задняя стенка."""
    x_mouth, length, depth = PI_L + PORTS_OUT, 17.5, 13.0
    mouth = k.plane_x(part, x_mouth)                      # эскиз (y, -h), прямое направление в -x
    body = k.rect(y_center - 6.6, -(PCB_T + 16.0), y_center + 6.6, -PCB_T)
    named(k.extrude_span(part, body, mouth, length, 0, METAL), name)
    back_plane = k.plane_x(part, x_mouth - depth)
    tongue_plane = k.plane_x(part, x_mouth - 1.5)
    for level, (h0, h1) in (("нижнее", (1.6, 6.6)), ("верхнее", (9.4, 14.4))):
        hole = k.rect(y_center - 6.0, -(PCB_T + h1), y_center + 6.0, -(PCB_T + h0))
        k.cut_span(part, hole, mouth, depth, 1.0, CAVITY)
        named(k.extrude_span(part, hole, back_plane, 0, 0.6, CAVITY), f"{name} - стенка {level}")
        top = PCB_T + h1 - 0.6
        tongue = k.rect(y_center - 5.0, -top, y_center + 5.0, -(top - 1.9))
        named(k.extrude_span(part, tongue, tongue_plane, depth - 1.5 - 0.6, 0, tongue_color),
              f"{name} - язычок {level}")


def d_shape(cx, bottom, w, h, chamfer):
    """Профиль micro-HDMI (тип D): прямоугольник со скошенными нижними углами; эскиз (x, h)."""
    l, r, top = cx - w / 2, cx + w / 2, bottom + h
    return k.polygon([(l, top), (r, top), (r, bottom + chamfer), (r - chamfer, bottom),
                      (l + chamfer, bottom), (l, bottom + chamfer)])


def micro_hdmi(part, name, cx):
    """micro-HDMI на краю y = 0: корпус, расширенный передний буртик, отверстие, язычок.

    Габариты (ширина 6.5, высота 3.0, выступ 1.2, длина 7.5) - как раньше, по чертежу;
    буртик 8.0 мм и внутренние размеры - типовые, не измерены.
    """
    edge = k.plane_y(part, 0)                          # эскиз (x, h), прямое направление - наружу
    named(k.extrude_span(part, d_shape(cx, PCB_T, 6.5, 3.0, 0.8), edge, 0.7, 6.3, METAL), name)
    lip = k.plane_y(part, -0.7)
    named(k.extrude_span(part, d_shape(cx, PCB_T, 8.0, 3.0, 0.8), lip, 0.5, 0, METAL),
          name + " - буртик")
    k.cut_span(part, d_shape(cx, PCB_T + 0.4, 5.6, 2.2, 0.6), edge, 1.2 + 1.0, 5.5 - 1.2, CAVITY)
    tongue_h = PCB_T + 0.4 + 1.1 + 0.15
    tongue = k.rect(cx - 2.3, tongue_h - 0.3, cx + 2.3, tongue_h + 0.3)
    named(k.extrude_span(part, tongue, k.plane_y(part, -0.6), 0, 4.9, DARK), name + " - язычок")


def ethernet(part):
    """RJ45: металлическая рамка, чёрный пластик внутри, гнездо с пазом под защёлку снизу."""
    c, x_mouth, length = 45.75, PI_L + PORTS_OUT, 21.3
    mouth = k.plane_x(part, x_mouth)
    named(k.extrude_span(part, k.rect(c - 8.0, -(PCB_T + 13.5), c + 8.0, -PCB_T), mouth, length, 0,
                         METAL), "Ethernet")

    def socket(m):   # гнездо, расширенное наружу на m со всех сторон (для рамки и пластика)
        top, mid, low = PCB_T + 11.3 + m, PCB_T + 4.3 - m, PCB_T + 1.7 - m
        a, b = 5.85 + m, 3.1 + m
        return k.polygon([(c - a, -top), (c + a, -top), (c + a, -mid), (c + b, -mid),
                          (c + b, -low), (c - b, -low), (c - b, -mid), (c - a, -mid)])
    k.cut_span(part, socket(0.5), mouth, 15.0, 1.0, CAVITY)

    def ring(d2):    # пластик - кольцо между рамкой и гнездом (два контура в одном эскизе)
        socket(0.5)(d2)
        socket(0.0)(d2)
    named(k.extrude_span(part, ring, mouth, 15.0, 0, CAVITY), "Ethernet - пластик")
    named(k.extrude_span(part, socket(0.0), k.plane_x(part, x_mouth - 14.0), 1.0, 0, CAVITY),
          "Ethernet - дно гнезда")


def build_pi(kompas, app):
    path = os.path.join(PARTS, "Плата Raspberry Pi 4.m3d")
    k.close_if_open(app, path)
    doc, part = k.new_part(kompas)
    k.extrude(part, k.rounded_rect(0, 0, PI_L, PI_W, PI_R), PCB_T, base=True)
    k.cut_through(part, k.circles(HOLES, HOLE_D))
    top = k.offset_plane(part, PCB_T)
    for name, x0, y0, x1, y1, height, color in PI_CONNECTORS:
        ent = k.extrude(part, k.rect(x0, y0, x1, y1), height, plane=top, color=color, new_body=True)
        ent.name = name
        ent.Update()
    chips = {name: (x0, y0, x1, y1, height) for name, x0, y0, x1, y1, height, _ in PI_CONNECTORS}
    for name, color, grooves in HEATSINKS:
        x0, y0, x1, y1, height = chips[name]
        heatsink(part, name, x0, y0, x1, y1, PCB_T + height, color, grooves)
    x0, y0, x1, y1, depth = SD_SLOT
    ent = k.extrude(part, k.rect(x0, y0, x1, y1), depth, down=True, color=PLASTIC, new_body=True)
    ent.name = "microSD (приблизительно)"
    ent.Update()
    front = part.GetDefaultEntity(k.o3d_planeXOY)   # край y = 0, выдавливание наружу
    ent = k.extrude(part, k.circles([(PI_JACK_X, PCB_T + PI_JACK_D / 2)], PI_JACK_D), PI_JACK_OUT,
                    plane=front, color=PLASTIC, new_body=True)
    ent.name = "Аудио 3.5 мм - шайба"
    ent.Update()
    # USB-C питания: край y = 0, разъём смотрит в -y ("прямое направление" плоскости - наружу)
    usb_c(part, "USB-C питание", k.plane_y(part, 0), k.plane_y(part, -1.2 + USBC_TONGUE_IN),
          (11.2, PCB_T + TYPEC_H / 2), 9.0, 7.4, 1.2, -1)
    micro_hdmi(part, "micro-HDMI 0", 26.0)
    micro_hdmi(part, "micro-HDMI 1", 39.5)
    usb_a_block(part, "USB 3.0 x2", 27.0, USB3_BLUE)
    usb_a_block(part, "USB 2.0 x2", 9.0, CAVITY)
    ethernet(part)
    return path, k.finish_part(app, doc, part, path, "Плата Raspberry Pi 4", GREEN)


# SMA-разъёмы на коротком крае платы расширения (x = 0), ось вдоль -X
SMA_SIDE = 6.5          # измерено: квадратное основание 6.5 x 6.5
SMA_OUT = 10.0          # измерено: выступ за край платы
SMA_GAP = 1.0           # измерено: от выемки между SMA до разъёма
SMA_BASE_L = 2.0        # измерено: толщина квадратного основания, дальше резьба
SMA_DROP = 1.0         # измерено: низ основания ниже низа платы расширения
SMA_THREAD_D = 6.35     # резьба SMA 1/4"-36UNS
SMA_Y = SMA_NOTCH_Y0 - SMA_GAP - SMA_SIDE / 2   # центр ближнего к HDMI разъёма
SMA_CENTERS_Y = [SMA_Y, HAT_W - SMA_Y]
GOLD = k.rgb(212, 175, 55)


def build_sma(kompas, app):
    """SMA-разъём: начало координат - на крае платы, по центру разъёма."""
    path = os.path.join(PARTS, "Разъём SMA.m3d")
    k.close_if_open(app, path)
    doc, part = k.new_part(kompas)
    side = part.GetDefaultEntity(k.o3d_planeYOZ)   # выдавливание от неё идёт в -X
    half = SMA_SIDE / 2
    k.extrude(part, k.rect(-half, -half, half, half), SMA_BASE_L, base=True, plane=side)
    k.extrude(part, k.circles([(0, 0)], SMA_THREAD_D), SMA_OUT, plane=side)
    return path, k.finish_part(app, doc, part, path, "Разъём SMA", GOLD)


# Слот, в который вставлен модуль Quectel (измерено): 6 x 30 мм в плане, высота 10 мм.
# По x заходит на 1 мм за торец выемки GPIO в сторону SMA, остальные 5 мм - в сторону USB;
# по y торец вровень с длинной стороной выемки GPIO.
SLOT_W, SLOT_L, SLOT_H = 6.0, 30.0, 10.0
SLOT_X1 = NOTCH_X0 + NOTCH_L + 5.0
SLOT_Y1 = HAT_W - NOTCH_W
DARK = k.rgb(70, 70, 78)
# USB-C "TYPEC" на торце платы расширения со стороны USB (в него идёт кабель от Pi).
# Измерено от длинных краёв платы до дальней стороны разъёма: 32.8 и 32.7 мм,
# то есть разъём стоит по центру ширины и занимает 9.5 мм.
TYPEC_FAR_A, TYPEC_FAR_B = 32.8, 32.7
TYPEC_Y0 = HAT_W - TYPEC_FAR_B
TYPEC_W = TYPEC_FAR_A - TYPEC_Y0
TYPEC_OUT = 1.0                                 # измерено примерно: выступ за торец платы
TYPEC_D, TYPEC_H = 7.35, 3.2                    # стандартные глубина и высота розетки USB-C
# USB-C "PWR_ONLY" на длинном крае со стороны GPIO (y = HAT_W). Измерено до дальней стороны
# разъёма: 17.1 от торца со стороны Ethernet и 18.45 от торца выемки GPIO (ширина выходит 8.35).
# Центр взят по замерам, ширина - стандартная 8.94.
PWR_X_CENTER = ((HAT_L - 17.1) + (NOTCH_X0 + NOTCH_L + 18.45)) / 2
PWR_W = 8.94
PWR_OUT = 0.0                                   # измерено: вровень с краем платы
# Детали на плате расширения: (название, x0, y0, x1, y1, высота над платой, цвет)
HAT_FEATURES = [
    ("Слот модуля", SLOT_X1 - SLOT_W, SLOT_Y1 - SLOT_L, SLOT_X1, SLOT_Y1, SLOT_H, DARK),
    ("Слот SIM у SMA", SIM_XS[0], SIM_NOTCH, SIM_XS[0] + SIM_W, SIM_NOTCH + SIM_L, SIM_H, METAL),
    ("Слот SIM у USB", SIM_XS[1], SIM_NOTCH, SIM_XS[1] + SIM_W, SIM_NOTCH + SIM_L, SIM_H, METAL),
]


# Модуль Quectel EP06-E (карта Mini PCIe). По даташиту Quectel: 30.0 x 50.95 x 3.95 мм.
MOD_FAR = 54.6          # измерено: от дальнего (со стороны USB) края слота до конца модуля
MOD_BOTTOM = 6.0        # измерено: от верха платы расширения до низа модуля
MOD_W = SLOT_L          # измерено: ширина как у слота
MOD_T = SLOT_H - MOD_BOTTOM                 # верх модуля вровень с верхом слота -> 4.0
MOD_X0 = SLOT_X1 - MOD_FAR                  # конец модуля со стороны SMA
MOD_VISIBLE = (SLOT_X1 - SLOT_W) - MOD_X0   # часть модуля снаружи слота
MOD_PCB_T = 1.0         # толщина платы карты Mini PCIe (стандарт)
# УСЛОВНО, по фото: экран модуля и две стойки с винтами под дальним концом карты
MOD_SHIELD = (8.0, 1.0, MOD_VISIBLE - 2.0, MOD_W - 1.0)
MOD_POSTS = [(2.9, MOD_W / 2 - 12.1), (2.9, MOD_W / 2 + 12.1)]
BLUE = k.rgb(40, 90, 150)


def build_module(kompas, app):
    """Модуль Quectel: начало координат - угол у SMA и HDMI, низ платы карты."""
    path = os.path.join(PARTS, "Модуль Quectel EP06-E.m3d")
    k.close_if_open(app, path)
    doc, part = k.new_part(kompas)
    ent = k.extrude(part, k.rect(0, 0, MOD_VISIBLE, MOD_W), MOD_PCB_T, base=True, color=BLUE)
    ent.name = "Плата карты"
    ent.Update()
    top = k.offset_plane(part, MOD_PCB_T)
    ent = k.extrude(part, k.rect(*MOD_SHIELD), MOD_T - MOD_PCB_T, plane=top, color=METAL)
    ent.name = "Экран модуля"
    ent.Update()
    ent = k.extrude(part, k.circles(MOD_POSTS, 4.5), 1.3, plane=top, color=STEEL)
    ent.name = "Винты"
    ent.Update()
    ent = k.extrude(part, k.circles(MOD_POSTS, 5.0), MOD_BOTTOM, down=True, color=STEEL)
    ent.name = "Стойки"
    ent.Update()
    return path, k.finish_part(app, doc, part, path, "Модуль Quectel EP06-E", BLUE)


# Аудиогнездо 3.5 мм на крае со стороны HDMI (y = 0), измерено: ширина 6, верх на 6.6 от низа
# платы расширения, длина 14 вместе с круглой шайбой и 12 без неё (шайба выступает за край на 2);
# от края гнезда со стороны SMA до торца платы со стороны USB - 19.
JACK_W, JACK_L, JACK_TOTAL_L = 6.0, 12.0, 14.0
JACK_H = 5.0            # измерено: высота корпуса = диаметру шайбы (6.6 - 1.5 давало 5.1)
JACK_X = HAT_L - 19.0 + JACK_W / 2                       # центр по x
JACK_BARREL_OUT = JACK_TOTAL_L - JACK_L
JACK_BARREL_D = 5.0                                      # измерено: наружный диаметр шайбы
# Кнопки, измерено: корпус 6.0 (вдоль края, по y) x 3.5 (по x).
# 1 - RESET у аудиогнезда: 8 от торца с USB, 2 от края с HDMI;
# 2 - FAN_SWITCH слева от USB-C TYPEC: зазор до разъёма 6, 2 от торца с USB;
# 3 - LED_SWITCH справа от USB-C TYPEC: зазор до разъёма 5, 2 от торца с USB.
BUTTON_L, BUTTON_W = 6.0, 3.5
BUTTON_H, BUTTON_TOP_H = 1.5, 0.6       # ПРЕДПОЛОЖЕНИЕ: высота корпуса кнопки и белого толкателя
# (название, x0, y0, x1, y1) - корпус кнопки; толкатель - по центру, 1.6 x 2.6
BUTTONS = [
    ("Кнопка 1 RESET", HAT_L - 8.0 - BUTTON_W, 2.0, HAT_L - 8.0, 2.0 + BUTTON_L),
    ("Кнопка 2 FAN_SWITCH", HAT_L - 2.0 - BUTTON_W, TYPEC_Y0 - 6.0 - BUTTON_L,
     HAT_L - 2.0, TYPEC_Y0 - 6.0),
    ("Кнопка 3 LED_SWITCH", HAT_L - 2.0 - BUTTON_W, TYPEC_Y0 + TYPEC_W + 5.0,
     HAT_L - 2.0, TYPEC_Y0 + TYPEC_W + 5.0 + BUTTON_L),
]
WHITE = k.rgb(240, 238, 230)

# Вентилятор под платой расширения, измерено: квадрат 30 мм, высота вместе с платой 9.4,
# край со стороны SMA - в 10 мм от дна выемки между SMA.
FAN_SIDE, FAN_TOTAL_H = 30.0, 9.4
FAN_T = FAN_TOTAL_H - PCB_T
FAN_X0 = SMA_NOTCH_W + 10.0
FAN_Y0 = HAT_W - NOTCH_W - FAN_SIDE   # измерено: вровень с краем платы со стороны GPIO
# Круглый вырез в плате над вентилятором: диаметр 26 - измерено; центр совмещён с центром
# вентилятора (по замерам до выреза 11.7 от выемки SMA и 2.4 от края GPIO - выходило на 0.3-0.4
# мм в стороне, в пределах точности замера).
FAN_CUT_D = 26.0
FAN_CUT_C = (FAN_X0 + FAN_SIDE / 2, FAN_Y0 + FAN_SIDE / 2)
# Прямоугольный вырез под провода вентилятора, измерено: 9 (вдоль платы) x 6, в 6.5 от торца
# со стороны USB и в 12.75 от края со стороны HDMI (сторона по фото 20, подтверждена).
WIRE_CUT_L, WIRE_CUT_W = 9.0, 6.0
WIRE_CUT = (HAT_L - 6.5 - WIRE_CUT_L, 12.75, HAT_L - 6.5, 12.75 + WIRE_CUT_W)
# Разъём вентилятора (белый, 2 контакта): измерено - в 8 от края со стороны HDMI и в 1 мм от
# аудиогнезда в сторону SMA; высота вместе со вставленным штекером 10 мм.
# Колодка - JST XH 2.5 мм (B2B-XH-A), 7.4 (вдоль платы) x 5.75 по данным дистрибьюторов;
# её высота 7.0 - ТИПОВАЯ, не подтверждена, остальное до 10 мм - штекер.
FAN_JST_L, FAN_JST_W, FAN_JST_H, FAN_JST_TOTAL = 7.5, 5.75, 7.0, 10.0
# длина колодки 7.5 - измерено (у дистрибьюторов 7.4)
FAN_PLUG_OUT = FAN_JST_TOTAL - FAN_JST_H
FAN_JST_X1 = JACK_X - JACK_W / 2 - 1.0
FAN_JST = (FAN_JST_X1 - FAN_JST_L, 8.0, FAN_JST_X1, 8.0 + FAN_JST_W)
# Провода вентилятора (красный и чёрный) - УПРОЩЁННО, по фото 9, 12, 20, 34: из штекера вверх,
# над платой к вырезу под провода, вниз сквозь вырез и по низу платы к углу вентилятора.
# Трасса - ломаная с плавными изгибами; диаметр провода и радиус изгиба - типовые.
WIRE_D, WIRE_BEND_R = 1.2, 1.5
WIRE_RISE = 4.0          # измерено: в высшей точке провод на 4 мм выше штекера (верх провода)
# Под платой провода уходят в щель между корпусами USB 2.0 (до y 15.6) и USB 3.0 (от y 20.4) на Pi -
# подтверждено пользователем (над USB до платы всего 0.6 мм). y осей - НА ГЛАЗ, в пределах выреза.
WIRE_Y_BLACK, WIRE_Y_RED = 16.5, 17.9

# Светодиоды U7 и U8 на нижней стороне платы (5050, фото 33-34), измерено: 5 x 5 мм, на средней
# линии вентилятора, в 1 мм от него со стороны SMA и со стороны USB.
# Высота 1.6 и окошко Ø3.6 - ТИПОВЫЕ для светодиодов 5050, не измерены.
LED_SIZE, LED_GAP, LED_H, LED_LENS_D, LED_LENS_T = 5.0, 1.0, 1.6, 3.6, 0.3
LED_CENTERS = (("Светодиод U7", FAN_X0 - LED_GAP - LED_SIZE / 2),
               ("Светодиод U8", FAN_X0 + FAN_SIDE + LED_GAP + LED_SIZE / 2))
# Стабилизатор на нижней стороне платы (фото 33-34), измерено: корпус 10 (вдоль платы) x 9.5,
# высота 4.5; в 3.8 мм от края со стороны HDMI (от полного края, не от выреза под SIM); от края
# со стороны SMA до ближней стороны корпуса - 26.5. Выводы (в сторону SMA) - ПО ФОТО, упрощённо.
REG_L, REG_W, REG_H = 10.0, 9.5, 4.5
REG = (26.5, 3.8, 26.5 + REG_L, 3.8 + REG_W)
REG_LEG_L, REG_LEG_W, REG_LEG_T = 2.5, 0.8, 0.6
# Лопасти - УПРОЩЁННЫЕ: 7 скошенных секторов между ступицей и окном рамки
FAN_BLADES, FAN_BLADE_SPAN, FAN_BLADE_SWEEP = 7, 30.0, 18.0     # шт., угловая ширина, скос, град.
FAN_BLADE_TOP, FAN_BLADE_H = 1.0, 5.4                           # отступ от платы и высота лопасти
FAN_HUB_D = 17.0        # измерено: диаметр основания (ступицы) вентилятора
FAN_HOLE_D = 28.0       # подтверждено: круглое окно в рамке

# Свободные отверстия в углах платы расширения со стороны USB: по фото такие же, как со
# стороны SMA, поэтому поставлены зеркально (3.5 мм от краёв) - подтверждено.
HAT_EXTRA_HOLES = [(HAT_L - HOLES[0][0], HOLES[0][1]), (HAT_L - HOLES[0][0], HAT_W - HOLES[0][1])]


BLADE = k.rgb(55, 55, 62)


def fan_blade(center, index):
    """Лопасть: сектор от ступицы до окна рамки, внешний край повёрнут на FAN_BLADE_SWEEP."""
    cx, cy = center
    r_in, r_out = FAN_HUB_D / 2 - 0.2, FAN_HOLE_D / 2 - 0.4
    a0 = index * 360.0 / FAN_BLADES

    def arc(r, start, end, n=6):
        return [(cx + r * math.cos(math.radians(start + (end - start) * t / n)),
                 cy + r * math.sin(math.radians(start + (end - start) * t / n))) for t in range(n + 1)]
    outer = arc(r_out, a0 + FAN_BLADE_SWEEP, a0 + FAN_BLADE_SWEEP + FAN_BLADE_SPAN)
    inner = arc(r_in, a0 + FAN_BLADE_SPAN, a0)
    return k.polygon(outer + inner)


def fan_wires(part):
    """Два провода от штекера разъёма вентилятора через вырез к вентилятору."""
    x0, y0, x1, y1 = FAN_JST
    pins_x = ((x0 + x1) / 2 - 1.25, (x0 + x1) / 2 + 1.25)   # шаг контактов XH - 2.5 мм
    y_pin = (y0 + y1) / 2
    top = PCB_T + FAN_JST_TOTAL                               # верх штекера
    loop = top + WIRE_RISE - WIRE_D / 2                       # ось провода в высшей точке
    under = -WIRE_D / 2                                       # вплотную к низу платы
    wx0, wy0, wx1, wy1 = WIRE_CUT
    x_down = (wx0 + wx1) / 2
    fan_side = FAN_X0 + FAN_SIDE                              # сторона вентилятора к USB
    # (x контакта, y над платой и под ней, x поворота к вентилятору, y входа в вентилятор)
    # под платой провод, что ближе к вентилятору (красный), поворачивает к нему раньше и входит
    # дальше от угла - так провода не пересекаются
    routes = (("Провод красный", pins_x[0], WIRE_Y_RED, fan_side + 2.7, FAN_Y0 + 2.9,
               k.rgb(200, 30, 30)),
              ("Провод чёрный", pins_x[1], WIRE_Y_BLACK, fan_side + 1.4, FAN_Y0 + 1.6,
               k.rgb(25, 25, 25)))
    for name, px, ry, turn_x, enter_y, color in routes:
        # конец провода заходит в рамку вентилятора на 1.5 мм
        path = [(px, y_pin, top), (px, y_pin, loop), (px, ry, loop), (x_down, ry, loop),
                (x_down, ry, under), (turn_x, ry, under), (turn_x, enter_y, under),
                (fan_side - 1.5, enter_y, under)]
        named(k.tube(part, path, WIRE_D, WIRE_BEND_R, color), name)


def hat_board(part):
    """Голая плата расширения: контур, отверстия и вырезы (без деталей)."""
    k.extrude(part, k.polygon(HAT_OUTLINE, HAT_FILLETS), PCB_T, base=True)
    k.cut_through(part, k.circles(HOLES + HAT_EXTRA_HOLES, HOLE_D))
    k.cut_through(part, k.circles([FAN_CUT_C], FAN_CUT_D))     # вырез над вентилятором
    k.cut_through(part, k.rect(*WIRE_CUT))                     # вырез под провода вентилятора


def build_hat(kompas, app):
    path = os.path.join(PARTS, "Плата расширения.m3d")
    k.close_if_open(app, path)
    doc, part = k.new_part(kompas)
    hat_board(part)
    top = k.offset_plane(part, PCB_T)
    for name, x0, y0, x1, y1, height, color in HAT_FEATURES:
        ent = k.extrude(part, k.rect(x0, y0, x1, y1), height, plane=top, color=color, new_body=True)
        ent.name = name
        ent.Update()

    # аудиогнездо: корпус на плате + носик, выходящий за край y = 0
    ent = k.extrude(part, k.rect(JACK_X - JACK_W / 2, 0, JACK_X + JACK_W / 2, JACK_L), JACK_H,
                    plane=top, color=PLASTIC, new_body=True)
    ent.name = "Аудиогнездо 3.5 мм"
    ent.Update()
    # плоскость XOY КОМПАСа - это край платы y = 0; выдавливание от неё идёт в -y (наружу),
    # координаты эскиза на ней: (x, высота)
    front = part.GetDefaultEntity(k.o3d_planeXOY)
    ent = k.extrude(part, k.circles([(JACK_X, PCB_T + JACK_H / 2)], JACK_BARREL_D), JACK_BARREL_OUT,
                    plane=front, color=PLASTIC, new_body=True)
    ent.name = "Аудиогнездо - носик"
    ent.Update()

    # USB-C TYPEC на торце x = HAT_L (смотрит в +x), PWR_ONLY на крае y = HAT_W (смотрит в +y);
    # у обеих плоскостей "прямое направление" смотрит вглубь платы
    usb_c(part, "USB-C TYPEC", k.plane_x(part, HAT_L),
          k.plane_x(part, HAT_L + TYPEC_OUT - USBC_TONGUE_IN),
          (TYPEC_Y0 + TYPEC_W / 2, -(PCB_T + TYPEC_H / 2)), TYPEC_W, TYPEC_D, TYPEC_OUT, +1)
    usb_c(part, "USB-C PWR_ONLY", k.plane_y(part, HAT_W),
          k.plane_y(part, HAT_W + PWR_OUT - USBC_TONGUE_IN),
          (PWR_X_CENTER, PCB_T + TYPEC_H / 2), PWR_W, TYPEC_D, PWR_OUT, +1)

    # вентилятор под платой: рамка с круглым окном и ступица (низ платы - базовая плоскость)
    base = part.GetDefaultEntity(k.o3d_planeXOZ)
    fan_c = (FAN_X0 + FAN_SIDE / 2, FAN_Y0 + FAN_SIDE / 2)

    def fan_frame(d2):   # рамка: квадрат с круглым окном (два контура в одном эскизе, без выреза)
        k.rect(FAN_X0, FAN_Y0, FAN_X0 + FAN_SIDE, FAN_Y0 + FAN_SIDE)(d2)
        k.circles([fan_c], FAN_HOLE_D)(d2)
    named(k.extrude_span(part, fan_frame, base, 0, FAN_T, PLASTIC), "Вентилятор")
    named(k.extrude_span(part, k.circles([fan_c], FAN_HUB_D), base, 0, FAN_T, DARK),
          "Вентилятор - ступица")
    blade_plane = k._offset(part, k.o3d_planeXOZ, FAN_BLADE_TOP, False)   # на 1 мм ниже платы
    for i in range(FAN_BLADES):
        named(k.extrude_span(part, fan_blade(fan_c, i), blade_plane, 0, FAN_BLADE_H, BLADE),
              f"Вентилятор - лопасть {i + 1}")

    # разъём вентилятора: колодка и ответная часть с проводами, вставленная сверху
    named(k.extrude(part, k.rect(*FAN_JST), FAN_JST_H, plane=top, color=WHITE, new_body=True),
          "Разъём вентилятора")
    x0, y0, x1, y1 = FAN_JST
    plug = k.rect(x0 + 0.8, y0 + 0.8, x1 - 0.8, y1 - 0.8)
    named(k.extrude(part, plug, FAN_PLUG_OUT, plane=k.offset_plane(part, PCB_T + FAN_JST_H),
                    color=k.rgb(222, 218, 205), new_body=True), "Разъём вентилятора - штекер")

    fan_wires(part)

    # стабилизатор под платой: корпус и два вывода в сторону SMA
    named(k.extrude_span(part, k.rect(*REG), base, 0, REG_H, PLASTIC), "Стабилизатор")
    rx0, ry0, rx1, ry1 = REG
    for i, dy in enumerate((-2.54, 2.54), 1):
        cy = (ry0 + ry1) / 2 + dy
        leg = k.rect(rx0 - REG_LEG_L, cy - REG_LEG_W / 2, rx0, cy + REG_LEG_W / 2)
        named(k.extrude_span(part, leg, base, 0, REG_LEG_T, METAL), f"Стабилизатор - вывод {i}")

    # светодиоды под платой: белый корпус и жёлтое окошко снизу (вровень с корпусом)
    led_y = FAN_Y0 + FAN_SIDE / 2
    led_bottom = k._offset(part, k.o3d_planeXOZ, LED_H, False)
    for name, led_x in LED_CENTERS:
        half = LED_SIZE / 2
        named(k.extrude_span(part, k.rect(led_x - half, led_y - half, led_x + half, led_y + half),
                             base, 0, LED_H, WHITE), name)
        lens = k.circles([(led_x, led_y)], LED_LENS_D)
        k.cut_span(part, lens, led_bottom, LED_LENS_T, 1.0, k.rgb(250, 238, 160))
        named(k.extrude_span(part, lens, led_bottom, LED_LENS_T, 0, k.rgb(250, 238, 160)),
              name + " - окошко")

    # кнопки: чёрный корпус и белый толкатель сверху
    button_top = k.offset_plane(part, PCB_T + BUTTON_H)
    for name, x0, y0, x1, y1 in BUTTONS:
        ent = k.extrude(part, k.rect(x0, y0, x1, y1), BUTTON_H, plane=top, color=PLASTIC, new_body=True)
        ent.name = name
        ent.Update()
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        hx, hy = (0.8, 1.3) if x1 - x0 < y1 - y0 else (1.3, 0.8)
        ent = k.extrude(part, k.rect(cx - hx, cy - hy, cx + hx, cy + hy), BUTTON_TOP_H,
                        plane=button_top, color=WHITE, new_body=True)
        ent.name = name + " - толкатель"
        ent.Update()
    return path, k.finish_part(app, doc, part, path, "Плата расширения", BLACK)


def build_standoff(kompas, app):
    path = os.path.join(PARTS, "Стойка M2.5.m3d")
    k.close_if_open(app, path)
    doc, part = k.new_part(kompas)
    k.extrude(part, k.hexagon(STANDOFF_AF), STANDOFF_L, base=True)
    k.cut_through(part, k.circles([(0, 0)], 2.1))
    return path, k.finish_part(app, doc, part, path, "Стойка M2.5", BRASS)


def build_screw(kompas, app, fname, name, head_up):
    """head_up=True: головка над базовой плоскостью, стержень вниз (верхний винт)."""
    path = os.path.join(PARTS, fname)
    k.close_if_open(app, path)
    doc, part = k.new_part(kompas)
    k.extrude(part, k.circles([(0, 0)], HEAD_D), HEAD_H, down=not head_up, base=True)
    k.extrude(part, k.circles([(0, 0)], SCREW_D), SCREW_L, down=head_up)
    return path, k.finish_part(app, doc, part, path, name, STEEL)


PART_BUILDERS = {
    "pi": [("Pi", build_pi)],
    "hat": [("плата расш.", build_hat)],
    "module": [("модуль", build_module)],
    "sma": [("SMA", build_sma)],
    "standoff": [("стойка", build_standoff)],
    "screws": [("винт нижн.", lambda kompas, app: build_screw(kompas, app, "Винт нижний.m3d",
                                                            "Винт M2.5 нижний", False)),
               ("винт верхн.", lambda kompas, app: build_screw(kompas, app, "Винт верхний.m3d",
                                                             "Винт M2.5 верхний", True))],
}


def build_hat_assembly(kompas, app, api7):
    """Подсборка для чертежей: плата расширения, модуль Quectel и два SMA, без Pi."""
    k.close_if_open(app, HAT_ASSEMBLY)
    doc7 = app.Documents.Add(k.ksDocumentAssembly, True)
    top = api7.IKompasDocument3D(doc7).TopPart

    def place(path, x, y, h):
        comp = top.Parts.AddFromFile(path, True, False)
        comp.Placement.SetOrigin(*k.to_model(x, y, h))
        comp.UpdatePlacement(True)
        comp.Update()

    place(os.path.join(PARTS, "Плата расширения.m3d"), 0, 0, 0)
    place(os.path.join(PARTS, "Модуль Quectel EP06-E.m3d"), MOD_X0, SLOT_Y1 - SLOT_L, PCB_T + MOD_BOTTOM)
    for y in SMA_CENTERS_Y:
        place(os.path.join(PARTS, "Разъём SMA.m3d"), 0, y, -SMA_DROP + SMA_SIDE / 2)
    doc5 = kompas.ActiveDocument3D()
    doc5.RebuildDocument()
    save_document(HAT_ASSEMBLY, doc5.SaveAs)
    doc7.Close(k.kdDoNotSaveChanges)
    print("подсборка платы расширения сохранена:", HAT_ASSEMBLY)


def print_info(label, info):
    print(f"{label:12s} V={info['v']:9.2f} мм3  центр масс=({info['c'][0]:.2f}, "
          f"{info['c'][1]:.2f}, {info['c'][2]:.2f})")


def rebuild_parts(names):
    """Перестраивает только указанные детали; сборка не пересоздаётся, а перечитывается."""
    unknown = [n for n in names if n not in PART_BUILDERS]
    if unknown:
        raise SystemExit(f"Неизвестные детали: {unknown}. Есть: {list(PART_BUILDERS)}")
    kompas, app, api7 = k.connect()
    app.HideMessage = k.ksHideMessageYes
    try:
        keeper, _ = k.new_part(kompas)      # чтобы КОМПАС не закрылся без документов
        k.close_if_open(app, ASSEMBLY)
        for name in names:
            for label, builder in PART_BUILDERS[name]:
                path, info = builder(kompas, app)
                print_info(label, info)
                k.close_if_open(app, path)
        k.open_assembly(app, ASSEMBLY)
        keeper.close()
        if set(names) & {"hat", "module", "sma"}:
            build_hat_assembly(kompas, app, api7)
        doc5 = kompas.ActiveDocument3D()
        doc5.RebuildDocument()
        save_document(ASSEMBLY, lambda _: doc5.Save())
        print("сборка перечитана и сохранена:", ASSEMBLY)
    finally:
        app.HideMessage = k.ksShowMessage


def main():
    os.makedirs(PARTS, exist_ok=True)
    kompas, app, api7 = k.connect()
    app.HideMessage = k.ksHideMessageYes
    try:
        # КОМПАС, запущенный скриптом, завершается при закрытии последнего документа,
        # поэтому на время перестроения держим открытой пустую деталь.
        keeper, _ = k.new_part(kompas)
        k.close_if_open(app, ASSEMBLY)
        pi, pi_info = build_pi(kompas, app)
        hat, hat_info = build_hat(kompas, app)
        standoff, st_info = build_standoff(kompas, app)
        sma, sma_info = build_sma(kompas, app)
        module, mod_info = build_module(kompas, app)
        screw_bot, sb_info = build_screw(kompas, app, "Винт нижний.m3d", "Винт M2.5 нижний", False)
        screw_top, sT_info = build_screw(kompas, app, "Винт верхний.m3d", "Винт M2.5 верхний", True)
        for label, info in (("Pi", pi_info), ("плата расш.", hat_info), ("стойка", st_info),
                            ("SMA", sma_info), ("модуль", mod_info),
                            ("винт нижн.", sb_info), ("винт верхн.", sT_info)):
            print_info(label, info)
        for p in (pi, hat, standoff, sma, module, screw_bot, screw_top):
            k.close_if_open(app, p)

        # ---------- сборка ----------
        z_pi_top = PCB_T
        z_hat_bot = PCB_T + STANDOFF_L
        z_hat_top = z_hat_bot + PCB_T
        doc7 = app.Documents.Add(k.ksDocumentAssembly, True)
        top = api7.IKompasDocument3D(doc7).TopPart

        def place(path, x, y, h):
            comp = top.Parts.AddFromFile(path, True, False)
            comp.Placement.SetOrigin(*k.to_model(x, y, h))
            comp.UpdatePlacement(True)
            comp.Update()

        place(pi, 0, 0, 0)
        place(hat, 0, 0, z_hat_bot)
        place(module, MOD_X0, SLOT_Y1 - SLOT_L, z_hat_top + MOD_BOTTOM)
        for y in SMA_CENTERS_Y:
            place(sma, 0, y, z_hat_bot - SMA_DROP + SMA_SIDE / 2)
        for x, y in HOLES:
            place(standoff, x, y, z_pi_top)
            place(screw_bot, x, y, 0)
            place(screw_top, x, y, z_hat_top)

        keeper.close()
        doc5 = kompas.ActiveDocument3D()
        doc5.RebuildDocument()
        save_document(ASSEMBLY, doc5.SaveAs)
        print("сборка сохранена:", ASSEMBLY)
        build_hat_assembly(kompas, app, api7)
        print(f"высоты: низ головки {-HEAD_H:.2f}, Pi 0..{z_pi_top}, стойка {z_pi_top}..{z_hat_bot}, "
              f"плата расш. {z_hat_bot}..{z_hat_top}, верх головки {z_hat_top + HEAD_H:.2f}")
        print(f"модуль: x {MOD_X0:.2f}..{SLOT_X1 - SLOT_W:.2f} (снаружи слота {MOD_VISIBLE:.2f}), "
              f"высота {z_hat_top + MOD_BOTTOM:.2f}..{z_hat_top + SLOT_H:.2f} от низа платы Pi")
        print(f"итого {z_hat_top + 2 * HEAD_H:.2f} мм (измерено {TOTAL})")
    finally:
        app.HideMessage = k.ksShowMessage


if __name__ == "__main__":
    import time
    started = time.time()
    targets = sys.argv[1:]
    if targets and targets != ["all"] and os.path.exists(ASSEMBLY):
        rebuild_parts(targets)
    else:
        main()
    print(f"время: {time.time() - started:.0f} с")
