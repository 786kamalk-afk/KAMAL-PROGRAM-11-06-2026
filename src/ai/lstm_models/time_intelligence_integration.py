import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Integration layer connecting time intelligence with core LSTM models.
"""

import torch
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
import pandas as pd

# Import core models
from src\1 import (
    EquityLSTM, IndexLSTM, CommodityLSTM, OptionsLSTM,
    LSTMTrainingPipeline, LSTMInferenceEngine
)

# Import time intelligence
from src\1 import OptionsTimeIntelligence, EnhancedOptionsLSTM
from src\1 import CommodityTimeIntelligence, CommoditySeasonalLSTM
from src\1 import (
    get_dte, get_days_to_holiday, get_expiry_phase,
    get_seasonal_features, get_time_features
)

class TimeIntelligenceLSTMSystem:
    """
    Complete time-aware LSTM system for all asset classes.
    """
    
    def __init__(self, config_path: str = "config/lstm_config.yaml"):
        self.config_path = config_path
        
        # Initialize time intelligence modules
        self.options_time_intel = OptionsTimeIntelligence()
        self.commodity_time_intel = CommodityTimeIntelligence()
        
        # Initialize enhanced models
        self.enhanced_models = {
            'equity': EquityLSTM(time_intel_enabled=True),
            'index': IndexLSTM(time_intel_enabled=True),
            'commodity': CommoditySeasonalLSTM(),
            'options': EnhancedOptionsLSTM()
        }
        
        # Initialize core models (for comparison)
        self.core_models = {
            'equity': EquityLSTM(time_intel_enabled=False),
            'index': IndexLSTM(time_intel_enabled=False),
            'commodity': CommodityLSTM(seasonality_enabled=False),
            'options': OptionsLSTM(time_intel_enabled=False)
        }
        
        # Training pipelines
        self.training_pipelines = {}
        self.inference_engines = {}
        
        # Cache for performance
        self.prediction_cache = {}
        self.cache_ttl = 60  # seconds
        
    def initialize_model(self, asset_type: str, model_type: str = 'enhanced'):
        """
        Initialize specific model with training pipeline.
        """
        if model_type == 'enhanced':
            model = self.enhanced_models[asset_type]
        else:
            model = self.core_models[asset_type]
        
        # Create training pipeline
        pipeline = LSTMTrainingPipeline(
            model=model,
            model_name=f"{asset_type}_{model_type}",
            config_path=self.config_path
        )
        
        # Create inference engine
        inference_engine = LSTMInferenceEngine(
            model=model,
            batch_size=32,
            sequence_length=60
        )
        
        self.training_pipelines[f"{asset_type}_{model_type}"] = pipeline
        self.inference_engines[f"{asset_type}_{model_type}"] = inference_engine
        
        return pipeline, inference_engine
    
    async def predict_with_time_intelligence(
        self,
        asset_type: str,
        features: np.ndarray,
        symbol: str,
        additional_context: Optional[Dict] = None
    ) -> Dict:
        """
        Main prediction method with full time intelligence.
        """
        current_time = datetime.now()
        cache_key = f"{asset_type}_{symbol}_{current_time.strftime('%Y%m%d_%H%M')}"
        
        # Check cache
        if cache_key in self.prediction_cache:
            cached_time, cached_pred = self.prediction_cache[cache_key]
            if (current_time - cached_time).total_seconds() < self.cache_ttl:
                return cached_pred
        
        predictions = {}
        
        if asset_type.lower() == 'option':
            predictions = await self._predict_option_with_time_intel(
                features, symbol, current_time, additional_context
            )
        elif asset_type.lower() == 'commodity':
            predictions = await self._predict_commodity_with_seasonality(
                features, symbol, current_time, additional_context
            )
        elif asset_type.lower() == 'equity':
            predictions = await self._predict_equity_with_time_intel(
                features, symbol, current_time, additional_context
            )
        elif asset_type.lower() == 'index':
            predictions = await self._predict_index_with_time_intel(
                features, symbol, current_time, additional_context
            )
        
        # Cache results
        self.prediction_cache[cache_key] = (current_time, predictions)
        
        # Clean old cache entries
        self._clean_cache()
        
        return predictions
    
    async def _predict_option_with_time_intel(
        self,
        features: np.ndarray,
        symbol: str,
        current_time: datetime,
        context: Optional[Dict]
    ) -> Dict:
        """
        Predict options with complete time intelligence.
        """
        # Extract time features
        time_features = get_time_features(symbol, current_time)
        
        # Get DTE
        dte = get_dte(symbol, current_time)
        
        # Get current IV (from features or context)
        current_iv = context.get('current_iv', 0.2) if context else 0.2
        
        # Enhanced prediction
        enhanced_pred = await self.inference_engines.get('options_enhanced').predict_single(
            features,
            additional_features={
                'time_features': time_features,
                'dte': dte,
                'current_iv': current_iv
            }
        )
        
        # Core prediction (for comparison)
        core_pred = await self.inference_engines.get('options_core').predict_single(features)
        
        # Time intelligence insights
        time_insights = {
            'dte': dte,
            'days_to_holiday': get_days_to_holiday(current_time),
            'expiry_phase': get_expiry_phase(current_time),
            'theta_decay_risk': self._calculate_theta_decay_risk(dte),
            'holiday_iv_impact': self._calculate_holiday_iv_impact(
                get_days_to_holiday(current_time)
            ),
            'optimal_entry_timing': self.options_time_intel.calculate_optimal_entry_time(
                strategy_type='long_option' if enhanced_pred.get('delta', 0) > 0.3 else 'short_premium',
                dte=dte,
                iv_percentile=current_iv * 100,
                day_of_week=current_time.strftime('%A')
            ),
            'expiry_day_strategy': self.options_time_intel.generate_expiry_day_strategy(
                symbol.split('_')[0] if '_' in symbol else 'NIFTY',
                context.get('current_price', 0) if context else 0,
                context.get('max_pain', 0) if context else 0,
                current_iv * 100
            ) if dte == 0 else None
        }
        
        return {
            'enhanced_prediction': enhanced_pred,
            'core_prediction': core_pred,
            'time_adjusted_prediction': self._apply_time_adjustments(enhanced_pred, time_insights),
            'time_insights': time_insights,
            'warnings': self._generate_option_warnings(dte, time_insights),
            'recommendations': self._generate_option_recommendations(enhanced_pred, time_insights)
        }
    
    async def _predict_commodity_with_seasonality(
        self,
        features: np.ndarray,
        symbol: str,
        current_time: datetime,
        context: Optional[Dict]
    ) -> Dict:
        """
        Predict commodities with complete seasonality intelligence.
        """
        # Extract seasonal features
        seasonal_features = get_seasonal_features(symbol, current_time)
        
        # Enhanced prediction
        enhanced_pred = await self.inference_engines.get('commodity_enhanced').predict_single(
            features,
            additional_features={
                'seasonal_features': seasonal_features,
                'commodity_type': symbol
            }
        )
        
        # Core prediction
        core_pred = await self.inference_engines.get('commodity_core').predict_single(features)
        
        # Seasonality insights
        from src\1 import CommodityType
        
        try:
            commodity_enum = CommodityType[symbol.upper()]
        except:
            commodity_enum = CommodityType.GOLD
        
        seasonality_insights = self.commodity_time_intel.get_seasonality_score(
            commodity_enum, current_time
        )
        
        # Additional insights
        additional_insights = {
            'weather_impact': self._get_weather_impact(symbol, current_time),
            'festival_impact': self._get_festival_impact(symbol, current_time),
            'crop_cycle_phase': self._get_crop_cycle_phase(symbol, current_time),
            'inventory_levels': context.get('inventory', 'normal') if context else 'normal',
            'global_correlation': self._get_global_correlation(symbol)
        }
        
        return {
            'enhanced_prediction': enhanced_pred,
            'core_prediction': core_pred,
            'seasonally_adjusted_prediction': self._apply_seasonal_adjustments(
                enhanced_pred, seasonality_insights, additional_insights
            ),
            'seasonality_insights': seasonality_insights,
            'additional_insights': additional_insights,
            'recommendations': self._generate_commodity_recommendations(
                enhanced_pred, seasonality_insights
            )
        }
    
    async def _predict_equity_with_time_intel(
        self,
        features: np.ndarray,
        symbol: str,
        current_time: datetime,
        context: Optional[Dict]
    ) -> Dict:
        """
        Predict equity with time intelligence.
        """
        # Equity-specific time features (earnings, dividends, corporate actions)
        equity_time_features = self._get_equity_time_features(symbol, current_time)
        
        enhanced_pred = await self.inference_engines.get('equity_enhanced').predict_single(
            features,
            additional_features={'time_features': equity_time_features}
        )
        
        core_pred = await self.inference_engines.get('equity_core').predict_single(features)
        
        return {
            'enhanced_prediction': enhanced_pred,
            'core_prediction': core_pred,
            'time_adjusted_prediction': enhanced_pred,  # No major time adjustment for equity
            'time_insights': equity_time_features,
            'corporate_action_impact': self._get_corporate_action_impact(symbol, current_time)
        }
    
    async def _predict_index_with_time_intel(
        self,
        features: np.ndarray,
        symbol: str,
        current_time: datetime,
        context: Optional[Dict]
    ) -> Dict:
        """
        Predict index with time intelligence.
        """
        # Index-specific time features (expiry, sector rotation)
        index_time_features = self._get_index_time_features(symbol, current_time)
        
        enhanced_pred = await self.inference_engines.get('index_enhanced').predict_single(
            features,
            additional_features={'time_features': index_time_features}
        )
        
        core_pred = await self.inference_engines.get('index_core').predict_single(features)
        
        return {
            'enhanced_prediction': enhanced_pred,
            'core_prediction': core_pred,
            'time_adjusted_prediction': self._apply_index_time_adjustments(
                enhanced_pred, index_time_features
            ),
            'time_insights': index_time_features,
            'expiry_impact': self._get_index_expiry_impact(symbol, current_time),
            'sector_rotation_phase': self._get_sector_rotation_phase(current_time)
        }
    
    def _calculate_theta_decay_risk(self, dte: int) -> float:
        """Calculate theta decay risk (0-1)."""
        if dte <= 1:
            return 1.0
        elif dte <= 3:
            return 0.8
        elif dte <= 7:
            return 0.6
        elif dte <= 14:
            return 0.4
        else:
            return 0.2
    
    def _calculate_holiday_iv_impact(self, days_to_holiday: int) -> float:
        """Calculate holiday IV impact (0-0.3)."""
        if days_to_holiday <= 1:
            return 0.3
        elif days_to_holiday <= 3:
            return 0.2
        elif days_to_holiday <= 7:
            return 0.1
        else:
            return 0.0
    
    def _apply_time_adjustments(self, predictions: Dict, time_insights: Dict) -> Dict:
        """Apply time-based adjustments to predictions."""
        adjusted = predictions.copy()
        
        # Theta decay adjustment
        if 'theta' in adjusted and 'dte' in time_insights:
            dte = time_insights['dte']
            if dte <= 7:
                theta_multiplier = 1 + (8 - dte) * 0.1  # 10% extra per day under 7
                adjusted['theta'] = adjusted['theta'] * theta_multiplier
        
        # Holiday IV adjustment
        if 'iv' in adjusted and 'holiday_iv_impact' in time_insights:
            adjusted['iv'] = adjusted['iv'] * (1 + time_insights['holiday_iv_impact'])
        
        return adjusted
    
    def _apply_seasonal_adjustments(
        self, 
        predictions: Dict, 
        seasonality: Dict,
        additional: Dict
    ) -> Dict:
        """Apply seasonal adjustments to predictions."""
        adjusted = predictions.copy()
        
        if 'price_prediction' in adjusted:
            # Base seasonal adjustment
            seasonal_score = seasonality.get('monthly_score', 50)
            seasonal_multiplier = 0.9 + (seasonal_score / 50.0) * 0.2  # 0.9-1.1 range
            
            # Weather impact
            weather_impact = additional.get('weather_impact', 0)
            
            # Festival impact
            festival_impact = additional.get('festival_impact', 0)
            
            # Apply all adjustments
            total_adjustment = seasonal_multiplier * (1 + weather_impact) * (1 + festival_impact)
            adjusted['price_prediction'] = adjusted['price_prediction'] * total_adjustment
        
        return adjusted
    
    def _generate_option_warnings(self, dte: int, time_insights: Dict) -> List[str]:
        """Generate option trading warnings."""
        warnings = []
        
        if dte <= 1:
            warnings.append("🚨 CRITICAL: Expiry today - Extreme theta decay")
        elif dte <= 3:
            warnings.append("⚠️ HIGH: 1-3 DTE - Accelerated theta decay")
        elif dte <= 7:
            warnings.append("⚠️ MEDIUM: 4-7 DTE - High theta decay")
        
        if time_insights.get('days_to_holiday', 30) <= 1:
            warnings.append("📅 Holiday tomorrow - IV expansion likely")
        
        if time_insights.get('expiry_phase', '').startswith('last_'):
            warnings.append("⏰ Expiry phase: " + time_insights['expiry_phase'])
        
        return warnings
    
    def _generate_option_recommendations(self, predictions: Dict, time_insights: Dict) -> List[str]:
        """Generate option trading recommendations."""
        recommendations = []
        
        optimal_timing = time_insights.get('optimal_entry_timing', {})
        if optimal_timing.get('recommendation') == 'ENTER':
            recommendations.append(f"✅ Good time to enter: {optimal_timing.get('reasons', [])}")
        elif optimal_timing.get('recommendation') == 'WAIT':
            recommendations.append(f"⏳ Wait for better entry: {optimal_timing.get('reasons', [])}")
        else:
            recommendations.append(f"🚫 Avoid entering now: {optimal_timing.get('reasons', [])}")
        
        # Strategy recommendations based on predictions
        delta = predictions.get('delta', 0)
        iv = predictions.get('iv', 0.2)
        
        if abs(delta) > 0.6:
            recommendations.append("📊 High delta - Consider spreads to reduce directional risk")
        
        if iv > 0.3:
            recommendations.append("💎 High IV - Good for selling premium")
        elif iv < 0.15:
            recommendations.append("💰 Low IV - Good for buying options")
        
        return recommendations
    
    def _generate_commodity_recommendations(self, predictions: Dict, seasonality: Dict) -> List[str]:
        """Generate commodity trading recommendations."""
        recommendations = []
        
        seasonal_strength = seasonality.get('seasonal_strength', 'NEUTRAL')
        recommendation = seasonality.get('recommendation', 'NEUTRAL')
        
        if recommendation == 'BULLISH':
            recommendations.append(f"📈 Bullish seasonality: {seasonal_strength} strength")
        elif recommendation == 'BEARISH':
            recommendations.append(f"📉 Bearish seasonality: {seasonal_strength} strength")
        
        next_peak = seasonality.get('next_peak_month')
        days_to_peak = seasonality.get('days_to_next_peak')
        
        if days_to_peak and days_to_peak <= 30:
            recommendations.append(f"🎯 Seasonal peak in {days_to_peak} days (Month: {next_peak})")
        
        return recommendations
    
    def _get_weather_impact(self, symbol: str, current_time: datetime) -> float:
        """Get weather impact for commodity."""
        # Would connect to weather API
        return 0.0  # Placeholder
    
    def _get_festival_impact(self, symbol: str, current_time: datetime) -> float:
        """Get festival impact for commodity."""
        month = current_time.month
        
        if symbol.upper() in ['GOLD', 'SILVER']:
            if month in [4, 8, 9, 10]:
                return 0.05  # 5% festival premium
        return 0.0
    
    def _get_crop_cycle_phase(self, symbol: str, current_time: datetime) -> str:
        """Get current crop cycle phase."""
        # Would connect to agricultural calendar
        return "normal"  # Placeholder
    
    def _get_global_correlation(self, symbol: str) -> Dict:
        """Get global market correlations."""
        # Would connect to correlation database
        return {'usd': 0.3, 'crude': 0.2}  # Placeholder
    
    def _get_equity_time_features(self, symbol: str, current_time: datetime) -> Dict:
        """Get equity-specific time features."""
        # Would connect to corporate action database
        return {
            'days_to_earnings': 15,
            'days_to_dividend': 30,
            'recent_split': False,
            'bonus_issue_pending': False
        }
    
    def _get_index_time_features(self, symbol: str, current_time: datetime) -> Dict:
        """Get index-specific time features."""
        dte = get_dte(symbol, current_time)
        
        return {
            'dte': dte,
            'expiry_week': dte <= 5,
            'month_end': current_time.day >= 25,
            'quarter_end': current_time.month in [3, 6, 9, 12] and current_time.day >= 25
        }
    
    def _apply_index_time_adjustments(self, predictions: Dict, time_features: Dict) -> Dict:
        """Apply index-specific time adjustments."""
        adjusted = predictions.copy()
        
        # Expiry week volatility
        if time_features.get('expiry_week', False):
            if 'price_prediction' in adjusted:
                adjusted['price_prediction'] = adjusted['price_prediction'] * 1.05  # 5% extra volatility
        
        # Month/Quarter end rebalancing
        if time_features.get('month_end', False) or time_features.get('quarter_end', False):
            if 'price_prediction' in adjusted:
                adjusted['price_prediction'] = adjusted['price_prediction'] * 0.98  # Slight pressure
        
        return adjusted
    
    def _get_index_expiry_impact(self, symbol: str, current_time: datetime) -> Dict:
        """Get index expiry impact."""
        dte = get_dte(symbol, current_time)
        
        return {
            'dte': dte,
            'max_pain_effect': dte <= 3,
            'rollover_pressure': dte <= 1,
            'volatility_expansion': dte <= 5
        }
    
    def _get_sector_rotation_phase(self, current_time: datetime) -> str:
        """Get current sector rotation phase."""
        month = current_time.month
        
        if month in [1, 2, 3]:
            return "early_cycle"
        elif month in [4, 5, 6]:
            return "mid_cycle"
        elif month in [7, 8, 9]:
            return "late_cycle"
        else:
            return "year_end"
    
    def _get_corporate_action_impact(self, symbol: str, current_time: datetime) -> Dict:
        """Get corporate action impact for equity."""
        # Would connect to corporate action database
        return {
            'upcoming_earnings': True,
            'dividend_date': '2024-03-15',
            'record_date': '2024-03-10',
            'ex_date': '2024-03-12',
            'impact': 'moderate'
        }
    
    def _clean_cache(self):
        """Clean old cache entries."""
        current_time = datetime.now()
        keys_to_remove = []
        
        for key, (cached_time, _) in self.prediction_cache.items():
            if (current_time - cached_time).total_seconds() > self.cache_ttl * 2:
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.prediction_cache[key]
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
