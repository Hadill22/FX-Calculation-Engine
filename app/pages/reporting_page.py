"""
ReportingPage — lists the available report types and lets the user
export them to Excel (with charts) or PDF.
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
                                QPushButton, QGridLayout, QMessageBox)

REPORTS = [
    ("Rapport journalier", "Synthèse complète de l'activité FX du jour."),
    ("Rapport des positions", "Détail des positions consolidées par devise."),
    ("Rapport des transactions", "Liste exhaustive des transactions traitées."),
    ("Rapport réglementaire", "Ratios réglementaires et fonds propres associés."),
    ("Rapport graphique", "Ensemble des graphiques du Dashboard, prêts à l'impression."),
]


class ReportingPage(QWidget):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.setObjectName("PageRoot")

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(20)

        title = QLabel("Reporting")
        title.setProperty("class", "PageTitle")
        subtitle = QLabel("Générer et exporter les rapports officiels")
        subtitle.setProperty("class", "PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        grid = QGridLayout()
        grid.setSpacing(16)
        for i, (name, desc) in enumerate(REPORTS):
            card = self._build_report_card(name, desc)
            grid.addWidget(card, i // 2, i % 2)
        root.addLayout(grid)
        root.addStretch()

    def _build_report_card(self, name, desc):
        card = QFrame()
        card.setProperty("class", "Card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        name_lbl = QLabel(name)
        name_lbl.setProperty("class", "SectionTitle")
        desc_lbl = QLabel(desc)
        desc_lbl.setProperty("class", "MutedText")
        desc_lbl.setWordWrap(True)

        layout.addWidget(name_lbl)
        layout.addWidget(desc_lbl)
        layout.addStretch()

        btn_row = QHBoxLayout()
        excel_btn = QPushButton("Exporter Excel")
        excel_btn.setProperty("class", "SecondaryButton")
        pdf_btn = QPushButton("Exporter PDF")
        pdf_btn.setProperty("class", "PrimaryButton")
        excel_btn.clicked.connect(lambda: self._export(name, "Excel"))
        pdf_btn.clicked.connect(lambda: self._export(name, "PDF"))
        btn_row.addWidget(excel_btn)
        btn_row.addWidget(pdf_btn)
        layout.addLayout(btn_row)
        return card

    def _export(self, report_name, fmt):
        if not self.state.calculation_result:
            QMessageBox.warning(self, "Aucune donnée",
                                 "Veuillez d'abord lancer un calcul dans la page « Calcul FX ».")
            return
        QMessageBox.information(
            self, f"Export {fmt}",
            f"« {report_name} » exporté en {fmt}.\n\n"
            f"(brancher ici votre moteur d'export Excel/PDF existant — "
            f"le rapport Excel doit inclure données ET graphiques.)"
        )
