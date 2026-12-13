"""Картинки платы расширения в сборе без Raspberry Pi: сверху, снизу и с углов.

Запуск:  python scripts\\tools\\render_hat.py   (сборка должна быть открыта в КОМПАСе)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import kompas_lib as k
from tools import render_views

# компоненты, которые прячем на время съёмки
HIDE = ("Плата Raspberry Pi 4", "Стойка M2.5", "Винт M2.5 нижний", "Винт M2.5 верхний")
VIEWS = {
    "сверху": (0.0, -0.001, 1.0),
    "снизу": (0.0, -0.001, -1.0),
    "угол_сверху": (-0.55, -0.65, 0.55),
    "угол_снизу": (-0.55, 0.65, -0.55),
}


def set_hidden(doc, hidden):
    """Прячет или показывает компоненты из HIDE (каждый раз заново находит их по имени)."""
    parts = doc.PartCollection(True)
    for i in range(parts.GetCount()):
        part = parts.GetByIndex(i)
        if part.name in HIDE and bool(part.hidden) != hidden:
            part.hidden = hidden
            part.Update()


def main():
    kompas, app, api7 = k.connect()
    doc = kompas.ActiveDocument3D()
    set_hidden(doc, True)
    try:
        render_views.render(VIEWS, prefix="плата_расширения", kompas=kompas)
    finally:
        set_hidden(doc, False)
        parts = doc.PartCollection(True)
        still = [parts.GetByIndex(i).name for i in range(parts.GetCount()) if parts.GetByIndex(i).hidden]
        print("скрытых компонентов после съёмки:", still or "нет")


if __name__ == "__main__":
    main()
