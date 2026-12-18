"""
KpiCard — compact metric card used on Dashboard / Analysis pages.

Usage:
    card = KpiCard("Position globale", "12,450,300", unit="EUR",
                    trend="+2.3% vs veille", trend_type="positive")
"""
from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import Qt


class KpiCard(QFrame):
    def __init__(self, label: str, value: str, unit: str = "",
                 trend: str = "", trend_type: str = "neutral", parent=None):
        """
        trend_type: "positive" | "negative" | "neutral"
        """
        super().__init__(parent)
        self.setObjectName("KpiCard")
        self.setProperty("class", "KpiCard")
        self.setMinimumHeight(108)
        self.setFrameShape(QFrame.NoFrame)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 14)
        root.setSpacing(8)

        lbl = QLabel(label.upper())
        lbl.setProperty("class", "KpiLabel")
        root.addWidget(lbl)

        value_row = QHBoxLayout()
        value_row.setSpacing(6)
        val = QLabel(value)
        val.setProperty("class", "KpiValue")
        value_row.addWidget(val)
        if unit:
            u = QLabel(unit)
            u.setProperty("class", "KpiSub")
            u.setStyleSheet("color:#98A2B3; font-weight:600;")
            value_row.addWidget(u, 0, Qt.AlignBottom)
        value_row.addStretch()
        root.addLayout(value_row)

        if trend:
            trend_lbl = QLabel(trend)
            css_class = {
                "positive": "KpiSubPositive",
                "negative": "KpiSubNegative",
            }.get(trend_type, "KpiSubNeutral")
            trend_lbl.setProperty("class", css_class)
            root.addWidget(trend_lbl)
        else:
            root.addStretch()

        self.setStyleSheet(self.styleSheet())  # force class-based QSS refresh

    def set_value(self, value: str):
        widgets = self.findChildren(QLabel)
        for w in widgets:
            if w.property("class") == "KpiValue":
                w.setText(value)
                break
