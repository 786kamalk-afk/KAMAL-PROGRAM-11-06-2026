import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
# 📁 src/ai/lstm_models/correlation_engine.py

class CrossAssetCorrelationLSTM(nn.Module):
    """
    LSTM that considers cross-asset correlations.
    """
    
    def __init__(self, asset_lstms, correlation_window=20):
        super().__init__()
        self.asset_lstms = nn.ModuleDict(asset_lstms)
        self.correlation_window = correlation_window
        
        # Correlation attention mechanism
        self.correlation_attention = nn.MultiheadAttention(
            embed_dim=128,
            num_heads=4,
            dropout=0.1
        )
        
        # Correlation weights (learnable)
        self.correlation_weights = nn.Parameter(
            torch.ones(len(asset_lstms), len(asset_lstms))
        )
        
        # Asset embedding
        self.asset_embedding = nn.Embedding(len(asset_lstms), 16)
        
    def calculate_correlation_matrix(self, asset_prices):
        """
        Calculate real-time correlation matrix.
        """
        # Using returns for correlation
        returns = asset_prices.pct_change().dropna()
        
        if len(returns) >= self.correlation_window:
            recent_returns = returns.iloc[-self.correlation_window:]
            corr_matrix = recent_returns.corr().values
        else:
            corr_matrix = np.eye(len(asset_prices.columns))
        
        return torch.tensor(corr_matrix, dtype=torch.float32)
    
    def forward(self, asset_data_dict):
        """
        Forward pass with cross-asset correlations.
        
        asset_data_dict = {
            'NIFTY': nifty_features,
            'BANKNIFTY': banknifty_features,
            'GOLD': gold_features,
            'USDINR': usdinr_features
        }
        """
        # Individual asset predictions
        individual_predictions = {}
        asset_embeddings = []
        
        for i, (asset_name, features) in enumerate(asset_data_dict.items()):
            if asset_name in self.asset_lstms:
                # Get prediction from asset-specific LSTM
                pred = self.asset_lstms[asset_name](features)
                individual_predictions[asset_name] = pred
                
                # Get asset embedding
                asset_idx = torch.tensor([i], dtype=torch.long)
                asset_embed = self.asset_embedding(asset_idx)
                asset_embeddings.append(asset_embed)
        
        # Stack predictions and embeddings
        if individual_predictions:
            pred_tensor = torch.stack(list(individual_predictions.values()))
            embed_tensor = torch.stack(asset_embeddings).squeeze(1)
            
            # Combine predictions with embeddings
            combined = torch.cat([pred_tensor, embed_tensor], dim=-1)
            
            # Apply correlation attention
            # Query: current asset, Key/Value: all assets
            attended, attention_weights = self.correlation_attention(
                combined, combined, combined
            )
            
            # Apply correlation weights
            corr_weighted = attended * self.correlation_weights.unsqueeze(-1)
            
            # Final aggregation
            final_prediction = corr_weighted.mean(dim=0)
            
            return {
                'final_prediction': final_prediction,
                'individual_predictions': individual_predictions,
                'attention_weights': attention_weights,
                'correlation_weights': self.correlation_weights.detach().numpy(),
                'dominant_influences': self._get_dominant_influences(attention_weights)
            }
        
        return None
    
    def _get_dominant_influences(self, attention_weights):
        """
        Identify which assets are influencing predictions the most.
        """
        # attention_weights shape: [num_heads, target_len, source_len]
        avg_attention = attention_weights.mean(dim=0)  # Average across heads
        
        # Get top influencing assets
        influences = []
        for i in range(avg_attention.size(0)):
            top_indices = torch.topk(avg_attention[i], 3).indices
            top_values = torch.topk(avg_attention[i], 3).values
            
            influences.append({
                'asset_index': i,
                'top_influencers': [
                    {'index': idx.item(), 'weight': val.item()}
                    for idx, val in zip(top_indices, top_values)
                ]
            })
        
        return influences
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
