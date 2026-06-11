# -*- coding: utf-8 -*-
"""
Sharpe DeepSeek Quantum-Groq Integration Module (Next-Gen Edition)
==================================================================
Bridges the Groq LLM architecture with the Quantum AI Core.
Provides hybrid analysis combining large-language intelligence and quantum math.

Version: 3.5
Author: Sharpe DeepSeek Quantum AI Team
"""

import numpy as np
import pandas as pd
import math
import warnings
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any, List, Optional

from src.ai.quantum.quantum_core import QuantumMarketSentiment, QuantumPortfolioOptimizer, QuantumRiskAnalyzer

warnings.filterwarnings("ignore")


# =====================================================================
# DATACLASS FOR HYBRID ANALYSIS RESULT
# =====================================================================
@dataclass
class QuantumGroqResult:
    symbol: str
    sentiment_action: str
    confidence: float
    quantum_signal: float
    groq_summary: str
    optimized_weights: Optional[List[float]]
    sharpe_ratio: float
    entropy: float
    risk_metrics: Dict[str, float]
    timestamp: datetime


# =====================================================================
# MAIN HYBRID ANALYZER
# =====================================================================
class QuantumGroqAnalyzer:
    """
    Integration layer between Groq LLM and Quantum Core.
    Uses Groq's NLP & reasoning ability to interpret market context,
    while Quantum Core handles probabilistic and risk-entropy computation.
    """

    def __init__(self):
        self.sentiment_engine = QuantumMarketSentiment()
        self.portfolio_optimizer = QuantumPortfolioOptimizer()
        self.risk_engine = QuantumRiskAnalyzer()
        self.version = "QUANTUM_GROQ_v3.5"
        print("🧠 Quantum-Groq Analyzer initialized – hybrid mode active.")

    # -----------------------------------------------------------------
    def analyze(self, symbol: str, market_context: Dict[str, Any], groq_summary: str) -> QuantumGroqResult:
        """
        Hybrid quantum-Groq sentiment & optimization pipeline.
        Parameters:
            symbol : str
            market_context : dict containing market features & returns
            groq_summary : str (Groq LLM interpretation of sentiment)
        """

        bullish_prob = float(market_context.get("bullish_prob", 0.5))
        bearish_prob = float(market_context.get("bearish_prob", 0.5))
        returns = np.array(market_context.get("returns", np.random.normal(0.001, 0.02, (5, 100))))

        # Step 1: Quantum Sentiment Analysis
        sentiment = self.sentiment_engine.analyze(bullish_prob, bearish_prob, symbol)

        # Step 2: Quantum Portfolio Optimization
        optimization = self.portfolio_optimizer.optimize(returns)

        # Step 3: Quantum Risk Analysis
        risk_metrics = self.risk_engine.analyze(returns.flatten())

        # Step 4: Fusion Logic – blend Groq text & Quantum metrics
        combined_confidence = float(
            min(1.0, 0.6 * sentiment.confidence + 0.4 * (optimization["sharpe_ratio"] / 3))
        )

        hybrid_summary = (
            f"Groq Summary: {groq_summary}\n"
            f"Quantum Analysis: {sentiment.reasoning}\n"
            f"Sharpe: {optimization['sharpe_ratio']:.3f}, "
            f"Entropy: {optimization['entropy']:.3f}"
        )

        return QuantumGroqResult(
            symbol=symbol,
            sentiment_action=sentiment.action,
            confidence=combined_confidence,
            quantum_signal=sentiment.quantum_signal,
            groq_summary=hybrid_summary,
            optimized_weights=optimization["weights"],
            sharpe_ratio=optimization["sharpe_ratio"],
            entropy=optimization["entropy"],
            risk_metrics=risk_metrics,
            timestamp=datetime.now(),
        )

    # -----------------------------------------------------------------
    def predict_next_action(self, groq_reasoning: str, sentiment_score: float) -> str:
        """
        Lightweight Groq-Quantum reasoning layer for directional prediction.
        """
        groq_reasoning = groq_reasoning.lower()
        bias = 0.0

        if "bullish" in groq_reasoning or "buy" in groq_reasoning:
            bias += 0.3
        elif "bearish" in groq_reasoning or "sell" in groq_reasoning:
            bias -= 0.3
        elif "uncertain" in groq_reasoning:
            bias += 0.0

        combined = sentiment_score + bias
        if combined > 0.25:
            return "BUY"
        elif combined < -0.25:
            return "SELL"
        return "HOLD"

    # -----------------------------------------------------------------
    def calculate_risk_score(self, returns: np.ndarray) -> float:
        """Compute composite risk score using entropy and drawdown."""
        metrics = self.risk_engine.analyze(returns)
        risk_score = (metrics["volatility"] + metrics["drawdown_probability"]) / (1 + metrics["sharpe_ratio"])
        return float(np.clip(risk_score, 0, 1))
