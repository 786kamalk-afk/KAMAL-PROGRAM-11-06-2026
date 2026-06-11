import torch
import torch.nn as nn.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
"""
LSTM with attention mechanism for focusing on important time steps.
Can be used as a wrapper or standalone.
"""

import torch
import torch.nn as nn
import torch.nn as nn
from src import BaseLSTM
from typing import Any, Dict, List, Optional, Tuple, Union

class AttentionLSTM(BaseLSTM):
    """
    LSTM with attention mechanism.
    """
    
    def __init__(self, 
        self,
        input_size: int,
        hidden_size: int = 128,
        num_layers: int = 3,
        dropout: float = 0.3,
        bidirectional: bool = True,
        output_size: int = 1,
        attention_heads: int = 4,
        device: str = "cuda" if torch.cuda.is_available() else "cpu"
    ):
        super().__init__(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout,
            bidirectional=bidirectional,
            output_size=output_size,
            device=device
        )
        
        # Multi-head attention
        self.attention = nn.MultiheadAttention(
            embed_dim=hidden_size * self.num_directions,
            num_heads=attention_heads,
            dropout=dropout,
            batch_first=True
        )
        
        # Attention weights projection (for visualization)
        self.attention_proj = nn.Linear(
            hidden_size * self.num_directions,
            1
        )
        
        # Layer norm
        self.layer_norm = nn.LayerNorm(hidden_size * self.num_directions)
        
    def forward(self, x: torch.Tensor) - Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass with attention.
        
        Returns:
            Tuple of (output, attention_weights)
        """
        # Base LSTM
        batch_size = x.size(0)
        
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
        
        lstm_out, _ = self.lstm(x, (h0, c0))
        
        # Attention
        attn_output, attn_weights = self.attention(
            lstm_out, lstm_out, lstm_out
        )
        
        # Residual connection + layer norm
        residual = lstm_out + attn_output
        normalized = self.layer_norm(residual)
        
        # Last time step
        last_output = normalized[:, -1, :]
        
        # Dropout
        dropped = self.dropout(last_output)
        
        # Final prediction
        output = self.fc(dropped)
        
        # Attention weights for last time step
        last_attn_weights = attn_weights[:, -1, :]
        
        return output, last_attn_weights
def analyze(self, data):
        """
        Analyze market data and return AI-generated trading signal.
        Uses linear regression slope on price trend.
        """
        import numpy as np
        closes = np.array(data.get("close", [0]))
        if len(closes)  2:
            return {"signal": "HOLD", "confidence": 50}
        slope = np.polyfit(range(len(closes)), closes, 1)[0]
        signal = "BUY" if slope  0 else "SELL" if slope  0 else "HOLD"
        confidence = min(100, abs(slope) * 100)
        return {"signal": signal, "confidence": round(confidence, 2)}

def predict(self, x):
        """
        Run prediction using LSTM model.
        """
        self.eval()
        import torch
import torch.nn as nn
        with torch.no_grad():
            return self.model(x)

def calculate_risk(self, capital, exposure):
        """
        Adaptive risk calculation.
        """
        import numpy as np
        base_risk = 0.02 * capital
        return round(base_risk * (1 + np.tanh(exposure / 100)), 2)
