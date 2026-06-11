from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QLabel
)

from PySide6.QtCore import Qt


class PositionCard(QFrame):
    """
    LIVE AI POSITION CARD – passive render component.
    No internal timer – all updates come from parent panel via full recreation.
    Stores a snapshot copy of position data to avoid mutation side effects.
    """

    def __init__(self, position_data):
        super().__init__()

        # ✅ SNAPSHOT COPY – prevents external mutation during UI lifecycle
        self.position_data = dict(position_data)

        self.setObjectName("PositionCard")
        self.setStyleSheet("""
            QFrame#PositionCard {
                background-color: #121821;
                border: 1px solid #1f2b3a;
                border-radius: 14px;
                padding: 10px;
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(6)
        self.setLayout(layout)

        # =================================================
        # SYMBOL
        # =================================================
        symbol = self.position_data.get("symbol", "UNKNOWN")
        self.symbol_label = QLabel(symbol)
        self.symbol_label.setStyleSheet("""
            color: #7df9ff;
            font-size: 16px;
            font-weight: bold;
        """)

        # =================================================
        # ENTRY
        # =================================================
        entry = self.position_data.get("entry_price", 0)
        self.entry_label = QLabel(f"Entry: ₹{entry}")

        # =================================================
        # LTP
        # =================================================
        ltp = self.position_data.get("current_price", 0)
        self.ltp_label = QLabel(f"LTP: ₹{ltp}")
        self.ltp_label.setStyleSheet("""
            color: #00ff99;
            font-size: 15px;
            font-weight: bold;
        """)

        # =================================================
        # PNL
        # =================================================
        pnl = self.position_data.get("pnl", 0)
        pnl_color = "#00ff99" if pnl >= 0 else "#ff6666"
        self.pnl_label = QLabel(f"PnL: ₹{round(pnl, 2)}")
        self.pnl_label.setStyleSheet(f"""
            color: {pnl_color};
            font-size: 18px;
            font-weight: bold;
        """)

        # =================================================
        # SL / TARGET
        # =================================================
        sl = self.position_data.get("sl", 0)
        target = self.position_data.get("target", 0)
        self.sl_label = QLabel(f"SL: ₹{sl}")
        self.target_label = QLabel(f"Target: ₹{target}")

        # =================================================
        # AI REASONING
        # =================================================
        ai_text = self.position_data.get("ai_reason", "AI monitoring...")
        self.ai_label = QLabel(f"🧠 {ai_text}")
        self.ai_label.setWordWrap(True)
        self.ai_label.setStyleSheet("""
            color: #ffcc66;
            font-size: 12px;
            padding-top: 6px;
        """)

        # =================================================
        # ADD WIDGETS
        # =================================================
        widgets = [
            self.symbol_label,
            self.entry_label,
            self.ltp_label,
            self.pnl_label,
            self.sl_label,
            self.target_label,
            self.ai_label
        ]
        for widget in widgets:
            widget.setAlignment(Qt.AlignLeft)
            layout.addWidget(widget)

        # ✅ NO TIMER – position data never changes inside this card
        # All updates happen by destroying and recreating cards from fresh data