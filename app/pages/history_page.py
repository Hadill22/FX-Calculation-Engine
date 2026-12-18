"""
HistoryPage — browse past calculation days and inspect historical
positions for the selected day.
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
                                QListWidget, QListWidgetItem)
from PySide6.QtCore import Qt

from app.widgets.data_table import DataTable
from app.engines.history_engine import HistoryEngine

COLUMNS = ["Date", "Heure", "Devise", "Position", "Résultat", "Ratio (%)"]


class HistoryPage(QWidget):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.engine = HistoryEngine()
        self.setObjectName("PageRoot")

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        title = QLabel("Historique")
        title.setProperty("class", "PageTitle")
        subtitle = QLabel("Consulter les positions et résultats des journées précédentes")
        subtitle.setProperty("class", "PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        body = QHBoxLayout()
        body.setSpacing(18)

        # ---- Day list -----------------------------------------------
        day_card = QFrame()
        day_card.setProperty("class", "Card")
        day_card.setFixedWidth(220)
        dc = QVBoxLayout(day_card)
        dc.setContentsMargins(14, 14, 14, 14)
        dc_title = QLabel("Journées")
        dc_title.setProperty("class", "SectionTitle")
        dc.addWidget(dc_title)

        self.day_list = QListWidget()
        self.day_list.setFrameShape(QFrame.NoFrame)
        for day in self.engine.list_days():
            item = QListWidgetItem(day.strftime("%A %d/%m/%Y").capitalize())
            item.setData(Qt.UserRole, day)
            self.day_list.addItem(item)
        self.day_list.currentItemChanged.connect(self._on_day_selected)
        dc.addWidget(self.day_list)
        body.addWidget(day_card)

        # ---- Table --------------------------------------------------
        table_card = QFrame()
        table_card.setProperty("class", "Card")
        tc = QVBoxLayout(table_card)
        tc.setContentsMargins(12, 12, 12, 12)
        self.table = DataTable(COLUMNS)
        tc.addWidget(self.table)
        body.addWidget(table_card, 1)

        root.addLayout(body, 1)

        if self.day_list.count():
            self.day_list.setCurrentRow(0)

    def _on_day_selected(self, current, previous):
        if not current:
            return
        day = current.data(Qt.UserRole)
        rows = self.engine.get_day_rows(day)
        table_rows = [[r["date"], r["heure"], r["devise"],
                       f"{r['position']:,.0f}".replace(",", " "),
                       f"{r['resultat']:+,.0f}".replace(",", " "),
                       f"{r['ratio']:.2f}"] for r in rows]
        self.table.load_rows(table_rows)
