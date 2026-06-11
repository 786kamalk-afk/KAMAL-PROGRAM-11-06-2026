import torch
import torch.nn as nn
import torch.optim as optim
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
"""
Regime Adapter
Adjusts logic for bull / bear / volatile regimes
"""
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import logging
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class RegimeAdjustmentType(Enum):
    POSITION_SIZING = "position_sizing"
    RISK_MANAGEMENT = "risk_management"
    MODEL_WEIGHTS = "model_weights"
    TRADING_STRATEGY = "trading_strategy"
    CONFIDENCE_ADJUSTMENT = "confidence_adjustment"

@dataclass
class RegimeAdjustment:
    """Individual regime adjustment"""
    adjustment_type: RegimeAdjustmentType
    regime: str
    parameter: str
    value: Any
    description: str
    confidence_impact: float  # 0-1, how much this adjustment affects confidence

class RegimeAdapter:
    """
    Adapts trading decisions based on market regime
    """
    
    def __init__(self):
        self.regime_adjustments: Dict[str, List[RegimeAdjustment]] = {}
        self.adjustment_history: List[Dict] = []
        
        self._initialize_regime_adjustments()
        logger.info("RegimeAdapter initialized")
    
    def _initialize_regime_adjustments(self):
        """Initialize regime-specific adjustments"""
        
        # Bull market adjustments
        bull_adjustments = [
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.POSITION_SIZING,
                regime="bull",
                parameter="position_size_multiplier",
                value=1.2,
                description="Increase position size in trending bull markets",
                confidence_impact=0.1
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.RISK_MANAGEMENT,
                regime="bull",
                parameter="stop_loss_multiplier",
                value=1.5,
                description="Wider stop losses to avoid being stopped out in trends",
                confidence_impact=0.2
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.MODEL_WEIGHTS,
                regime="bull",
                parameter="lstm_equity_weight_boost",
                value=0.3,
                description="Increase weight on equity LSTM models in bull markets",
                confidence_impact=0.15
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.CONFIDENCE_ADJUSTMENT,
                regime="bull",
                parameter="confidence_multiplier",
                value=1.1,
                description="Slightly increase confidence in trending markets",
                confidence_impact=0.3
            )
        ]
        self.regime_adjustments["bull"] = bull_adjustments
        
        # Bear market adjustments
        bear_adjustments = [
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.POSITION_SIZING,
                regime="bear",
                parameter="position_size_multiplier",
                value=0.7,
                description="Reduce position size in bear markets",
                confidence_impact=0.3
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.RISK_MANAGEMENT,
                regime="bear",
                parameter="stop_loss_multiplier",
                value=1.0,
                description="Tighter stop losses in volatile downtrends",
                confidence_impact=0.4
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.MODEL_WEIGHTS,
                regime="bear",
                parameter="groq_llm_weight_boost",
                value=0.4,
                description="Increase weight on GROQ LLM for risk assessment",
                confidence_impact=0.25
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.CONFIDENCE_ADJUSTMENT,
                regime="bear",
                parameter="confidence_multiplier",
                value=0.9,
                description="Reduce confidence in bear markets due to higher risk",
                confidence_impact=0.5
            )
        ]
        self.regime_adjustments["bear"] = bear_adjustments
        
        # Range-bound market adjustments
        range_adjustments = [
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.POSITION_SIZING,
                regime="range",
                parameter="position_size_multiplier",
                value=0.8,
                description="Conservative position sizing in range-bound markets",
                confidence_impact=0.2
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.RISK_MANAGEMENT,
                regime="range",
                parameter="stop_loss_multiplier",
                value=0.8,
                description="Tighter stops near range boundaries",
                confidence_impact=0.3
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.MODEL_WEIGHTS,
                regime="range",
                parameter="technical_weight_boost",
                value=0.3,
                description="Increase weight on technical models for range trading",
                confidence_impact=0.2
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.TRADING_STRATEGY,
                regime="range",
                parameter="preferred_strategy",
                value="mean_reversion",
                description="Prefer mean-reversion strategies in range markets",
                confidence_impact=0.4
            )
        ]
        self.regime_adjustments["range"] = range_adjustments
        
        # Volatile market adjustments
        volatile_adjustments = [
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.POSITION_SIZING,
                regime="volatile",
                parameter="position_size_multiplier",
                value=0.5,
                description="Significantly reduce position size in high volatility",
                confidence_impact=0.6
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.RISK_MANAGEMENT,
                regime="volatile",
                parameter="stop_loss_multiplier",
                value=2.0,
                description="Much wider stops to avoid volatility whipsaws",
                confidence_impact=0.7
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.MODEL_WEIGHTS,
                regime="volatile",
                parameter="market_regime_weight_boost",
                value=0.5,
                description="Heavy weight on regime detection models",
                confidence_impact=0.4
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.CONFIDENCE_ADJUSTMENT,
                regime="volatile",
                parameter="confidence_multiplier",
                value=0.7,
                description="Significantly reduce confidence in volatile markets",
                confidence_impact=0.8
            )
        ]
        self.regime_adjustments["volatile"] = volatile_adjustments
        
        # Reversal market adjustments
        reversal_adjustments = [
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.POSITION_SIZING,
                regime="reversal",
                parameter="position_size_multiplier",
                value=0.6,
                description="Small position sizes during potential reversals",
                confidence_impact=0.5
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.RISK_MANAGEMENT,
                regime="reversal",
                parameter="stop_loss_multiplier",
                value=1.2,
                description="Moderate stops during reversal patterns",
                confidence_impact=0.4
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.MODEL_WEIGHTS,
                regime="reversal",
                parameter="sentiment_weight_boost",
                value=0.4,
                description="Increase weight on sentiment analysis",
                confidence_impact=0.3
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.TRADING_STRATEGY,
                regime="reversal",
                parameter="preferred_strategy",
                value="breakout_fading",
                description="Fade initial breakout moves",
                confidence_impact=0.6
            )
        ]
        self.regime_adjustments["reversal"] = reversal_adjustments
        
        # Normal market adjustments
        normal_adjustments = [
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.POSITION_SIZING,
                regime="normal",
                parameter="position_size_multiplier",
                value=1.0,
                description="Standard position sizing",
                confidence_impact=0.1
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.RISK_MANAGEMENT,
                regime="normal",
                parameter="stop_loss_multiplier",
                value=1.0,
                description="Standard stop losses",
                confidence_impact=0.1
            ),
            RegimeAdjustment(
                adjustment_type=RegimeAdjustmentType.CONFIDENCE_ADJUSTMENT,
                regime="normal",
                parameter="confidence_multiplier",
                value=1.0,
                description="No confidence adjustment",
                confidence_impact=0.0
            )
        ]
        self.regime_adjustments["normal"] = normal_adjustments
    
    def adjust_decision(self, 
                       decision: Dict[str, Any], 
                       regime: str) -> Dict[str, Any]:
        """
        Adjust trading decision based on market regime
        """
        if regime not in self.regime_adjustments:
            logger.warning(f"Unknown regime: {regime}. Using normal regime adjustments.")
            regime = "normal"
        
        adjustments = self.regime_adjustments.get(regime, [])
        
        adjusted_decision = decision.copy()
        applied_adjustments = []
        risk_multiplier = 1.0
        
        # Apply each adjustment
        for adjustment in adjustments:
            adjusted_value = self._apply_adjustment(adjusted_decision, adjustment)
            
            if adjusted_value is not None:
                applied_adjustments.append({
                    "type": adjustment.adjustment_type.value,
                    "parameter": adjustment.parameter,
                    "value": adjusted_value,
                    "description": adjustment.description,
                    "confidence_impact": adjustment.confidence_impact
                })
                
                # Track risk multiplier separately
                if adjustment.parameter == "stop_loss_multiplier":
                    risk_multiplier = adjusted_value
        
        # Adjust confidence based on regime
        confidence_adjustment = self._adjust_confidence(decision.get("confidence", 0.5), regime)
        adjusted_decision["confidence"] = confidence_adjustment["adjusted_confidence"]
        
        # Add regime information to decision
        adjusted_decision["regime"] = regime
        adjusted_decision["regime_adjustments_applied"] = applied_adjustments
        adjusted_decision["risk_multiplier"] = risk_multiplier
        
        # Log the adjustment
        self._record_adjustment(regime, decision, adjusted_decision, applied_adjustments)
        
        logger.info(f"Applied {len(applied_adjustments)} adjustments for {regime} regime")
        
        return adjusted_decision
    
    def _apply_adjustment(self, 
                         decision: Dict[str, Any], 
                         adjustment: RegimeAdjustment) -> Optional[Any]:
        """Apply a single regime adjustment"""
        
        if adjustment.adjustment_type == RegimeAdjustmentType.POSITION_SIZING:
            if adjustment.parameter == "position_size_multiplier":
                if "recommended_position_size" in decision:
                    original_size = decision["recommended_position_size"]
                    adjusted_size = original_size * adjustment.value
                    decision["recommended_position_size"] = float(np.clip(adjusted_size, 0.1, 0.9))
                    return adjusted_size
        
        elif adjustment.adjustment_type == RegimeAdjustmentType.RISK_MANAGEMENT:
            if adjustment.parameter == "stop_loss_multiplier":
                decision["stop_loss_multiplier"] = adjustment.value
                return adjustment.value
        
        elif adjustment.adjustment_type == RegimeAdjustmentType.CONFIDENCE_ADJUSTMENT:
            if adjustment.parameter == "confidence_multiplier":
                if "confidence" in decision:
                    original_confidence = decision["confidence"]
                    adjusted_confidence = original_confidence * adjustment.value
                    decision["confidence"] = float(np.clip(adjusted_confidence, 0, 1))
                    return adjusted_confidence
        
        elif adjustment.adjustment_type == RegimeAdjustmentType.MODEL_WEIGHTS:
            # This would adjust model weights in the contributions
            if "contributions" in decision:
                contributions = decision["contributions"]
                
                if "lstm_equity_weight_boost" in adjustment.parameter:
                    for model in ["lstm_equity", "equity_lstm"]:
                        if model in contributions:
                            contributions[model] *= (1 + adjustment.value)
                
                elif "groq_llm_weight_boost" in adjustment.parameter:
                    for model in ["groq_llm", "llm", "groq"]:
                        if model in contributions:
                            contributions[model] *= (1 + adjustment.value)
                
                elif "technical_weight_boost" in adjustment.parameter:
                    for model in ["technical", "ta", "technical_analysis"]:
                        if model in contributions:
                            contributions[model] *= (1 + adjustment.value)
                
                elif "market_regime_weight_boost" in adjustment.parameter:
                    for model in ["market_regime", "regime"]:
                        if model in contributions:
                            contributions[model] *= (1 + adjustment.value)
                
                elif "sentiment_weight_boost" in adjustment.parameter:
                    for model in ["sentiment", "sentiment_analysis"]:
                        if model in contributions:
                            contributions[model] *= (1 + adjustment.value)
                
                # Renormalize contributions
                total = sum(contributions.values())
                if total > 0:
                    decision["contributions"] = {k: v/total for k, v in contributions.items()}
                
                return adjustment.value
        
        elif adjustment.adjustment_type == RegimeAdjustmentType.TRADING_STRATEGY:
            decision["regime_preferred_strategy"] = adjustment.value
            return adjustment.value
        
        return None
    
    def _adjust_confidence(self, original_confidence: float, regime: str) -> Dict[str, Any]:
        """Adjust confidence based on regime"""
        regime_confidence_factors = {
            "bull": 1.1,      # Slightly more confident in trends
            "bear": 0.9,      # Less confident in downtrends
            "range": 0.8,     # Less confident in choppy markets
            "volatile": 0.7,  # Much less confident in high volatility
            "reversal": 0.6,  # Least confident during reversals
            "normal": 1.0     # No adjustment
        }
        
        factor = regime_confidence_factors.get(regime, 1.0)
        adjusted_confidence = original_confidence * factor
        
        # Additional adjustments based on confidence level
        if original_confidence < 0.3:
            # Very low confidence: be conservative
            adjusted_confidence *= 0.9
        elif original_confidence > 0.7:
            # Very high confidence: slight reduction
            adjusted_confidence *= 0.95
        
        adjusted_confidence = float(np.clip(adjusted_confidence, 0, 1))
        
        return {
            "original_confidence": original_confidence,
            "adjusted_confidence": adjusted_confidence,
            "adjustment_factor": factor,
            "regime": regime
        }
    
    def _record_adjustment(self, 
                          regime: str, 
                          original_decision: Dict[str, Any],
                          adjusted_decision: Dict[str, Any],
                          applied_adjustments: List[Dict]):
        """Record regime adjustment"""
        adjustment_record = {
            "timestamp": np.datetime64('now').astype(str),
            "regime": regime,
            "original_confidence": original_decision.get("confidence", 0),
            "adjusted_confidence": adjusted_decision.get("confidence", 0),
            "applied_adjustments": applied_adjustments,
            "signal": adjusted_decision.get("signal", "HOLD"),
            "confidence_change": adjusted_decision.get("confidence", 0) - original_decision.get("confidence", 0)
        }
        
        self.adjustment_history.append(adjustment_record)
        
        if len(self.adjustment_history) > 1000:
            self.adjustment_history = self.adjustment_history[-500:]
    
    def get_regime_guidelines(self, regime: str) -> Dict[str, Any]:
        """Get trading guidelines for specific regime"""
        if regime not in self.regime_adjustments:
            return {"error": f"Unknown regime: {regime}"}
        
        adjustments = self.regime_adjustments[regime]
        
        guidelines = {
            "regime": regime,
            "position_sizing": "Normal",
            "risk_management": "Standard",
            "preferred_models": [],
            "confidence_level": "Normal",
            "trading_strategy": "Adaptive",
            "adjustments": []
        }
        
        for adjustment in adjustments:
            guidelines["adjustments"].append({
                "type": adjustment.adjustment_type.value,
                "parameter": adjustment.parameter,
                "value": adjustment.value,
                "description": adjustment.description
            })
            
            # Summarize guidelines
            if adjustment.adjustment_type == RegimeAdjustmentType.POSITION_SIZING:
                if adjustment.value > 1.0:
                    guidelines["position_sizing"] = "Aggressive"
                elif adjustment.value < 0.7:
                    guidelines["position_sizing"] = "Conservative"
                else:
                    guidelines["position_sizing"] = "Moderate"
            
            elif adjustment.adjustment_type == RegimeAdjustmentType.RISK_MANAGEMENT:
                if adjustment.value > 1.5:
                    guidelines["risk_management"] = "Loose"
                elif adjustment.value < 0.8:
                    guidelines["risk_management"] = "Tight"
                else:
                    guidelines["risk_management"] = "Standard"
            
            elif adjustment.adjustment_type == RegimeAdjustmentType.MODEL_WEIGHTS:
                if "lstm_equity" in adjustment.parameter:
                    guidelines["preferred_models"].append("Equity LSTM")
                elif "groq_llm" in adjustment.parameter:
                    guidelines["preferred_models"].append("GROQ LLM")
                elif "technical" in adjustment.parameter:
                    guidelines["preferred_models"].append("Technical Analysis")
                elif "sentiment" in adjustment.parameter:
                    guidelines["preferred_models"].append("Sentiment Analysis")
            
            elif adjustment.adjustment_type == RegimeAdjustmentType.CONFIDENCE_ADJUSTMENT:
                if adjustment.value > 1.0:
                    guidelines["confidence_level"] = "High"
                elif adjustment.value < 0.8:
                    guidelines["confidence_level"] = "Low"
                else:
                    guidelines["confidence_level"] = "Normal"
            
            elif adjustment.adjustment_type == RegimeAdjustmentType.TRADING_STRATEGY:
                guidelines["trading_strategy"] = adjustment.value
        
        return guidelines
    
    def get_adjustment_summary(self, last_n: int = 100) -> Dict[str, Any]:
        """Get summary of recent regime adjustments"""
        if not self.adjustment_history:
            return {"status": "No adjustment history"}
        
        recent_adjustments = self.adjustment_history[-last_n:]
        
        regime_counts = {}
        confidence_changes = []
        signal_distribution = {}
        
        for adj in recent_adjustments:
            regime = adj["regime"]
            regime_counts[regime] = regime_counts.get(regime, 0) + 1
            
            confidence_changes.append(adj["confidence_change"])
            
            signal = adj["signal"]
            signal_distribution[signal] = signal_distribution.get(signal, 0) + 1
        
        # Calculate statistics
        total_adjustments = len(recent_adjustments)
        
        if confidence_changes:
            avg_confidence_change = np.mean(confidence_changes)
            std_confidence_change = np.std(confidence_changes)
        else:
            avg_confidence_change = 0
            std_confidence_change = 0
        
        regime_percentages = {
            regime: count/total_adjustments 
            for regime, count in regime_counts.items()
        }
        
        return {
            "total_adjustments": total_adjustments,
            "time_period": f"Last {total_adjustments} adjustments",
            "regime_distribution": regime_counts,
            "regime_percentages": regime_percentages,
            "signal_distribution": signal_distribution,
            "confidence_change_stats": {
                "average": float(avg_confidence_change),
                "std_dev": float(std_confidence_change),
                "min": float(np.min(confidence_changes)) if confidence_changes else 0,
                "max": float(np.max(confidence_changes)) if confidence_changes else 0
            },
            "most_common_regime": max(regime_counts.items(), key=lambda x: x[1])[0] if regime_counts else None,
            "most_common_signal": max(signal_distribution.items(), key=lambda x: x[1])[0] if signal_distribution else None
        }
    
    def get_regime_performance(self, 
                              trade_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze performance by market regime"""
        if not trade_results:
            return {"status": "No trade results available"}
        
        regime_performance = {}
        
        for trade in trade_results:
            regime = trade.get("regime", "unknown")
            
            if regime not in regime_performance:
                regime_performance[regime] = {
                    "trades": 0,
                    "winning_trades": 0,
                    "total_pnl": 0.0,
                    "pnl_history": [],
                    "signal_accuracy": {}
                }
            
            perf = regime_performance[regime]
            perf["trades"] += 1
            
            pnl = trade.get("pnl", 0.0)
            perf["total_pnl"] += pnl
            perf["pnl_history"].append(pnl)
            
            if pnl > 0:
                perf["winning_trades"] += 1
            
            signal = trade.get("signal", "HOLD")
            if signal not in perf["signal_accuracy"]:
                perf["signal_accuracy"][signal] = {"total": 0, "correct": 0}
            
            perf["signal_accuracy"][signal]["total"] += 1
            if pnl > 0:
                perf["signal_accuracy"][signal]["correct"] += 1
        
        # Calculate statistics for each regime
        for regime, perf in regime_performance.items():
            trades = perf["trades"]
            
            if trades > 0:
                perf["win_rate"] = perf["winning_trades"] / trades
                perf["avg_pnl"] = perf["total_pnl"] / trades
                
                if perf["pnl_history"]:
                    perf["std_pnl"] = np.std(perf["pnl_history"])
                    perf["sharpe_ratio"] = (perf["avg_pnl"] / (perf["std_pnl"] + 1e-10)) * np.sqrt(252)
                else:
                    perf["std_pnl"] = 0
                    perf["sharpe_ratio"] = 0
                
                # Calculate signal accuracy
                for signal, accuracy in perf["signal_accuracy"].items():
                    if accuracy["total"] > 0:
                        accuracy["accuracy"] = accuracy["correct"] / accuracy["total"]
            
            perf.pop("pnl_history", None)  # Remove raw history
        
        return {
            "total_trades": sum(p["trades"] for p in regime_performance.values()),
            "regime_performance": regime_performance,
            "best_performing_regime": max(
                regime_performance.items(), 
                key=lambda x: x[1].get("sharpe_ratio", -999)
            )[0] if regime_performance else None,
            "worst_performing_regime": min(
                regime_performance.items(), 
                key=lambda x: x[1].get("sharpe_ratio", 999)
            )[0] if regime_performance else None
        }
def analyze(self, data):
        """
        Analyze market data and return AI-generated trading signal.
        Uses linear regression slope on price trend.
        """
        import numpy as np
        closes = np.array(data.get("close", [0]))
        if len(closes) < 2:
            return {"signal": "HOLD", "confidence": 50}
        slope = np.polyfit(range(len(closes)), closes, 1)[0]
        signal = "BUY" if slope > 0 else "SELL" if slope < 0 else "HOLD"
        confidence = min(100, abs(slope) * 100)
        return {"signal": signal, "confidence": round(confidence, 2)}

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
