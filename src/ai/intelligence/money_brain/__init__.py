"""
MASTER MONEY BRAIN
Where + When + How Money is Made
"""

from .time_regime_governor import TimeRegimeGovernor
from .market_selection_brain import MarketSelectionBrain
from .money_edge_brain import MoneyEdgeBrain
from .strategy_selection_brain import StrategySelectionBrain
from .strike_price_brain import StrikePriceBrain
from .risk_quantity_brain import RiskQuantityBrain
from .explainability_brain import ExplainabilityBrain
from .master_money_orchestrator import MasterMoneyOrchestrator
from .confidence_calibrator import ConfidenceCalibrator
from .pattern_recognition_brain import PatternRecognitionBrain
from .planning_chat import PlanningChat
# 🔥 REMOVED: from .self_improvement_engine import SelfImprovementEngine
# (file doesn't exist – correct file is self_improvement_controller.py)

__all__ = [
    'TimeRegimeGovernor',
    'MarketSelectionBrain',
    'MoneyEdgeBrain',
    'StrategySelectionBrain',
    'StrikePriceBrain',
    'RiskQuantityBrain',
    'ExplainabilityBrain',
    'MasterMoneyOrchestrator'
]

print("✅ MONEY BRAIN PACKAGE LOADED - READY TO MAKE MONEY")
# =====================================================
# FINAL LEGACY ENUM (DO NOT REMOVE)
# =====================================================
class PatternType:
    UNKNOWN = "UNKNOWN"