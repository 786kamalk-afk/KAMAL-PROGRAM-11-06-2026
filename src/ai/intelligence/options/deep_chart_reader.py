from dataclasses import dataclass
from typing import List, Dict


@dataclass
class DeepChartState:
    trend: str                  # UP / DOWN / RANGE
    momentum: str               # STRONG / WEAK / DYING
    acceptance: str             # ABOVE_LEVEL / BELOW_LEVEL / REJECTED
    trap_probability: float     # 0–1
    structure_note: str


class DeepChartReader:
    """
    Deep chart reading like a senior trader.
    """

    def read(
        self,
        prices: List[float],
        volumes: List[float],
        key_level: float
    ) -> DeepChartState:

        last = prices[-1]
        prev = prices[-2]

        # Trend
        if last > max(prices[-15:]):
            trend = "UP"
        elif last < min(prices[-15:]):
            trend = "DOWN"
        else:
            trend = "RANGE"

        # Momentum
        price_delta = last - prices[-5]
        if abs(price_delta) > 0.6 * (max(prices[-10:]) - min(prices[-10:])):
            momentum = "STRONG"
        elif abs(price_delta) < 0.2 * (max(prices[-10:]) - min(prices[-10:])):
            momentum = "DYING"
        else:
            momentum = "WEAK"

        # Acceptance / rejection
        if last > key_level and prev > key_level:
            acceptance = "ABOVE_LEVEL"
        elif last < key_level and prev < key_level:
            acceptance = "BELOW_LEVEL"
        else:
            acceptance = "REJECTED"

        # Trap probability
        vol_avg = sum(volumes[-20:]) / 20
        vol_now = volumes[-1]

        if trend != "RANGE" and vol_now < 0.8 * vol_avg:
            trap = 0.7
        else:
            trap = 0.2

        note = (
            "Move dikhta hai par sustain nahi ho raha"
            if trap > 0.6
            else "Price behaviour clean lag raha hai"
        )

        return DeepChartState(
            trend=trend,
            momentum=momentum,
            acceptance=acceptance,
            trap_probability=trap,
            structure_note=note
        )
