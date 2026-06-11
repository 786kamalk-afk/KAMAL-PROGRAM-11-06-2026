from PyQt5.QtWidgets import *

class TradingDashboard(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔥 SHRISHTI AI TERMINAL")

        layout = QVBoxLayout()

        self.signal_label = QLabel("No Signal")
        self.pnl_label = QLabel("PnL: ₹0")
        self.mode_label = QLabel("Mode: NORMAL")

        layout.addWidget(self.signal_label)
        layout.addWidget(self.pnl_label)
        layout.addWidget(self.mode_label)

        self.setLayout(layout)

    def update_signal(self, text):
        self.signal_label.setText(text)

    def update_pnl(self, pnl):
        self.pnl_label.setText(f"PnL: ₹{pnl}")