from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem
)

from PySide6.QtCore import Qt, QTimer

from src.ai.app.core.app_state import app_state


class LiveEventFeed(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        layout.setContentsMargins(0, 0, 0, 0)

        self.feed = QListWidget()

        self.feed.setSpacing(6)

        layout.addWidget(self.feed)

        self.setLayout(layout)

        # =================================================
        # AUTO REFRESH
        # =================================================

        self.timer = QTimer()

        self.timer.timeout.connect(
            self.refresh_feed
        )

        self.timer.start(1000)

    # =================================================

    def refresh_feed(self):

        self.feed.clear()

        latest_events = app_state.trade_feed[-100:]

        for event in reversed(latest_events):

            event_type = event.get(
                "type",
                "UNKNOWN"
            )

            data = event.get(
                "data",
                {}
            )

            symbol = data.get(
                "symbol",
                "N/A"
            )

            pnl = data.get(
                "final_pnl",
                ""
            )

            reason = data.get(
                "exit_reason",
                ""
            )

            # -------------------------------------------------

            text = f"⚡ {event_type}"

            if symbol:
                text += f"\n{symbol}"

            if pnl != "":
                text += f"\nPnL: ₹{round(float(pnl), 2)}"

            if reason:
                text += f"\nReason: {reason}"

            # -------------------------------------------------

            item = QListWidgetItem(text)

            item.setTextAlignment(
                Qt.AlignLeft
            )

            self.feed.addItem(item)