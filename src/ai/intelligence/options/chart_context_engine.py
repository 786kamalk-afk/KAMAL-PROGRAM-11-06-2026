from dataclasses import dataclass
from typing import Dict, List


@dataclass
class ChartContext:
    market_structure: str          # RANGE / TREND_UP / TREND_DOWN
    key_levels: Dict[str, float]    # support / resistance / vwap
    price_behavior: str             # acceptance / rejection / breakout_attempt
    breakout_quality: str           # strong / weak / fake
    volume_confirmation: bool
    commentary: str


class ChartContextEngine:
    """
    Reads PRICE like a trader.
    No indicator jungle. Pure behaviour.
    """

    def analyze(
        self,
        prices: List[float],
        volumes: List[float],
        vwap: float
    ) -> ChartContext:

        last_price = prices[-1]
        prev_price = prices[-2]

        # --- Structure ---
        if last_price > max(prices[-10:]):
            structure = "TREND_UP"
        elif last_price < min(prices[-10:]):
            structure = "TREND_DOWN"
        else:
            structure = "RANGE"

        # --- Levels ---
        support = min(prices[-20:])
        resistance = max(prices[-20:])

        # --- Behaviour ---
        if last_price > vwap and prev_price <= vwap:
            behavior = "accepting_above_vwap"
        elif last_price < vwap and prev_price >= vwap:
            behavior = "rejecting_vwap"
        else:
            behavior = "rotating"

        # --- Breakout quality ---
        vol_avg = sum(volumes[-20:]) / 20
        vol_now = volumes[-1]

        if vol_now > 1.3 * vol_avg:
            breakout_quality = "strong"
            vol_confirm = True
        elif vol_now < 0.8 * vol_avg:
            breakout_quality = "weak"
            vol_confirm = False
        else:
            breakout_quality = "neutral"
            vol_confirm = False

        commentary = (
            "Price upar dikhta hai par volume saath nahi hai"
            if breakout_quality == "weak"
            else "Price + volume aligned"
        )

        return ChartContext(
            market_structure=structure,
            key_levels={
                "support": support,
                "resistance": resistance,
                "vwap": vwap
            },
            price_behavior=behavior,
            breakout_quality=breakout_quality,
            volume_confirmation=vol_confirm,
            commentary=commentary
        )
