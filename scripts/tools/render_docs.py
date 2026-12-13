"""Все рендеры для документации из текущей модели в docs/images/renders.

Запуск:  python scripts\\tools\\render_docs.py
Снимает: стек с ракурсов render_views.VIEWS и сбоку со стороны HDMI; плату расширения в сборе
без Pi (как render_hat.py); Raspberry Pi отдельно.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_stack as m
from lib import kompas_lib as k
from tools import render_hat
from tools import render_views

STACK_VIEWS = dict(render_views.VIEWS, сбоку_HDMI=(0.0, -1.0, 0.001))
PI_VIEWS = {"угол": (0.45, -0.70, 0.60)}
PI_NAME = "Плата Raspberry Pi 4"


def set_hidden(doc, should_hide):
    """Прячет компоненты, для имени которых should_hide(name) истинно, остальные показывает."""
    parts = doc.PartCollection(True)
    for i in range(parts.GetCount()):
        part = parts.GetByIndex(i)
        want = bool(should_hide(part.name))
        if bool(part.hidden) != want:
            part.hidden = want
            part.Update()


def main():
    kompas, app, api7 = k.connect()
    k.close_saved(kompas, app)
    k.open_assembly(app, m.ASSEMBLY)
    doc = kompas.ActiveDocument3D()
    try:
        set_hidden(doc, lambda name: False)
        render_views.render(STACK_VIEWS, prefix="рендер", kompas=kompas)
        set_hidden(doc, lambda name: name in render_hat.HIDE)
        render_views.render(render_hat.VIEWS, prefix="плата_расширения", kompas=kompas)
        set_hidden(doc, lambda name: name != PI_NAME)
        render_views.render(PI_VIEWS, prefix="pi4", kompas=kompas)
    finally:
        set_hidden(doc, lambda name: False)


if __name__ == "__main__":
    main()
