"""
Base Strategy Class – All strategies inherit from this
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
import numpy as np


class BaseStrategy(ABC):
    """Base class for all trading strategies"""
    
    def __init__(self, name: str, asset_class: str, timeframe: str):
        self.name = name
        self.asset_class = asset_class
        self.timeframe = timeframe
        self.performance = {
            "trades": 0,
            "wins": 0,
            "losses": 0,
            "total_pnl": 0.0,
            "avg_edge": 0.0
        }
    
    @abstractmethod
    def calculate_edge(self, data: Dict[str, Any]) -> float:
        """
        Calculate edge for this strategy
        Returns edge value between 0 and 1
        """
        pass
    
    @abstractmethod
    def generate_signals(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate trading signals
        Returns dict with signal details
        """
        pass
    
    def update_performance(self, pnl: float, edge: float):
        """Update strategy performance metrics"""
        self.performance["trades"] += 1
        self.performance["total_pnl"] += pnl
        self.performance["avg_edge"] = (
            (self.performance["avg_edge"] * (self.performance["trades"] - 1) + edge) 
            / self.performance["trades"]
        )
        if pnl > 0:
            self.performance["wins"] += 1
        else:
            self.performance["losses"] += 1
    
    def get_confidence(self) -> float:
        """Get strategy confidence based on performance"""
        if self.performance["trades"] < 10:
            return 0.5  # Default confidence
        
        win_rate = self.performance["wins"] / self.performance["trades"]
        return min(win_rate + 0.2, 0.95)  # Cap at 95%