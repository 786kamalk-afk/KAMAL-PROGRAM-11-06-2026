from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem
)

from PySide6.QtCore import (
    QTimer,
    Qt
)

from src.ai.app.core.app_state import (
    app_state
)


class SystemConsolePanel(QWidget):

    """
    LIVE SYSTEM OBSERVABILITY CONSOLE
    """

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        layout.setContentsMargins(
            0,
            0,
            0,
            0
        )

        self.setLayout(layout)

        # =================================================
        # CONSOLE
        # =================================================

        self.console = QListWidget()

        self.console.setSpacing(4)

        layout.addWidget(
            self.console
        )

        # =================================================
        # AUTO REFRESH
        # =================================================

        self.timer = QTimer()

        self.timer.timeout.connect(
            self.refresh_console
        )

        self.timer.start(800)

    # =================================================

    def refresh_console(self):

        self.console.clear()

        logs = app_state.system_logs[-200:]

        for log in reversed(logs):

            timestamp = log.get(
                "timestamp",
                ""
            )

            category = log.get(
                "category",
                "SYSTEM"
            )

            message = log.get(
                "message",
                ""
            )

            text = (
                f"[{timestamp}] "
                f"[{category}] "
                f"{message}"
            )

            item = QListWidgetItem(text)

            item.setTextAlignment(
                Qt.AlignLeft
            )

            self.console.addItem(item)