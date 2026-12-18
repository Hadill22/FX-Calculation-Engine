"""
ImportPage — dedicated page for loading and validating the source Excel file.
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
                                QPushButton, QFileDialog, QGridLayout)
from PySide6.QtCore import Qt

from app.engines.import_engine import ImportEngine


class ImportPage(QWidget):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.engine = ImportEngine()
        self.setObjectName("PageRoot")

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(20)

        title = QLabel("Import des données")
        title.setProperty("class", "PageTitle")
        subtitle = QLabel("Charger et valider le fichier de transactions FX du jour")
        subtitle.setProperty("class", "PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        # ---- File selection card --------------------------------------
        select_card = QFrame()
        select_card.setProperty("class", "Card")
        sc = QVBoxLayout(select_card)
        sc.setContentsMargins(22, 20, 22, 20)
        sc.setSpacing(14)

        row = QHBoxLayout()
        self.file_label = QLabel("Aucun fichier sélectionné")
        self.file_label.setProperty("class", "MutedText")
        browse_btn = QPushButton("Sélectionner un fichier Excel…")
        browse_btn.setProperty("class", "PrimaryButton")
        browse_btn.clicked.connect(self._browse_file)
        row.addWidget(self.file_label, 1)
        row.addWidget(browse_btn, 0)
        sc.addLayout(row)

        root.addWidget(select_card)

        # ---- Import summary grid ---------------------------------------
        summary_card = QFrame()
        summary_card.setProperty("class", "Card")
        sm = QVBoxLayout(summary_card)
        sm.setContentsMargins(22, 20, 22, 20)
        sm.setSpacing(14)

        sm_title = QLabel("Résumé de l'import")
        sm_title.setProperty("class", "SectionTitle")
        sm.addWidget(sm_title)

        grid = QGridLayout()
        grid.setHorizontalSpacing(40)
        grid.setVerticalSpacing(10)
        self.fields = {}
        labels = [
            ("file_name", "Nom du fichier"),
            ("data_date", "Date des données"),
            ("nb_transactions", "Nombre de transactions"),
            ("nb_system_rows", "Nombre de lignes système"),
            ("status", "Statut de l'import"),
        ]
        for i, (key, label) in enumerate(labels):
            l = QLabel(label)
            l.setProperty("class", "FieldLabel")
            v = QLabel("—")
            v.setStyleSheet("font-size:13px; font-weight:600; color:#101828;")
            self.fields[key] = v
            grid.addWidget(l, i, 0)
            grid.addWidget(v, i, 1)
        sm.addLayout(grid)
        root.addWidget(summary_card)

        # ---- Validation checklist ---------------------------------------
        check_card = QFrame()
        check_card.setProperty("class", "Card")
        cc = QVBoxLayout(check_card)
        cc.setContentsMargins(22, 20, 22, 20)
        cc.setSpacing(10)
        cc_title = QLabel("Validation des colonnes")
        cc_title.setProperty("class", "SectionTitle")
        cc.addWidget(cc_title)

        self.check_labels = {}
        for key, text in [
            ("file", "Fichier chargé"),
            ("transactions", "Transactions validées"),
            ("system", "Données système validées"),
        ]:
            lbl = QLabel(f"○  {text}")
            lbl.setStyleSheet("color:#98A2B3; font-size:13px;")
            self.check_labels[key] = (lbl, text)
            cc.addWidget(lbl)

        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color:#C0362C; font-size:12px;")
        self.error_label.setWordWrap(True)
        cc.addWidget(self.error_label)

        root.addWidget(check_card)
        root.addStretch()

    # ------------------------------------------------------------------
    def _browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Sélectionner le fichier de transactions", "",
            "Fichiers Excel (*.xlsx *.xls)"
        )
        if not file_path:
            return
        self.file_label.setText(file_path)
        summary = self.engine.run(file_path)
        self.state.set_import(file_path, summary)
        self._render_summary(file_path, summary)

    def _render_summary(self, file_path, summary):
        self.fields["file_name"].setText(summary.file_name)
        self.fields["data_date"].setText(summary.data_date.strftime("%d/%m/%Y") if summary.data_date else "—")
        self.fields["nb_transactions"].setText(str(summary.nb_transactions))
        self.fields["nb_system_rows"].setText(str(summary.nb_system_rows))
        self.fields["status"].setText("Succès" if summary.columns_valid and not summary.errors else "Erreur")

        ok_color = "#12805C"
        for key in ("file", "transactions", "system"):
            lbl, text = self.check_labels[key]
            is_ok = summary.columns_valid and not summary.errors
            lbl.setText(f"{'✓' if is_ok else '✗'}  {text}")
            lbl.setStyleSheet(f"color:{ok_color if is_ok else '#C0362C'}; font-size:13px; font-weight:600;")

        self.error_label.setText(" · ".join(summary.errors) if summary.errors else "")
