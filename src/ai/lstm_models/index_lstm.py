import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
"""
Specialized LSTM for index prediction (NIFTY, BANKNIFTY, etc.).
Includes market breadth, sector rotation, and macro features.
"""

from src\1 import BaseLSTM
import torch.nn as nn
from typing import Any, Dict, List, Optional, Tuple, Union

class IndexLSTM(BaseLSTM):
    """
    LSTM for index prediction with macro and breadth features.
    """
    
    def __init__(self, 
        self,
        feature_count: int = 25,  # Index OHLCV + breadth + macro
        hidden_size: int = 96,
        num_layers: int = 2,
        dropout: float = 0.2,
        bidirectional: bool = True,
        device: str = "cuda" if torch.cuda.is_available() else "cpu"
    ):
        super().__init__(
            input_size=feature_count,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout,
            bidirectional=bidirectional,
            output_size=1,
            device=device
        )
        
        # Index-specific: Volatility embedding
        self.volatility_embedding = nn.Linear(5, 10)  # 5 volatility measures
        
        # Sector rotation attention
        self.sector_attention = nn.MultiheadAttention(
            embed_dim=hidden_size * self.num_directions,
            num_heads=2,
            dropout=dropout,
            batch_first=True
        )
        
        # GRU for capturing short-term dependencies
        self.gru = nn.GRU(
            input_size=hidden_size * self.num_directions,
            hidden_size=64,
            num_layers=1,
            batch_first=True,
            bidirectional=False
        )
        
        self.fc_final = nn.Linear(64, 1)
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass with volatility embedding and sector attention.
        """
        # Separate volatility features (last 5 columns)
        main_features = x[:, :, :-5]
        vol_features = x[:, :, -5:]
        
        # Embed volatility
        vol_embedded = self.volatility_embedding(vol_features)
        
        # Concatenate
        combined = torch.cat([main_features, vol_embedded], dim=-1)
        
        # Base LSTM
        batch_size = combined.size(0)
        
        h0 = torch.zeros(
            self.num_layers * self.num_directions,
            batch_size,
            self.hidden_size
        ).to(self.device)
        
        c0 = torch.zeros(
            self.num_layers * self.num_directions,
            batch_size,
            self.hidden_size
        ).to(self.device)
        
        lstm_out, _ = self.lstm(combined, (h0, c0))
        
        # Sector attention
        attn_out, _ = self.sector_attention(lstm_out, lstm_out, lstm_out)
        
        # GRU for short-term patterns
        gru_out, _ = self.gru(attn_out)
        
        # Last time step
        last_output = gru_out[:, -1, :]
        
        # Final prediction
        output = self.fc_final(last_output)
        
        return output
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
