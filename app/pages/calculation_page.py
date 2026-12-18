"""
CalculationPage — parameters, calculation pipeline visualization, and
the main "Lancer le calcul" action.
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
                                QPushButton, QComboBox, QDoubleSpinBox, QDateEdit,
                                QGridLayout, QProgressBar)
from PySide6.QtCore import Qt, QDate, QTimer

from app.engines.financial_calculation_engine import FinancialCalculationEngine

PIPELINE_STEPS = [
    "Transaction", "Intervalle", "Mouvement", "Position", "CVC Position",
    "Prix de revient", "Position de réévaluation", "Résultat", "Ratio réglementaire",
]


class CalculationPage(QWidget):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.engine = FinancialCalculationEngine()
        self.setObjectName("PageRoot")

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(20)

        title = QLabel("Calcul FX")
        title.setProperty("class", "PageTitle")
        subtitle = QLabel("Paramétrer et lancer le moteur de calcul des positions de change")
        subtitle.setProperty("class", "PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        # ---- Parameters card --------------------------------------------
        param_card = QFrame()
        param_card.setProperty("class", "Card")
        pc = QVBoxLayout(param_card)
        pc.setContentsMargins(22, 20, 22, 20)
        pc.setSpacing(14)
        pc_title = QLabel("Paramètres de calcul")
        pc_title.setProperty("class", "SectionTitle")
        pc.addWidget(pc_title)

        grid = QGridLayout()
        grid.setHorizontalSpacing(24)
        grid.setVerticalSpacing(6)

        self.source_label = QLabel("Aucun fichier importé")
        self.source_label.setStyleSheet("font-weight:600;")

        self.interval_combo = QComboBox()
        self.interval_combo.addItems(["15 minutes", "30 minutes", "60 minutes", "Journalier"])
        self.interval_combo.setCurrentIndex(2)

        self.fonds_spin = QDoubleSpinBox()
        self.fonds_spin.setRange(0, 1_000_000_000)
        self.fonds_spin.setDecimals(0)
        self.fonds_spin.setSingleStep(100_000)
        self.fonds_spin.setValue(self.state.settings["fonds_propres"])
        self.fonds_spin.setSuffix(" EUR")

        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)

        self._add_field(grid, 0, "Fichier source", self.source_label)
        self._add_field(grid, 1, "Intervalle de calcul", self.interval_combo)
        self._add_field(grid, 2, "Fonds propres", self.fonds_spin)
        self._add_field(grid, 3, "Date de calcul", self.date_edit)

        pc.addLayout(grid)
        root.addWidget(param_card)

        # ---- Pipeline visualization --------------------------------------
        pipe_card = QFrame()
        pipe_card.setProperty("class", "Card")
        pp = QVBoxLayout(pipe_card)
        pp.setContentsMargins(22, 20, 22, 20)
        pp.setSpacing(14)
        pp_title = QLabel("Étapes du calcul")
        pp_title.setProperty("class", "SectionTitle")
        pp.addWidget(pp_title)

        pipeline_row = QHBoxLayout()
        pipeline_row.setSpacing(0)
        self.step_labels = []
        for i, step in enumerate(PIPELINE_STEPS):
            chip = QLabel(step)
            chip.setAlignment(Qt.AlignCenter)
            chip.setStyleSheet(
                "background-color:#F7F9FC; color:#667085; border:1px solid #E4E7EC;"
                "border-radius:16px; padding:7px 12px; font-size:11px; font-weight:600;"
            )
            self.step_labels.append(chip)
            pipeline_row.addWidget(chip)
            if i < len(PIPELINE_STEPS) - 1:
                arrow = QLabel("→")
                arrow.setStyleSheet("color:#98A2B3; font-size:14px; padding:0 4px;")
                pipeline_row.addWidget(arrow)
        pp.addLayout(pipeline_row)

        self.progress = QProgressBar()
        self.progress.setRange(0, len(PIPELINE_STEPS))
        self.progress.setValue(0)
        self.progress.setFormat("En attente")
        pp.addWidget(self.progress)

        root.addWidget(pipe_card)

        # ---- Action -----------------------------------------------------
        action_row = QHBoxLayout()
        action_row.addStretch()
        self.run_btn = QPushButton("Lancer le calcul")
        self.run_btn.setProperty("class", "PrimaryButton")
        self.run_btn.setMinimumWidth(180)
        self.run_btn.clicked.connect(self._start_calculation)
        action_row.addWidget(self.run_btn)
        root.addLayout(action_row)

        root.addStretch()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance_progress)
        self._current_step = 0

    def _add_field(self, grid, row, label_text, widget):
        l = QLabel(label_text)
        l.setProperty("class", "FieldLabel")
        grid.addWidget(l, row, 0)
        grid.addWidget(widget, row, 1)

    def on_shown(self):
        if self.state.import_file_path:
            self.source_label.setText(self.state.import_file_path.split("/")[-1])

    def _start_calculation(self):
        self.run_btn.setEnabled(False)
        self.progress.setValue(0)
        self.progress.setFormat("Calcul en cours…")
        self._current_step = 0
        for chip in self.step_labels:
            chip.setStyleSheet(
                "background-color:#F7F9FC; color:#667085; border:1px solid #E4E7EC;"
                "border-radius:16px; padding:7px 12px; font-size:11px; font-weight:600;"
            )
        self._timer.start(220)

    def _advance_progress(self):
        if self._current_step < len(self.step_labels):
            self.step_labels[self._current_step].setStyleSheet(
                "background-color:#EAF0FF; color:#2F5FD9; border:1px solid #C7D7FB;"
                "border-radius:16px; padding:7px 12px; font-size:11px; font-weight:700;"
            )
            self._current_step += 1
            self.progress.setValue(self._current_step)
        else:
            self._timer.stop()
            self.progress.setFormat("Calcul terminé")
            self.run_btn.setEnabled(True)

            interval_minutes = {0: 15, 1: 30, 2: 60, 3: 1440}[self.interval_combo.currentIndex()]
            result = self.engine.run(
                file_path=self.state.import_file_path or "",
                interval_minutes=interval_minutes,
                fonds_propres=self.fonds_spin.value(),
            )
            self.state.set_calculation(result)
