"""
Chart widgets used across Dashboard / Analysis / Reporting pages.

Wraps matplotlib in a themed QWidget so every chart in the app shares the
same fonts, colors and spacing (banking / financial dashboard look).
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout, QFrame
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib as mpl

from app.resources import theme

mpl.rcParams["font.family"] = "sans-serif"
mpl.rcParams["axes.edgecolor"] = theme.LINE_200
mpl.rcParams["axes.labelcolor"] = theme.INK_600
mpl.rcParams["xtick.color"] = theme.INK_400
mpl.rcParams["ytick.color"] = theme.INK_400
mpl.rcParams["text.color"] = theme.INK_900
mpl.rcParams["axes.grid"] = True
mpl.rcParams["grid.color"] = "#EEF1F5"
mpl.rcParams["grid.linewidth"] = 0.8
mpl.rcParams["font.size"] = 9


class ChartCard(QFrame):
    """A titled card container holding a matplotlib chart."""

    def __init__(self, title: str, subtitle: str = "", parent=None):
        super().__init__(parent)
        self.setProperty("class", "Card")
        self.setFrameShape(QFrame.NoFrame)
        self.setMinimumHeight(260)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 12)
        root.setSpacing(4)

        header = QHBoxLayout()
        title_lbl = QLabel(title)
        title_lbl.setProperty("class", "SectionTitle")
        header.addWidget(title_lbl)
        header.addStretch()
        root.addLayout(header)

        if subtitle:
            sub_lbl = QLabel(subtitle)
            sub_lbl.setProperty("class", "MutedText")
            root.addWidget(sub_lbl)

        self.figure = Figure(figsize=(4, 2.4), dpi=100)
        self.figure.patch.set_facecolor(theme.SURFACE_0)
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setStyleSheet("background-color: transparent;")
        root.addWidget(self.canvas, 1)

    def axes(self):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_facecolor(theme.SURFACE_0)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        return ax

    def draw(self):
        self.figure.tight_layout()
        self.canvas.draw()


def line_chart(card: ChartCard, x_labels, series: dict):
    """series: {label: [values]}"""
    ax = card.axes()
    for i, (label, values) in enumerate(series.items()):
        color = theme.CHART_PALETTE[i % len(theme.CHART_PALETTE)]
        ax.plot(x_labels, values, label=label, color=color, linewidth=2,
                marker="o", markersize=3)
    if len(series) > 1:
        ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.tick_params(axis="x", rotation=0, labelsize=8)
    card.draw()


def bar_chart(card: ChartCard, x_labels, series: dict, stacked=False):
    ax = card.axes()
    n = len(series)
    width = 0.7 / max(n, 1)
    import numpy as np
    x = np.arange(len(x_labels))
    bottom = np.zeros(len(x_labels))
    for i, (label, values) in enumerate(series.items()):
        color = theme.CHART_PALETTE[i % len(theme.CHART_PALETTE)]
        if stacked:
            ax.bar(x, values, width=0.55, bottom=bottom, label=label, color=color)
            bottom += np.array(values)
        else:
            ax.bar(x + i * width - (width * (n - 1) / 2), values, width=width,
                   label=label, color=color)
    ax.set_xticks(x)
    ax.set_xticklabels(x_labels, fontsize=8)
    if len(series) > 1:
        ax.legend(frameon=False, fontsize=8, loc="upper left")
    card.draw()


def donut_chart(card: ChartCard, labels, values):
    ax = card.axes()
    colors = [theme.CHART_PALETTE[i % len(theme.CHART_PALETTE)] for i in range(len(labels))]
    wedges, _ = ax.pie(values, colors=colors, startangle=90,
                        wedgeprops=dict(width=0.42, edgecolor=theme.SURFACE_0))
    ax.legend(wedges, labels, frameon=False, fontsize=8, loc="center left",
              bbox_to_anchor=(1.0, 0.5))
    ax.set_aspect("equal")
    card.draw()
