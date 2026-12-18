"""
PositionsPage — professional table of currency positions with filter,
search, column sorting and export.
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
                                QPushButton, QLineEdit, QComboBox, QFileDialog, QMessageBox)

from app.widgets.data_table import DataTable

COLUMNS = ["Devise", "Position", "Mouvement", "CVC Position", "Prix de revient",
           "Position de réévaluation", "Résultat", "Ratio réglementaire (%)"]


class PositionsPage(QWidget):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.setObjectName("PageRoot")

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        title = QLabel("Positions")
        title.setProperty("class", "PageTitle")
        subtitle = QLabel("Positions de change consolidées par devise")
        subtitle.setProperty("class", "PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        # ---- Toolbar ------------------------------------------------
        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Rechercher…")
        self.search_edit.setMinimumWidth(220)
        self.search_edit.textChanged.connect(self._apply_search)
        toolbar.addWidget(self.search_edit)

        self.currency_filter = QComboBox()
        self.currency_filter.addItem("Toutes les devises")
        self.currency_filter.currentTextChanged.connect(self._apply_filter)
        toolbar.addWidget(self.currency_filter)

        self.interval_filter = QComboBox()
        self.interval_filter.addItems(["Tous les intervalles", "15 min", "30 min", "60 min", "Journalier"])
        toolbar.addWidget(self.interval_filter)

        toolbar.addStretch()

        export_btn = QPushButton("Exporter")
        export_btn.setProperty("class", "SecondaryButton")
        export_btn.clicked.connect(self._export)
        toolbar.addWidget(export_btn)

        root.addLayout(toolbar)

        # ---- Table card ------------------------------------------------
        table_card = QFrame()
        table_card.setProperty("class", "Card")
        tc = QVBoxLayout(table_card)
        tc.setContentsMargins(12, 12, 12, 12)

        self.table = DataTable(COLUMNS)
        tc.addWidget(self.table)
        root.addWidget(table_card, 1)

        self.state.calculation_updated.connect(self.refresh)
        self.refresh()

    def _apply_search(self, text):
        self.table.set_search_text(text)

    def _apply_filter(self, currency_text):
        if currency_text == "Toutes les devises":
            self.table.set_search_text(self.search_edit.text())
        else:
            self.table.filter_by_column(0, currency_text)

    def refresh(self):
        result = self.state.calculation_result
        if not result:
            self.table.load_rows([])
            return

        rows = []
        self.currency_filter.blockSignals(True)
        self.currency_filter.clear()
        self.currency_filter.addItem("Toutes les devises")
        for p in result.positions:
            rows.append([
                p.currency,
                f"{p.position:,.0f}".replace(",", " "),
                f"{p.movement:,.0f}".replace(",", " "),
                f"{p.cvc_position:,.0f}".replace(",", " "),
                f"{p.prix_de_revient:.4f}",
                f"{p.position_reevaluation:,.0f}".replace(",", " "),
                f"{p.resultat:+,.0f}".replace(",", " "),
                f"{p.ratio_reglementaire:.2f}",
            ])
            self.currency_filter.addItem(p.currency)
        self.currency_filter.blockSignals(False)
        self.table.load_rows(rows)

    def _export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Exporter les positions", "positions.csv",
                                               "CSV (*.csv)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(";".join(COLUMNS) + "\n")
                for r in range(self.table.rowCount()):
                    values = [self.table.item(r, c).text() for c in range(self.table.columnCount())]
                    f.write(";".join(values) + "\n")
            QMessageBox.information(self, "Export réussi", f"Positions exportées vers :\n{path}")
        except OSError as e:
            QMessageBox.critical(self, "Erreur d'export", str(e))
