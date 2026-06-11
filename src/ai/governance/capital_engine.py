from dataclasses import dataclass
from typing import Dict, Any


# =========================================================
# CAPITAL CONFIG
# =========================================================

@dataclass
class CapitalConfig:

    initial_capital: float = 500000

    max_risk_per_trade_pct: float = 2

    max_daily_loss_pct: float = 5

    max_total_exposure_pct: float = 80

    reserve_cash_pct: float = 10


# =========================================================
# CAPITAL ENGINE
# =========================================================

class CapitalEngine:

    """
    =====================================================
    ADVANCED CAPITAL GOVERNANCE ENGINE
    =====================================================

    Responsibilities:
    - capital tracking
    - exposure governance
    - risk limits
    - strategy allocation
    - daily loss monitoring
    - available capital calculation
    """

    def __init__(self):

        self.config = CapitalConfig()

        # -------------------------------------------------

        self.total_capital = (
            self.config.initial_capital
        )

        self.available_capital = (
            self.config.initial_capital
        )

        self.used_capital = 0

        self.realized_pnl = 0

        self.unrealized_pnl = 0

        self.daily_loss = 0

        self.active_exposure = 0

        # -------------------------------------------------

        self.strategy_allocations = {}

        print(
            "🏦 CapitalEngine initialized"
        )

    # =====================================================
    # UPDATE BROKER BALANCE
    # =====================================================

    def update_broker_balance(
        self,
        balance: float
    ):

        self.total_capital = balance

        self._recalculate_available()

    # =====================================================
    # ALLOCATE CAPITAL
    # =====================================================

    def allocate_capital(
        self,
        strategy_name: str,
        amount: float
    ) -> bool:

        if amount > self.available_capital:

            return False

        self.strategy_allocations[
            strategy_name
        ] = (

            self.strategy_allocations.get(
                strategy_name,
                0
            )

            + amount
        )

        self.used_capital += amount

        self._recalculate_available()

        return True

    # =====================================================
    # RELEASE CAPITAL
    # =====================================================

    def release_capital(
        self,
        strategy_name: str,
        amount: float
    ):

        existing = (
            self.strategy_allocations.get(
                strategy_name,
                0
            )
        )

        updated = max(
            0,
            existing - amount
        )

        self.strategy_allocations[
            strategy_name
        ] = updated

        self.used_capital = max(
            0,
            self.used_capital - amount
        )

        self._recalculate_available()

    # =====================================================
    # DAILY LOSS LIMIT
    # =====================================================

    def is_daily_loss_limit_hit(self):

        limit = (
            self.total_capital
            *
            (
                self.config.max_daily_loss_pct
                / 100
            )
        )

        return abs(
            self.daily_loss
        ) >= limit

    # =====================================================
    # MAX RISK PER TRADE
    # =====================================================

    def calculate_max_trade_risk(self):

        return (
            self.total_capital
            *
            (
                self.config.max_risk_per_trade_pct
                / 100
            )
        )

    # =====================================================
    # EXPOSURE CHECK
    # =====================================================

    def can_take_exposure(
        self,
        required_capital: float
    ) -> bool:

        projected_exposure = (
            self.used_capital
            + required_capital
        )

        max_allowed = (
            self.total_capital
            *
            (
                self.config.max_total_exposure_pct
                / 100
            )
        )

        return projected_exposure <= max_allowed

    # =====================================================
    # UPDATE PNL
    # =====================================================

    def update_realized_pnl(
        self,
        pnl: float
    ):

        self.realized_pnl += pnl

        if pnl < 0:

            self.daily_loss += abs(pnl)

        self.total_capital += pnl

        self._recalculate_available()

    # =====================================================
    # UNREALIZED
    # =====================================================

    def update_unrealized_pnl(
        self,
        pnl: float
    ):

        self.unrealized_pnl = pnl

    # =====================================================
    # SNAPSHOT
    # =====================================================

    def get_capital_snapshot(self) -> Dict[str, Any]:

        return {

            "total_capital":
                round(
                    self.total_capital,
                    2
                ),

            "available_capital":
                round(
                    self.available_capital,
                    2
                ),

            "used_capital":
                round(
                    self.used_capital,
                    2
                ),

            "realized_pnl":
                round(
                    self.realized_pnl,
                    2
                ),

            "unrealized_pnl":
                round(
                    self.unrealized_pnl,
                    2
                ),

            "daily_loss":
                round(
                    self.daily_loss,
                    2
                ),

            "strategy_allocations":
                self.strategy_allocations,

            "daily_loss_limit_hit":
                self.is_daily_loss_limit_hit()
        }

    # =====================================================
    # INTERNAL
    # =====================================================

    def _recalculate_available(self):

        reserve = (
            self.total_capital
            *
            (
                self.config.reserve_cash_pct
                / 100
            )
        )

        self.available_capital = max(
            0,
            self.total_capital
            - self.used_capital
            - reserve
        )


# =========================================================
# GLOBAL SINGLETON
# =========================================================

capital_engine = CapitalEngine()