"""
DataTable — professional table used on Positions / Results / History pages.

Provides:
    - column sorting (native QTableWidget sort)
    - text search across all columns via set_search_text()
    - numeric / text row coloring helpers
"""
from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QAbstractItemView, QHeaderView
from PySide6.QtCore import Qt
from app.resources import theme


class DataTable(QTableWidget):
    def __init__(self, columns: list[str], parent=None):
        super().__init__(parent)
        self._columns = columns
        self._all_rows: list[list[str]] = []

        self.setColumnCount(len(columns))
        self.setHorizontalHeaderLabels(columns)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setAlternatingRowColors(False)
        self.setSortingEnabled(True)
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.horizontalHeader().setStretchLastSection(True)
        self.setShowGrid(True)

    def load_rows(self, rows: list[list[str]]):
        """rows: list of row values (strings), same order as columns."""
        self._all_rows = rows
        self._render(rows)

    def _render(self, rows: list[list[str]]):
        self.setSortingEnabled(False)
        self.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignVCenter | (Qt.AlignRight if c > 0 else Qt.AlignLeft))
                if isinstance(value, str) and value.startswith("-") and c > 0:
                    item.setForeground(_qcolor(theme.NEGATIVE))
                elif c > 0 and _looks_positive(value):
                    item.setForeground(_qcolor(theme.POSITIVE))
                self.setItem(r, c, item)
        self.setSortingEnabled(True)

    def set_search_text(self, text: str):
        text = text.strip().lower()
        if not text:
            self._render(self._all_rows)
            return
        filtered = [row for row in self._all_rows
                    if any(text in str(v).lower() for v in row)]
        self._render(filtered)

    def filter_by_column(self, column_index: int, value: str):
        if not value or value.lower() in ("tous", "all", "toutes"):
            self._render(self._all_rows)
            return
        filtered = [row for row in self._all_rows
                    if str(row[column_index]).lower() == value.lower()]
        self._render(filtered)


def _looks_positive(value) -> bool:
    try:
        cleaned = str(value).replace(" ", "").replace(",", "").replace("%", "")
        return float(cleaned) > 0
    except ValueError:
        return False


def _qcolor(hex_str: str):
    from PySide6.QtGui import QColor
    return QColor(hex_str)
