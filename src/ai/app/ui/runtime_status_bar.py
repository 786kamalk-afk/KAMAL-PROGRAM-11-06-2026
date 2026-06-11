from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLabel,
    QSizePolicy
)

from PySide6.QtCore import Qt


class RuntimeStatusBar(QWidget):

    """
    =================================================
    NEXT-ZEN RUNTIME STATUS HUD
    =================================================
    """

    def __init__(self):

        super().__init__()

        self.build_ui()

    # =================================================
    # BUILD UI
    # =================================================

    def build_ui(self):

        self.setObjectName(
            "RuntimeStatusBar"
        )

        # -------------------------------------------------

        self.setMinimumHeight(100)

        self.setMaximumHeight(120)

        # -------------------------------------------------

        layout = QHBoxLayout()

        layout.setContentsMargins(
            16,
            16,
            16,
            16
        )

        layout.setSpacing(16)

        layout.setAlignment(
            Qt.AlignVCenter
        )

        # =================================================
        # LABELS
        # =================================================

        self.market_label = self.create_label(
            "📈 MARKET: WAITING"
        )

        self.ai_label = self.create_label(
            "🧠 AI: ACTIVE"
        )

        self.position_label = self.create_label(
            "📦 POSITIONS: 0"
        )

        self.pnl_label = self.create_label(
            "💰 PnL: ₹0"
        )

        self.runtime_label = self.create_label(
            "⚡ RUNTIME: LIVE"
        )

        # =================================================
        # ADD
        # =================================================

        layout.addWidget(
            self.market_label
        )

        layout.addWidget(
            self.ai_label
        )

        layout.addWidget(
            self.position_label
        )

        layout.addWidget(
            self.pnl_label
        )

        layout.addWidget(
            self.runtime_label
        )

        self.setLayout(layout)

    # =================================================
    # CREATE LABEL
    # =================================================

    def create_label(self, text):

        label = QLabel(text)

        label.setAlignment(
            Qt.AlignCenter
        )

        # -------------------------------------------------

        label.setMinimumWidth(230)

        label.setMinimumHeight(56)

        # -------------------------------------------------

        label.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        # -------------------------------------------------

        label.setStyleSheet(
            """
            QLabel {

                background-color: #111111;

                border: 1px solid #2b2b2b;

                border-radius: 10px;

                padding: 10px;

                font-size: 13px;

                font-weight: bold;

                color: #00ffcc;
            }
            """
        )

        return label

    # =================================================
    # UPDATE MARKET
    # =================================================

    def update_market_status(
        self,
        text
    ):

        self.market_label.setText(
            f"📈 MARKET: {text}"
        )

    # =================================================
    # UPDATE AI
    # =================================================

    def update_ai_status(
        self,
        text
    ):

        self.ai_label.setText(
            f"🧠 AI: {text}"
        )

    # =================================================
    # UPDATE POSITIONS
    # =================================================

    def update_positions(
        self,
        count
    ):

        self.position_label.setText(
            f"📦 POSITIONS: {count}"
        )

    # =================================================
    # UPDATE PNL
    # =================================================

    def update_pnl(
        self,
        pnl
    ):

        try:

            pnl = round(float(pnl), 2)

        except:

            pnl = 0

        self.pnl_label.setText(
            f"💰 PnL: ₹{pnl}"
        )

    # =================================================
    # UPDATE RUNTIME
    # =================================================

    def update_runtime(
        self,
        text
    ):

        self.runtime_label.setText(
            f"⚡ RUNTIME: {text}"
        )