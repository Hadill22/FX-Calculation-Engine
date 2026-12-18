"""
ResultsPage — detailed calculation results with filter/search, total
row, and export to Excel / PDF.
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
                                QPushButton, QLineEdit, QFileDialog, QMessageBox)

from app.widgets.data_table import DataTable

COLUMNS = ["Devise", "Position", "CVC Position", "Position de réévaluation",
           "Résultat", "Ratio réglementaire (%)"]


class ResultsPage(QWidget):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.setObjectName("PageRoot")

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        title = QLabel("Résultats")
        title.setProperty("class", "PageTitle")
        subtitle = QLabel("Résultats détaillés du dernier calcul")
        subtitle.setProperty("class", "PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        toolbar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Rechercher…")
        self.search_edit.setMinimumWidth(240)
        self.search_edit.textChanged.connect(lambda t: self.table.set_search_text(t))
        toolbar.addWidget(self.search_edit)
        toolbar.addStretch()

        export_excel = QPushButton("Exporter Excel")
        export_excel.setProperty("class", "SecondaryButton")
        export_excel.clicked.connect(lambda: self._export("csv"))
        export_pdf = QPushButton("Exporter PDF")
        export_pdf.setProperty("class", "PrimaryButton")
        export_pdf.clicked.connect(lambda: self._export("pdf"))
        toolbar.addWidget(export_excel)
        toolbar.addWidget(export_pdf)
        root.addLayout(toolbar)

        table_card = QFrame()
        table_card.setProperty("class", "Card")
        tc = QVBoxLayout(table_card)
        tc.setContentsMargins(12, 12, 12, 12)
        self.table = DataTable(COLUMNS)
        tc.addWidget(self.table)
        root.addWidget(table_card, 1)

        total_row = QHBoxLayout()
        total_row.addStretch()
        self.total_label = QLabel("Résultat total : —")
        self.total_label.setStyleSheet("font-size:14px; font-weight:700;")
        total_row.addWidget(self.total_label)
        root.addLayout(total_row)

        self.state.calculation_updated.connect(self.refresh)
        self.refresh()

    def refresh(self):
        result = self.state.calculation_result
        if not result:
            self.table.load_rows([])
            self.total_label.setText("Résultat total : —")
            return

        rows = []
        for p in result.positions:
            rows.append([
                p.currency,
                f"{p.position:,.0f}".replace(",", " "),
                f"{p.cvc_position:,.0f}".replace(",", " "),
                f"{p.position_reevaluation:,.0f}".replace(",", " "),
                f"{p.resultat:+,.0f}".replace(",", " "),
                f"{p.ratio_reglementaire:.2f}",
            ])
        self.table.load_rows(rows)
        self.total_label.setText(f"Résultat total : {result.resultat_total:+,.0f} EUR".replace(",", " "))

    def _export(self, fmt):
        ext = "csv" if fmt == "csv" else "pdf"
        path, _ = QFileDialog.getSaveFileName(self, f"Exporter en {fmt.upper()}",
                                               f"resultats.{ext}", f"{fmt.upper()} (*.{ext})")
        if not path:
            return
        if fmt == "csv":
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(";".join(COLUMNS) + "\n")
                    for r in range(self.table.rowCount()):
                        values = [self.table.item(r, c).text() for c in range(self.table.columnCount())]
                        f.write(";".join(values) + "\n")
                QMessageBox.information(self, "Export réussi", f"Résultats exportés vers :\n{path}")
            except OSError as e:
                QMessageBox.critical(self, "Erreur d'export", str(e))
        else:
            QMessageBox.information(self, "Export PDF",
                                     "Génération PDF à brancher sur votre moteur de reporting existant.")
