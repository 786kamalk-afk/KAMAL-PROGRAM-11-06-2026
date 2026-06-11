"""
HOLIDAY / EVENT DISTORTION ENGINE
--------------------------------
ROLE: MARKET CONDITION OVERRIDE INTELLIGENCE
MARKET: INDIAN OPTIONS

🔗 INTEGRATED WITH: MarketSessionManager (CENTRAL AUTHORITY)
🔗 LOCATION: src/ai/execution/ (Execution folder)
🔗 AUTHORITY: Defers to MarketSessionManager for base detection
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import date, datetime
import logging

# Import central manager
try:
    from src.ai.execution.market_session_manager import market_session
    CENTRAL_AVAILABLE = True
except ImportError:
    CENTRAL_AVAILABLE = False
    print("⚠️ MarketSessionManager not available - using standalone mode")


# ===================== OUTPUT STRUCTURE =====================

@dataclass
class DistortionInsight:
    distortion_level: str          # NONE / LOW / MEDIUM / HIGH
    distortion_type: str           # EVENT / HOLIDAY / GLOBAL / MIXED / NONE
    disabled_edges: List[str]
    allowed_behavior: List[str]
    confidence: float              # 0.0 – 1.0
    warnings: List[str]
    note: str
    trade_allowed: bool            # Can it block trades?


# ===================== CORE ENGINE =====================

class HolidayEventDistortionEngine:
    """
    Distortion Detection Engine
    🔥 INTEGRATED: Uses MarketSessionManager for base detection
    🔥 AUTHORITY: Adds edge-specific rules
    """

    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.version = "2.0_CENTRALIZED"
        
        print(f"✅ HolidayEventDistortionEngine v{self.version} initialized")
        if CENTRAL_AVAILABLE:
            print(f"   🔗 Connected to MarketSessionManager (CENTRAL AUTHORITY)")
    
    def analyze(
        self,
        *,
        days_to_expiry: Optional[int] = None,
        iv_change_pct: float = 0.0,
        volume_drop_pct: float = 0.0,
        use_central: bool = True
    ) -> DistortionInsight:
        """
        Analyze market distortion
        🔥 Uses Central Manager for base detection
        """
        
        # =================================================================
        # 🔥 GET BASE FROM CENTRAL MANAGER
        # =================================================================
        if use_central and CENTRAL_AVAILABLE:
            base = market_session.get_distortion_level()
            status = market_session.get_market_status()
            
            distortion_level = base['level']
            distortion_type = base['type']
            base_reason = base['reason']
            base_trade_allowed = base['can_trade']
        else:
            # Fallback if central not available
            distortion_level = "NONE"
            distortion_type = "NONE"
            base_reason = "Unknown"
            base_trade_allowed = True
        
        # Default values
        if days_to_expiry is None:
            days_to_expiry = 7
        
        warnings = []
        disabled = []
        allowed = []
        confidence = 0.5
        trade_allowed = base_trade_allowed

        # -------------------------------------------------
        # 1. ADD CENTRAL WARNINGS
        # -------------------------------------------------
        if base_reason != "Normal market conditions":
            warnings.append(base_reason)

        # -------------------------------------------------
        # 2. VOLUME & IV CONFIRMATION
        # -------------------------------------------------
        if volume_drop_pct > 30:
            warnings.append("Participation low – signals unreliable")
            confidence -= 0.1

        if iv_change_pct > 8:
            warnings.append("IV spike – fear or protection pricing")
            confidence += 0.1

        # -------------------------------------------------
        # 3. EXPIRY SENSITIVITY
        # -------------------------------------------------
        if days_to_expiry <= 2 and distortion_level != "NONE":
            warnings.append("Late expiry + distortion = high gamma chaos")
            distortion_level = "HIGH"

        # -------------------------------------------------
        # 4. DISABLE EDGES (EXPERIENCE RULES)
        # -------------------------------------------------
        if distortion_level in ["MEDIUM", "HIGH"]:
            disabled.extend([
                "INTRADAY_BREAKOUTS",
                "THETA_PRECISION",
                "OPENING_RANGE_LOGIC"
            ])

        if distortion_level == "HIGH":
            disabled.extend([
                "NAKED_OPTION_BUYING",
                "AGGRESSIVE_SELLING",
                "FULL_SIZE_TRADES"
            ])
            trade_allowed = False  # Block trades for HIGH distortion

        # -------------------------------------------------
        # 5. ALLOWED BEHAVIOR (SAFE MODE)
        # -------------------------------------------------
        if distortion_level == "NONE":
            allowed.append("NORMAL_RULES")
        elif distortion_level == "MEDIUM":
            allowed.extend([
                "LIGHT_POSITIONING",
                "WAIT_AND_WATCH",
                "ONLY_HIGH_CONFIDENCE_SETUPS"
            ])
        else:  # HIGH
            allowed.extend([
                "NO_TRADE",
                "CAPITAL_PROTECTION",
                "OBSERVATION_ONLY"
            ])

        # -------------------------------------------------
        # 6. CONFIDENCE ADJUSTMENT
        # -------------------------------------------------
        if distortion_level == "HIGH":
            confidence += 0.3
        elif distortion_level == "MEDIUM":
            confidence += 0.2

        confidence = max(0.2, min(confidence, 0.9))

        # -------------------------------------------------
        # 7. FINAL NOTE
        # -------------------------------------------------
        if distortion_level == "NONE":
            note = "Normal market behaviour expected."
        elif distortion_level == "MEDIUM":
            note = "Distorted session. Reduce expectations and size."
        else:
            note = "Highly distorted market. Survival over profit."

        return DistortionInsight(
            distortion_level=distortion_level,
            distortion_type=distortion_type,
            disabled_edges=sorted(set(disabled)),
            allowed_behavior=sorted(set(allowed)),
            confidence=round(confidence, 2),
            warnings=warnings,
            note=note,
            trade_allowed=trade_allowed
        )


# =====================================================================
# GLOBAL INSTANCE
# =====================================================================
distortion_engine = HolidayEventDistortionEngine()