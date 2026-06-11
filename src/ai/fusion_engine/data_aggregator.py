import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Aggregate data from multiple sources
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import logging
from scipy import stats

logger = logging.getLogger(__name__)

class DataAggregator:
    """Aggregate and fuse data from multiple sources"""
    
    def __init__(self):
        self.sources_weights = {
            'yfinance': 0.4,
            'alpaca': 0.3,
            'polygon': 0.3,
            'nse': 0.5,
            'moneycontrol': 0.3,
            'bse': 0.2
        }
        
        self.confidence_metrics = {}
    
    def aggregate_ohlcv(self, data_dict: Dict[str, pd.DataFrame], 
                       symbol: str) -> pd.DataFrame:
        """
        Aggregate OHLCV data from multiple sources
        
        Args:
            data_dict: Dictionary of {source: dataframe}
            symbol: Symbol being aggregated
            
        Returns:
            Aggregated DataFrame
        """
        if not data_dict:
            return pd.DataFrame()
        
        # If only one source, return it
        if len(data_dict) == 1:
            return list(data_dict.values())[0]
        
        # Align all dataframes by index
        aligned_data = self._align_dataframes(data_dict)
        
        if aligned_data.empty:
            return pd.DataFrame()
        
        # Calculate weights for each source
        weights = self._calculate_source_weights(aligned_data, symbol)
        
        # Aggregate each column
        aggregated = pd.DataFrame(index=aligned_data.index)
        
        for column in ['open', 'high', 'low', 'close', 'volume']:
            if column in aligned_data.columns:
                aggregated[column] = self._aggregate_column(
                    aligned_data[column], 
                    weights,
                    column
                )
        
        # Calculate confidence metrics
        self.confidence_metrics[symbol] = self._calculate_confidence(
            aligned_data, 
            aggregated
        )
        
        return aggregated
    
    def _align_dataframes(self, data_dict: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Align multiple dataframes by index"""
        # Get common time index
        all_indices = []
        for df in data_dict.values():
            if not df.empty:
                all_indices.append(df.index)
        
        if not all_indices:
            return pd.DataFrame()
        
        common_index = all_indices[0]
        for idx in all_indices[1:]:
            common_index = common_index.intersection(idx)
        
        if len(common_index) == 0:
            logger.warning("No common time points across sources")
            return pd.DataFrame()
        
        # Create multi-index dataframe
        multi_data = {}
        for source, df in data_dict.items():
            if not df.empty:
                df_aligned = df.reindex(common_index)
                for col in df_aligned.columns:
                    multi_data[(source, col)] = df_aligned[col]
        
        # Create multi-index dataframe
        multi_df = pd.DataFrame(multi_data, index=common_index)
        multi_df.columns = pd.MultiIndex.from_tuples(multi_df.columns)
        
        return multi_df
    
    def _calculate_source_weights(self, data: pd.DataFrame, symbol: str) -> Dict[str, float]:
        """Calculate dynamic weights for each source"""
        sources = data.columns.get_level_values(0).unique()
        
        # Start with base weights
        weights = {}
        for source in sources:
            weights[source] = self.sources_weights.get(source, 0.1)
        
        # Adjust based on data quality
        for source in sources:
            source_data = data.xs(source, axis=1, level=0)
            
            # Check for missing values
            missing_ratio = source_data.isnull().sum().sum() / source_data.size
            weights[source] *= (1 - missing_ratio)
            
            # Check for outliers (for close price)
            if 'close' in source_data.columns:
                close_data = source_data['close'].dropna()
                if len(close_data) > 10:
                    # Check variance consistency
                    returns = close_data.pct_change().dropna()
                    if len(returns) > 5:
                        # Lower weight for extreme volatility
                        vol = returns.std()
                        if vol > 0.1:  # More than 10% daily volatility
                            weights[source] *= 0.8
        
        # Normalize weights
        total_weight = sum(weights.values())
        if total_weight > 0:
            weights = {k: v/total_weight for k, v in weights.items()}
        
        return weights
    
    def _aggregate_column(self, column_data: pd.DataFrame, 
                         weights: Dict[str, float],
                         column_name: str) -> pd.Series:
        """Aggregate a specific column across sources"""
        aggregated = pd.Series(index=column_data.index, dtype=float)
        
        for timestamp in column_data.index:
            values = {}
            valid_sources = []
            
            for source in column_data.columns.get_level_values(0).unique():
                value = column_data.loc[timestamp, (source, column_name)]
                if not pd.isna(value):
                    values[source] = value
                    valid_sources.append(source)
            
            if not values:
                aggregated[timestamp] = np.nan
                continue
            
            if len(values) == 1:
                # Only one source has data
                aggregated[timestamp] = list(values.values())[0]
            else:
                # Weighted average
                valid_weights = {s: weights.get(s, 0) for s in valid_sources}
                total_weight = sum(valid_weights.values())
                
                if total_weight > 0:
                    # Normalize weights for available sources
                    normalized_weights = {s: w/total_weight 
                                        for s, w in valid_weights.items()}
                    
                    # Calculate weighted average
                    weighted_sum = sum(values[s] * normalized_weights[s] 
                                      for s in valid_sources)
                    aggregated[timestamp] = weighted_sum
                else:
                    # Simple average if no weights
                    aggregated[timestamp] = np.mean(list(values.values()))
        
        return aggregated
    
    def _calculate_confidence(self, source_data: pd.DataFrame, 
                            aggregated_data: pd.DataFrame) -> Dict[str, float]:
        """Calculate confidence metrics for aggregation"""
        confidence = {}
        
        # Agreement between sources
        if 'close' in aggregated_data.columns:
            close_confidence = self._calculate_agreement_confidence(
                source_data, 'close'
            )
            confidence['close_agreement'] = close_confidence
        
        # Data completeness
        completeness = self._calculate_completeness_confidence(source_data)
        confidence['completeness'] = completeness
        
        # Temporal consistency
        temporal = self._calculate_temporal_confidence(source_data)
        confidence['temporal_consistency'] = temporal
        
        # Overall confidence
        if confidence:
            confidence['overall'] = np.mean(list(confidence.values()))
        
        return confidence
    
    def _calculate_agreement_confidence(self, data: pd.DataFrame, 
                                       column: str) -> float:
        """Calculate agreement confidence between sources"""
        sources = data.columns.get_level_values(0).unique()
        
        if len(sources) < 2:
            return 1.0  # Perfect confidence if only one source
        
        agreements = []
        
        for i, source1 in enumerate(sources):
            for source2 in sources[i+1:]:
                col1 = data[(source1, column)].dropna()
                col2 = data[(source2, column)].dropna()
                
                # Align by index
                common_idx = col1.index.intersection(col2.index)
                if len(common_idx) > 10:
                    aligned1 = col1.reindex(common_idx)
                    aligned2 = col2.reindex(common_idx)
                    
                    # Calculate correlation
                    corr = aligned1.corr(aligned2)
                    if not pd.isna(corr):
                        agreements.append((corr + 1) / 2)  # Scale to 0-1
        
        if agreements:
            return np.mean(agreements)
        else:
            return 0.5  # Neutral confidence
    
    def _calculate_completeness_confidence(self, data: pd.DataFrame) -> float:
        """Calculate confidence based on data completeness"""
        total_cells = data.size
        missing_cells = data.isnull().sum().sum()
        
        completeness = 1 - (missing_cells / total_cells)
        return max(0.0, min(1.0, completeness))
    
    def _calculate_temporal_confidence(self, data: pd.DataFrame) -> float:
        """Calculate temporal consistency confidence"""
        sources = data.columns.get_level_values(0).unique()
        
        if len(sources) < 2:
            return 1.0
        
        # Check if all sources have same timestamps
        timestamp_sets = []
        for source in sources:
            source_data = data.xs(source, axis=1, level=0)
            timestamp_sets.append(set(source_data.dropna().index))
        
        # Calculate Jaccard similarity between timestamp sets
        similarities = []
        for i in range(len(timestamp_sets)):
            for j in range(i+1, len(timestamp_sets)):
                intersection = timestamp_sets[i].intersection(timestamp_sets[j])
                union = timestamp_sets[i].union(timestamp_sets[j])
                
                if union:
                    similarity = len(intersection) / len(union)
                    similarities.append(similarity)
        
        if similarities:
            return np.mean(similarities)
        else:
            return 0.5
    
    def aggregate_multi_symbol(self, symbols: List[str], 
                              data_dict: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, pd.DataFrame]:
        """Aggregate data for multiple symbols"""
        aggregated = {}
        
        for symbol in symbols:
            if symbol in data_dict:
                symbol_data = data_dict[symbol]
                aggregated[symbol] = self.aggregate_ohlcv(symbol_data, symbol)
        
        return aggregated
    
    def get_confidence_report(self, symbol: str = None) -> Dict[str, Any]:
        """Get confidence report for aggregated data"""
        if symbol:
            return self.confidence_metrics.get(symbol, {})
        else:
            return self.confidence_metrics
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
