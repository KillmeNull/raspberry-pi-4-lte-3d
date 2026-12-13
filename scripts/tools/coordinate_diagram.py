"""Схема отсчёта размеров для документации.

Запуск: python scripts/tools/coordinate_diagram.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_stack as m

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrow, Polygon, Rectangle
from lib.project_paths import DOC_IMAGES
from lib.output import export_file


ETH_L, ETH_W, ETH_Y, ETH_H = 21.3, 16.0, 45.75, 13.5   # гнездо Ethernet, как в таблице ЗАМЕРЫ 3.2


def coordinate_scheme(path):
    """Схема к разделу «Как читать размеры»: оси x/y на виде сверху и два способа отсчёта высот."""
    fmt = lambda v: f"{v:g}".replace(".", ",").replace("-", "−")
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(12, 10.5), gridspec_kw={"height_ratios": [1.25, 1]})
    for a in (ax, ax2):
        a.set_aspect("equal")
        a.axis("off")

    # вид сверху: Pi, контур платы расширения, SMA и Ethernet как примеры из текста
    eth_x1 = m.PI_L + m.PORTS_OUT
    eth_x0 = eth_x1 - ETH_L
    ax.add_patch(Rectangle((0, 0), m.PI_L, m.PI_W, fc="#d7eadb", ec="#2f7d45", lw=1.2))
    ax.add_patch(Polygon(m.HAT_OUTLINE, closed=True, fc="none", ec="#222", lw=1.4, ls="--"))
    for y in m.SMA_CENTERS_Y:
        ax.add_patch(Rectangle((-m.SMA_OUT, y - 3.25), m.SMA_OUT, 6.5, fc="#e7c64a", ec="#8a6d12"))
    ax.add_patch(Rectangle((eth_x0, ETH_Y - ETH_W / 2), ETH_L, ETH_W, fc="#c9ccd2", ec="#555", lw=1.2))
    ax.add_patch(FancyArrow(0, 0, 100, 0, width=0.4, head_width=2.5, head_length=3, color="#c0392b"))
    ax.add_patch(FancyArrow(0, 0, 0, 64, width=0.4, head_width=2.5, head_length=3, color="#1f63b5"))
    ax.text(104.5, -1.8, "x", color="#c0392b", fontsize=16, weight="bold")
    ax.text(-3, 67, "y", color="#1f63b5", fontsize=16, weight="bold")
    ax.text(-1.5, -4, "0", fontsize=11)
    ax.text(m.PI_L / 2, -7, "край с HDMI и слотами SIM (y = 0)", ha="center", fontsize=10)
    ax.text(m.PI_L / 2, m.PI_W + 3, "край с GPIO (y = 56)", ha="center", fontsize=10)
    ax.text(-13, m.PI_W / 2, "край с антеннами\nи microSD (x = 0)", ha="right", va="center", fontsize=10)
    ax.text(m.PI_L + 5, 18, "торец с USB\nи Ethernet (x = 85)", ha="left", va="center", fontsize=10)
    ax.text(m.PI_L / 2 - 8, m.PI_W / 2, "Raspberry Pi 4 (зелёный)\nплата расширения (пунктир)",
            ha="center", va="center", fontsize=10, color="#444")
    # примеры из текста раздела 2
    ax.annotate(f"Ethernet:\nx {eth_x0:.1f} … {eth_x1:.1f}\n".replace(".", ",") +
                f"y {fmt(ETH_Y - ETH_W / 2)} … {fmt(ETH_Y + ETH_W / 2)}",
                xy=(eth_x1, ETH_Y), xytext=(m.PI_L + 9, ETH_Y), va="center", fontsize=10,
                arrowprops=dict(arrowstyle="-", color="#555", lw=0.8))
    sma_y = m.SMA_CENTERS_Y[0]
    ax.annotate(f"SMA: x {fmt(-m.SMA_OUT)} … 0\n(выступает за край)", xy=(-m.SMA_OUT, sma_y),
                xytext=(-13, sma_y - 2), ha="right", va="center", fontsize=10,
                arrowprops=dict(arrowstyle="-", color="#8a6d12", lw=0.8))
    ax.set_xlim(-38, 128)
    ax.set_ylim(-12, 72)
    ax.set_title("Вид сверху: x и y — расстояния от краёв плат", fontsize=12)

    # вид сбоку (со стороны HDMI): высоты от низа Pi и высоты деталей над своей платой
    hat0 = m.PCB_T + m.STANDOFF_L
    hat1 = hat0 + m.PCB_T
    top = hat1 + m.SLOT_H
    ax2.add_patch(Rectangle((0, 0), m.PI_L, m.PCB_T, fc="#2f7d45"))
    ax2.add_patch(Rectangle((0, hat0), m.PI_L, m.PCB_T, fc="#222"))
    for x, _ in m.HOLES[:2]:
        ax2.add_patch(Rectangle((x - 2.5, m.PCB_T), 5, m.STANDOFF_L, fc="#d4a93a"))
    mod_x1 = m.SLOT_X1 - m.SLOT_W
    ax2.add_patch(Rectangle((m.MOD_X0, hat1 + m.MOD_BOTTOM), mod_x1 - m.MOD_X0, m.MOD_T,
                            fc="#b8bcc4", ec="#2a5d9a"))
    ax2.add_patch(Rectangle((mod_x1, hat1), m.SLOT_W, m.SLOT_H, fc="#555"))
    ax2.add_patch(Rectangle((-m.SMA_OUT, hat1 + 0.75 - 3.25), m.SMA_OUT, 6.5, fc="#e7c64a", ec="#8a6d12"))
    ax2.add_patch(Rectangle((m.FAN_X0, hat0 - m.FAN_T), m.FAN_SIDE, m.FAN_T, fc="#3a3a3a"))
    ax2.add_patch(Rectangle((eth_x0, m.PCB_T), ETH_L, ETH_H, fc="#c9ccd2", ec="#555"))
    btn = m.BUTTONS[-1]
    btn_h = m.BUTTON_H + m.BUTTON_TOP_H
    ax2.add_patch(Rectangle((btn[1], hat1), btn[3] - btn[1], btn_h, fc="#eee", ec="#333"))

    # высоты от низа платы Pi - шкала слева
    ax2.add_patch(FancyArrow(-18, 0, 0, top + 3, width=0.3, head_width=1.6, head_length=2, color="#2e7d32"))
    for z in (0, m.PCB_T, hat0, hat1, top):
        ax2.plot([-19, m.PI_L], [z, z], color="#999", lw=0.6, ls=":")
    for z, label in [(m.PCB_T / 2, f"плата Pi: 0 … {fmt(m.PCB_T)}"),
                     (hat0 + m.PCB_T / 2, f"плата расширения: {fmt(hat0)} … {fmt(hat1)}"),
                     (top, f"верх модуля: {fmt(top)}")]:
        ax2.text(-20.5, z, label, ha="right", va="center", fontsize=9)
    ax2.text(-18, top + 6, "высота от низа платы Pi", ha="center", fontsize=10, color="#2e7d32")

    # высоты над своей платой - примеры
    def span(x, z0, z1):
        ax2.annotate("", xy=(x, z1), xytext=(x, z0),
                     arrowprops=dict(arrowstyle="<|-|>", color="#c0392b", lw=1, shrinkA=0, shrinkB=0))
    span(eth_x1 + 1.5, m.PCB_T, m.PCB_T + ETH_H)
    ax2.text(eth_x1 + 3, m.PCB_T + ETH_H / 2, f"Ethernet: {fmt(ETH_H)}\nнад платой Pi",
             va="center", fontsize=9, color="#c0392b")
    span(btn[3] + 1.0, hat1, hat1 + btn_h)
    ax2.annotate(f"кнопка: {fmt(btn_h)}\nнад платой расширения", xy=(btn[3] + 1.0, hat1 + btn_h),
                 xytext=(eth_x1 + 3, top), va="center", fontsize=9, color="#c0392b",
                 arrowprops=dict(arrowstyle="-", color="#c0392b", lw=0.6))
    span(m.FAN_X0 - 1.5, hat0, hat0 - m.FAN_T)
    ax2.annotate(f"вентилятор: {fmt(m.FAN_T)} вниз\nот платы расширения",
                 xy=(m.FAN_X0 - 1.5, hat0 - m.FAN_T / 2), xytext=(m.FAN_X0 + 2, -6),
                 va="center", fontsize=9, color="#c0392b",
                 arrowprops=dict(arrowstyle="-", color="#c0392b", lw=0.6))
    ax2.set_xlim(-50, 128)
    ax2.set_ylim(-11, top + 9)
    ax2.set_title("Вид сбоку: высоты (мм)", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=130)


if __name__ == "__main__":
    export_file(DOC_IMAGES / "схема_координат.png", coordinate_scheme)
