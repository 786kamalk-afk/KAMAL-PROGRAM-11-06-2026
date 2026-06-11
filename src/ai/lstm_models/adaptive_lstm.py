# -*- coding: utf-8 -*-
# 📁 src/ai/lstm_models/adaptive_lstm.py

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random


class AdaptiveLSTM(nn.Module):
    """
    LSTM with adaptive weights based on market conditions.
    Automatically adjusts to market regimes using dynamic embeddings and weights.
    """

    def __init__(self, base_lstm, regime_detector):
        super().__init__()
        self.base_lstm = base_lstm
        self.regime_detector = regime_detector

        # Adaptive weight matrices for each market regime
        self.regime_weights = nn.ParameterDict({
            'BULL_TREND': nn.Parameter(torch.ones(base_lstm.hidden_size)),
            'BEAR_TREND': nn.Parameter(torch.ones(base_lstm.hidden_size)),
            'SIDEWAYS': nn.Parameter(torch.ones(base_lstm.hidden_size)),
            'HIGH_VOLATILITY': nn.Parameter(torch.ones(base_lstm.hidden_size)),
            'LOW_VOLATILITY': nn.Parameter(torch.ones(base_lstm.hidden_size)),
        })

        # Regime embedding for contextual learning
        self.regime_embedding = nn.Embedding(5, 16)  # 5 regimes

        # Final projection layer after adaptive weighting
        self.output_projection = nn.Linear(base_lstm.hidden_size + 16, base_lstm.hidden_size)

    def _regime_to_idx(self, regime_name: str):
        """Map regime string to numerical index for embedding."""
        mapping = {
            'BULL_TREND': 0,
            'BEAR_TREND': 1,
            'SIDEWAYS': 2,
            'HIGH_VOLATILITY': 3,
            'LOW_VOLATILITY': 4
        }
        return torch.tensor([mapping.get(regime_name, 2)], dtype=torch.long)

    def forward(self, x, market_data):
        """Forward pass integrating adaptive weights and market regime embeddings."""
        # Detect current regime
        regime_info = self.regime_detector.detect_regime(
            market_data.get('prices', []),
            market_data.get('volumes', []),
            market_data.get('vix', []),
            market_data.get('adv_dec', [])
        )

        current_regime = regime_info.get('regime', 'SIDEWAYS')

        # Base LSTM output
        base_output = self.base_lstm(x)

        # Apply regime-specific weight adjustments
        if current_regime in self.regime_weights:
            regime_weight = self.regime_weights[current_regime]
            weight_expanded = regime_weight.unsqueeze(0).unsqueeze(-1).expand_as(base_output)
            weighted_output = base_output * weight_expanded
        else:
            weighted_output = base_output

        # Regime embedding vector
        regime_idx = self._regime_to_idx(current_regime)
        regime_embed = self.regime_embedding(regime_idx)
        regime_embed = regime_embed.unsqueeze(0).expand(base_output.size(0), -1)

        # Concatenate and project final output
        final_output = torch.cat([weighted_output, regime_embed], dim=-1)
        adjusted_output = self.output_projection(final_output)

        return {
            'prediction': adjusted_output,
            'regime': current_regime,
            'regime_confidence': regime_info.get('confidence', 0.5),
            'weight_applied': float(self.regime_weights[current_regime].mean().item())
        }

    # ------------------------------
    # Additional Core AI Methods
    # ------------------------------

    def analyze(self, data):
        """
        Analyze market data and return AI-generated trading signal.
        Uses linear regression slope on price trend.
        """
        closes = np.array(data.get("close", [0]))
        if len(closes) < 2:
            return {"signal": "HOLD", "confidence": 50}

        slope = np.polyfit(range(len(closes)), closes, 1)[0]
        signal = "BUY" if slope > 0 else "SELL" if slope < 0 else "HOLD"
        confidence = min(100, abs(slope) * 100)
        return {"signal": signal, "confidence": round(confidence, 2)}

    def predict(self, x):
        """
        Run prediction using trained LSTM model.
        """
        self.eval()
        with torch.no_grad():
            return self.base_lstm(x)

    def calculate_risk(self, capital, exposure):
        """
        Adaptive risk calculation based on market exposure.
        """
        base_risk = 0.02 * capital
        return round(base_risk * (1 + np.tanh(exposure / 100)), 2)
