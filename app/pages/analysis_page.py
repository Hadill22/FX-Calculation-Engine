"""
AnalysisPage — selectable currency / interval / chart type analysis,
KPI cards and system alerts (ratio élevé, position importante, etc.).
"""
import random
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
                                QComboBox, QGridLayout)

from app.widgets.kpi_card import KpiCard
from app.widgets.charts import ChartCard, line_chart, bar_chart


class AnalysisPage(QWidget):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.setObjectName("PageRoot")

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(20)

        title = QLabel("Analyse / Monitoring")
        title.setProperty("class", "PageTitle")
        subtitle = QLabel("Analyse fine des positions et surveillance des seuils réglementaires")
        subtitle.setProperty("class", "PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        # ---- Selectors --------------------------------------------------
        selector_card = QFrame()
        selector_card.setProperty("class", "Card")
        sc = QHBoxLayout(selector_card)
        sc.setContentsMargins(20, 16, 20, 16)
        sc.setSpacing(24)

        self.currency_combo = QComboBox()
        self.currency_combo.addItems(["Toutes devises", "USD", "GBP", "JPY", "CHF", "CAD", "AUD"])
        self.interval_combo = QComboBox()
        self.interval_combo.addItems(["15 min", "30 min", "60 min", "Journalier"])
        self.chart_type_combo = QComboBox()
        self.chart_type_combo.addItems(["Courbe", "Barres"])

        for label_text, combo in [("Devise", self.currency_combo),
                                   ("Intervalle", self.interval_combo),
                                   ("Type de graphique", self.chart_type_combo)]:
            col = QVBoxLayout()
            l = QLabel(label_text)
            l.setProperty("class", "FieldLabel")
            col.addWidget(l)
            col.addWidget(combo)
            sc.addLayout(col)
        sc.addStretch()

        self.currency_combo.currentTextChanged.connect(self._render_charts)
        self.chart_type_combo.currentTextChanged.connect(self._render_charts)

        root.addWidget(selector_card)

        # ---- KPI row -----------------------------------------------------
        kpi_row = QGridLayout()
        kpi_row.setSpacing(16)
        self.kpi_cards = {}
        specs = [
            ("vol", "Volatilité 30j", "1.8", "%", "normal", "neutral"),
            ("ecart", "Écart système/calcul", "0.04", "%", "sous tolérance", "positive"),
            ("expo", "Exposition nette", "3 210 500", "EUR", "+1.1%", "positive"),
            ("alertes", "Alertes actives", "1", "", "à vérifier", "negative"),
        ]
        for i, (key, label, value, unit, trend, ttype) in enumerate(specs):
            card = KpiCard(label, value, unit, trend, ttype)
            self.kpi_cards[key] = card
            kpi_row.addWidget(card, 0, i)
        root.addLayout(kpi_row)

        # ---- Charts --------------------------------------------------------
        charts_grid = QGridLayout()
        charts_grid.setSpacing(18)
        self.chart_a = ChartCard("Position sélectionnée", "Évolution sur la période")
        self.chart_b = ChartCard("Ratio réglementaire", "vs seuil d'alerte")
        charts_grid.addWidget(self.chart_a, 0, 0)
        charts_grid.addWidget(self.chart_b, 0, 1)
        root.addLayout(charts_grid)

        # ---- Alerts --------------------------------------------------------
        alerts_title = QLabel("Alertes")
        alerts_title.setProperty("class", "SectionTitle")
        root.addWidget(alerts_title)

        self.alerts_box = QVBoxLayout()
        self.alerts_box.setSpacing(8)
        root.addLayout(self.alerts_box)
        root.addStretch()

        self.state.calculation_updated.connect(self._render_charts)
        self._render_charts()
        self._render_alerts()

    def _render_charts(self):
        days = [f"J-{9-i}" for i in range(10)]
        random.seed(3)
        chart_fn = line_chart if self.chart_type_combo.currentText() == "Courbe" else bar_chart

        chart_fn(self.chart_a, days, {
            self.currency_combo.currentText(): [random.uniform(-4, 8) for _ in days]
        })
        chart_fn(self.chart_b, days, {
            "Ratio (%)": [random.uniform(8, 19) for _ in days]
        })

    def _render_alerts(self):
        alerts = [
            ("warn", "Ratio élevé", "Le ratio réglementaire sur USD approche le seuil de 20%."),
            ("info", "Écart système/calcul", "Écart résiduel de 0.04% détecté, sous tolérance."),
        ]
        for level, title, message in alerts:
            frame = QFrame()
            css_class = "AlertWarn" if level == "warn" else "AlertInfo"
            frame.setProperty("class", css_class)
            layout = QVBoxLayout(frame)
            layout.setContentsMargins(14, 10, 14, 10)
            t = QLabel(title)
            t.setStyleSheet("font-weight:700; font-size:12px;")
            m = QLabel(message)
            m.setProperty("class", "MutedText")
            m.setWordWrap(True)
            layout.addWidget(t)
            layout.addWidget(m)
            self.alerts_box.addWidget(frame)
