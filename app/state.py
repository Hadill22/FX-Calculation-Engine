"""
AppState — shared state passed to every page.

Pages read and write this object and use Qt signals to refresh related
views after an import or calculation run.
"""

from PySide6.QtCore import QObject, Signal

from app.engines.base import ImportSummary, CalculationResult


class AppState(QObject):
    import_updated = Signal()
    calculation_updated = Signal()
    settings_updated = Signal()

    def __init__(self):
        super().__init__()

        self.import_summary: ImportSummary | None = None
        self.import_file_path: str | None = None
        self.calculation_result: CalculationResult | None = None

        self.settings = {
            "default_interval_minutes": 30,
            "fonds_propres": 25_000_000.0,
            "main_currency": "EUR",
            "number_format": "1 234 567,89",
            "reporting_recipients": "",
        }

    def set_import(self, file_path: str, summary: ImportSummary):
        self.import_file_path = file_path
        self.import_summary = summary
        self.import_updated.emit()

    def set_calculation(self, result: CalculationResult):
        self.calculation_result = result
        self.calculation_updated.emit()

    def update_settings(self, **kwargs):
        self.settings.update(kwargs)
        self.settings_updated.emit()
