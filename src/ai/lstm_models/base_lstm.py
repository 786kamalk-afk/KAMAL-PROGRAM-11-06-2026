# -*- coding: utf-8 -*-
"""
Base LSTM model for all asset classes.
Contains common architecture, forward pass, and utility methods.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Optional


class BaseLSTM(nn.Module):
    """
    Base LSTM model with configurable layers, dropout, and batch normalization.
    """

    def __init__(
        self,
        input_size: int,
        hidden_size: int = 128,
        num_layers: int = 3,
        dropout: float = 0.3,
        bidirectional: bool = True,
        output_size: int = 1,
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
    ):
        super().__init__()

        self.input_size = input_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.bidirectional = bidirectional
        self.device = device

        # LSTM layer
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            bidirectional=bidirectional,
            batch_first=True,
        )

        # Bidirectional factor
        self.num_directions = 2 if bidirectional else 1

        # Dropout + BatchNorm + Output layer
        self.dropout = nn.Dropout(dropout)
        self.batch_norm = nn.BatchNorm1d(hidden_size * self.num_directions)
        self.fc = nn.Linear(hidden_size * self.num_directions, output_size)

        self._init_weights()

    def _init_weights(self):
        """Initialize LSTM and FC layer weights."""
        for name, param in self.lstm.named_parameters():
            if "weight" in name:
                nn.init.xavier_normal_(param)
            elif "bias" in name:
                nn.init.zeros_(param)

        nn.init.xavier_normal_(self.fc.weight)
        nn.init.zeros_(self.fc.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass through LSTM.

        Args:
            x: Input tensor of shape (batch_size, sequence_length, input_size)
        Returns:
            Output tensor of shape (batch_size, output_size)
        """
        batch_size = x.size(0)

        h0 = torch.zeros(
            self.num_layers * self.num_directions, batch_size, self.hidden_size
        ).to(self.device)
        c0 = torch.zeros(
            self.num_layers * self.num_directions, batch_size, self.hidden_size
        ).to(self.device)

        lstm_out, _ = self.lstm(x, (h0, c0))
        last_output = lstm_out[:, -1, :]

        normalized = self.batch_norm(last_output)
        dropped = self.dropout(normalized)
        output = self.fc(dropped)

        return output

    def predict(self, sequence: np.ndarray, scaler: Optional[object] = None) -> np.ndarray:
        """Run prediction using the model (with optional inverse scaling)."""
        self.eval()
        with torch.no_grad():
            sequence_tensor = torch.FloatTensor(sequence).unsqueeze(0).to(self.device)
            prediction = self.forward(sequence_tensor)
            pred_np = prediction.cpu().numpy()
            if scaler:
                pred_np = scaler.inverse_transform(pred_np)
            return pred_np.flatten()


def analyze(self, data):
    """Analyze market data and return AI-generated trading signal."""
    closes = np.array(data.get("close", [0]))
    if len(closes) < 2:
        return {"signal": "HOLD", "confidence": 50}
    slope = np.polyfit(range(len(closes)), closes, 1)[0]
    signal = "BUY" if slope > 0 else "SELL" if slope < 0 else "HOLD"
    confidence = min(100, abs(slope) * 100)
    return {"signal": signal, "confidence": round(confidence, 2)}


def calculate_risk(self, capital, exposure):
    """Adaptive risk calculation."""
    base_risk = 0.02 * capital
    return round(base_risk * (1 + np.tanh(exposure / 100)), 2)
