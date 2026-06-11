# ============================================================
# 🧠 BASE BROKER - ABSTRACT EXECUTION LAYER
# ============================================================

from abc import ABC, abstractmethod
from typing import Dict, List, Any


class BaseBroker(ABC):
    """
    Abstract broker interface.
    PaperBroker and LiveBroker must follow this contract.
    """

    def __init__(self):
        self.positions: List[Any] = []
        self.orders: List[Dict] = []

    # --------------------------------------------------------
    # 📥 PLACE ORDER
    # --------------------------------------------------------
    @abstractmethod
    def place_order(self, order: Dict) -> Dict:
        """
        order example:
        {
            "symbol": "NIFTY",
            "direction": "BUY",
            "quantity": 1,
            "entry_price": 22350,
            "strategy": "INDEX_OPTIONS",
            "stop_loss": 22280,
            "target": 22450
        }
        """
        pass

    # --------------------------------------------------------
    # 📊 UPDATE POSITIONS (LTP Feed)
    # --------------------------------------------------------
    @abstractmethod
    def update_positions(self, ltp_map: Dict[str, float]) -> None:
        pass

    # --------------------------------------------------------
    # 📌 GET POSITIONS
    # --------------------------------------------------------
    @abstractmethod
    def get_positions(self) -> List[Any]:
        pass

    # --------------------------------------------------------
    # 📌 GET OPEN POSITIONS ONLY
    # --------------------------------------------------------
    def get_open_positions(self) -> List[Any]:
        return [p for p in self.positions if getattr(p, "state", None) != "CLOSED"]

    # --------------------------------------------------------
    # 📌 GET CLOSED POSITIONS
    # --------------------------------------------------------
    def get_closed_positions(self) -> List[Any]:
        return [p for p in self.positions if getattr(p, "state", None) == "CLOSED"]