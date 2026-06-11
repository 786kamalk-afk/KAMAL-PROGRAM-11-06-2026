import torch.optim as optim
import pandas as pd
import math
import random

# -*- coding: utf-8 -*-
"""
UPDATED: Commodity LSTM with seasonality integration.
"""

import torch
import torch.nn as nn
from typing import Dict, Optional
import numpy as np
from datetime import datetime
from enum import Enum

# Import seasonality intelligence
from src\1 import (
    CommodityTimeIntelligence, 
    CommodityType
)

class CommodityLSTM(nn.Module):
    """
    UPDATED: Commodity LSTM with seasonality hooks.
    """
    
    def __init__(self, 
        self,
        feature_size: int = 30,
        seasonality_enabled: bool = True,  # NEW: Seasonality toggle
        hidden_size: int = 112,
        num_layers: int = 3,
        dropout: float = 0.25,
        device: str = "cuda" if torch.cuda.is_available() else "cpu"
    ):
        super().__init__()
        
        self.seasonality_enabled = seasonality_enabled
        
        if seasonality_enabled:
            self.season_intel = CommodityTimeIntelligence()
        
        # Existing architecture
        self.input_size = feature_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.device = device
        
        self.lstm = nn.LSTM(
            input_size=feature_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            bidirectional=True,
            batch_first=True
        )
        
        # Seasonality encoder (NEW)
        if seasonality_enabled:
            self.season_encoder = nn.Sequential(
                nn.Linear(8, 16),  # 8 seasonal features
                nn.ReLU(),
                nn.Dropout(dropout)
            )
        
        # Output layer
        output_size = hidden_size * 2 + (16 if seasonality_enabled else 0)
        self.fc = nn.Linear(output_size, 1)
        
        # Seasonality adjustment head (NEW)
        if seasonality_enabled:
            self.seasonal_adjustment = nn.Linear(16, 1)
    
    def forward(
        self,
        x: torch.Tensor,
        seasonal_features: Optional[torch.Tensor] = None,  # NEW
        commodity_type: str = "GOLD"
    ) -> torch.Tensor:
        """
        UPDATED: Forward pass with optional seasonality.
        """
        batch_size = x.size(0)
        
        # LSTM forward
        h0 = torch.zeros(
            self.num_layers * 2,
            batch_size,
            self.hidden_size
        ).to(self.device)
        
        c0 = torch.zeros(
            self.num_layers * 2,
            batch_size,
            self.hidden_size
        ).to(self.device)
        
        lstm_out, _ = self.lstm(x, (h0, c0))
        last_output = lstm_out[:, -1, :]
        
        # Seasonality integration (NEW)
        if self.seasonality_enabled and seasonal_features is not None:
            season_encoded = self.season_encoder(seasonal_features)
            last_output = torch.cat([last_output, season_encoded], dim=-1)
            
            # Get seasonal multiplier
            seasonal_multiplier = self.get_seasonal_multiplier(
                commodity_type, 
                seasonal_features
            )
        else:
            seasonal_multiplier = 1.0
        
        # Base prediction
        base_prediction = self.fc(last_output)
        
        # Apply seasonal adjustment (NEW)
        if self.seasonality_enabled and seasonal_features is not None:
            seasonal_adjustment = self.seasonal_adjustment(season_encoded)
            final_prediction = base_prediction * (1 + seasonal_adjustment * seasonal_multiplier)
        else:
            final_prediction = base_prediction
        
        return final_prediction
    
    def get_seasonal_multiplier(
        self,
        commodity_type: str,
        seasonal_features: torch.Tensor
    ) -> torch.Tensor:
        """
        Calculate seasonal multiplier based on month.
        """
        # Extract month from features (assuming index 0 is month)
        months = seasonal_features[:, 0].long()
        
        # Get commodity enum
        try:
            commodity_enum = CommodityType[commodity_type.upper()]
        except:
            commodity_enum = CommodityType.GOLD
        
        # Get base seasonality scores
        base_scores = []
        for month in months:
            month_int = month.item()
            score = self.season_intel.seasonality.SEASONALITY_DATA.get(
                commodity_enum,
                self.season_intel.seasonality.SEASONALITY_DATA[CommodityType.GOLD]
            ).get(month_int, 50)
            base_scores.append(score)
        
        scores_tensor = torch.tensor(base_scores, dtype=torch.float32).to(self.device)
        
        # Convert to multiplier (50 = 1.0, 100 = 1.2, 0 = 0.8)
        multiplier = 0.8 + (scores_tensor / 50.0) * 0.2
        
        return multiplier.unsqueeze(-1)
    
    def predict_with_seasonality(
        self,
        sequence: np.ndarray,
        seasonal_features: np.ndarray,
        symbol: str,
        current_date: datetime = None
    ) -> Dict:
        """
        NEW: Complete prediction with seasonality intelligence.
        """
        if current_date is None:
            current_date = datetime.now()
        
        self.eval()
        
        with torch.no_grad():
            # Convert to tensors
            seq_tensor = torch.FloatTensor(sequence).unsqueeze(0).to(self.device)
            season_tensor = torch.FloatTensor(seasonal_features).unsqueeze(0).to(self.device)
            
            # Get prediction
            prediction = self.forward(seq_tensor, season_tensor, symbol)
            price_pred = prediction.cpu().numpy().flatten()[0]
            
            result = {'price_prediction': price_pred}
            
            # Add seasonality insights
            if self.seasonality_enabled:
                # Get commodity type
                try:
                    commodity_enum = CommodityType[symbol.upper()]
                except:
                    commodity_enum = CommodityType.GOLD
                
                # Seasonality score
                season_score = self.season_intel.get_seasonality_score(
                    commodity_enum, current_date
                )
                result['seasonality_score'] = season_score['monthly_score']
                result['seasonal_strength'] = season_score['seasonal_strength']
                result['seasonal_recommendation'] = season_score['recommendation']
                
                # Festival impact
                month = current_date.month
                if month in [4, 8, 9, 10] and symbol.upper() in ['GOLD', 'SILVER']:
                    result['festival_alert'] = "🎯 Festival season - Bullish bias"
                
                # Weather impact for agri commodities
                if symbol.upper() in ['COTTON', 'SOYBEAN', 'MENTHAOIL']:
                    monsoon_status = self.season_intel.get_monsoon_status(current_date)
                    result['monsoon_status'] = monsoon_status
                    if monsoon_status != 'normal':
                        result['weather_warning'] = f"⚠️ Non-normal monsoon: {monsoon_status}"
                
                # Next seasonal peak
                result['next_peak_month'] = season_score['next_peak_month']
                result['days_to_next_peak'] = season_score['days_to_next_peak']
            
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
