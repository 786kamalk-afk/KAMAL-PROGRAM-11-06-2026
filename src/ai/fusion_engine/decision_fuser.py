# -*- coding: utf-8 -*-
"""
Sharpe DeepSeek Quantum AI Decision Fusion Engine (Next-Gen Edition)
===================================================================
Fusion system combining Deep Learning, Quantum Models, and Reinforcement Learning
for intelligent market decision making.

Version: 3.6 (2025 Optimized) + Legacy Alpha Sources Added
Author: Sharpe DeepSeek Quantum AI Team
License: Open Research Model
"""

import os
import json
import math
import numpy as np
import pandas as pd
import logging
import warnings
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
from scipy.stats import norm

warnings.filterwarnings("ignore")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DeepSeek.DecisionFuser")

# =====================================================================
# ENUM DEFINITIONS
# =====================================================================

class SignalType(Enum):
    """Trading signal strength and type."""
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    HOLD = "HOLD"
    SELL = "SELL"
    STRONG_SELL = "STRONG_SELL"
    EXIT_LONG = "EXIT_LONG"
    EXIT_SHORT = "EXIT_SHORT"
    REDUCE_POSITION = "REDUCE_POSITION"


class ModelSource(Enum):
    """AI model identifiers used in the fusion engine."""
    GROQ_LLM = "groq_llm"
    LSTM_EQUITY = "lstm_equity"
    LSTM_COMMODITY = "lstm_commodity"
    LSTM_OPTIONS = "lstm_options"
    SENTIMENT = "sentiment"
    TECHNICAL = "technical"
    QUANTUM = "quantum"
    MARKET_REGIME = "market_regime"
    TRADING_ENGINE = "trading_engine"
    INSIDER_ACTIVITY = "insider_activity"
    MACRO_SIGNAL = "macro_signal"
    VOLATILITY_AI = "volatility_ai"
    RISK_MANAGER = "risk_manager"

    # ========== LEGACY ALPHA SOURCES (MERGED FROM OLD FILE) ==========
    OPTIONS_FLOW = "options_flow"          # Options flow / OI signals
    WHALE_ACTIVITY = "whale_activity"      # Large order detection
    SOCIAL_SENTIMENT = "social_sentiment"  # Twitter/Reddit sentiment
    INSIDER_TRADING = "insider_trading"    # Insider transaction data
    # ================================================================


# =====================================================================
# DATA STRUCTURES
# =====================================================================

@dataclass
class MarketData:
    """
    Market Data structure — used for historical and real-time analysis.
    Includes support for indicators, options chain, and microstructure data.
    """
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    vwap: Optional[float] = None
    bid: Optional[float] = None
    ask: Optional[float] = None
    bid_size: Optional[int] = None
    ask_size: Optional[int] = None
    indicators: Dict[str, float] = field(default_factory=dict)
    options_data: Optional[Dict[str, Any]] = None
    order_book: Optional[Dict[str, List]] = None

    def compute_volatility(self, window: int = 14) -> float:
        """Compute rolling volatility from indicators."""
        if "volatility" in self.indicators:
            return self.indicators["volatility"]
        hl_range = self.high - self.low
        return float(max(hl_range / self.close, 0.0001))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "symbol": self.symbol,
            "timestamp": self.timestamp.isoformat(),
            "close": self.close,
            "volume": self.volume,
            "indicators": self.indicators,
        }


@dataclass
class ModelSignal:
    """Represents a model’s directional opinion and confidence."""
    source: ModelSource
    signal: SignalType
    confidence: float
    price_target: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    time_horizon: str = "short_term"
    reasoning: str = ""
    timestamp: datetime = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    market_data: Optional[MarketData] = None
    weight: float = 1.0
    reliability_score: float = 0.5
    volatility_sensitivity: float = 1.0

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        self.confidence = float(np.clip(self.confidence, 0, 1))
        self.reliability_score = float(np.clip(self.reliability_score, 0, 1))


@dataclass
class RiskMetrics:
    """Risk-related performance and drawdown statistics."""
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    max_drawdown: float = 0.0
    value_at_risk: float = 0.0
    conditional_var: float = 0.0
    expected_shortfall: float = 0.0
    volatility: float = 0.0


@dataclass
class FusedDecision:
    """Final trading decision structure created by the fusion engine."""
    final_signal: SignalType
    confidence: float
    model_contributions: Dict[str, float]
    price_target: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    position_size: float = 0.0
    risk_adjustment_factor: float = 1.0
    uncertainty: float = 0.0
    expected_value: float = 0.0
    risk_metrics: RiskMetrics = field(default_factory=RiskMetrics)
    timestamp: datetime = None
    reasoning_summary: str = ""
    regime: str = "normal"

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "final_signal": self.final_signal.value,
            "confidence": round(self.confidence, 3),
            "expected_value": round(self.expected_value, 3),
            "risk_adjustment_factor": self.risk_adjustment_factor,
            "uncertainty": round(self.uncertainty, 3),
            "model_contributions": self.model_contributions,
            "sharpe_ratio": round(self.risk_metrics.sharpe_ratio, 3),
            "max_drawdown": round(self.risk_metrics.max_drawdown, 3),
            "timestamp": self.timestamp.isoformat(),
        }


# =====================================================================
# ADVANCED CONFIDENCE CALCULATOR
# =====================================================================

class AdvancedConfidenceCalculator:
    """
    Adaptive Bayesian confidence calibration engine.
    Uses model reliability, contextual entropy, and trend regimes
    to dynamically adjust the model’s predictive confidence.
    """

    def __init__(self):
        self.model_stats: Dict[str, Dict[str, float]] = {}
        self.decay = 0.92  # Bayesian memory factor
        self.entropy_weight = 0.15

    def calculate(self, signal: ModelSignal, context: Dict[str, Any]) -> float:
        base_conf = signal.confidence
        model_key = signal.source.value
        stats = self.model_stats.get(model_key, {"accuracy": 0.5, "total": 1})

        # Bayesian update
        prior = stats["accuracy"]
        likelihood = self._compute_likelihood(signal, context)
        posterior = (prior * likelihood) / max((prior * likelihood) + ((1 - prior) * (1 - likelihood)), 1e-6)
        adjusted = 0.7 * posterior + 0.3 * base_conf

        # Entropy adjustment
        entropy = self._calculate_entropy(signal, context)
        final_conf = adjusted * (1 - self.entropy_weight * entropy)

        # Update reliability record
        self._update_model_stats(model_key, posterior)
        return float(np.clip(final_conf, 0, 1))

    # -----------------------------------------------------------------
    def _compute_likelihood(self, signal: ModelSignal, context: Dict[str, Any]) -> float:
        """Estimate probability of correctness given trend & volatility."""
        volatility = context.get("volatility", 0.2)
        trend_strength = abs(context.get("trend_strength", 0.0))
        return float(np.clip(0.5 + 0.25 * trend_strength - 0.15 * volatility, 0, 1))

    def _calculate_entropy(self, signal: ModelSignal, context: Dict[str, Any]) -> float:
        """Information-theoretic entropy adjustment based on model dispersion."""
        rel = signal.reliability_score
        conf = signal.confidence
        return -1 * (conf * math.log(conf + 1e-8) + (1 - conf) * math.log(1 - conf + 1e-8)) * (1 - rel)

    def _update_model_stats(self, key: str, posterior: float):
        """Update long-term reliability of a model."""
        stats = self.model_stats.setdefault(key, {"accuracy": 0.5, "total": 1})
        stats["accuracy"] = self.decay * stats["accuracy"] + (1 - self.decay) * posterior
        stats["total"] += 1


# =====================================================================
# REINFORCEMENT WEIGHT OPTIMIZER (Q-LEARNING)
# =====================================================================

class ReinforcementWeightOptimizer:
    """
    Adaptive model weight optimizer using Reinforcement Learning (Q-Learning).
    Each model acts as an agent whose weight is updated based on trading outcome rewards.
    """

    def __init__(self, learning_rate=0.05, discount=0.9, exploration=0.1):
        self.q_table: Dict[str, Dict[str, float]] = {}
        self.learning_rate = learning_rate
        self.discount = discount
        self.exploration = exploration

    # -----------------------------------------------------------------
    def compute_weights(self, signals: List[ModelSignal], context: Dict[str, Any]) -> Dict[str, float]:
        """Return normalized adaptive model weights."""
        if not signals:
            return {}
        state = self._get_state(context)
        if np.random.random() < self.exploration:
            return self._random_weights(signals)

        q_state = self.q_table.get(state, {})
        weights = {
            s.source.value: math.exp(q_state.get(s.source.value, s.reliability_score))
            for s in signals
        }
        # Normalize
        total = sum(weights.values()) or 1
        return {k: v / total for k, v in weights.items()}

    def _random_weights(self, signals: List[ModelSignal]) -> Dict[str, float]:
        """Exploratory random weighting."""
        w = {s.source.value: np.random.uniform(0.5, 1.5) * s.reliability_score for s in signals}
        total = sum(w.values()) or 1
        return {k: v / total for k, v in w.items()}

    def _get_state(self, context: Dict[str, Any]) -> str:
        """Compact state encoding from context."""
        regime = context.get("regime", "normal")[:3]
        vol = round(context.get("volatility", 0.2), 2)
        return f"{regime}_{vol}"

    def update_rewards(self, state: str, weights: Dict[str, float], reward: float, next_state: str):
        """Q-value update."""
        self.q_table.setdefault(state, {k: 0.0 for k in weights.keys()})
        for k, w in weights.items():
            old_q = self.q_table[state][k]
            next_best = max(self.q_table.get(next_state, {}).values() or [0])
            new_q = old_q + self.learning_rate * (reward + self.discount * next_best - old_q)
            self.q_table[state][k] = new_q

    def reward_function(self, decision: "FusedDecision", pnl: float, risk: float) -> float:
        """Reward signal quality based on profit and uncertainty."""
        reward = 0.5 * np.sign(pnl) + 0.3 * decision.confidence - 0.2 * decision.uncertainty - 0.1 * risk
        return float(np.clip(reward, -1.5, 1.5))


# =====================================================================
# ADVANCED MONTE CARLO RISK SIMULATOR
# =====================================================================

class MonteCarloRiskEngine:
    """
    Monte Carlo risk analysis with Value-at-Risk, Conditional VaR, and Sharpe ratio simulation.
    Used for scenario testing of price path and outcome probability estimation.
    """

    def __init__(self, simulations=5000, seed=42):
        self.simulations = simulations
        self.random = np.random.default_rng(seed)

    def simulate(
        self,
        entry_price: float,
        stop_loss: float,
        take_profit: float,
        volatility: float,
        horizon: int = 5,
    ) -> RiskMetrics:
        """Simulate price path distributions and derive risk metrics."""
        paths = self._simulate_paths(entry_price, volatility, horizon)
        pnl = paths - entry_price
        profits = pnl[pnl >= 0]
        losses = pnl[pnl < 0]

        rm = RiskMetrics()
        rm.volatility = float(np.std(pnl))
        rm.max_drawdown = float(self._max_drawdown(paths))
        rm.value_at_risk = float(np.percentile(pnl, 5))
        rm.conditional_var = float(np.mean(losses[losses <= rm.value_at_risk])) if len(losses) else 0.0
        rm.expected_shortfall = float(rm.conditional_var)
        rm.sharpe_ratio = float(self._sharpe_ratio(pnl))
        rm.sortino_ratio = float(self._sortino_ratio(pnl))
        return rm

    # -----------------------------------------------------------------
    def _simulate_paths(self, start: float, vol: float, horizon: int) -> np.ndarray:
        """Generate multiple stochastic price paths using log-normal model."""
        dt = 1 / 252
        returns = self.random.normal(0, vol * math.sqrt(dt), (self.simulations, horizon))
        price_paths = start * np.exp(np.cumsum(returns, axis=1))
        return price_paths[:, -1]

    def _max_drawdown(self, paths: np.ndarray) -> float:
        """Compute max drawdown over all paths."""
        peak = np.maximum.accumulate(paths)
        dd = (peak - paths) / np.maximum(peak, 1e-6)
        return float(np.percentile(dd, 95))

    def _sharpe_ratio(self, pnl: np.ndarray, risk_free=0.02) -> float:
        """Compute Sharpe ratio from simulated profit/loss."""
        if pnl.std() == 0:
            return 0.0
        excess = pnl - risk_free / 252
        return float(np.mean(excess) / pnl.std() * math.sqrt(252))

    def _sortino_ratio(self, pnl: np.ndarray, risk_free=0.02) -> float:
        """Compute Sortino ratio using downside deviation."""
        downside = pnl[pnl < 0]
        if downside.std() == 0:
            return 0.0
        excess = np.mean(pnl) - risk_free / 252
        return float(excess / downside.std() * math.sqrt(252))


# =====================================================================
# DECISION FUSER — CORE ENGINE
# =====================================================================

class DecisionFuser:
    """
    The master fusion engine that combines multiple AI model signals
    (Deep Learning, Quantum, Technical, LSTM, Sentiment, etc.)
    into a single, risk-adjusted, confidence-weighted decision.
    """

    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.signals: Dict[ModelSource, ModelSignal] = {}
        self.history: List[FusedDecision] = []
        self.performance: Dict[str, Any] = {"total": 0, "correct": 0, "avg_conf": 0.0}

        # Core engines
        self.confidence_calc = AdvancedConfidenceCalculator()
        self.weight_optimizer = ReinforcementWeightOptimizer()
        self.risk_engine = MonteCarloRiskEngine(simulations=3000)

        logger.info("✅ DecisionFuser initialized successfully (Next-Gen Fusion Engine).")

    # ---------------------------------------------------------------
    # CONFIGURATION LOADER
    # ---------------------------------------------------------------
    def _load_config(self, path: Optional[str]) -> Dict[str, Any]:
        default = {
            "fusion_method": "reinforced_adaptive",
            "confidence_threshold": 0.6,
            "veto_confidence": 0.85,
            "max_signals": 8,
            "use_monte_carlo": True,
            "enable_learning": True,
            "position_limit_pct": 10.0,
            "risk_tolerance": 0.02,
        }
        if path and os.path.exists(path):
            try:
                with open(path, "r") as f:
                    cfg = json.load(f)
                    default.update(cfg)
            except Exception as e:
                logger.warning(f"⚠️ Config load error: {e}")
        return default

    # ---------------------------------------------------------------
    # SIGNAL REGISTRATION
    # ---------------------------------------------------------------
    def register_signal(self, signal: ModelSignal, context: Optional[Dict[str, Any]] = None):
        """Register a model signal and calibrate confidence."""
        if not isinstance(signal, ModelSignal):
            logger.warning("Invalid signal ignored.")
            return

        context = context or {}
        signal.confidence = self.confidence_calc.calculate(signal, context)
        self.signals[signal.source] = signal
        logger.info(f"📈 Registered {signal.source.value}: {signal.signal.value} (conf={signal.confidence:.2f})")

    # ---------------------------------------------------------------
    # DECISION FUSION
    # ---------------------------------------------------------------
    def fuse(self, context: Optional[Dict[str, Any]] = None) -> FusedDecision:
        """Fuse all registered model signals into a final trading decision."""
        context = context or {}
        if not self.signals:
            return self._default_decision("No signals available")

        valid_signals = [s for s in self.signals.values() if s.confidence >= self.config["confidence_threshold"]]
        if not valid_signals:
            return self._default_decision("No valid signals")

        # Veto power (high-confidence override)
        veto = next(
            (s for s in valid_signals if s.confidence >= self.config["veto_confidence"] and s.reliability_score > 0.7),
            None,
        )
        if veto:
            return FusedDecision(
                final_signal=veto.signal,
                confidence=veto.confidence,
                model_contributions={veto.source.value: 1.0},
                reasoning_summary=f"Veto signal from {veto.source.value}",
            )

        # Compute adaptive weights
        weights = self.weight_optimizer.compute_weights(valid_signals, context)
        fused_signal, fused_conf, contributions = self._weighted_fusion(valid_signals, weights)

        # Compute risk metrics
        uncertainty = self._compute_uncertainty(valid_signals, fused_conf)
        position_size = self._compute_position_size(fused_conf, uncertainty)

        # Monte Carlo simulation
        risk_metrics = RiskMetrics()
        if self.config.get("use_monte_carlo", True):
            md = valid_signals[0].market_data
            if md:
                stop = np.mean([s.stop_loss for s in valid_signals if s.stop_loss])
                target = np.mean([s.take_profit for s in valid_signals if s.take_profit])
                if stop and target:
                    risk_metrics = self.risk_engine.simulate(md.close, stop, target, md.compute_volatility())

        # Build fused decision
        decision = FusedDecision(
            final_signal=fused_signal,
            confidence=fused_conf,
            model_contributions=contributions,
            position_size=position_size,
            risk_adjustment_factor=1.0 + uncertainty,
            uncertainty=uncertainty,
            expected_value=self._expected_value(valid_signals, fused_signal),
            risk_metrics=risk_metrics,
            reasoning_summary="Adaptive fusion of model signals",
        )

        # Learning feedback
        if self.config.get("enable_learning", True):
            self._learn_feedback(decision, context)

        self.history.append(decision)
        self.performance["total"] += 1
        self.performance["avg_conf"] += (decision.confidence - self.performance["avg_conf"]) / self.performance["total"]

        logger.info(
            f"✅ Fused Decision: {decision.final_signal.value} | "
            f"Confidence: {decision.confidence:.2f} | "
            f"Uncertainty: {decision.uncertainty:.2f}"
        )

        return decision

    # ---------------------------------------------------------------
    # CORE FUSION CALCULATIONS
    # ---------------------------------------------------------------
    def _weighted_fusion(
        self, signals: List[ModelSignal], weights: Dict[str, float]
    ) -> Tuple[SignalType, float, Dict[str, float]]:
        """Perform weighted signal averaging."""
        signal_values = {
            SignalType.STRONG_BUY: 2,
            SignalType.BUY: 1,
            SignalType.HOLD: 0,
            SignalType.SELL: -1,
            SignalType.STRONG_SELL: -2,
        }
        weighted_sum, total_weight = 0.0, 0.0
        for s in signals:
            w = weights.get(s.source.value, s.weight * s.reliability_score)
            weighted_sum += signal_values[s.signal] * w * s.confidence
            total_weight += w

        avg_signal = weighted_sum / max(total_weight, 1e-6)
        if avg_signal >= 1.0:
            signal = SignalType.BUY
        elif avg_signal <= -1.0:
            signal = SignalType.SELL
        else:
            signal = SignalType.HOLD

        conf = float(np.clip(abs(avg_signal), 0, 1))
        normalized_contribs = {k: v / total_weight for k, v in weights.items()}
        return signal, conf, normalized_contribs

    # ---------------------------------------------------------------
    # RISK & UNCERTAINTY
    # ---------------------------------------------------------------
    def _compute_uncertainty(self, signals: List[ModelSignal], fused_conf: float) -> float:
        vals = np.array([s.confidence for s in signals])
        entropy = -np.sum(vals * np.log(vals + 1e-8))
        return float(np.clip(entropy / len(signals), 0, 1) * (1 - fused_conf))

    def _compute_position_size(self, conf: float, uncertainty: float) -> float:
        base = conf * self.config["position_limit_pct"] / 100
        adjusted = base * (1 - uncertainty)
        return float(np.clip(adjusted, 0.001, self.config["position_limit_pct"] / 100))

    def _expected_value(self, signals: List[ModelSignal], fused_signal: SignalType) -> float:
        """Compute expected return from model probabilities."""
        mapping = {SignalType.BUY: 0.5, SignalType.SELL: -0.5, SignalType.HOLD: 0.0}
        vals = [mapping.get(s.signal, 0.0) * s.confidence for s in signals]
        return float(np.mean(vals))

    # ---------------------------------------------------------------
    # REINFORCEMENT LEARNING FEEDBACK LOOP
    # ---------------------------------------------------------------
    def _learn_feedback(self, decision: FusedDecision, context: Dict[str, Any]):
        """Update Q-table based on decision outcome feedback."""
        pnl = context.get("pnl", 0)
        risk = context.get("risk", 0.1)
        state = "default"
        next_state = "future"
        reward = self.weight_optimizer.reward_function(decision, pnl, risk)
        self.weight_optimizer.update_rewards(state, decision.model_contributions, reward, next_state)

    # ---------------------------------------------------------------
    # HISTORY AND REPORTING
    # ---------------------------------------------------------------
    def performance_report(self) -> Dict[str, Any]:
        total = self.performance["total"]
        correct = self.performance["correct"]
        avg_conf = self.performance["avg_conf"]
        return {
            "total_decisions": total,
            "accuracy": correct / total if total > 0 else 0.0,
            "avg_confidence": round(avg_conf, 3),
            "recent_decisions": [d.to_dict() for d in self.history[-5:]],
        }

    def _default_decision(self, reason: str) -> FusedDecision:
        return FusedDecision(
            final_signal=SignalType.HOLD,
            confidence=0.0,
            model_contributions={},
            reasoning_summary=reason,
        )

    def clear(self):
        """Reset signals and history."""
        self.signals.clear()
        self.history.clear()
        self.performance = {"total": 0, "correct": 0, "avg_conf": 0.0}
        logger.info("🔄 DecisionFuser reset complete.")


# Factory method for external module initialization
def create_decision_fuser(config_path: Optional[str] = None) -> DecisionFuser:
    return DecisionFuser(config_path)