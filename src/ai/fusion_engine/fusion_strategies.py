import torch
import torch.nn as nn
import torch.optim as optim
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
"""
Fusion Strategies
Multiple logic methods for combining model signals
"""
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class FusionStrategy(Enum):
    WEIGHTED_AVERAGE = "weighted_average"
    MAJORITY_VOTING = "majority_voting"
    ADAPTIVE_WEIGHTED = "adaptive_weighted"
    BAYESIAN = "bayesian"
    HIERARCHICAL = "hierarchical"
    STACKING = "stacking"
    VETO_POWER = "veto_power"

class FusionStrategies:
    """Multiple fusion strategies for combining model signals"""
    
    def __init__(self):
        self.strategy_history: List[Dict] = []
        logger.info("FusionStrategies initialized")
    
    def weighted_average(self, 
                        signals: Dict[str, Any], 
                        weights: Dict[str, float]) -> Dict[str, Any]:
        """Weighted average fusion"""
        if not signals:
            return self._create_empty_result()
        
        signal_values = []
        weighted_values = []
        contributions = {}
        
        for model_id, signal in signals.items():
            weight = weights.get(model_id, 0.1)
            
            signal_value = self._signal_to_numeric(signal.signal)
            weighted_value = signal_value * signal.confidence * weight
            
            signal_values.append(signal_value)
            weighted_values.append(weighted_value)
            contributions[model_id] = weight * signal.confidence
        
        total_weight = sum(contributions.values())
        if total_weight > 0:
            contributions = {k: v/total_weight for k, v in contributions.items()}
            final_value = sum(weighted_values) / total_weight
        else:
            final_value = np.mean(signal_values) if signal_values else 0
        
        final_signal = self._numeric_to_signal(final_value)
        avg_confidence = np.mean([s.confidence for s in signals.values()])
        
        result = {
            "signal": final_signal.value,
            "confidence": float(avg_confidence),
            "contributions": contributions,
            "method": "weighted_average",
            "weights_used": weights,
            "numeric_value": float(final_value)
        }
        
        self._record_strategy_use("weighted_average", result)
        return result
    
    def majority_voting(self, signals: Dict[str, Any]) -> Dict[str, Any]:
        """Majority voting fusion"""
        if not signals:
            return self._create_empty_result()
        
        from src\1 import VoteType, ModelVote
        
        votes = []
        for model_id, signal in signals.items():
            vote_type = self._signal_to_vote_type(signal.signal)
            votes.append(ModelVote(
                model_id=model_id,
                vote=vote_type,
                confidence=signal.confidence
            ))
        
        from src\1 import VotingSystem
        voting_system = VotingSystem()
        result = voting_system.collect_votes(votes)
        
        result["method"] = "majority_voting"
        self._record_strategy_use("majority_voting", result)
        
        return result
    
    def adaptive_weighted(self, 
                         signals: Dict[str, Any], 
                         context: Dict[str, Any]) -> Dict[str, Any]:
        """Adaptive weighted fusion based on context"""
        if not signals:
            return self._create_empty_result()
        
        base_weights = self._calculate_base_weights(signals)
        context_weights = self._adjust_weights_by_context(base_weights, context)
        
        performance_weights = self._adjust_weights_by_performance(signals)
        
        final_weights = {}
        for model_id in signals.keys():
            context_w = context_weights.get(model_id, 0.1)
            perf_w = performance_weights.get(model_id, 0.1)
            
            final_weights[model_id] = 0.6 * context_w + 0.4 * perf_w
        
        total = sum(final_weights.values())
        if total > 0:
            final_weights = {k: v/total for k, v in final_weights.items()}
        
        return self.weighted_average(signals, final_weights)
    
    def bayesian_fusion(self, signals: Dict[str, Any]) -> Dict[str, Any]:
        """Bayesian fusion incorporating uncertainties"""
        if not signals:
            return self._create_empty_result()
        
        model_likelihoods = {}
        model_priors = {}
        
        for model_id, signal in signals.items():
            confidence = signal.confidence
            
            model_likelihoods[model_id] = confidence
            
            prior = 0.5
            if hasattr(signal, 'metadata') and 'historical_accuracy' in signal.metadata:
                prior = signal.metadata['historical_accuracy']
            
            model_priors[model_id] = prior
        
        posterior_scores = {}
        for model_id, signal in signals.items():
            likelihood = model_likelihoods[model_id]
            prior = model_priors[model_id]
            
            signal_value = self._signal_to_numeric(signal.signal)
            posterior = likelihood * prior
            
            posterior_scores[model_id] = signal_value * posterior
        
        total_posterior = sum(posterior_scores.values())
        if total_posterior == 0:
            return self.weighted_average(signals, {})
        
        contributions = {k: abs(v)/abs(total_posterior) for k, v in posterior_scores.items()}
        final_value = total_posterior / len(signals)
        
        final_signal = self._numeric_to_signal(final_value)
        avg_confidence = np.mean([s.confidence for s in signals.values()])
        
        result = {
            "signal": final_signal.value,
            "confidence": float(avg_confidence),
            "contributions": contributions,
            "method": "bayesian",
            "posterior_scores": {k: float(v) for k, v in posterior_scores.items()},
            "numeric_value": float(final_value)
        }
        
        self._record_strategy_use("bayesian", result)
        return result
    
    def hierarchical_fusion(self, 
                          signals: Dict[str, Any], 
                          context: Dict[str, Any]) -> Dict[str, Any]:
        """Hierarchical fusion for different model types"""
        if not signals:
            return self._create_empty_result()
        
        grouped_signals = self._group_signals_by_type(signals)
        
        level1_results = {}
        for group_name, group_signals in grouped_signals.items():
            if group_signals:
                group_weights = self._calculate_group_weights(group_name, context)
                group_result = self.weighted_average(group_signals, group_weights)
                level1_results[group_name] = group_result
        
        if not level1_results:
            return self.weighted_average(signals, {})
        
        group_weights = {
            'llm_models': 0.35,
            'lstm_models': 0.40,
            'other_models': 0.25
        }
        
        final_signal_scores = {}
        final_contributions = {}
        
        for group_name, group_result in level1_results.items():
            weight = group_weights.get(group_name, 0.2)
            signal_value = self._signal_to_numeric_str(group_result['signal'])
            
            final_signal_scores[group_name] = signal_value * weight * group_result['confidence']
            
            for model_id, contrib in group_result['contributions'].items():
                final_contributions[model_id] = contrib * weight
        
        total_score = sum(final_signal_scores.values())
        if total_score == 0:
            final_value = 0
        else:
            final_value = total_score / sum(group_weights.values())
        
        total_contrib = sum(final_contributions.values())
        if total_contrib > 0:
            final_contributions = {k: v/total_contrib for k, v in final_contributions.items()}
        
        final_signal = self._numeric_to_signal(final_value)
        avg_confidence = np.mean([r['confidence'] for r in level1_results.values()])
        
        result = {
            "signal": final_signal.value,
            "confidence": float(avg_confidence),
            "contributions": final_contributions,
            "method": "hierarchical",
            "group_results": level1_results,
            "group_weights": group_weights,
            "numeric_value": float(final_value)
        }
        
        self._record_strategy_use("hierarchical", result)
        return result
    
    def _calculate_base_weights(self, signals: Dict[str, Any]) -> Dict[str, float]:
        """Calculate base weights for signals"""
        weights = {}
        
        for model_id, signal in signals.items():
            base_weight = 0.2
            
            if 'lstm' in model_id.lower():
                base_weight = 0.25
            elif 'groq' in model_id.lower() or 'llm' in model_id.lower():
                base_weight = 0.30
            elif 'sentiment' in model_id.lower():
                base_weight = 0.15
            elif 'technical' in model_id.lower():
                base_weight = 0.10
            
            weights[model_id] = base_weight
        
        total = sum(weights.values())
        if total > 0:
            weights = {k: v/total for k, v in weights.items()}
        
        return weights
    
    def _adjust_weights_by_context(self, 
                                  weights: Dict[str, float],
                                  context: Dict[str, Any]) -> Dict[str, float]:
        """Adjust weights based on market context"""
        regime = context.get('regime', 'normal')
        volatility = context.get('volatility', 0.2)
        
        adjustments = {}
        
        for model_id, weight in weights.items():
            adjustment = 1.0
            
            if regime == 'bull':
                if 'lstm' in model_id.lower():
                    adjustment *= 1.2
                if 'sentiment' in model_id.lower():
                    adjustment *= 1.1
            
            elif regime == 'bear':
                if 'groq' in model_id.lower():
                    adjustment *= 1.3
                if 'lstm_options' in model_id.lower():
                    adjustment *= 1.2
            
            elif regime == 'volatile':
                if 'groq' in model_id.lower():
                    adjustment *= 1.1
                if 'technical' in model_id.lower():
                    adjustment *= 0.8
            
            if volatility > 0.3:
                if 'lstm' in model_id.lower():
                    adjustment *= 0.9
                if 'sentiment' in model_id.lower():
                    adjustment *= 0.7
            
            adjustments[model_id] = adjustment
        
        adjusted_weights = {}
        for model_id, weight in weights.items():
            adjustment = adjustments.get(model_id, 1.0)
            adjusted_weights[model_id] = weight * adjustment
        
        total = sum(adjusted_weights.values())
        if total > 0:
            adjusted_weights = {k: v/total for k, v in adjusted_weights.items()}
        
        return adjusted_weights
    
    def _adjust_weights_by_performance(self, signals: Dict[str, Any]) -> Dict[str, float]:
        """Adjust weights based on model performance"""
        weights = {}
        
        for model_id, signal in signals.items():
            confidence = signal.confidence
            
            base_weight = 0.2
            
            if hasattr(signal, 'metadata'):
                metadata = signal.metadata
                
                if 'recent_accuracy' in metadata:
                    accuracy = metadata['recent_accuracy']
                    base_weight *= (0.5 + 0.5 * accuracy)
                
                if 'consistency' in metadata:
                    consistency = metadata['consistency']
                    base_weight *= (0.7 + 0.3 * consistency)
            
            base_weight *= confidence
            
            weights[model_id] = base_weight
        
        total = sum(weights.values())
        if total > 0:
            weights = {k: v/total for k, v in weights.items()}
        
        return weights
    
    def _group_signals_by_type(self, signals: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Group signals by model type"""
        groups = {
            'llm_models': {},
            'lstm_models': {},
            'other_models': {}
        }
        
        for model_id, signal in signals.items():
            model_lower = model_id.lower()
            
            if 'groq' in model_lower or 'llm' in model_lower:
                groups['llm_models'][model_id] = signal
            elif 'lstm' in model_lower:
                groups['lstm_models'][model_id] = signal
            else:
                groups['other_models'][model_id] = signal
        
        return {k: v for k, v in groups.items() if v}
    
    def _calculate_group_weights(self, 
                                group_name: str, 
                                context: Dict[str, Any]) -> Dict[str, float]:
        """Calculate weights for models within a group"""
        weights = {}
        
        if group_name == 'llm_models':
            weights = {'groq_llm': 1.0}
        
        elif group_name == 'lstm_models':
            regime = context.get('regime', 'normal')
            
            if regime == 'bull':
                weights = {
                    'lstm_equity': 0.40,
                    'lstm_commodity': 0.30,
                    'lstm_options': 0.20,
                    'adaptive_lstm': 0.10
                }
            elif regime == 'bear':
                weights = {
                    'lstm_equity': 0.25,
                    'lstm_commodity': 0.20,
                    'lstm_options': 0.35,
                    'adaptive_lstm': 0.20
                }
            else:
                weights = {
                    'lstm_equity': 0.30,
                    'lstm_commodity': 0.30,
                    'lstm_options': 0.25,
                    'adaptive_lstm': 0.15
                }
        
        elif group_name == 'other_models':
            weights = {
                'sentiment': 0.40,
                'technical': 0.35,
                'market_regime': 0.25
            }
        
        total = sum(weights.values())
        if total > 0:
            weights = {k: v/total for k, v in weights.items()}
        
        return weights
    
    def _signal_to_numeric(self, signal) -> float:
        """Convert signal to numeric value"""
        from src\1 import SignalType
        
        if isinstance(signal, SignalType):
            signal = signal
        
        signal_map = {
            SignalType.STRONG_BUY: 2.0,
            SignalType.BUY: 1.0,
            SignalType.HOLD: 0.0,
            SignalType.SELL: -1.0,
            SignalType.STRONG_SELL: -2.0
        }
        
        return signal_map.get(signal, 0.0)
    
    def _signal_to_numeric_str(self, signal_str: str) -> float:
        """Convert signal string to numeric value"""
        signal_map = {
            "STRONG_BUY": 2.0,
            "BUY": 1.0,
            "HOLD": 0.0,
            "SELL": -1.0,
            "STRONG_SELL": -2.0
        }
        
        return signal_map.get(signal_str, 0.0)
    
    def _numeric_to_signal(self, value: float):
        """Convert numeric value to signal"""
        from src\1 import SignalType
        
        if value >= 1.5:
            return SignalType.STRONG_BUY
        elif value >= 0.5:
            return SignalType.BUY
        elif value <= -1.5:
            return SignalType.STRONG_SELL
        elif value <= -0.5:
            return SignalType.SELL
        else:
            return SignalType.HOLD
    
    def _signal_to_vote_type(self, signal):
        """Convert signal to vote type"""
        from src\1 import VoteType
        from src\1 import SignalType
        
        if isinstance(signal, SignalType):
            signal = signal
        
        mapping = {
            SignalType.STRONG_BUY: VoteType.STRONG_BUY,
            SignalType.BUY: VoteType.BUY,
            SignalType.HOLD: VoteType.HOLD,
            SignalType.SELL: VoteType.SELL,
            SignalType.STRONG_SELL: VoteType.STRONG_SELL
        }
        
        return mapping.get(signal, VoteType.HOLD)
    
    def _create_empty_result(self) -> Dict[str, Any]:
        """Create empty result"""
        return {
            "signal": "HOLD",
            "confidence": 0.0,
            "contributions": {},
            "method": "empty",
            "reasoning": "No signals available"
        }
    
    def _record_strategy_use(self, strategy: str, result: Dict[str, Any]):
        """Record strategy usage"""
        self.strategy_history.append({
            "strategy": strategy,
            "timestamp": np.datetime64('now').astype(str),
            "result": result
        })
        
        if len(self.strategy_history) > 1000:
            self.strategy_history = self.strategy_history[-500:]
    
    def get_strategy_performance(self) -> Dict[str, Any]:
        """Get performance of different strategies"""
        if not self.strategy_history:
            return {"status": "No strategy history"}
        
        strategy_counts = {}
        strategy_confidences = {}
        
        for record in self.strategy_history:
            strategy = record["strategy"]
            result = record["result"]
            
            if strategy not in strategy_counts:
                strategy_counts[strategy] = 0
                strategy_confidences[strategy] = []
            
            strategy_counts[strategy] += 1
            strategy_confidences[strategy].append(result.get("confidence", 0.0))
        
        performance = {}
        for strategy, count in strategy_counts.items():
            confidences = strategy_confidences[strategy]
            performance[strategy] = {
                "usage_count": count,
                "usage_percentage": count / len(self.strategy_history),
                "avg_confidence": np.mean(confidences) if confidences else 0,
                "std_confidence": np.std(confidences) if confidences else 0
            }
        
        return {
            "total_records": len(self.strategy_history),
            "strategy_performance": performance,
            "most_used_strategy": max(strategy_counts.items(), key=lambda x: x[1])[0] if strategy_counts else None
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
