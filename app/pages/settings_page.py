"""
SettingsPage — application-wide parameters: default interval, fonds
propres, display options, number format, main currency, reporting.
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
                                QComboBox, QDoubleSpinBox, QLineEdit, QPushButton,
                                QGridLayout, QCheckBox, QMessageBox)


class SettingsPage(QWidget):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.setObjectName("PageRoot")

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(20)

        title = QLabel("Paramètres")
        title.setProperty("class", "PageTitle")
        subtitle = QLabel("Configuration générale de l'application")
        subtitle.setProperty("class", "PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        # ---- Calculation defaults --------------------------------------
        calc_card = self._section("Paramètres de calcul par défaut")
        grid = QGridLayout()
        grid.setHorizontalSpacing(24)
        grid.setVerticalSpacing(10)

        self.interval_combo = QComboBox()
        self.interval_combo.addItems(["15", "30", "60", "1440"])
        self.interval_combo.setCurrentText(str(self.state.settings["default_interval_minutes"]))

        self.fonds_spin = QDoubleSpinBox()
        self.fonds_spin.setRange(0, 1_000_000_000)
        self.fonds_spin.setDecimals(0)
        self.fonds_spin.setSingleStep(100_000)
        self.fonds_spin.setValue(self.state.settings["fonds_propres"])
        self.fonds_spin.setSuffix(" EUR")

        self.currency_combo = QComboBox()
        self.currency_combo.addItems(["EUR", "USD", "GBP"])
        self.currency_combo.setCurrentText(self.state.settings["main_currency"])

        self._add_row(grid, 0, "Intervalle par défaut (minutes)", self.interval_combo)
        self._add_row(grid, 1, "Fonds propres", self.fonds_spin)
        self._add_row(grid, 2, "Devise principale", self.currency_combo)
        calc_card.layout().addLayout(grid)
        root.addWidget(calc_card)

        # ---- Display options ---------------------------------------------
        display_card = self._section("Options d'affichage")
        dgrid = QGridLayout()
        dgrid.setHorizontalSpacing(24)
        dgrid.setVerticalSpacing(10)

        self.number_format_combo = QComboBox()
        self.number_format_combo.addItems(["1 234 567,89", "1,234,567.89", "1.234.567,89"])
        self.number_format_combo.setCurrentText(self.state.settings["number_format"])

        self.dark_mode_check = QCheckBox("Activer le thème sombre (bêta)")

        self._add_row(dgrid, 0, "Format numérique", self.number_format_combo)
        display_card.layout().addLayout(dgrid)
        display_card.layout().addWidget(self.dark_mode_check)
        root.addWidget(display_card)

        # ---- Reporting -----------------------------------------------------
        report_card = self._section("Paramètres de reporting")
        rgrid = QGridLayout()
        rgrid.setHorizontalSpacing(24)
        rgrid.setVerticalSpacing(10)

        self.recipients_edit = QLineEdit(self.state.settings["reporting_recipients"])
        self.recipients_edit.setPlaceholderText("adresse1@banque.com; adresse2@banque.com")
        self._add_row(rgrid, 0, "Destinataires des rapports", self.recipients_edit)
        report_card.layout().addLayout(rgrid)
        root.addWidget(report_card)

        # ---- Save ------------------------------------------------------------
        save_row = QHBoxLayout()
        save_row.addStretch()
        save_btn = QPushButton("Enregistrer les paramètres")
        save_btn.setProperty("class", "PrimaryButton")
        save_btn.clicked.connect(self._save)
        save_row.addWidget(save_btn)
        root.addLayout(save_row)
        root.addStretch()

    def _section(self, title_text):
        card = QFrame()
        card.setProperty("class", "Card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(12)
        title = QLabel(title_text)
        title.setProperty("class", "SectionTitle")
        layout.addWidget(title)
        return card

    def _add_row(self, grid, row, label_text, widget):
        l = QLabel(label_text)
        l.setProperty("class", "FieldLabel")
        grid.addWidget(l, row, 0)
        grid.addWidget(widget, row, 1)

    def _save(self):
        self.state.update_settings(
            default_interval_minutes=int(self.interval_combo.currentText()),
            fonds_propres=self.fonds_spin.value(),
            main_currency=self.currency_combo.currentText(),
            number_format=self.number_format_combo.currentText(),
            reporting_recipients=self.recipients_edit.text(),
        )
        QMessageBox.information(self, "Paramètres enregistrés",
                                 "Les paramètres ont été mis à jour avec succès.")
