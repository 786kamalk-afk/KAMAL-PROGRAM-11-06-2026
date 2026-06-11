from dataclasses import dataclass
from typing import Dict, Any


# =========================================================
# MARGIN CONFIG
# =========================================================

@dataclass
class MarginConfig:

    margin_safety_buffer_pct: float = 10

    max_margin_utilization_pct: float = 75

    intraday_leverage_enabled: bool = True

    hedge_benefit_enabled: bool = True


# =========================================================
# MARGIN ENGINE
# =========================================================

class MarginEngine:

    """
    =====================================================
    ADVANCED MARGIN GOVERNANCE ENGINE
    =====================================================

    Responsibilities:
    - live margin estimation
    - broker exposure awareness
    - affordability checks
    - hedge benefit logic
    - margin utilization tracking
    """

    def __init__(self):

        self.config = MarginConfig()

        # -------------------------------------------------

        self.total_available_margin = 0

        self.used_margin = 0

        self.free_margin = 0

        self.margin_utilization_pct = 0

        print(
            "📊 MarginEngine initialized"
        )

    # =====================================================
    # UPDATE BROKER MARGIN
    # =====================================================

    def update_margin_snapshot(
        self,
        total_margin: float,
        used_margin: float
    ):

        self.total_available_margin = (
            total_margin
        )

        self.used_margin = used_margin

        self.free_margin = max(
            0,
            total_margin - used_margin
        )

        self._update_utilization()

    # =====================================================
    # ESTIMATE TRADE MARGIN
    # =====================================================

    def estimate_trade_margin(
        self,
        trade_type: str,
        quantity: int,
        premium_price: float,
        lot_size: int = 1,
        hedged: bool = False
    ) -> Dict[str, Any]:

        # -------------------------------------------------
        # BASE VALUE
        # -------------------------------------------------

        notional_value = (
            premium_price
            *
            quantity
            *
            lot_size
        )

        # -------------------------------------------------
        # OPTIONS BUY
        # -------------------------------------------------

        if trade_type == "options_buy":

            estimated_margin = notional_value

        # -------------------------------------------------
        # OPTIONS SELL
        # -------------------------------------------------

        elif trade_type == "options_sell":

            estimated_margin = (
                notional_value * 0.18
            )

        # -------------------------------------------------
        # FUTURES
        # -------------------------------------------------

        elif trade_type == "futures":

            estimated_margin = (
                notional_value * 0.12
            )

        else:

            estimated_margin = notional_value

        # -------------------------------------------------
        # HEDGE BENEFIT
        # -------------------------------------------------

        hedge_benefit = 0

        if hedged and self.config.hedge_benefit_enabled:

            hedge_benefit = (
                estimated_margin * 0.35
            )

            estimated_margin -= hedge_benefit

        # -------------------------------------------------
        # SAFETY BUFFER
        # -------------------------------------------------

        safety_buffer = (
            estimated_margin
            *
            (
                self.config.margin_safety_buffer_pct
                / 100
            )
        )

        final_margin_required = (
            estimated_margin
            + safety_buffer
        )

        return {

            "trade_type": trade_type,

            "notional_value":
                round(notional_value, 2),

            "base_margin":
                round(estimated_margin, 2),

            "hedge_benefit":
                round(hedge_benefit, 2),

            "safety_buffer":
                round(safety_buffer, 2),

            "final_margin_required":
                round(
                    final_margin_required,
                    2
                )
        }

    # =====================================================
    # CAN TAKE TRADE
    # =====================================================

    def can_execute_trade(
        self,
        required_margin: float
    ) -> Dict[str, Any]:

        projected_used = (
            self.used_margin
            + required_margin
        )

        projected_utilization = (
            (
                projected_used
                / max(
                    self.total_available_margin,
                    1
                )
            )
            * 100
        )

        allowed = (
            projected_utilization
            <=
            self.config.max_margin_utilization_pct
        )

        return {

            "allowed": allowed,

            "required_margin":
                round(required_margin, 2),

            "free_margin":
                round(self.free_margin, 2),

            "projected_utilization_pct":
                round(projected_utilization, 2)
        }

    # =====================================================
    # BLOCK MARGIN
    # =====================================================

    def block_margin(
        self,
        amount: float
    ):

        self.used_margin += amount

        self.free_margin = max(
            0,
            self.total_available_margin
            - self.used_margin
        )

        self._update_utilization()

    # =====================================================
    # RELEASE MARGIN
    # =====================================================

    def release_margin(
        self,
        amount: float
    ):

        self.used_margin = max(
            0,
            self.used_margin - amount
        )

        self.free_margin = max(
            0,
            self.total_available_margin
            - self.used_margin
        )

        self._update_utilization()

    # =====================================================
    # SNAPSHOT
    # =====================================================

    def get_margin_snapshot(self) -> Dict[str, Any]:

        return {

            "total_available_margin":
                round(
                    self.total_available_margin,
                    2
                ),

            "used_margin":
                round(
                    self.used_margin,
                    2
                ),

            "free_margin":
                round(
                    self.free_margin,
                    2
                ),

            "margin_utilization_pct":
                round(
                    self.margin_utilization_pct,
                    2
                )
        }

    # =====================================================
    # INTERNAL
    # =====================================================

    def _update_utilization(self):

        if self.total_available_margin <= 0:

            self.margin_utilization_pct = 0

            return

        self.margin_utilization_pct = (

            self.used_margin
            /
            self.total_available_margin

        ) * 100


# =========================================================
# GLOBAL SINGLETON
# =========================================================

margin_engine = MarginEngine()