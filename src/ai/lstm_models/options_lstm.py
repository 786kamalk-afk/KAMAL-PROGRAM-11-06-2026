import torch.optim as optim
import pandas as pd
import math
import random

# -*- coding: utf-8 -*-
"""
UPDATED: Options LSTM with time intelligence integration.
"""

import torch
import torch.nn as nn
from typing import Dict, Optional
import numpy as np
from datetime import datetime

# Import time intelligence
from src\1 import OptionsTimeIntelligence

class OptionsLSTM(nn.Module):
    """
    UPDATED: Options LSTM with time intelligence hooks.
    """
    
    def __init__(self, 
        self,
        feature_size: int = 35,
        time_intel_enabled: bool = True,  # NEW: Time intelligence toggle
        hidden_size: int = 96,
        num_layers: int = 2,
        dropout: float = 0.3,
        device: str = "cuda" if torch.cuda.is_available() else "cpu"
    ):
        super().__init__()
        
        self.time_intel_enabled = time_intel_enabled
        
        if time_intel_enabled:
            self.time_intel = OptionsTimeIntelligence()
        
        # Existing architecture (keep as is)
        self.input_size = feature_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.device = device
        
        # LSTM Layer
        self.lstm = nn.LSTM(
            input_size=feature_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            bidirectional=True,
            batch_first=True
        )
        
        # Time intelligence layer (NEW)
        if time_intel_enabled:
            self.time_encoder = nn.Linear(10, 16)  # 10 time features
        
        # Output heads
        self.iv_head = nn.Linear(
            hidden_size * 2 + (16 if time_intel_enabled else 0), 
            1
        )
        self.delta_head = nn.Linear(
            hidden_size * 2 + (16 if time_intel_enabled else 0), 
            1
        )
        self.gamma_head = nn.Linear(
            hidden_size * 2 + (16 if time_intel_enabled else 0), 
            1
        )
        self.theta_head = nn.Linear(
            hidden_size * 2 + (16 if time_intel_enabled else 0), 
            1
        )
        self.vega_head = nn.Linear(
            hidden_size * 2 + (16 if time_intel_enabled else 0), 
            1
        )
    
    def forward(
        self,
        x: torch.Tensor,
        time_features: Optional[torch.Tensor] = None,  # NEW: Time features
        current_dte: Optional[int] = None,
        current_iv: Optional[float] = None
    ) -> Dict[str, torch.Tensor]:
        """
        UPDATED: Forward pass with optional time intelligence.
        """
        batch_size = x.size(0)
        
        # Initialize hidden states
        h0 = torch.zeros(
            self.num_layers * 2,  # bidirectional
            batch_size,
            self.hidden_size
        ).to(self.device)
        
        c0 = torch.zeros(
            self.num_layers * 2,
            batch_size,
            self.hidden_size
        ).to(self.device)
        
        # LSTM forward
        lstm_out, _ = self.lstm(x, (h0, c0))
        last_output = lstm_out[:, -1, :]
        
        # Time intelligence integration (NEW)
        if self.time_intel_enabled and time_features is not None:
            time_encoded = self.time_encoder(time_features)
            last_output = torch.cat([last_output, time_encoded], dim=-1)
            
            # Apply time-based adjustments if DTE provided
            if current_dte is not None:
                # Theta decay adjustment based on DTE
                theta_multiplier = self.calculate_theta_multiplier(current_dte)
                # Will be applied later
        else:
            theta_multiplier = 1.0
        
        # Predictions
        predictions = {
            'iv': self.iv_head(last_output),
            'delta': self.delta_head(last_output),
            'gamma': self.gamma_head(last_output),
            'theta': self.theta_head(last_output),
            'vega': self.vega_head(last_output)
        }
        
        # Apply time adjustments (NEW)
        if self.time_intel_enabled and current_dte is not None:
            predictions['theta'] = predictions['theta'] * theta_multiplier
            
            # Holiday IV adjustment
            if time_features is not None:
                holiday_impact = self.calculate_holiday_impact(time_features)
                predictions['iv'] = predictions['iv'] * (1 + holiday_impact)
        
        return predictions
    
    def calculate_theta_multiplier(self, dte: int) -> float:
        """
        Calculate theta decay multiplier based on DTE.
        """
        if dte <= 1:
            return 2.0  # Double decay on expiry day
        elif dte <= 3:
            return 1.5  # 50% extra decay
        elif dte <= 7:
            return 1.2  # 20% extra decay
        elif dte <= 14:
            return 1.1  # 10% extra decay
        else:
            return 1.0  # Normal decay
    
    def calculate_holiday_impact(self, time_features: torch.Tensor) -> torch.Tensor:
        """
        Calculate holiday impact on IV.
        """
        # Assuming time_features contains days_to_holiday at index 2
        days_to_holiday = time_features[:, 2]
        
        # IV expands as holiday approaches (0-20% increase)
        holiday_impact = torch.sigmoid(-days_to_holiday) * 0.2
        
        return holiday_impact
    
    def predict_with_time_intelligence(
        self,
        sequence: np.ndarray,
        time_features: np.ndarray,
        dte: int,
        iv: float,
        symbol: str
    ) -> Dict:
        """
        NEW: Complete prediction with time intelligence.
        """
        self.eval()
        
        with torch.no_grad():
            # Convert to tensors
            seq_tensor = torch.FloatTensor(sequence).unsqueeze(0).to(self.device)
            time_tensor = torch.FloatTensor(time_features).unsqueeze(0).to(self.device)
            
            # Get base predictions
            predictions = self.forward(seq_tensor, time_tensor, dte, iv)
            
            # Convert to numpy
            result = {k: v.cpu().numpy().flatten()[0] for k, v in predictions.items()}
            
            # Add time intelligence insights
            if self.time_intel_enabled:
                # Theta decay warning
                if dte <= 3:
                    result['theta_warning'] = f"⚠️ High theta decay: {dte} DTE remaining"
                elif dte <= 7:
                    result['theta_warning'] = f"⚠️ Moderate theta decay: {dte} DTE"
                else:
                    result['theta_warning'] = f"✅ Low theta decay: {dte} DTE"
                
                # Expiry phase
                current_time = datetime.now()
                expiry_phase = self.time_intel.get_expiry_day_phase(current_time)
                result['expiry_phase'] = expiry_phase
                
                # Optimal entry timing
                optimal_timing = self.time_intel.calculate_optimal_entry_time(
                    strategy_type='long_option' if result['delta'] > 0.3 else 'short_premium',
                    dte=dte,
                    iv_percentile=iv * 100,
                    day_of_week=current_time.strftime('%A')
                )
                result['optimal_timing'] = optimal_timing
            
            return result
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

def calculate_risk(self, capital, exposure):
        """
        Adaptive risk calculation.
        """
        import numpy as np
        base_risk = 0.02 * capital
        return round(base_risk * (1 + np.tanh(exposure / 100)), 2)
