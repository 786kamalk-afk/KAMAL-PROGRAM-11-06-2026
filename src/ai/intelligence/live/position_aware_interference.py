from dataclasses import dataclass
from typing import Dict, Optional
from datetime import datetime


@dataclass
class PositionInterference:
    guidance: str                 # HOLD / TRAIL / PARTIAL / HEDGE / EXIT
    reason: str
    urgency: str                  # LOW / MEDIUM / HIGH
    suggested_action: Optional[str]
    timestamp: str
    authority: str = "TRADER"


class PositionAwareInterferenceEngine:
    """
    Intervenes ONLY when position risk/edge materially changes.
    """

    def evaluate(
        self,
        *,
        position: Dict,            # entry_price, qty, pnl, structure
        live_price: float,
        greeks: Dict,              # delta, gamma, theta, vega
        iv_context: Dict,          # iv_now, iv_change
        expiry_context: Dict,      # dte, phase
        silence_mode: Dict         # current mode
    ) -> Optional[PositionInterference]:

        # Respect Silence Mode: only alerts when needed
        if silence_mode.get("mode") == "DISCUSSION":
            pass  # full messages allowed
        # else alerts-only; still return if urgent

        entry = position.get("entry_price")
        pnl = position.get("pnl", 0)
        dte = expiry_context.get("dte", 999)
        phase = expiry_context.get("phase", "NORMAL")

        # --- High Risk: Expiry Pressure ---
        if dte <= 1 and phase == "EXPIRY_LAST_HOURS":
            return PositionInterference(
                guidance="EXIT",
                reason="Expiry pressure high — risk asymmetry",
                urgency="HIGH",
                suggested_action="Square off or convert to hedge",
                timestamp=self._now()
            )

        # --- Profit Protection ---
        if pnl > 0 and greeks.get("gamma", 0) < 0 and iv_context.get("iv_change", 0) < -0.05:
            return PositionInterference(
                guidance="TRAIL",
                reason="IV cooling + negative gamma — protect profits",
                urgency="MEDIUM",
                suggested_action="Trail SL to cost or book partial",
                timestamp=self._now()
            )

        # --- Loss Containment ---
        if pnl < 0 and abs(greeks.get("delta", 0)) > 0.6:
            return PositionInterference(
                guidance="HEDGE",
                reason="Directional delta high in loss",
                urgency="MEDIUM",
                suggested_action="Add opposite wing or reduce size",
                timestamp=self._now()
            )

        # --- Calm State ---
        return None  # No interference when stable

    def _now(self) -> str:
        return datetime.now().isoformat()
