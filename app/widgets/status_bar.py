"""
AppStatusBar — bottom status bar: connection state, last data refresh,
active calculation engine version, current user/environment.
"""
from PySide6.QtWidgets import QStatusBar, QLabel
from datetime import datetime


class AppStatusBar(QStatusBar):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("AppStatusBar")
        self.setFixedHeight(30)
        self.setContentsMargins(12, 0, 12, 0)

        self.status_dot = QLabel("●")
        self.status_dot.setObjectName("StatusDot")
        self.addWidget(self.status_dot)

        self.status_label = QLabel("Système opérationnel")
        self.addWidget(self.status_label)

        self.addPermanentWidget(QLabel("|"))

        self.env_label = QLabel("Environnement : Production")
        self.addPermanentWidget(self.env_label)

        self.addPermanentWidget(QLabel("|"))

        self.updated_label = QLabel()
        self.addPermanentWidget(self.updated_label)
        self.set_last_update()

    def set_status(self, ok: bool, message: str):
        self.status_dot.setStyleSheet(f"color: {'#12805C' if ok else '#C0362C'};")
        self.status_label.setText(message)

    def set_last_update(self, dt: datetime | None = None):
        dt = dt or datetime.now()
        self.updated_label.setText(f"Dernière mise à jour : {dt.strftime('%d/%m/%Y %H:%M')}")
