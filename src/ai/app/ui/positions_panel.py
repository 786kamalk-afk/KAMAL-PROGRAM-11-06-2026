from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QScrollArea,
    QLabel
)

from PySide6.QtCore import QTimer, Qt

from src.ai.app.core.runtime_bridge import runtime_bridge   # ✅ single authority

from src.ai.app.ui.position_card import PositionCard


class PositionsPanel(QWidget):
    """
    LIVE AI POSITION PANEL
    Refreshes every second → recreates cards from fresh snapshot.
    (Full rebuild is acceptable for <50 positions; future diff update optional)
    """

    def __init__(self):
        super().__init__()

        root_layout = QVBoxLayout()
        self.setLayout(root_layout)

        # =================================================
        # TITLE
        # =================================================
        title = QLabel("📈 LIVE AI POSITIONS")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            color: #00ff99;
            font-size: 16px;
            font-weight: bold;
            padding: 8px;
        """)
        root_layout.addWidget(title)

        # =================================================
        # SCROLL AREA
        # =================================================
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        root_layout.addWidget(scroll)

        # =================================================
        # CONTAINER
        # =================================================
        self.container = QWidget()
        self.cards_layout = QVBoxLayout()
        self.cards_layout.setSpacing(12)
        self.container.setLayout(self.cards_layout)
        scroll.setWidget(self.container)

        # =================================================
        # AUTO REFRESH (every second)
        # =================================================
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_positions)
        self.timer.start(1000)

    # =================================================
    def refresh_positions(self):
        # Clear old cards
        while self.cards_layout.count():
            child = self.cards_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        # ✅ Get a fresh snapshot from runtime bridge (copy inside bridge)
        positions = runtime_bridge.get_positions()

        # Empty state
        if not positions:
            empty = QLabel("⚡ No Active AI Positions")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("""
                color: #5f7285;
                font-size: 14px;
                padding: 20px;
            """)
            self.cards_layout.addWidget(empty)
            return

        # Create new cards from snapshot data
        for position in positions:
            card = PositionCard(position)   # position is already a dict copy
            self.cards_layout.addWidget(card)

        self.cards_layout.addStretch()