import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
import math
import random

# -*- coding: utf-8 -*-
"""
DEEPSEEK ZEN DECISION ENGINE - FIXED VERSION
Market wisdom with no import errors
"""

from datetime import datetime

class ZenDecisionEngine:
    """Zen Market Wisdom Engine"""
    
    def __init__(self):
        self.wisdom_base = {
            "patience": "The best trade is the one not taken",
            "discipline": "Plan your trade, trade your plan",
            "risk": "Never risk more than 2% per trade",
            "profit": "Let profits run, cut losses quickly"
        }
        self.decision_count = 0
    
    def analyze_decision(self, market_context, proposed_action):
        """
        Apply Zen wisdom to trading decisions
        Simple, error-free implementation
        """
        self.decision_count += 1
        
        # Calculate Zen score
        zen_score = 0.7  # Base wisdom
        
        # Market phase adjustment
        market_phase = market_context.get("market_phase", "neutral")
        if market_phase == "trending":
            if "BUY" in proposed_action:
                zen_score += 0.15
            elif "SELL" in proposed_action:
                zen_score -= 0.1
        elif market_phase == "ranging":
            if "HOLD" in proposed_action:
                zen_score += 0.1
        
        # Volatility consideration
        volatility = market_context.get("volatility", 0.2)
        if volatility > 0.3:
            zen_score -= 0.1  # Be cautious in high volatility
        
        # Time wisdom (market hours)
        hour = datetime.now().hour
        if 9 <= hour <= 15:  # Market hours
            zen_score += 0.05
        else:
            zen_score -= 0.05  # Extra caution outside market hours
        
        # Clip score
        zen_score = max(0.3, min(0.95, zen_score))
        
        # Determine decision
        if zen_score >= 0.8:
            decision = "PROCEED_WITH_CONFIDENCE"
            wisdom = "✅ Strong alignment. Execute with discipline."
        elif zen_score >= 0.65:
            decision = "PROCEED_WITH_CAUTION"
            wisdom = "⚠️ Moderate setup. Use smaller position size."
        elif zen_score >= 0.5:
            decision = "WAIT_FOR_CONFIRMATION"
            wisdom = "⏳ Wait for better confirmation. Patience pays."
        else:
            decision = "AVOID_TRADE"
            wisdom = "❌ High risk or poor alignment. Better opportunities await."
        
        # Risk assessment
        if "STRONG" in proposed_action:
            risk = "MODERATE" if "BUY" in proposed_action else "HIGH"
        elif "BUY" in proposed_action or "SELL" in proposed_action:
            risk = "LOW_MEDIUM"
        else:
            risk = "LOW"
        
        return {
            "zen_score": round(zen_score, 3),
            "decision": decision,
            "wisdom": wisdom,
            "risk_assessment": risk,
            "timestamp": datetime.now().isoformat(),
            "decision_id": self.decision_count,
            "zen_wisdom": list(self.wisdom_base.values())[:2]
        }


class ZenRiskManager:
    """Simple risk manager"""
    
    def calculate_position(self, capital, risk_pct, entry, stop_loss):
        """Calculate position size"""
        risk_amount = capital * (risk_pct / 100)
        risk_per_unit = abs(entry - stop_loss)
        
        if risk_per_unit == 0:
            return {"error": "Invalid stop loss"}
        
        units = int(risk_amount / risk_per_unit)
        position_value = units * entry
        
        return {
            "units": units,
            "position_value": round(position_value, 2),
            "risk_amount": round(risk_amount, 2),
            "risk_percentage": risk_pct
        }
def predict(self, x):
        """
        Run prediction using LSTM model.
        """
        self.eval()
        import torch
        with torch.no_grad():
            return self.model(x)

def calculate_risk(self, capital, exposure):
        """
        Adaptive risk calculation.
        """
        import numpy as np
        base_risk = 0.02 * capital
        return round(base_risk * (1 + np.tanh(exposure / 100)), 2)
