from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QSizePolicy
)

from PySide6.QtCore import Qt

# =================================================
# UI COMPONENTS
# =================================================

from src.ai.app.ui.runtime_status_bar import (
    RuntimeStatusBar
)

from src.ai.app.ui.live_event_feed import (
    LiveEventFeed
)

from src.ai.app.ui.positions_panel import (
    PositionsPanel
)

from src.ai.app.ui.ai_feed_panel import (
    AIFeedPanel
)

from src.ai.app.ui.system_console_panel import (
    SystemConsolePanel
)

# =================================================


class MainTerminal(QWidget):

    """
    =================================================
    SHARPE-X COGNITIVE AI TERMINAL
    =================================================
    """

    def __init__(self):

        super().__init__()

        self.setup_window()

        self.build_ui()

    # =================================================
    # WINDOW
    # =================================================

    def setup_window(self):

        self.setWindowTitle(
            "SHARPE-X • Cognitive AI Terminal"
        )

        self.resize(
            1700,
            950
        )

        self.setMinimumSize(
            1400,
            850
        )

    # =================================================
    # BUILD UI
    # =================================================

    def build_ui(self):

        # =================================================
        # MAIN LAYOUT
        # =================================================

        main_layout = QVBoxLayout()

        main_layout.setContentsMargins(
            12,
            12,
            12,
            12
        )

        main_layout.setSpacing(14)

        # =================================================
        # HEADER CONTAINER
        # =================================================

        header_container = QFrame()

        header_container.setObjectName(
            "HeaderContainer"
        )

        header_container.setMinimumHeight(150)

        header_container.setMaximumHeight(170)

        header_layout = QVBoxLayout()

        header_layout.setContentsMargins(
            14,
            14,
            14,
            14
        )

        header_layout.setSpacing(12)

        # =================================================
        # TITLE
        # =================================================

        title = QLabel(
            "⚡  SHARPE-X Cognitive Runtime"
        )

        title.setAlignment(
            Qt.AlignLeft | Qt.AlignVCenter
        )

        title.setStyleSheet(
            """
            QLabel {

                color: #66f2ff;

                font-size: 30px;

                font-weight: bold;

                padding-left: 10px;
            }
            """
        )

        # =================================================
        # STATUS BAR
        # =================================================

        self.runtime_status_bar = (
            RuntimeStatusBar()
        )

        self.runtime_status_bar.setMinimumHeight(
            95
        )

        self.runtime_status_bar.setMaximumHeight(
            110
        )

        # =================================================
        # ADD HEADER ITEMS
        # =================================================

        header_layout.addWidget(
            title
        )

        header_layout.addWidget(
            self.runtime_status_bar
        )

        header_container.setLayout(
            header_layout
        )

        # =================================================
        # CENTER CONTENT
        # =================================================

        center_layout = QHBoxLayout()

        center_layout.setSpacing(16)

        # -------------------------------------------------
        # LEFT PANEL
        # -------------------------------------------------

        self.live_feed = LiveEventFeed()

        self.live_feed.setMinimumWidth(
            360
        )

        self.live_feed.setMaximumWidth(
            420
        )

        # -------------------------------------------------
        # CENTER PANEL
        # -------------------------------------------------

        self.positions_panel = (
            PositionsPanel()
        )

        self.positions_panel.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )

        # -------------------------------------------------
        # RIGHT PANEL
        # -------------------------------------------------

        self.ai_feed_panel = (
            AIFeedPanel()
        )

        self.ai_feed_panel.setMinimumWidth(
            360
        )

        self.ai_feed_panel.setMaximumWidth(
            420
        )

        # -------------------------------------------------

        center_layout.addWidget(
            self.live_feed,
            1
        )

        center_layout.addWidget(
            self.positions_panel,
            2
        )

        center_layout.addWidget(
            self.ai_feed_panel,
            1
        )

        # =================================================
        # SYSTEM CONSOLE
        # =================================================

        self.console_panel = (
            SystemConsolePanel()
        )

        self.console_panel.setMinimumHeight(
            260
        )

        self.console_panel.setMaximumHeight(
            320
        )

        # =================================================
        # FINAL ASSEMBLY
        # =================================================

        main_layout.addWidget(
            header_container,
            0
        )

        main_layout.addLayout(
            center_layout,
            1
        )

        main_layout.addWidget(
            self.console_panel,
            0
        )

        # =================================================

        self.setLayout(
            main_layout
        )