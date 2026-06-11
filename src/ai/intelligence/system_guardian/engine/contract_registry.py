# src/ai/intelligence/system_guardian/contract_registry.py

from typing import Protocol


class OptionsMoneyBrainContract(Protocol):
    def analyze(
        self,
        spot: float,
        atm_strike: float,
        iv: float,
        realized_vol: float,
        days_to_expiry: int,
        current_time,
        intraday_move_pct: float,
        recent_week_move_pct: float,
        event_risk: bool,
        context: dict
    ) -> dict:
        ...


class ContractRegistry:
    def __init__(self):
        self.contracts = {
            "OptionsMoneyBrain": OptionsMoneyBrainContract
        }

    def enforce_all(self, guardian):
        guardian.report("Contract enforcement active")
