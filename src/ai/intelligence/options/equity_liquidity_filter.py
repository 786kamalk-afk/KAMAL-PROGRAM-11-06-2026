from dataclasses import dataclass
from typing import Dict
import math


@dataclass
class LiquidityVerdict:
    is_tradable: bool
    reason: str
    liquidity_score: int


class EquityLiquidityFilter:
    """
    Filters equity option strikes based on real tradability.
    """

    def __init__(
        self,
        *,
        min_oi: int = 500,
        min_volume: int = 300,
        max_spread_pct: float = 8.0,   # % of option price
        max_atm_distance: int = 3      # strikes away
    ):
        self.min_oi = min_oi
        self.min_volume = min_volume
        self.max_spread_pct = max_spread_pct
        self.max_atm_distance = max_atm_distance

    def evaluate(
        self,
        *,
        strike: float,
        atm_strike: float,
        option_price: float,
        oi: int,
        volume: int,
        bid: float,
        ask: float,
        strike_step: int
    ) -> LiquidityVerdict:

        score = 100

        # ---- OI Check ----
        if oi < self.min_oi:
            return LiquidityVerdict(False, "LOW_OI", 0)

        # ---- Volume Check ----
        if volume < self.min_volume:
            score -= 30

        # ---- Spread Check ----
        spread = max(ask - bid, 0)
        spread_pct = (spread / max(option_price, 1e-6)) * 100
        if spread_pct > self.max_spread_pct:
            return LiquidityVerdict(False, "WIDE_SPREAD", 0)

        # ---- ATM Distance Check ----
        distance = abs(strike - atm_strike) / max(strike_step, 1)
        if distance > self.max_atm_distance:
            score -= 40

        # ---- Final Verdict ----
        if score < 50:
            return LiquidityVerdict(False, "LOW_LIQUIDITY_SCORE", score)

        return LiquidityVerdict(True, "OK", score)
