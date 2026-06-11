import sys
import threading
import traceback
from PySide6.QtWidgets import QApplication
from src.ai.app.ui.main_terminal import MainTerminal
from src.ai.app.ui.theme import NEXT_ZEN_THEME
from src.ai.app.core.state_sync import state_sync
from src.ai.app.core.runtime_bridge import runtime_bridge

print("\n⚡ STARTING SHARPE-X\n🧠 Initializing Cognitive Runtime\n📡 Connecting Backend Systems\n🔥 Booting AI Terminal\n")

app = QApplication(sys.argv)
app.setStyleSheet(NEXT_ZEN_THEME)
window = MainTerminal()
window.show()

def start_backend():
    print("🚀 Backend thread started")
    try:
        from src.ai.intelligence.runtime.scan_loop import ScanLoop
        print("✅ ScanLoop imported")
        scan_loop = ScanLoop()
        print("✅ ScanLoop created")
        scan_loop.start()          # 🔥 infinite loop inside
    except Exception:
        print("❌ Backend crash:")
        traceback.print_exc()

backend_thread = threading.Thread(target=start_backend, daemon=True)
backend_thread.start()

sys.exit(app.exec())