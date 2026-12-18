"""
MainWindow — top-level shell: header, sidebar navigation, stacked pages,
status bar. Pages themselves live in app/pages/ and never know about
each other directly — they communicate through the shared AppState.
"""
from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QStackedWidget
from PySide6.QtCore import Qt

from app.state import AppState
from app.widgets.navigation import SideNav
from app.widgets.status_bar import AppStatusBar

from app.pages.dashboard_page import DashboardPage
from app.pages.import_page import ImportPage
from app.pages.calculation_page import CalculationPage
from app.pages.positions_page import PositionsPage
from app.pages.analysis_page import AnalysisPage
from app.pages.results_page import ResultsPage
from app.pages.reporting_page import ReportingPage
from app.pages.history_page import HistoryPage
from app.pages.settings_page import SettingsPage

PAGE_TITLES = {
    "dashboard": "Dashboard",
    "import": "Import des données",
    "calculation": "Calcul FX",
    "positions": "Positions",
    "analysis": "Analyse / Monitoring",
    "results": "Résultats",
    "reporting": "Reporting",
    "history": "Historique",
    "settings": "Paramètres",
}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FX Calculation Engine")
        self.resize(1440, 900)
        self.setMinimumSize(1180, 720)

        self.state = AppState()

        central = QWidget()
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        outer.addWidget(self._build_header())

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        self.nav = SideNav()
        self.nav.page_changed.connect(self._go_to_page)
        body.addWidget(self.nav)

        self.stack = QStackedWidget()
        body.addWidget(self.stack, 1)

        body_widget = QWidget()
        body_widget.setLayout(body)
        outer.addWidget(body_widget, 1)

        self.status_bar = AppStatusBar()
        self.setStatusBar(self.status_bar)

        self._pages = {}
        self._register_pages()
        self._go_to_page("dashboard")

    # ------------------------------------------------------------------
    def _build_header(self) -> QWidget:
        header = QWidget()
        header.setObjectName("AppHeader")
        header.setFixedHeight(60)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(24, 0, 24, 0)

        title_col = QVBoxLayout()
        title_col.setSpacing(0)
        title = QLabel("FX Calculation Engine")
        title.setObjectName("AppTitle")
        subtitle = QLabel("Front Office · Middle Office — Gestion des opérations de change")
        subtitle.setObjectName("AppSubtitle")
        title_col.addWidget(title)
        title_col.addWidget(subtitle)
        layout.addLayout(title_col)

        layout.addStretch()

        self.header_page_label = QLabel("Dashboard")
        self.header_page_label.setObjectName("HeaderMetaValue")
        layout.addWidget(self.header_page_label)

        return header

    def _register_pages(self):
        pages = {
            "dashboard": DashboardPage(self.state),
            "import": ImportPage(self.state),
            "calculation": CalculationPage(self.state),
            "positions": PositionsPage(self.state),
            "analysis": AnalysisPage(self.state),
            "results": ResultsPage(self.state),
            "reporting": ReportingPage(self.state),
            "history": HistoryPage(self.state),
            "settings": SettingsPage(self.state),
        }
        for key, widget in pages.items():
            self._pages[key] = widget
            self.stack.addWidget(widget)

        # Keep the dashboard in sync with new calculations wherever they happen
        self.state.calculation_updated.connect(self._pages["dashboard"].refresh)

    def _go_to_page(self, key: str):
        page = self._pages.get(key)
        if not page:
            return
        self.stack.setCurrentWidget(page)
        self.nav.set_active(key)
        self.header_page_label.setText(PAGE_TITLES.get(key, key))
        if hasattr(page, "on_shown"):
            page.on_shown()
        self.status_bar.set_last_update()
