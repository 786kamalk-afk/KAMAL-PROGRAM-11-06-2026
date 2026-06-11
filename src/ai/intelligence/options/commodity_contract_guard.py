from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class CommodityGuardVerdict:
    allowed: bool
    severity: str        # ALLOW / WARN / BLOCK
    reason: str
    notes: str


class CommodityContractGuard:
    """
    Guards commodity option trades from delivery,
    expiry traps, thin liquidity, and shock days.
    """

    def __init__(
        self,
        *,
        min_days_to_expiry: int = 3,
        delivery_buffer_days: int = 2,
        min_open_interest: int = 200,
        min_volume: int = 100
    ):
        self.min_days_to_expiry = min_days_to_expiry
        self.delivery_buffer_days = delivery_buffer_days
        self.min_open_interest = min_open_interest
        self.min_volume = min_volume

    def evaluate(
        self,
        *,
        symbol: str,
        today: date,
        expiry_date: date,
        delivery_start_date: Optional[date],
        open_interest: int,
        volume: int,
        is_event_day: bool = False
    ) -> CommodityGuardVerdict:

        days_to_expiry = (expiry_date - today).days

        # ---- Expiry Kill Zone ----
        if days_to_expiry <= 1:
            return CommodityGuardVerdict(
                False,
                "BLOCK",
                "EXPIRY_KILL_ZONE",
                f"{symbol}: expiry in {days_to_expiry} day(s)"
            )

        # ---- Delivery Risk ----
        if delivery_start_date:
            days_to_delivery = (delivery_start_date - today).days
            if days_to_delivery <= self.delivery_buffer_days:
                return CommodityGuardVerdict(
                    False,
                    "BLOCK",
                    "DELIVERY_RISK",
                    f"{symbol}: delivery window starts in {days_to_delivery} day(s)"
                )

        # ---- Liquidity Check ----
        if open_interest < self.min_open_interest or volume < self.min_volume:
            return CommodityGuardVerdict(
                False,
                "BLOCK",
                "THIN_LIQUIDITY",
                f"{symbol}: OI={open_interest}, VOL={volume}"
            )

        # ---- Event Shock Warning ----
        if is_event_day:
            return CommodityGuardVerdict(
                True,
                "WARN",
                "EVENT_DAY_VOLATILITY",
                f"{symbol}: high impact event day"
            )

        # ---- All Clear ----
        return CommodityGuardVerdict(
            True,
            "ALLOW",
            "OK",
            f"{symbol}: contract safe for options trade"
        )
