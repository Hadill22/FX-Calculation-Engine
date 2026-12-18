"""
SideNav — primary application navigation (Dashboard, Import, Calcul FX, ...).

Emits page_changed(page_key: str) whenever the user selects a new page.
Buttons are checkable and mutually exclusive (QButtonGroup) so exactly one
page is highlighted at all times, mirroring professional trading terminals.
"""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    QButtonGroup,
    QLabel,
    QFrame,
)
from PySide6.QtCore import Signal, Qt


NAV_ITEMS = [
    ("dashboard", "Dashboard"),
    ("import", "Import des données"),
    ("calculation", "Calcul FX"),
    ("positions", "Positions"),
    ("analysis", "Analyse / Monitoring"),
    ("results", "Résultats"),
    ("reporting", "Reporting"),
    ("history", "Historique"),
    ("settings", "Paramètres"),
]


class SideNav(QWidget):
    page_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SideNav")
        self.setFixedWidth(232)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 12, 0, 12)
        root.setSpacing(2)

        section = QLabel("NAVIGATION")
        section.setObjectName("NavSection")
        root.addWidget(section)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons = {}

        for key, label in NAV_ITEMS:
            btn = QPushButton(label)
            btn.setObjectName("NavItem")
            btn.setCheckable(True)

            # PySide6 requires a QCursor or Qt.CursorShape here.
            btn.setCursor(Qt.PointingHandCursor)

            btn.clicked.connect(
                lambda _checked, k=key: self.page_changed.emit(k)
            )
            self._group.addButton(btn)
            self._buttons[key] = btn
            root.addWidget(btn)

        root.addStretch()

        divider = QFrame()
        divider.setProperty("class", "Divider")
        divider.setFixedHeight(1)
        root.addWidget(divider)

        version = QLabel("FX Calculation Engine · v1.0")
        version.setProperty("class", "MutedText")
        version.setStyleSheet("color:#5C7099; padding: 12px 20px;")
        root.addWidget(version)

        self.set_active("dashboard")

    def set_active(self, key: str):
        btn = self._buttons.get(key)
        if btn:
            btn.setChecked(True)
