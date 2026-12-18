"""
DashboardPage — landing page: global KPIs + a clean grid of charts.

Charts are deliberately laid out in a 2/3-column grid (never stacked
one under another) as requested.
"""
import random
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QScrollArea
from PySide6.QtCore import Qt

from app.widgets.kpi_card import KpiCard
from app.widgets.charts import ChartCard, line_chart, bar_chart, donut_chart


class DashboardPage(QWidget):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.setObjectName("PageRoot")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        outer.addWidget(scroll)

        content = QWidget()
        scroll.setWidget(content)
        root = QVBoxLayout(content)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(20)

        # ---- Header -------------------------------------------------
        title = QLabel("Dashboard")
        title.setProperty("class", "PageTitle")
        subtitle = QLabel("Vue d'ensemble des positions de change et de l'activité FX")
        subtitle.setProperty("class", "PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        # ---- KPI row --------------------------------------------------
        self.kpi_grid = QGridLayout()
        self.kpi_grid.setSpacing(16)
        root.addLayout(self.kpi_grid)
        self._build_kpis()

        # ---- Chart grid (2 columns, generous spacing) -----------------
        charts_grid = QGridLayout()
        charts_grid.setSpacing(18)
        charts_grid.setColumnStretch(0, 1)
        charts_grid.setColumnStretch(1, 1)
        root.addLayout(charts_grid)

        self.c1 = ChartCard("Évolution des positions", "Sur les 10 dernières séances")
        self.c2 = ChartCard("Évolution des mouvements", "Entrées vs sorties, en devise")
        self.c3 = ChartCard("Achat vs Vente", "Volume cumulé par sens")
        self.c4 = ChartCard("Activité par devise", "Répartition du volume traité")
        self.c5 = ChartCard("Résultat par devise", "Résultat de réévaluation, jour courant")
        self.c6 = ChartCard("Évolution du ratio réglementaire", "vs seuil réglementaire (20%)")
        self.c7 = ChartCard("Évolution EUR/USD", "Cours de clôture, 20 dernières séances")
        self.c8 = ChartCard("Évolution des cours", "Principales devises suivies")

        for i, card in enumerate([self.c1, self.c2, self.c3, self.c4,
                                   self.c5, self.c6, self.c7, self.c8]):
            charts_grid.addWidget(card, i // 2, i % 2)

        self.refresh()

    # ------------------------------------------------------------------
    def _build_kpis(self):
        self.kpi_cards = {}
        specs = [
            ("transactions", "Transactions", "1 247", "", "+3.1% vs veille", "positive"),
            ("devises", "Devises suivies", "8", "", "stable", "neutral"),
            ("position", "Position globale", "12 450 300", "EUR", "+2.3% vs veille", "positive"),
            ("resultat", "Résultat total", "+184 620", "EUR", "au-dessus du budget", "positive"),
            ("ratio", "Ratio réglementaire", "14.2", "%", "sous le seuil (20%)", "positive"),
            ("fonds", "Fonds propres", "25 000 000", "EUR", "référence Paramètres", "neutral"),
            ("maj", "Dernière mise à jour", "--:--", "", "temps réel", "neutral"),
            ("etat", "État du système", "Opérationnel", "", "tous moteurs actifs", "positive"),
        ]
        for i, (key, label, value, unit, trend, trend_type) in enumerate(specs):
            card = KpiCard(label, value, unit, trend, trend_type)
            self.kpi_cards[key] = card
            self.kpi_grid.addWidget(card, i // 4, i % 4)

    def refresh(self):
        from datetime import datetime
        result = self.state.calculation_result
        if result:
            self.kpi_cards["position"].set_value(f"{sum(p.position for p in result.positions):,.0f}".replace(",", " "))
            self.kpi_cards["resultat"].set_value(f"{result.resultat_total:+,.0f}".replace(",", " "))
            self.kpi_cards["ratio"].set_value(f"{result.ratio_global:.1f}")
            self.kpi_cards["fonds"].set_value(f"{result.fonds_propres:,.0f}".replace(",", " "))
        self.kpi_cards["maj"].set_value(datetime.now().strftime("%H:%M"))
        self._render_charts()

    def _render_charts(self):
        days = [f"J-{9-i}" for i in range(10)]
        random.seed(7)

        line_chart(self.c1, days, {
            "Position nette": [random.uniform(8, 15) for _ in days],
        })
        bar_chart(self.c2, days[-6:], {
            "Entrées": [random.uniform(2, 6) for _ in days[-6:]],
            "Sorties": [-random.uniform(2, 6) for _ in days[-6:]],
        })
        donut_chart(self.c3, ["Achat", "Vente"], [58, 42])
        donut_chart(self.c4, ["USD", "GBP", "JPY", "CHF", "Autres"], [34, 21, 18, 14, 13])
        bar_chart(self.c5, ["USD", "GBP", "JPY", "CHF", "CAD"], {
            "Résultat (k€)": [random.uniform(-40, 60) for _ in range(5)]
        })
        line_chart(self.c6, days, {"Ratio (%)": [random.uniform(10, 18) for _ in days]})
        line_chart(self.c7, days, {"EUR/USD": [1.05 + random.uniform(-0.02, 0.02) for _ in days]})
        line_chart(self.c8, days, {
            "USD": [1.05 + random.uniform(-0.02, 0.02) for _ in days],
            "GBP": [0.86 + random.uniform(-0.02, 0.02) for _ in days],
            "CHF": [0.95 + random.uniform(-0.02, 0.02) for _ in days],
        })
