# -*- coding: utf-8 -*-
"""
Sharpe DeepSeek Fusion Engine – Confidence Calculator (Part 1)
==============================================================
Computes dynamic AI confidence blending, coherence tracking, and
probabilistic entropy-based uncertainty estimation.
ENHANCED: Expected range integration for probabilistic confidence
UPGRADED: Bayesian sigmoid transformation for true probability
"""

import numpy as np
import torch
import math
from typing import Dict, List, Any, Optional
from datetime import datetime


class ConfidenceCalculator:
    """
    Core engine that calculates adaptive confidence levels and coherence scores
    between DeepSeek, Quantum, and LSTM signals.
    ENHANCED: Now uses expected range for probabilistic confidence
    UPGRADED: Bayesian sigmoid transformation for true probability
    """

    def __init__(self):
        self.version = "CONFIDENCE_CALCULATOR_V5.0_BAYESIAN"
        self.base_confidence = 0.5
        # Sigmoid scaling factor (higher = steeper curve)
        self.sigmoid_scale = 4.0
        print(f"🧠 ConfidenceCalculator initialized | Version: {self.version}")

    # ----------------------------------------------------------------------
    def sigmoid(self, x: float) -> float:
        """
        Sigmoid function to convert raw score to probability [0,1]
        
        Formula: 1 / (1 + e^(-x))
        Maps any real number to probability between 0 and 1
        """
        return 1 / (1 + math.exp(-x))

    # ----------------------------------------------------------------------
    def bayesian_transform(self, raw_score: float, scale: float = None) -> float:
        """
        Convert raw confidence score to true probability using sigmoid
        
        Args:
            raw_score: Raw confidence score (typically 0-1 but can be any real)
            scale: Sigmoid scaling factor (higher = sharper decision boundary)
        
        Returns:
            Probability between 0 and 1
        """
        if scale is None:
            scale = self.sigmoid_scale
        
        # Center around 0.5 and scale
        centered = (raw_score - 0.5) * scale
        probability = self.sigmoid(centered)
        
        return round(float(probability), 4)

    # ----------------------------------------------------------------------
    def calculate_confidence(self, signals: List[Dict[str, Any]]) -> float:
        """
        Combine multiple AI signals into a unified confidence score.
        Uses Bayesian aggregation and variance normalization.
        Now applies sigmoid transformation for true probability.
        """
        if not signals or len(signals) == 0:
            return 0.0

        conf_values = np.array([max(0.0, min(1.0, s.get("confidence", 0.0))) for s in signals])
        weights = np.array([1.0 for _ in conf_values])  # equal prior weights

        weighted_mean = np.average(conf_values, weights=weights)
        variance = np.var(conf_values)

        # Penalize high variance (disagreement)
        adjusted_conf = weighted_mean * (1.0 - variance)
        
        # 🔥 Bayesian transform: convert to true probability
        probability = self.bayesian_transform(adjusted_conf)
        
        return round(float(np.clip(probability, 0.0, 1.0)), 4)

    # ----------------------------------------------------------------------
    def calculate_probabilistic_confidence(self, 
                                          edge: float,
                                          expected_move: Optional[float] = None,
                                          spot: Optional[float] = None,
                                          volatility: float = 0.15,
                                          volume_trend: float = 1.0,
                                          technical_score: float = 0.5,
                                          regime_multiplier: float = 1.0) -> float:
        """
        Calculate confidence score using probabilistic factors including expected range
        Now applies sigmoid transformation for true probability.
        
        Args:
            edge: Raw edge from scan engine (0-1)
            expected_move: Expected price move in absolute terms
            spot: Current spot price
            volatility: Current volatility
            volume_trend: Volume trend multiplier
            technical_score: Technical analysis score (0-1)
            regime_multiplier: Market regime multiplier
        
        Returns:
            Probability between 0 and 1
        """
        try:
            confidence = self.base_confidence
            
            # 1️⃣ Edge contribution (40% weight)
            edge_factor = min(edge * 1.5, 1.0)  # Scale edge
            confidence += edge_factor * 0.4
            
            # 2️⃣ Expected range contribution (30% weight)
            if expected_move and spot and spot > 0:
                # Higher confidence when expected move is significant
                move_percent = expected_move / spot
                if move_percent > 0.005:  # >0.5% move
                    range_factor = min(move_percent * 40, 1.0)  # Scale
                    confidence += range_factor * 0.3
                    # print(f"   [CONF] Range factor: {range_factor:.3f} ({move_percent:.2%} move)")
            
            # 3️⃣ Technical confluence (20% weight)
            confidence += technical_score * 0.2
            
            # 4️⃣ Volume confirmation (10% weight)
            volume_factor = min(volume_trend * 0.5, 0.5)  # Max 0.5 from volume
            confidence += volume_factor * 0.1
            
            # Apply regime multiplier
            confidence *= regime_multiplier
            
            # Ensure raw confidence stays within reasonable bounds before transform
            confidence = max(0.1, min(confidence, 0.95))
            
            # 🔥 Bayesian transform: convert to true probability
            probability = self.bayesian_transform(confidence)
            
            return round(float(probability), 4)
            
        except Exception as e:
            print(f"⚠️ Probabilistic confidence error: {e}")
            return self.bayesian_transform(edge)

    # ----------------------------------------------------------------------
    def calculate_entropy(self, signals: List[Dict[str, Any]]) -> float:
        """
        Shannon entropy to quantify model disagreement / uncertainty.
        """
        if not signals or len(signals) == 0:
            return 0.0

        probs = np.array([s.get("confidence", 0.5) for s in signals])
        probs = np.clip(probs, 1e-9, 1.0)
        probs /= np.sum(probs)
        entropy = -np.sum(probs * np.log(probs)) / np.log(len(probs))
        return round(float(entropy), 4)

    # ----------------------------------------------------------------------
    def bayesian_confidence_update(self, prior: float, likelihood: float, evidence: float) -> float:
        """
        Bayesian confidence update rule:
        posterior = (likelihood * prior) / evidence
        Now applies sigmoid transformation.
        """
        if evidence <= 0:
            evidence = 1e-6
        posterior = (likelihood * prior) / evidence
        posterior = np.clip(posterior, 0.0, 1.0)
        
        # 🔥 Bayesian transform
        probability = self.bayesian_transform(posterior)
        
        return round(float(probability), 4)

    # ----------------------------------------------------------------------
    def weighted_blend(self, base_conf: float, new_conf: float, alpha: float = 0.7) -> float:
        """
        Smooth blending between two confidence sources.
        Applies sigmoid transformation to final blend.
        """
        blend = alpha * base_conf + (1 - alpha) * new_conf
        
        # 🔥 Bayesian transform
        probability = self.bayesian_transform(blend)
        
        return round(float(probability), 4)
    
    # ----------------------------------------------------------------------
    def calculate_coherence(self, signals: List[Dict[str, Any]]) -> float:
        """
        Calculate coherence between AI models based on signal direction alignment.
        High coherence => models agree on direction (BUY/SELL), low => disagreement.
        """
        if not signals or len(signals) < 2:
            return 1.0

        # Encode BUY=1, SELL=-1, HOLD=0
        mapping = {"BUY": 1, "SELL": -1, "HOLD": 0}
        directions = [mapping.get(s.get("signal", "HOLD"), 0) for s in signals]
        mean_dir = np.mean(directions)
        variance = np.var(directions)

        # coherence = 1 - variance normalized
        coherence = 1 - min(1.0, variance)
        return round(float(np.clip(coherence, 0.0, 1.0)), 4)

    # ----------------------------------------------------------------------
    def reinforcement_confidence(self, signals: List[Dict[str, Any]]) -> float:
        """
        Reinforcement-style confidence update based on time stability and coherence.
        Now applies sigmoid transformation.
        """
        if not signals or len(signals) == 0:
            return 0.0

        coherence = self.calculate_coherence(signals)
        entropy = self.calculate_entropy(signals)
        avg_conf = np.mean([s.get("confidence", 0.0) for s in signals])

        reinforcement = (avg_conf * 0.6) + (coherence * 0.3) - (entropy * 0.2)
        reinforcement = np.clip(reinforcement, 0.0, 1.0)
        
        # 🔥 Bayesian transform
        probability = self.bayesian_transform(reinforcement)
        
        return round(float(probability), 4)

    # ----------------------------------------------------------------------
    def normalize_confidences(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalize all confidence values to [0, 1] range.
        """
        if not signals:
            return []

        vals = np.array([s.get("confidence", 0.5) for s in signals])
        min_v, max_v = vals.min(), vals.max()
        if max_v - min_v == 0:
            return signals

        for s in signals:
            s["confidence"] = float((s["confidence"] - min_v) / (max_v - min_v))
        return signals

    # ----------------------------------------------------------------------
    def debug_report(self, signals: List[Dict[str, Any]]) -> None:
        """Diagnostic console report."""
        if not signals:
            print("⚠️  No signals to report.")
            return

        entropy = self.calculate_entropy(signals)
        coherence = self.calculate_coherence(signals)
        avg_conf = np.mean([s["confidence"] for s in signals])
        
        # Get probability version of average confidence
        prob_avg = self.bayesian_transform(avg_conf)

        print("\n🧩 ConfidenceCalculator Debug Report")
        print(f"   → Raw Avg Confidence : {avg_conf:.4f}")
        print(f"   → Probabilistic Avg   : {prob_avg:.4f}")
        print(f"   → Coherence           : {coherence:.4f}")
        print(f"   → Entropy             : {entropy:.4f}")
        print(f"   → Sigmoid Scale       : {self.sigmoid_scale}")

    # ----------------------------------------------------------------------
    def get_parameters(self) -> Dict[str, Any]:
        """Get calculator parameters"""
        return {
            "version": self.version,
            "base_confidence": self.base_confidence,
            "sigmoid_scale": self.sigmoid_scale,
            "weights": {
                "edge": 0.4,
                "range": 0.3,
                "technical": 0.2,
                "volume": 0.1
            }
        }

# ------------------------------------------------------------------------------------------
if __name__ == "__main__":
    calc = ConfidenceCalculator()
    test_signals = [
        {"signal": "BUY", "confidence": 0.82},
        {"signal": "SELL", "confidence": 0.64},
        {"signal": "HOLD", "confidence": 0.54},
    ]
    
    print("\n🔬 TESTING BAYESIAN CONFIDENCE CALCULATOR")
    print("="*50)
    
    # Test sigmoid function
    print(f"\n📈 Sigmoid Test:")
    for x in [-3, -1, 0, 1, 3]:
        print(f"   sigmoid({x:2d}) = {calc.sigmoid(x):.4f}")
    
    # Test probabilistic confidence
    print(f"\n🎯 Probabilistic Confidence Test:")
    prob_conf = calc.calculate_probabilistic_confidence(
        edge=0.45,
        expected_move=125.5,
        spot=25728.70,
        volume_trend=1.2,
        technical_score=0.6
    )
    print(f"   Edge: 0.45")
    print(f"   Expected Move: 125.5")
    print(f"   Raw Confidence: 0.5 + contributions")
    print(f"   → Probability: {prob_conf}")
    
    # Test Bayesian update
    print(f"\n🔄 Bayesian Update Test:")
    posterior = calc.bayesian_confidence_update(0.6, 0.8, 0.9)
    print(f"   Prior: 0.6, Likelihood: 0.8, Evidence: 0.9")
    print(f"   → Posterior Probability: {posterior}")
    
    # Test weighted blend
    print(f"\n🔄 Weighted Blend Test:")
    blend = calc.weighted_blend(0.7, 0.5, alpha=0.6)
    print(f"   Base: 0.7, New: 0.5, Alpha: 0.6")
    print(f"   → Blend Probability: {blend}")
    
    # Test calculate_confidence
    print(f"\n📊 Multi-Signal Confidence Test:")
    multi_conf = calc.calculate_confidence(test_signals)
    print(f"   Signals: {test_signals}")
    print(f"   → Probability: {multi_conf}")
    
    # Test reinforcement confidence
    print(f"\n🧠 Reinforcement Confidence Test:")
    reinforce = calc.reinforcement_confidence(test_signals)
    print(f"   → Reinforcement Probability: {reinforce}")
    
    # Debug report
    calc.debug_report(test_signals)
    
    print("\n" + "="*50)
    print("✅ ConfidenceCalculator Bayesian self-test complete.")
    print(f"   Version: {calc.version}")