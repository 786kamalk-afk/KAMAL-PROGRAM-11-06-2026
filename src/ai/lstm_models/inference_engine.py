import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Real-time inference engine for LSTM models.
Handles batching, scaling, and post-processing.
"""

import torch
import numpy as np
from typing import Dict, List, Optional, Union
import pandas as pd
from datetime import datetime
import asyncio

class LSTMInferenceEngine:
    """
    Real-time inference engine for all LSTM models.
    """
    
    def __init__(self, 
        model: torch.nn.Module,
        scaler = None,
        device: str = "cuda" if torch.cuda.is_available() else "cpu",  # ✅ GPU PIN LINE
        batch_size: int = 32,
        sequence_length: int = 60
    ):
        self.model = model
        self.scaler = scaler
        self.device = device
        self.batch_size = batch_size
        self.sequence_length = sequence_length
        
        # Move model to device
        self.model.to(self.device)
        self.model.eval()
        
        # Cache for recent predictions
        self.prediction_cache = {}
        self.cache_size = 1000
    
    async def predict_batch(
        self,
        sequences: np.ndarray,
        additional_features: Optional[Dict] = None
    ) -> np.ndarray:
        """
        Predict on a batch of sequences.
        
        Args:
            sequences: Array of shape (batch_size, sequence_length, features)
            additional_features: Optional dict of additional inputs
            
        Returns:
            Predictions array
        """
        # Convert to tensor
        sequences_tensor = torch.FloatTensor(sequences).to(self.device)
        
        with torch.no_grad():
            if additional_features:
                # Handle additional inputs (e.g., seasonal indices)
                if 'seasonal_indices' in additional_features:
                    seasonal_tensor = torch.LongTensor(
                        additional_features['seasonal_indices']
                    ).to(self.device)
                    predictions = self.model(
                        sequences_tensor, 
                        seasonal_tensor
                    )
                elif 'dte_indices' in additional_features:
                    dte_tensor = torch.LongTensor(
                        additional_features['dte_indices']
                    ).to(self.device)
                    predictions = self.model(
                        sequences_tensor,
                        dte_tensor
                    )
                else:
                    predictions = self.model(sequences_tensor)
            else:
                predictions = self.model(sequences_tensor)
        
        # Convert to numpy
        predictions_np = predictions.cpu().numpy()
        
        # Inverse scaling if scaler provided
        if self.scaler:
            predictions_np = self.scaler.inverse_transform(predictions_np)
        
        return predictions_np
    
    async def predict_single(
        self,
        sequence: np.ndarray,
        cache_key: Optional[str] = None,
        additional_features: Optional[Dict] = None
    ) -> np.ndarray:
        """
        Predict on a single sequence with optional caching.
        """
        # Check cache
        if cache_key and cache_key in self.prediction_cache:
            cached_pred, timestamp = self.prediction_cache[cache_key]
            
            # Check if cache is fresh (less than 5 seconds old)
            if (datetime.now() - timestamp).total_seconds() < 5:
                return cached_pred
        
        # Prepare batch
        sequence_batch = sequence.reshape(1, *sequence.shape)
        
        # Predict
        prediction = await self.predict_batch(
            sequence_batch,
            additional_features
        )
        
        # Cache if key provided
        if cache_key:
            self.prediction_cache[cache_key] = (
                prediction,
                datetime.now()
            )
            
            # Limit cache size
            if len(self.prediction_cache) > self.cache_size:
                # Remove oldest
                oldest_key = list(self.prediction_cache.keys())[0]
                del self.prediction_cache[oldest_key]
        
        return prediction.flatten()
    
    async def predict_multiple_assets(
        self,
        asset_sequences: Dict[str, np.ndarray],
        additional_features_map: Optional[Dict[str, Dict]] = None
    ) -> Dict[str, np.ndarray]:
        """
        Predict for multiple assets concurrently.
        """
        tasks = []
        results = {}
        
        for asset_id, sequence in asset_sequences.items():
            additional_features = (
                additional_features_map.get(asset_id) 
                if additional_features_map else None
            )
            
            task = asyncio.create_task(
                self.predict_single(
                    sequence,
                    cache_key=asset_id,
                    additional_features=additional_features
                )
            )
            tasks.append((asset_id, task))
        
        # Gather results
        for asset_id, task in tasks:
            try:
                results[asset_id] = await task
            except Exception as e:
                print(f"Error predicting {asset_id}: {e}")
                results[asset_id] = np.array([np.nan])
        
        return results
    
    def update_model(self, new_model: torch.nn.Module):
        """
        Update the model (for live model swapping).
        """
        self.model = new_model
        self.model.to(self.device)
        self.model.eval()
        print("Model updated successfully")
    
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

    def calculate_risk(self, capital, exposure):
        """
        Adaptive risk calculation.
        """
        base_risk = 0.02 * capital
        return round(base_risk * (1 + np.tanh(exposure / 100)), 2)