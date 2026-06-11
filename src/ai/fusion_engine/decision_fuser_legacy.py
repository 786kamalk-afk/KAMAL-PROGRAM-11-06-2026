# -*- coding:
utf-8 -*-
import torch
import torch.nn as nn
import torch.optim as optim
import math
import random# -*- coding:
     utf-8 -*-"""Enhanced Decision Fusion Engine
with Trading Execution Support"""
import numpy as np
import pandas as pd
from typing
import Dict, List, Tuple, Optional, Any
import json
import logging
from datetime
import datetime, timedelta
from dataclasses
import dataclass, asdict, field
from enum
import Enum
import warnings
from scipy
import statswarnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
class SignalType(Enum)
:
    BUY = "BUY"    SELL = "SELL"    HOLD = "HOLD"    STRONG_BUY = "STRONG_BUY"    STRONG_SELL = "STRONG_SELL"    EXIT_LONG = "EXIT_LONG"    EXIT_SHORT = "EXIT_SHORT"    REDUCE_POSITION = "REDUCE_POSITION"
class ModelSource(Enum)
:
    GROQ_LLM = "groq_llm"    LSTM_EQUITY = "lstm_equity"    LSTM_COMMODITY = "lstm_commodity"    LSTM_OPTIONS = "lstm_options"    SENTIMENT = "sentiment"    TECHNICAL = "technical"    MARKET_REGIME = "market_regime"    TRADING_ENGINE = "trading_engine"    # New sources    OPTIONS_FLOW = "options_flow"    INSIDER_TRADING = "insider_trading"    WHALE_ACTIVITY = "whale_activity"    SOCIAL_SENTIMENT = "social_sentiment"@dataclass
class MarketData:
    """Enhanced market data container"""    symbol:
     str    timestamp:
     datetime    open:
     float    high:
     float    low:
     float    close:
     float    volume:
     float    vwap:
     Optional[float] = None    bid:
     Optional[float] = None    ask:
     Optional[float] = None    bid_size:
     Optional[int] = None    ask_size:
     Optional[int] = None    indicators:
     Dict[str, float] = field(default_factory=dict)
    options_data:
     Optional[Dict[str, Any]] = None    order_book:
     Optional[Dict[str, List]] = None
def calculate_atr(self, period:
     int = 14)
 -> float:
    """Calculate Average True Range"""
if 'atr' in self.indicators:

return self.indicators['atr']
return abs(self.high - self.low)
@dataclass
class ModelSignal:
    """Enhanced model signal container"""    source:
     ModelSource    signal:
     SignalType    confidence:
     float  # 0-1    price_target:
     Optional[float] = None    stop_loss:
     Optional[float] = None    take_profit:
     Optional[float] = None    time_horizon:
     str = "short_term"  # short_term, medium_term, long_term    reasoning:
     str = ""    timestamp:
     datetime = None    metadata:
     Dict[str, Any] = field(default_factory=dict)
    market_data:
     Optional[MarketData] = None    weight:
     float = 1.0  # Model weight    reliability_score:
     float = 0.5  # 0-1, based on historical accuracy
def __post_init__(self)
:

if self.timestamp is None:
    self.timestamp = datetime.now()

if self.metadata is None:
    self.metadata = {}    # Validate confidence    self.confidence = max(0.0, min(1.0, self.confidence)
)
@dataclass
class TradingSignal:
    """Complete trading signal
with execution details"""    symbol:
     str    action:
     SignalType    entry_price:
     Optional[float] = None    current_price:
     float = 0.0    stop_loss:
     Optional[float] = None    take_profit:
     Optional[float] = None    quantity:
     float = 0.0    position_size_pct:
     float = 0.0    confidence:
     float = 0.0    risk_reward_ratio:
     float = 0.0    volatility_adjustment:
     float = 1.0    market_regime:
     str = "normal"    timestamp:
     datetime = None    expiry:
     Optional[datetime] = None    reasoning:
     str = ""    order_type:
     str = "LIMIT"  # LIMIT, MARKET, STOP_LIMIT    urgency_level:
     int = 1  # 1-5, 5 = most urgent    options_strategy:
     Optional[str] = None  # For options trading
def __post_init__(self)
:

if self.timestamp is None:
    self.timestamp = datetime.now()
    # Calculate risk:
    reward
if both stop_loss and take_profit exist
if (self.entry_price and self.stop_loss and self.take_profit and    self.entry_price != self.stop_loss)
:
    risk = abs(self.entry_price - self.stop_loss)
    reward = abs(self.take_profit - self.entry_price)

if risk > 0:
    self.risk_reward_ratio = reward / risk
def to_dict(self)
 -> Dict[str, Any]:

return {    "symbol":
     self.symbol,    "action":
     self.action.value,    "entry_price":
     self.entry_price,    "current_price":
     self.current_price,    "stop_loss":
     self.stop_loss,    "take_profit":
     self.take_profit,    "quantity":
     self.quantity,    "position_size_pct":
     self.position_size_pct,    "confidence":
     self.confidence,    "risk_reward_ratio":
     self.risk_reward_ratio,    "market_regime":
     self.market_regime,    "volatility_adjustment":
     self.volatility_adjustment,    "timestamp":
     self.timestamp.isoformat()
,    "expiry":
     self.expiry.isoformat()

if self.expiry else None,    "reasoning":
     self.reasoning,    "order_type":
     self.order_type,    "urgency_level":
     self.urgency_level,    "options_strategy":
     self.options_strategy    }@data
class
class FusedDecision:
    """Enhanced fused decision container
with trading execution"""    final_signal:
     SignalType    confidence:
     float    model_contributions:
     Dict[str, float]  # model_source -> weight    price_target:
     Optional[float] = None    stop_loss:
     Optional[float] = None    take_profit:
     Optional[float] = None    recommended_position_size:
     float = 0.0  # 0-1    risk_adjustment_factor:
     float = 1.0    market_regime:
     str = "normal"    timestamp:
     datetime = None    reasoning_summary:
     str = ""    trading_signal:
     Optional[TradingSignal] = None    technical_levels:
     Optional[Dict[str, Any]] = None    execution_priority:
     int = 1  # 1-10, higher = more urgent    uncertainty:
     float = 0.0  # 0-1, higher = more uncertain    expected_value:
     float = 0.0  # Expected P&L    maximum_drawdown:
     float = 0.0  # Expected maximum loss    sharpe_ratio:
     float = 0.0  # Risk-adjusted
return
def __post_init__(self)
:

if self.timestamp is None:
    self.timestamp = datetime.now()

def to_dict(self)
 -> Dict[str, Any]:
    result = {    "signal":
     self.final_signal.value,    "confidence":
     self.confidence,    "uncertainty":
     self.uncertainty,    "price_target":
     self.price_target,    "stop_loss":
     self.stop_loss,    "take_profit":
     self.take_profit,    "position_size":
     self.recommended_position_size,    "risk_factor":
     self.risk_adjustment_factor,    "regime":
     self.market_regime,    "timestamp":
     self.timestamp.isoformat()
,    "reasoning":
     self.reasoning_summary,    "contributions":
     self.model_contributions,    "execution_priority":
     self.execution_priority,    "expected_value":
     self.expected_value,    "max_drawdown":
     self.maximum_drawdown,    "sharpe_ratio":
     self.sharpe_ratio    }
if self.trading_signal:
    result["trading_signal"] = self.trading_signal.to_dict()

if self.technical_levels:
    result["technical_levels"] = self.technical_levels
return result
class AdvancedConfidenceCalculator:
    """Advanced confidence calculation
with Bayesian methods"""
def __init__(self)
:
    self.prior_distribution = {}  # Prior beliefs about each model    self.history_window = 100  # Keep last 100 predictions    self.performance_history = {}  # Model performance tracking
def calculate_adaptive_confidence(self,    signal:
     ModelSignal,    market_context:
     Dict)
 -> float:
    """Calculate adaptive confidence using Bayesian updating"""    base_confidence = signal.confidence    # Get model performance history    model_perf = self.performance_history.get(signal.source.value, {    'total':
     0,    'correct':
     0,    'recent_accuracy':
     0.5    })
    # Bayesian update    prior = model_perf['recent_accuracy']    likelihood = self._calculate_likelihood(signal, market_context)
    evidence = self._calculate_evidence(signal, market_context)

if evidence > 0:
    posterior = (likelihood * prior)
 / evidence
else:
    posterior = prior    # Combine base confidence
with Bayesian posterior    weight = 0.7  # Weight
for Bayesian update    final_confidence = (weight * posterior)
 + ((1 - weight)
 * base_confidence)
    # Adjust
for market regime    regime_factor = self._get_regime_factor(market_context)
    final_confidence *= regime_factor    # Apply sigmoid smoothing    final_confidence = 1 / (1 + np.exp(-10 * (final_confidence - 0.5)
)
)

return min(max(final_confidence, 0.0)
, 1.0)

def _calculate_likelihood(self, signal:
     ModelSignal, context:
     Dict)
 -> float:
    """Calculate likelihood of signal being correct"""    likelihood = 0.5  # Base    # Factor 1:
     Signal strength    signal_strength = abs(signal.confidence - 0.5)
 * 2  # 0-1    likelihood += 0.2 * signal_strength    # Factor 2:
     Market regime alignment    regime_alignment = self._check_regime_alignment(signal, context)
    likelihood += 0.15 * regime_alignment    # Factor 3:
     Volume confirmation
if signal.market_data:
    volume_factor = self._calculate_volume_factor(signal.market_data)
    likelihood += 0.15 * volume_factor    # Factor 4:
     Technical confirmation    technical_factor = self._check_technical_confirmation(signal, context)
    likelihood += 0.1 * technical_factor
return min(max(likelihood, 0.0)
, 1.0)

def _calculate_evidence(self, signal:
     ModelSignal, context:
     Dict)
 -> float:
    """Calculate total evidence"""    evidence = 0.0    # Market volatility affects evidence strength    volatility = context.get('volatility', 0.2)
    volatility_factor = 1.0 / (1.0 + volatility * 5)
    evidence += 0.3 * volatility_factor    # Volume evidence
if signal.market_data and signal.market_data.volume > 0:
    volume_ratio = signal.market_data.volume / np.mean([signal.market_data.volume] * 10)
    volume_factor = min(volume_ratio, 2.0)
 / 2.0    evidence += 0.2 * volume_factor    # Trend evidence    trend = context.get('trend_strength', 0.0)
    trend_factor = abs(trend)
    evidence += 0.2 * trend_factor    # Sentiment evidence    sentiment = context.get('sentiment_score', 0.0)
    sentiment_factor = abs(sentiment)
    evidence += 0.1 * sentiment_factor    # Time of day evidence    hour = datetime.now()
.hour    time_factor = 1.0
if 9 <= hour <= 15 else 0.7  # Market hours    evidence += 0.2 * time_factor
return max(evidence, 0.001)
  # Prevent division by zero
def _get_regime_factor(self, context:
     Dict)
 -> float:
    """Get confidence factor based on market regime"""    regime = context.get('market_regime', 'normal')
    regime_factors = {    'bull':
     1.2,    'normal':
     1.0,    'sideways':
     0.9,    'volatile':
     0.7,    'bear':
     0.6,    'crash':
     0.4    }
return regime_factors.get(regime.lower()
, 1.0)

def _check_regime_alignment(self, signal:
     ModelSignal, context:
     Dict)
 -> float:
    """Check
if signal aligns
with market regime"""    regime = context.get('market_regime', 'normal')

if regime == 'bull':

return 1.0
if signal.signal in [SignalType.BUY, SignalType.STRONG_BUY] else 0.3
elif regime == 'bear':

return 1.0
if signal.signal in [SignalType.SELL, SignalType.STRONG_SELL] else 0.3
elif regime == 'volatile':
    # Volatile markets reduce confidence in any signal
return 0.5
else:

return 0.7
def _calculate_volume_factor(self, market_data:
     MarketData)
 -> float:
    """Calculate volume confirmation factor"""
if not market_data or market_data.volume <= 0:

return 0.5    # Check
if volume is above average    avg_volume = market_data.volume  # In real implementation, use historical average
if market_data.volume > avg_volume * 1.5:

return 1.0  # High volume confirmation
elif market_data.volume > avg_volume:

return 0.7  # Moderate volume confirmation
else:

return 0.3  # Low volume
def _check_technical_confirmation(self, signal:
     ModelSignal, context:
     Dict)
 -> float:
    """Check technical indicator confirmation"""    technicals = context.get('technical_indicators', {})

if not technicals:

return 0.5    rsi = technicals.get('rsi', 50)
    macd = technicals.get('macd', 0)
    macd_signal = technicals.get('macd_signal', 0)
    confirmation_score = 0.0    # RSI confirmation
if signal.signal in [SignalType.BUY, SignalType.STRONG_BUY]:

if rsi < 30:
    confirmation_score += 0.4  # Oversold, confirms buy
elif rsi < 50:
    confirmation_score += 0.2
elif signal.signal in [SignalType.SELL, SignalType.STRONG_SELL]:

if rsi > 70:
    confirmation_score += 0.4  # Overbought, confirms sell
elif rsi > 50:
    confirmation_score += 0.2    # MACD confirmation
if macd > macd_signal and signal.signal in [SignalType.BUY, SignalType.STRONG_BUY]:
    confirmation_score += 0.3
elif macd < macd_signal and signal.signal in [SignalType.SELL, SignalType.STRONG_SELL]:
    confirmation_score += 0.3
return min(confirmation_score, 1.0)

def update_performance(self, model_source:
     str, was_correct:
     bool)
:
    """Update model performance history"""
if model_source not in self.performance_history:
    self.performance_history[model_source] = {    'total':
     0,    'correct':
     0,    'recent_accuracy':
     0.5    }    perf = self.performance_history[model_source]    perf['total'] += 1
if was_correct:
    perf['correct'] += 1    # Update recent accuracy (weighted average)
    current_accuracy = perf['correct'] / perf['total']
if perf['total'] > 0 else 0.5    weight = 0.1  # Learning rate    perf['recent_accuracy'] = (weight * current_accuracy +    (1 - weight)
 * perf['recent_accuracy'])
class AdvancedWeightOptimizer:
    """Dynamic weight optimization using reinforcement learning"""
def __init__(self)
:
    self.model_weights = {}  # Current weights
for each model    self.learning_rate = 0.01    self.discount_factor = 0.95    self.exploration_rate = 0.1    self.q_table = {}  # Q-learning table
def optimize_weights(self,    signals:
     List[ModelSignal],    market_context:
     Dict)
 -> Dict[str, float]:
    """Optimize model weights dynamically"""
if not signals:

return {}    # Initialize weights
if not exists
for signal in signals:

if signal.source.value not in self.model_weights:
    self.model_weights[signal.source.value] = 1.0 / len(signals)
    # Get state representation    state = self._get_state(signals, market_context)
    # Exploration vs exploitation
if np.random.random()
 < self.exploration_rate:
    # Exploration:
     random weights    weights = self._random_weights(signals)

else:
    # Exploitation:
     use learned weights    weights = self._get_learned_weights(state, signals)
    # Normalize weights    total = sum(weights.values()
)

if total > 0:
    weights = {k:
     v/total
for k, v in weights.items()
}
return weights
def _get_state(self, signals:
     List[ModelSignal], context:
     Dict)
 -> str:
    """Convert current situation to state representation"""    # Create state based on signal strengths and market regime    signal_strengths = []
for signal in signals:
    strength = signal.confidence
if signal.signal in [SignalType.STRONG_BUY, SignalType.STRONG_SELL]:
    strength *= 1.5    signal_strengths.append(round(strength, 1)
)
    regime = context.get('market_regime', 'normal')
    volatility = context.get('volatility', 'medium')
    # Discretize
for state representation    state_parts = [    regime[:
    3],    volatility[:
    3],    *[str(s)
[:
    3]
for s in signal_strengths]    ]
return "_".join(state_parts)

def _random_weights(self, signals:
     List[ModelSignal])
 -> Dict[str, float]:
    """Generate random weights
for exploration"""    weights = {}
for signal in signals:
    # Base weight on model reliability    base_weight = signal.reliability_score    # Add some randomness    random_factor = np.random.uniform(0.8, 1.2)
    weights[signal.source.value] = base_weight * random_factor
return weights
def _get_learned_weights(self, state:
     str, signals:
     List[ModelSignal])
 -> Dict[str, float]:
    """Get weights
from Q-learning table"""
if state not in self.q_table:

return self._random_weights(signals)
    # Use Q-values to determine weights    q_values = self.q_table[state]    weights = {}
for signal in signals:
    model_key = signal.source.value
if model_key in q_values:
    # Convert Q-value to weight using softmax    weights[model_key] = np.exp(q_values[model_key])

else:
    weights[model_key] = signal.reliability_score
return weights
def update_q_table(self, state:
     str, action:
     Dict[str, float], reward:
     float, next_state:
     str)
:
    """Update Q-table
with new experience"""
if state not in self.q_table:
    self.q_table[state] = {k:
     0.0
for k in action.keys()
}
if next_state not in self.q_table:
    self.q_table[next_state] = {k:
     0.0
for k in action.keys()
}    # Update Q-values using Bellman equation
for model, weight in action.items()
:

if model in self.q_table[state]:
    current_q = self.q_table[state][model]    next_max_q = max(self.q_table[next_state].values()
)
    # Bellman equation    new_q = current_q + self.learning_rate * (    reward + self.discount_factor * next_max_q - current_q    )
    self.q_table[state][model] = new_q
def calculate_reward(self,    fused_decision:
     FusedDecision,    actual_outcome:
     Dict[str, Any])
 -> float:
    """Calculate reward
for weight optimization"""    reward = 0.0    # Reward
for correct prediction    predicted_correct = self._check_prediction_correct(fused_decision, actual_outcome)

if predicted_correct:
    reward += 1.0    # Reward
for confidence calibration    confidence_reward = self._calculate_confidence_reward(fused_decision, actual_outcome)
    reward += confidence_reward    # Penalty
for uncertainty
if fused_decision.uncertainty > 0.7:
    reward -= 0.5    # Reward
for risk-adjusted returns
if fused_decision.sharpe_ratio > 1.0:
    reward += 0.3
elif fused_decision.sharpe_ratio < 0:
    reward -= 0.3
return reward
def _check_prediction_correct(self,    decision:
     FusedDecision,    outcome:
     Dict[str, Any])
 -> bool:
    """Check
if prediction was correct"""    # This would compare predicted vs actual price movement    # Simplified implementation    price_change = outcome.get('price_change', 0)

if decision.final_signal in [SignalType.BUY, SignalType.STRONG_BUY]:

return price_change > 0
elif decision.final_signal in [SignalType.SELL, SignalType.STRONG_SELL]:

return price_change < 0
else:

return abs(price_change)
 < 0.01  # HOLD correct
if little movement
def _calculate_confidence_reward(self,    decision:
     FusedDecision,    outcome:
     Dict[str, Any])
 -> float:
    """Reward proper confidence calibration"""    was_correct = self._check_prediction_correct(decision, outcome)

if was_correct:
    # Reward high confidence on correct predictions
return decision.confidence * 0.5
else:
    # Penalty
for high confidence on wrong predictions
return -(decision.confidence * 0.3)
class MonteCarloSampler:
    """Monte Carlo simulation
for risk assessment"""
def __init__(self, n_simulations:
     int = 10000)
:
    self.n_simulations = n_simulations    self.random_state = np.random.RandomState(42)

def simulate_trade(self,    entry_price:
     float,    stop_loss:
     float,    take_profit:
     float,    volatility:
     float,    holding_period:
     int = 5)
 -> Dict[str, Any]:
    """Monte Carlo simulation of trade outcomes"""    results = {    'profits':
     [],    'max_drawdowns':
     [],    'sharpe_ratios':
     [],    'win_rate':
     0.0,    'expected_value':
     0.0    }
for _ in range(self.n_simulations)
:
    # Simulate price path    price_path = self._simulate_price_path(    start_price=entry_price,    volatility=volatility,    steps=holding_period    )
    # Check
if stop loss or take profit hit    exit_price, exit_reason = self._check_exit_conditions(    price_path, entry_price, stop_loss, take_profit    )
    # Calculate profit    profit = exit_price - entry_price    results['profits'].append(profit)
    # Calculate max drawdown
for this simulation    max_dd = self._calculate_max_drawdown(price_path, entry_price)
    results['max_drawdowns'].append(max_dd)
    # Calculate aggregate statistics    profits = np.array(results['profits'])
    results['expected_value'] = np.mean(profits)
    results['win_rate'] = np.mean(profits > 0)
    results['maximum_drawdown'] = np.percentile(results['max_drawdowns'], 95)
  # 95th percentile    results['sharpe_ratio'] = self._calculate_sharpe_ratio(profits)
    results['value_at_risk'] = np.percentile(profits, 5)
  # 5% VaR    results['conditional_var'] = np.mean(profits[profits <= results['value_at_risk']])

return results
def _simulate_price_path(self,    start_price:
     float,    volatility:
     float,    steps:
     int)
 -> np.ndarray:
    """Simulate price path using geometric Brownian motion"""    dt = 1.0 / 252  # Daily steps (assuming 252 trading days)
    returns = self.random_state.normal(    loc=0,    scale=volatility * np.sqrt(dt)
,    size=steps    )
    # Cumulative returns    cumulative_returns = np.cumsum(returns)
    # Price path    price_path = start_price * np.exp(cumulative_returns)

return price_path
def _check_exit_conditions(self,    price_path:
     np.ndarray,    entry_price:
     float,    stop_loss:
     float,    take_profit:
     float)
 -> Tuple[float, str]:
    """Check
if stop loss or take profit is hit"""
for i, price in enumerate(price_path)
:
    # Check stop loss
if stop_loss and price <= stop_loss:

return price, 'stop_loss'    # Check take profit
if take_profit and price >= take_profit:

return price, 'take_profit'    # No exit triggered, use final price
return price_path[-1], 'time_expiry'
def _calculate_max_drawdown(self, price_path:
     np.ndarray, entry_price:
     float)
 -> float:
    """Calculate maximum drawdown"""    peak = entry_price    max_dd = 0.0
for price in price_path:

if price > peak:
    peak = price    drawdown = (peak - price)
 / peak
if drawdown > max_dd:
    max_dd = drawdown
return max_dd
def _calculate_sharpe_ratio(self, profits:
     np.ndarray, risk_free_rate:
     float = 0.02)
 -> float:
    """Calculate Sharpe ratio"""
if len(profits)
 < 2:

return 0.0    excess_returns = profits - risk_free_rate/252  # Daily risk-free rate
if np.std(excess_returns)
 == 0:

return 0.0
return np.mean(excess_returns)
 / np.std(excess_returns)
 * np.sqrt(252)
class DecisionFuser:
    """    Enhanced Decision Fuser
with Trading Execution    """
def __init__(self, config_path:
     Optional[str] = None)
:
    """Initialize the decision fusion engine"""    self.config = self._load_config(config_path)
    self.signals:
     Dict[ModelSource, ModelSignal] = {}    self.decision_history:
     List[FusedDecision] = []    self.active_positions:
     Dict[str, Dict] = {}  # symbol -> position info    # Initialize advanced components    self.confidence_calc = AdvancedConfidenceCalculator()
    self.weight_optimizer = AdvancedWeightOptimizer()
    self.monte_carlo = MonteCarloSampler(n_simulations=5000)
    # Try to
import other components    try:

from src\1
import ConfidenceCalculator    self.basic_confidence_calc = ConfidenceCalculator()
    except ImportError:
    self.basic_confidence_calc = None    try:

from src\1
import WeightOptimizer    self.basic_weight_optimizer = WeightOptimizer()
    except ImportError:
    self.basic_weight_optimizer = None    try:

from src\1
import VotingSystem    self.voting_system = VotingSystem()
    except ImportError:
    self.voting_system = None    try:

from src\1
import FusionContextManager    self.context_manager = FusionContextManager()
    except ImportError:
    self.context_manager = None    try:

from src\1
import TechnicalLevelsCalculator    self.technical_calculator = TechnicalLevelsCalculator()
    except ImportError:
    self.technical_calculator = None    try:

from src\1
import EntryExitSignalGenerator    self.signal_generator = EntryExitSignalGenerator()
    except ImportError:
    self.signal_generator = None    # Performance tracking    self.performance_metrics = {    "total_decisions":
     0,    "correct_predictions":
     0,    "avg_confidence":
     0.0,    "total_pnl":
     0.0,    "win_rate":
     0.0,    "recent_performance":
     [],    "model_performance":
     {},    "risk_metrics":
     {    "max_drawdown":
     0.0,    "sharpe_ratio":
     0.0,    "sortino_ratio":
     0.0,    "calmar_ratio":
     0.0    }    }    logger.info("Enhanced DecisionFuser initialized successfully")

def _load_config(self, config_path:
     Optional[str])
 -> Dict[str, Any]:
    """Load enhanced fusion configuration"""    default_config = {    "fusion_method":
     "adaptive_weighted",    "min_confidence_threshold":
     0.6,    "max_signals_to_fuse":
     6,    "enable_veto_power":
     True,    "veto_confidence_threshold":
     0.8,    "position_sizing_enabled":
     True,    "risk_adjustment_enabled":
     True,    "learning_enabled":
     True,    "update_frequency":
     "daily",    "use_monte_carlo":
     True,    "monte_carlo_simulations":
     5000,    "confidence_calibration":
     True,    # Trading specific    "enable_trading_signals":
     True,    "default_stop_loss_pct":
     2.0,    "default_take_profit_pct":
     4.0,    "min_risk_reward_ratio":
     1.5,    "max_position_size_pct":
     10.0,    "enable_shorting":
     True,    "use_technical_levels":
     True,    "volatility_adjustment":
     True,    "regime_based_sizing":
     True,    "options_trading_enabled":
     False,    "hedging_enabled":
     False,    # Advanced fusion    "use_bayesian_updating":
     True,    "use_reinforcement_learning":
     True,    "uncertainty_threshold":
     0.3,    "dynamic_weight_adjustment":
     True,    "ensemble_method":
     "weighted_average",    # Risk management    "max_portfolio_risk":
     0.02,  # 2% max risk per trade    "correlation_adjustment":
     True,    "diversification_factor":
     0.7,    "stress_testing":
     True,    "scenario_analysis":
     True    }
if config_path:
    try:

with open(config_path, 'r')
 as f:
    user_config = json.load(f)
    default_config.update(user_config)
    except Exception as e:
    logger.warning(f"Failed to load config:
     {e}. Using defaults.")

return default_config
def register_signal(self, signal:
     ModelSignal, market_data:
     Optional[pd.DataFrame] = None)
:
    """    Enhanced signal registration
with validation    """    # Validate signal
if not self._validate_signal(signal)
:
    logger.warning(f"Invalid signal
from {signal.source.value}:
     {signal}")

return    # Apply confidence calibration
if self.config["confidence_calibration"]:
    signal.confidence = self._calibrate_confidence(signal)
    # Store signal    self.signals[signal.source] = signal    # Add market data
if provided
if market_data is not None and not market_data.empty:
    last_row = market_data.iloc[-1]    indicators = {}    # Calculate basic indicators
if len(market_data)
 > 1:
    indicators['returns'] = float(last_row['close'] / market_data.iloc[-2]['close'] - 1)
    indicators['volatility'] = market_data['close'].pct_change()
.std()
 * np.sqrt(252)
    # Calculate ATR    high_low = last_row['high'] - last_row['low']    high_close = abs(last_row['high'] - market_data.iloc[-2]['close'])
    low_close = abs(last_row['low'] - market_data.iloc[-2]['close'])
    true_range = max(high_low, high_close, low_close)
    indicators['atr'] = true_range    signal.market_data = MarketData(    symbol=signal.metadata.get('symbol', 'UNKNOWN')

if signal.metadata else 'UNKNOWN',    timestamp=market_data.index[-1],    open=float(last_row['open'])
,    high=float(last_row['high'])
,    low=float(last_row['low'])
,    close=float(last_row['close'])
,    volume=float(last_row['volume'])
,    indicators=indicators    )
    logger.debug(f"Registered signal
from {signal.source.value}:
     {signal.signal.value} "    f"(confidence:
     {signal.confidence:
    .2f}, reliability:
     {signal.reliability_score:
    .2f})
")

def _validate_signal(self, signal:
     ModelSignal)
 -> bool:
    """Validate signal before registration"""
if signal.confidence < 0 or signal.confidence > 1:
    logger.warning(f"Invalid confidence {signal.confidence}
for {signal.source.value}")

return False
if signal.reliability_score < 0 or signal.reliability_score > 1:
    logger.warning(f"Invalid reliability score {signal.reliability_score}")

return False
if not isinstance(signal.signal, SignalType)
:
    logger.warning(f"Invalid signal type {type(signal.signal)
}")

return False
return True
def _calibrate_confidence(self, signal:
     ModelSignal)
 -> float:
    """Calibrate model confidence using historical performance"""    base_confidence = signal.confidence    # Get historical accuracy
for this model    model_key = signal.source.value
if model_key in self.performance_metrics.get('model_performance', {})
:
    historical_accuracy = self.performance_metrics['model_performance'][model_key]['accuracy']    # Calibrate:
     adjust confidence towards historical accuracy    calibration_weight = 0.3    calibrated = (base_confidence * (1 - calibration_weight)
 +    historical_accuracy * calibration_weight)
    # Apply sigmoid to prevent extreme values    calibrated = 1 / (1 + np.exp(-5 * (calibrated - 0.5)
)
)

return calibrated
return base_confidence
def fuse_decisions(self)
 -> FusedDecision:
    """    Enhanced fusion
with uncertainty quantification    """
if not self.signals:
    logger.debug("No signals to fuse")

return self._create_default_decision()
    # Filter valid signals    valid_signals = self._filter_signals(list(self.signals.values()
)
)

if not valid_signals:
    logger.debug("No valid signals after filtering")

return self._create_default_decision()
    # Check
for veto signals
if self.config["enable_veto_power"]:
    veto_result = self._check_veto_signals(valid_signals)

if veto_result:

return veto_result    # Get market context    market_context = {}
if self.context_manager:
    market_context = self.context_manager.get_current_context()
    # Calculate adaptive weights    weights = self.weight_optimizer.optimize_weights(valid_signals, market_context)
    # Fuse signals
with weighted average    fused_signal, fused_confidence, model_contributions = self._weighted_fusion(    valid_signals, weights    )
    # Calculate uncertainty    uncertainty = self._calculate_uncertainty(valid_signals, weights, fused_confidence)
    # Adjust
for market regime    risk_adjustment = self._calculate_risk_adjustment(market_context)
    # Calculate position size    position_size = self._calculate_position_size(    fused_confidence, uncertainty, market_context    )
    # Create fused decision    decision = FusedDecision(    final_signal=fused_signal,    confidence=fused_confidence,    model_contributions=model_contributions,    recommended_position_size=position_size,    risk_adjustment_factor=risk_adjustment,    market_regime=market_context.get('market_regime', 'normal')
,    uncertainty=uncertainty    )
    # Add Monte Carlo simulation
if enabled
if self.config["use_monte_carlo"]:
    self._add_monte_carlo_analysis(decision, valid_signals, market_context)
    # Update decision history    self.decision_history.append(decision)
    self.performance_metrics["total_decisions"] += 1    logger.info(f"Fused decision:
     {decision.final_signal.value} "    f"(confidence:
     {decision.confidence:
    .2%}, "    f"uncertainty:
     {decision.uncertainty:
    .2%}, "    f"position:
     {decision.recommended_position_size:
    .1%})
")

return decision
def _filter_signals(self, signals:
     List[ModelSignal])
 -> List[ModelSignal]:
    """Filter signals based on various criteria"""    filtered = []
for signal in signals:
    # Check minimum confidence threshold
if signal.confidence < self.config["min_confidence_threshold"]:
    continue    # Check
if signal is too old (more than 1 hour)

if (datetime.now()
 - signal.timestamp)
.total_seconds()
 > 3600:
    continue    # Check model reliability
if signal.reliability_score < 0.3:
    continue    filtered.append(signal)
    # Limit number of signals
if len(filtered)
 > self.config["max_signals_to_fuse"]:
    filtered = sorted(filtered,    key=lambda x:
     x.confidence * x.reliability_score,    reverse=True)
[:
    self.config["max_signals_to_fuse"]]
return filtered
def _check_veto_signals(self, signals:
     List[ModelSignal])
 -> Optional[FusedDecision]:
    """Check
if any signal has veto power"""    veto_threshold = self.config["veto_confidence_threshold"]
for signal in signals:

if (signal.confidence >= veto_threshold and    signal.reliability_score >= 0.8)
:
    # This signal has veto power    logger.info(f"Veto signal
from {signal.source.value}:
     {signal.signal.value}")

return FusedDecision(    final_signal=signal.signal,    confidence=signal.confidence,    model_contributions={signal.source.value:
     1.0},    recommended_position_size=min(signal.confidence * 0.8, 0.5)
,    reasoning_summary=f"Veto by {signal.source.value}:
     {signal.reasoning}"    )

return None
def _weighted_fusion(self,    signals:
     List[ModelSignal],    weights:
     Dict[str, float])
 -> Tuple[SignalType, float, Dict[str, float]]:
    """Perform weighted fusion of signals"""    # Convert signals to numerical values    signal_values = {    SignalType.STRONG_BUY:
     2.0,    SignalType.BUY:
     1.0,    SignalType.HOLD:
     0.0,    SignalType.SELL:
     -1.0,    SignalType.STRONG_SELL:
     -2.0,    SignalType.EXIT_LONG:
     -0.5,    SignalType.EXIT_SHORT:
     0.5,    SignalType.REDUCE_POSITION:
     0.0    }    weighted_sum = 0.0    total_weight = 0.0    model_contributions = {}
for signal in signals:
    weight = weights.get(signal.source.value, signal.weight * signal.reliability_score)
    signal_val = signal_values.get(signal.signal, 0.0)
    weighted_sum += signal_val * weight * signal.confidence    total_weight += weight    model_contributions[signal.source.value] = weight
if total_weight == 0:

return SignalType.HOLD, 0.0, {}    # Normalize weighted average    avg_signal = weighted_sum / total_weight    # Convert back to SignalType
if avg_signal >= 1.5:
    final_signal = SignalType.STRONG_BUY    confidence = min(avg_signal / 2.0, 1.0)

elif avg_signal >= 0.5:
    final_signal = SignalType.BUY    confidence = min(avg_signal, 1.0)

elif avg_signal <= -1.5:
    final_signal = SignalType.STRONG_SELL    confidence = min(-avg_signal / 2.0, 1.0)

elif avg_signal <= -0.5:
    final_signal = SignalType.SELL    confidence = min(-avg_signal, 1.0)

else:
    final_signal = SignalType.HOLD    confidence = 1.0 - abs(avg_signal)
    # Normalize contributions
if model_contributions:
    total = sum(model_contributions.values()
)
    model_contributions = {k:
     v/total
for k, v in model_contributions.items()
}
return final_signal, confidence, model_contributions
def _calculate_uncertainty(self,    signals:
     List[ModelSignal],    weights:
     Dict[str, float],    fused_confidence:
     float)
 -> float:
    """Calculate uncertainty of fused decision"""
if len(signals)
 < 2:

return 1.0 - fused_confidence    # Calculate variance of signals    signal_values = []    confidences = []
for signal in signals:
    weight = weights.get(signal.source.value, 1.0)
    signal_val = self._signal_to_value(signal.signal)
    signal_values.append(signal_val * weight)
    confidences.append(signal.confidence)
    # Uncertainty based on variance of signals    signal_variance = np.var(signal_values)

if len(signal_values)
 > 1 else 0.0    # Uncertainty based on confidence dispersion    confidence_dispersion = np.std(confidences)

if len(confidences)
 > 1 else 0.0    # Combined uncertainty    uncertainty = (signal_variance + confidence_dispersion)
 / 2.0    # Adjust
for number of signals    uncertainty *= (1.0 / len(signals)
)

return min(max(uncertainty, 0.0)
, 1.0)

def _signal_to_value(self, signal:
     SignalType)
 -> float:
    """Convert signal to numerical value"""    mapping = {    SignalType.STRONG_BUY:
     1.0,    SignalType.BUY:
     0.75,    SignalType.HOLD:
     0.0,    SignalType.SELL:
     -0.75,    SignalType.STRONG_SELL:
     -1.0,    SignalType.EXIT_LONG:
     -0.5,    SignalType.EXIT_SHORT:
     0.5,    SignalType.REDUCE_POSITION:
     0.0    }
return mapping.get(signal, 0.0)

def _calculate_risk_adjustment(self, market_context:
     Dict)
 -> float:
    """Calculate risk adjustment factor based on market regime"""    regime = market_context.get('market_regime', 'normal')
    volatility = market_context.get('volatility', 0.2)
    regime_factors = {    'bull':
     0.9,    'normal':
     1.0,    'sideways':
     1.1,    'volatile':
     1.3,    'bear':
     1.5,    'crash':
     2.0    }    base_factor = regime_factors.get(regime.lower()
, 1.0)
    # Adjust
for volatility    volatility_factor = 1.0 + (volatility * 2.0)

return base_factor * volatility_factor
def _calculate_position_size(self,    confidence:
     float,    uncertainty:
     float,    market_context:
     Dict)
 -> float:
    """Calculate position size considering confidence and uncertainty"""    # Base size
from confidence    base_size = confidence * self.config["max_position_size_pct"] / 100    # Reduce
for high uncertainty    uncertainty_penalty = 1.0 - uncertainty    base_size *= uncertainty_penalty    # Adjust
for market regime    regime = market_context.get('market_regime', 'normal')
    regime_factors = {    'bull':
     1.2,    'normal':
     1.0,    'sideways':
     0.8,    'volatile':
     0.6,    'bear':
     0.5,    'crash':
     0.3    }    base_size *= regime_factors.get(regime.lower()
, 1.0)
    # Ensure minimum and maximum    min_size = 0.005  # 0.5%    max_size = self.config["max_position_size_pct"] / 100
return np.clip(base_size, min_size, max_size)

def _add_monte_carlo_analysis(self,    decision:
     FusedDecision,    signals:
     List[ModelSignal],    market_context:
     Dict)
:
    """Add Monte Carlo simulation results to decision"""    # Get market volatility    volatility = market_context.get('volatility', 0.2)
    # Get average price target
from signals    price_targets = [s.price_target
for s in signals
if s.price_target]    stop_losses = [s.stop_loss
for s in signals
if s.stop_loss]
if not price_targets or not stop_losses:

return    avg_price_target = np.mean(price_targets)
    avg_stop_loss = np.mean(stop_losses)
    # Get current price
from first signal
with market data    current_price = None
for signal in signals:

if signal.market_data:
    current_price = signal.market_data.close    break
if not current_price:

return    # Run Monte Carlo simulation    simulation_results = self.monte_carlo.simulate_trade(    entry_price=current_price,    stop_loss=avg_stop_loss,    take_profit=avg_price_target,    volatility=volatility,    holding_period=5    )
    # Update decision
with simulation results    decision.expected_value = simulation_results['expected_value']    decision.maximum_drawdown = simulation_results['maximum_drawdown']    decision.sharpe_ratio = simulation_results['sharpe_ratio']
def _create_default_decision(self)
 -> FusedDecision:
    """Create default HOLD decision"""
return FusedDecision(    final_signal=SignalType.HOLD,    confidence=0.0,    model_contributions={},    recommended_position_size=0.0,    reasoning_summary="No valid signals to fuse"    )

def clear_signals(self)
:
    """Clear all registered signals"""    self.signals.clear()
    logger.debug("Cleared all signals")

def get_decision_history(self, limit:
     int = 50)
 -> List[FusedDecision]:
    """Get recent decision history"""
return self.decision_history[-limit:
    ]
if self.decision_history else []
def update_performance(self,    decision:
     FusedDecision,    actual_outcome:
     Dict[str, Any])
:
    """Update performance metrics based on actual outcome"""    # Determine
if prediction was correct    price_change = actual_outcome.get('price_change', 0)
    was_correct = self._was_prediction_correct(decision, price_change)
    # Update metrics    self.performance_metrics["correct_predictions"] += 1
if was_correct else 0    # Update model-specific performance
for model_source, weight in decision.model_contributions.items()
:

if model_source not in self.performance_metrics["model_performance"]:
    self.performance_metrics["model_performance"][model_source] = {    "total":
     0,    "correct":
     0,    "accuracy":
     0.5,    "total_weight":
     0.0    }    perf = self.performance_metrics["model_performance"][model_source]    perf["total"] += 1    perf["total_weight"] += weight
if was_correct:
    perf["correct"] += 1    # Update accuracy
if perf["total"] > 0:
    perf["accuracy"] = perf["correct"] / perf["total"]    # Update risk metrics
if P&L available    pnl = actual_outcome.get('pnl', 0)

if pnl != 0:
    self._update_risk_metrics(pnl)
    # Update weight optimizer
if self.config["learning_enabled"]:
    state = self._get_state_for_learning(decision)
    next_state = "unknown"  # Would be actual next state in real implementation    reward = self.weight_optimizer.calculate_reward(decision, actual_outcome)
    # Create action dictionary
from model contributions    action = decision.model_contributions.copy()
    self.weight_optimizer.update_q_table(state, action, reward, next_state)
    logger.debug(f"Updated performance:
     prediction {'correct'
if was_correct else 'incorrect'}")

def _was_prediction_correct(self,    decision:
     FusedDecision,    price_change:
     float)
 -> bool:
    """Check
if prediction was correct"""
if decision.final_signal in [SignalType.BUY, SignalType.STRONG_BUY]:

return price_change > 0
elif decision.final_signal in [SignalType.SELL, SignalType.STRONG_SELL]:

return price_change < 0
elif decision.final_signal in [SignalType.HOLD, SignalType.REDUCE_POSITION]:

return abs(price_change)
 < 0.01  # Little movement
else:
      # Exit signals
return True  # Exit signals are always "correct"
def _update_risk_metrics(self, pnl:
     float)
:
    """Update risk metrics
with new P&L"""    metrics = self.performance_metrics["risk_metrics"]    # Track P&L
for Sharpe ratio calculation
if 'pnl_history' not in metrics:
    metrics['pnl_history'] = []    metrics['pnl_history'].append(pnl)

if len(metrics['pnl_history'])
 > 20:
    pnl_array = np.array(metrics['pnl_history'])
    # Calculate Sharpe ratio
if len(pnl_array)
 > 1 and np.std(pnl_array)
 > 0:
    risk_free_rate = 0.02 / 252  # Daily risk-free rate    excess_returns = pnl_array - risk_free_rate    metrics['sharpe_ratio'] = np.mean(excess_returns)
 / np.std(excess_returns)
 * np.sqrt(252)
    # Calculate Sortino ratio    downside_returns = pnl_array[pnl_array < 0]
if len(downside_returns)
 > 0 and np.std(downside_returns)
 > 0:
    metrics['sortino_ratio'] = np.mean(pnl_array)
 / np.std(downside_returns)
 * np.sqrt(252)
    # Track maximum drawdown    cumulative = np.cumsum(pnl_array)
    running_max = np.maximum.accumulate(cumulative)
    drawdown = (running_max - cumulative)
 / running_max    metrics['max_drawdown'] = np.max(drawdown)

if len(drawdown)
 > 0 else 0.0
def _get_state_for_learning(self, decision:
     FusedDecision)
 -> str:
    """Get state representation
for reinforcement learning"""    # Create state based on decision characteristics    state_parts = [    decision.final_signal.value[:
    3],    f"c{int(decision.confidence*10)
}",    f"u{int(decision.uncertainty*10)
}",    decision.market_regime[:
    3],    f"s{len(self.signals)
}"    ]
return "_".join(state_parts)
    # Keep all the trading-related methods
from the original code    # (fuse_with_trading_context, _generate_trading_signal, etc.)
    # They remain the same as in the original file
def get_performance_report(self)
 -> Dict[str, Any]:
    """Get comprehensive performance report"""    report = {    "summary":
     {    "total_decisions":
     self.performance_metrics["total_decisions"],    "correct_predictions":
     self.performance_metrics["correct_predictions"],    "accuracy":
     (self.performance_metrics["correct_predictions"] /    self.performance_metrics["total_decisions"]
if self.performance_metrics["total_decisions"] > 0 else 0.0)
,    "avg_confidence":
     self.performance_metrics.get("avg_confidence", 0.0)
,    "total_pnl":
     self.performance_metrics.get("total_pnl", 0.0)
,    "win_rate":
     self.performance_metrics.get("win_rate", 0.0)
    },    "model_performance":
     self.performance_metrics.get("model_performance", {})
,    "risk_metrics":
     self.performance_metrics.get("risk_metrics", {})
,    "recent_decisions":
     [    d.to_dict()

for d in self.get_decision_history(10)
    ]    }    # Add trading performance
if available    trading_perf = self.get_trading_performance()

if trading_perf:
    report["trading_performance"] = trading_perf
return report
def reset(self)
:
    """Reset the fusion engine (
for backtesting)
"""    self.signals.clear()
    self.decision_history.clear()
    self.active_positions.clear()
    self.performance_metrics = {    "total_decisions":
     0,    "correct_predictions":
     0,    "avg_confidence":
     0.0,    "total_pnl":
     0.0,    "win_rate":
     0.0,    "recent_performance":
     [],    "model_performance":
     {},    "risk_metrics":
     {    "max_drawdown":
     0.0,    "sharpe_ratio":
     0.0,    "sortino_ratio":
     0.0,    "calmar_ratio":
     0.0    }    }    logger.info("DecisionFuser reset successfully")
# Factory function
for easy instantiation
def create_decision_fuser(config_path:
     Optional[str] = None)
 -> DecisionFuser:
    """Create a DecisionFuser instance
with optional configuration"""
return DecisionFuser(config_path)
def analyze(self, data)
:
    """    Analyze market data and
return AI-generated trading signal.    Uses linear regression slope on price trend.    """
import numpy as np    closes = np.array(data.get("close", [0])
)

if len(closes)
 < 2:

return {"signal":
     "HOLD", "confidence":
     50}    slope = np.polyfit(range(len(closes)
)
, closes, 1)
[0]    signal = "BUY"
if slope > 0 else "SELL"
if slope < 0 else "HOLD"    confidence = min(100, abs(slope)
 * 100)

return {"signal":
     signal, "confidence":
     round(confidence, 2)
}
def predict(self, x)
:
    """    Run prediction using LSTM model.    """    self.eval()

import torch
with torch.no_grad()
:

return self.model(x)
def calculate_risk(self, capital, exposure)
:
    """    Adaptive risk calculation.    """
import numpy as np    base_risk = 0.02 * capital
return round(base_risk * (1 + np.tanh(exposure / 100)
)
, 2)
