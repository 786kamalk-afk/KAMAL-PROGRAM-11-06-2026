"""
================================================================================
🧘‍♂️ SILENCE MODE CONTROLLER - PHASE 6: ZEN INTELLIGENCE INTEGRATION
================================================================================
Behavior:
- Default: Silent (no verbose output)
- Speaks only on CONFIRMED opportunities
- Integrated with Money Brain & ScanLoop
- Supports console + alert notifications
================================================================================
"""

import logging
import time
from datetime import datetime

logger = logging.getLogger(__name__)

class SilenceModeController:
    def __init__(self, mode: str = "SILENT", speak_threshold: float = 0.7):
        """
        :param mode: 'SILENT' (default) or 'ACTIVE'
        :param speak_threshold: minimum edge score to trigger output
        """
        self.mode = mode.upper()
        self.speak_threshold = speak_threshold
        self.last_spoken_time = None
        self.cooldown_seconds = 60  # avoid spam even if multiple signals

        logger.info(f"🧘‍♂️ SilenceModeController initialized | Mode: {self.mode}")

    # ================================================================
    # 🔇  Default silent behavior
    # ================================================================
    def remain_silent(self):
        """Keeps AI quiet unless a confirmed opportunity emerges."""
        if self.mode == "SILENT":
            return  # no logs or printouts
        else:
            logger.debug("SilenceModeController: Passive monitoring...")

    # ================================================================
    # 🧠  Decision logic: should the AI speak?
    # ================================================================
    def should_speak(self, edge_score: float) -> bool:
        """
        Determines whether AI should announce a signal.
        Returns True if all conditions are satisfied.
        """
        now = time.time()

        if edge_score is None:
            return False

        # Prevent over-communication
        if self.last_spoken_time and (now - self.last_spoken_time) < self.cooldown_seconds:
            return False

        # Speak only if edge crosses threshold
        if edge_score >= self.speak_threshold:
            self.last_spoken_time = now
            return True
        return False

    # ================================================================
    # 🗣️  Speak when confirmed opportunity detected
    # ================================================================
    def speak_alert(self, symbol: str, edge: float, confidence: float = None, mode: str = "PAPER"):
        """
        Console + alert print for confirmed opportunity.
        """
        ts = datetime.now().strftime("%H:%M:%S")

        message = (
            f"\n🧠 [CONFIRMED OPPORTUNITY] {symbol}\n"
            f"Edge: {edge:.3f} | Confidence: {confidence or 'N/A'} | Mode: {mode}\n"
            f"🕒 Time: {ts}\n"
            f"📩 Silence Mode → Speaking after deep verification.\n"
        )

        # Print to console
        print(message)
        logger.info(message)

        # Placeholder for alert extension
        self.send_alert(message)

    # ================================================================
    # 📩  Alert engine bridge (to be upgraded for Telegram/email)
    # ================================================================
    def send_alert(self, message: str):
        """
        Future hook for QuantumAlertEngine or Telegram integration.
        """
        try:
            # Example placeholder (safe to keep if alert engine not configured)
            logger.debug("Alert placeholder active: no external alerts sent.")
        except Exception as e:
            logger.warning(f"Failed to send alert: {e}")

    # ================================================================
    # 🔄  Mode switchers
    # ================================================================
    def activate(self, reason: str = None):
        self.mode = "ACTIVE"
        msg = f"🔊 Silence Mode deactivated (ACTIVE) - {reason or 'No reason provided'}"
        print(msg)
        logger.info(msg)

    def deactivate(self, reason: str = None):
        self.mode = "SILENT"
        msg = f"🤫 Silence Mode reactivated (SILENT) - {reason or 'No reason provided'}"
        print(msg)
        logger.info(msg)
