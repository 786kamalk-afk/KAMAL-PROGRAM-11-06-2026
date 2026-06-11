from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem
)

from PySide6.QtCore import QTimer

from src.ai.app.core.app_state import app_state


class AIFeedPanel(QWidget):

    """
    Live AI cognitive stream.
    """

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        layout.setContentsMargins(0, 0, 0, 0)

        self.feed = QListWidget()

        self.feed.setSpacing(8)

        layout.addWidget(self.feed)

        self.setLayout(layout)

        # =================================================
        # AUTO REFRESH
        # =================================================

        self.timer = QTimer()

        self.timer.timeout.connect(
            self.refresh_feed
        )

        self.timer.start(1500)

    # =================================================

    def refresh_feed(self):

        self.feed.clear()

        latest = app_state.ai_feed[-50:]

        for item_data in reversed(latest):

            text = str(item_data)

            item = QListWidgetItem(
                f"?? {text}"
            )

            self.feed.addItem(item)