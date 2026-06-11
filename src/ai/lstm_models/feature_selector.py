import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Dynamic feature selection based on market conditions and model performance.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from sklearn.feature_selection import (
    SelectKBest, f_regression, mutual_info_regression,
    RFE, RFECV, SelectFromModel
)
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Lasso, Ridge
import xgboost as xgb
import lightgbm as lgb
from datetime import datetime

class DynamicFeatureSelector:
    """
    Intelligent feature selection that adapts to market conditions.
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or self._default_config()
        self.selected_features_history = []
        self.feature_importance_history = []
        self.performance_by_feature_set = {}
        
    def _default_config(self) -> Dict:
        """Default feature selection configuration."""
        return {
            'selection_methods': ['correlation', 'mutual_info', 'lasso', 'random_forest'],
            'max_features': 50,
            'min_features': 10,
            'correlation_threshold': 0.8,
            'importance_threshold': 0.01,
            'market_regime_aware': True,
            'regime_specific_features': True,
            'adaptive_selection': True,
            'retrain_frequency': 5,  # days
            'performance_threshold': 0.02,  # 2% improvement needed to change features
            'feature_stability_weight': 0.3,
            'ensemble_selection': True,
            'ensemble_methods': ['voting', 'weighted', 'stacking'],
            'monitor_feature_drift': True,
            'drift_threshold': 0.1
        }
    
    def select_features(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        market_regime: str = None,
        asset_type: str = None,
        current_features: List[str] = None
    ) -> Dict[str, Any]:
        """
        Select features dynamically based on current conditions.
        """
        # 1. Initial feature pruning
        X_pruned = self._prune_redundant_features(X)
        
        # 2. Get feature importance from multiple methods
        importance_scores = self._calculate_feature_importance(
            X_pruned, y, market_regime, asset_type
        )
        
        # 3. Combine importance scores
        combined_importance = self._combine_importance_scores(importance_scores)
        
        # 4. Apply market regime adjustments
        if market_regime and self.config['market_regime_aware']:
            regime_adjusted = self._apply_regime_adjustments(
                combined_importance, market_regime, asset_type
            )
            combined_importance = regime_adjusted
        
        # 5. Select final features
        selected_features = self._select_final_features(
            combined_importance, X_pruned.columns.tolist()
        )
        
        # 6. Check if we should change features
        should_change = self._should_change_features(
            selected_features, current_features
        )
        
        # 7. Prepare feature metadata
        feature_metadata = self._prepare_feature_metadata(
            selected_features, combined_importance, importance_scores
        )
        
        return {
            'selected_features': selected_features,
            'should_change': should_change,
            'feature_importance': combined_importance,
            'metadata': feature_metadata,
            'stability_score': self._calculate_stability_score(selected_features),
            'regime_specific': market_regime if market_regime else 'GENERAL'
        }
    
    def _prune_redundant_features(self, X: pd.DataFrame) -> pd.DataFrame:
        """Remove highly correlated features."""
        corr_matrix = X.corr().abs()
        upper_tri = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        
        # Find features with correlation above threshold
        to_drop = []
        for column in upper_tri.columns:
            if column in to_drop:
                continue
            
            high_corr_features = upper_tri.index[
                upper_tri[column] > self.config['correlation_threshold']
            ].tolist()
            
            # Keep the first one, drop others
            to_drop.extend([f for f in high_corr_features if f not in to_drop])
        
        return X.drop(columns=to_drop)
    
    def _calculate_feature_importance(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        regime: str = None,
        asset_type: str = None
    ) -> Dict[str, pd.Series]:
        """Calculate feature importance using multiple methods."""
        importance_scores = {}
        
        # 1. Correlation-based
        if 'correlation' in self.config['selection_methods']:
            corr_scores = abs(X.corrwith(y))
            importance_scores['correlation'] = corr_scores / corr_scores.sum()
        
        # 2. Mutual Information
        if 'mutual_info' in self.config['selection_methods']:
            try:
                mi_scores = mutual_info_regression(X, y, random_state=42)
                mi_series = pd.Series(mi_scores, index=X.columns)
                importance_scores['mutual_info'] = mi_series / mi_series.sum()
            except:
                pass
        
        # 3. Lasso (L1 regularization)
        if 'lasso' in self.config['selection_methods']:
            try:
                lasso = Lasso(alpha=0.01, random_state=42)
                lasso.fit(X, y)
                lasso_scores = pd.Series(abs(lasso.coef_), index=X.columns)
                if lasso_scores.sum() > 0:
                    importance_scores['lasso'] = lasso_scores / lasso_scores.sum()
            except:
                pass
        
        # 4. Random Forest
        if 'random_forest' in self.config['selection_methods']:
            try:
                rf = RandomForestRegressor(n_estimators=100, random_state=42)
                rf.fit(X, y)
                rf_scores = pd.Series(rf.feature_importances_, index=X.columns)
                importance_scores['random_forest'] = rf_scores / rf_scores.sum()
            except:
                pass
        
        # 5. XGBoost
        if 'xgboost' in self.config['selection_methods']:
            try:
                xgb_model = xgb.XGBRegressor(n_estimators=100, random_state=42)
                xgb_model.fit(X, y)
                xgb_scores = pd.Series(xgb_model.feature_importances_, index=X.columns)
                importance_scores['xgboost'] = xgb_scores / xgb_scores.sum()
            except:
                pass
        
        # 6. LightGBM
        if 'lightgbm' in self.config['selection_methods']:
            try:
                lgb_model = lgb.LGBMRegressor(n_estimators=100, random_state=42)
                lgb_model.fit(X, y)
                lgb_scores = pd.Series(lgb_model.feature_importances_, index=X.columns)
                importance_scores['lightgbm'] = lgb_scores / lgb_scores.sum()
            except:
                pass
        
        # 7. Recursive Feature Elimination
        if 'rfe' in self.config['selection_methods']:
            try:
                estimator = RandomForestRegressor(n_estimators=50, random_state=42)
                rfe = RFE(estimator, n_features_to_select=20)
                rfe.fit(X, y)
                rfe_scores = pd.Series(rfe.ranking_, index=X.columns)
                # Convert ranking to importance (lower rank = more important)
                max_rank = rfe_scores.max()
                rfe_importance = (max_rank - rfe_scores + 1) / max_rank
                importance_scores['rfe'] = rfe_importance / rfe_importance.sum()
            except:
                pass
        
        return importance_scores
    
    def _combine_importance_scores(self, importance_scores: Dict[str, pd.Series]) -> pd.Series:
        """Combine importance scores from multiple methods."""
        if not importance_scores:
            return pd.Series()
        
        # Initialize combined scores
        combined = pd.Series(0.0, index=list(importance_scores.values())[0].index)
        method_weights = self._get_method_weights()
        
        # Weighted combination
        for method, scores in importance_scores.items():
            weight = method_weights.get(method, 1.0)
            combined = combined + (scores * weight)
        
        # Normalize
        if combined.sum() > 0:
            combined = combined / combined.sum()
        
        return combined.sort_values(ascending=False)
    
    def _get_method_weights(self) -> Dict[str, float]:
        """Get weights for different feature selection methods."""
        # Base weights
        weights = {
            'correlation': 0.8,
            'mutual_info': 1.0,
            'lasso': 1.2,
            'random_forest': 1.5,
            'xgboost': 1.5,
            'lightgbm': 1.5,
            'rfe': 1.3
        }
        
        return weights
    
    def _apply_regime_adjustments(
        self,
        importance_scores: pd.Series,
        regime: str,
        asset_type: str = None
    ) -> pd.Series:
        """Adjust feature importance based on market regime."""
        adjusted = importance_scores.copy()
        
        # Regime-specific feature boosts
        regime_boosts = self._get_regime_boosts(regime, asset_type)
        
        for feature_pattern, boost_factor in regime_boosts.items():
            matching_features = [
                feature for feature in adjusted.index
                if feature_pattern in feature.lower()
            ]
            
            for feature in matching_features:
                if feature in adjusted.index:
                    adjusted[feature] = adjusted[feature] * boost_factor
        
        # Renormalize
        if adjusted.sum() > 0:
            adjusted = adjusted / adjusted.sum()
        
        return adjusted.sort_values(ascending=False)
    
    def _get_regime_boosts(self, regime: str, asset_type: str = None) -> Dict[str, float]:
        """Get feature boost factors for specific regime."""
        boosts = {}
        
        if regime == 'BULL_TREND':
            boosts = {
                'momentum': 1.3,
                'trend': 1.4,
                'volume': 1.2,
                'volatility': 0.8,
                'mean_reversion': 0.7
            }
        elif regime == 'BEAR_TREND':
            boosts = {
                'volatility': 1.4,
                'risk': 1.3,
                'downside': 1.5,
                'momentum': 0.8,
                'trend': 0.9
            }
        elif regime == 'HIGH_VOLATILITY':
            boosts = {
                'volatility': 1.6,
                'atr': 1.5,
                'range': 1.4,
                'iv': 1.5,
                'theta': 1.3,
                'mean_reversion': 0.6
            }
        elif regime == 'LOW_VOLATILITY':
            boosts = {
                'mean_reversion': 1.4,
                'range': 0.7,
                'volatility': 0.6,
                'trend': 1.1,
                'volume': 1.2
            }
        elif regime == 'SIDEWAYS':
            boosts = {
                'range': 1.5,
                'support': 1.4,
                'resistance': 1.4,
                'mean_reversion': 1.6,
                'oscillator': 1.3,
                'trend': 0.7
            }
        
        # Asset type specific adjustments
        if asset_type == 'options':
            boosts.update({
                'iv': 1.8,
                'theta': 1.6,
                'gamma': 1.4,
                'vega': 1.5
            })
        elif asset_type == 'commodity':
            boosts.update({
                'seasonal': 1.7,
                'inventory': 1.6,
                'spread': 1.5,
                'weather': 1.4
            })
        
        return boosts
    
    def _select_final_features(
        self,
        importance_scores: pd.Series,
        all_features: List[str]
    ) -> List[str]:
        """Select final features based on importance scores."""
        # Apply importance threshold
        threshold = self.config['importance_threshold']
        important_features = importance_scores[importance_scores >= threshold].index.tolist()
        
        # Ensure we have between min and max features
        min_features = self.config['min_features']
        max_features = self.config['max_features']
        
        if len(important_features) < min_features:
            # Take top min_features
            important_features = importance_scores.head(min_features).index.tolist()
        elif len(important_features) > max_features:
            # Take top max_features
            important_features = importance_scores.head(max_features).index.tolist()
        
        # Ensure diversity of feature types
        final_features = self._ensure_feature_diversity(important_features)
        
        return final_features
    
    def _ensure_feature_diversity(self, features: List[str]) -> List[str]:
        """Ensure we have diverse feature types."""
        feature_categories = {
            'price': ['open', 'high', 'low', 'close', 'returns'],
            'volume': ['volume', 'obv', 'mfi'],
            'volatility': ['volatility', 'atr', 'range', 'bb_width'],
            'trend': ['sma', 'ema', 'macd', 'adx'],
            'momentum': ['rsi', 'stochastic', 'williams', 'cci'],
            'oscillator': ['rsi', 'stochastic', 'cci', 'mfi'],
            'time': ['dte', 'theta', 'week', 'month', 'quarter'],
            'iv': ['iv', 'iv_rank', 'iv_percentile'],
            'greeks': ['delta', 'gamma', 'theta', 'vega'],
            'seasonal': ['seasonal', 'month_sin', 'month_cos'],
            'fundamental': ['pe', 'pb', 'roe', 'debt_equity']
        }
        
        # Count features by category
        category_counts = {category: 0 for category in feature_categories.keys()}
        
        for feature in features:
            for category, keywords in feature_categories.items():
                if any(keyword in feature.lower() for keyword in keywords):
                    category_counts[category] += 1
        
        # Add missing important categories
        final_features = features.copy()
        
        for category, count in category_counts.items():
            if count == 0:
                # Try to find a feature from this category
                for cat_feature in feature_categories[category]:
                    # Look for similar features that might exist
                    potential_features = [f for f in self._get_all_possible_features() 
                                         if cat_feature in f.lower()]
                    
                    if potential_features:
                        # Add the most important one that's not already selected
                        for pf in potential_features:
                            if pf not in final_features:
                                final_features.append(pf)
                                break
        
        return list(set(final_features))[:self.config['max_features']]
    
    def _get_all_possible_features(self) -> List[str]:
        """Get list of all possible features (would be loaded from config)."""
        # This would typically load from a feature registry
        return [
            'open', 'high', 'low', 'close', 'volume', 'returns', 'log_returns',
            'sma_20', 'sma_50', 'sma_200', 'ema_12', 'ema_26', 'rsi', 'macd',
            'bb_upper', 'bb_middle', 'bb_lower', 'bb_width', 'atr', 'obv',
            'mfi', 'adx', 'cci', 'williams_r', 'stochastic_k', 'stochastic_d',
            'day_of_week', 'month', 'quarter', 'iv', 'iv_rank', 'iv_percentile',
            'dte', 'theta', 'delta', 'gamma', 'vega', 'moneyness', 'hv_20',
            'month_sin', 'month_cos', 'seasonal_score', 'inventory_level'
        ]
    
    def _should_change_features(
        self,
        new_features: List[str],
        current_features: List[str] = None
    ) -> bool:
        """Determine if we should change the feature set."""
        if not current_features:
            return True
        
        # Calculate feature set similarity
        similarity = len(set(new_features) & set(current_features)) / len(set(new_features) | set(current_features))
        
        # Check performance history
        recent_performance = self._get_recent_performance()
        
        # Decision logic
        if similarity < 0.5:
            # Very different feature set
            if recent_performance.get('trend', 'stable') == 'declining':
                return True
            else:
                return False
        elif similarity < 0.7:
            # Moderately different
            performance_improvement_needed = self.config['performance_threshold']
            current_perf = recent_performance.get('current', 0.5)
            avg_perf = recent_performance.get('average', 0.5)
            
            if current_perf < avg_perf - performance_improvement_needed:
                return True
        
        return False
    
    def _get_recent_performance(self) -> Dict[str, float]:
        """Get recent model performance."""
        if not self.performance_by_feature_set:
            return {'current': 0.5, 'average': 0.5, 'trend': 'stable'}
        
        # Get last 5 performance records
        recent_perf = list(self.performance_by_feature_set.values())[-5:]
        
        if not recent_perf:
            return {'current': 0.5, 'average': 0.5, 'trend': 'stable'}
        
        current = recent_perf[-1]
        average = np.mean(recent_perf)
        
        # Determine trend
        if len(recent_perf) >= 3:
            trend = 'improving' if recent_perf[-1] > recent_perf[-3] else 'declining'
        else:
            trend = 'stable'
        
        return {
            'current': current,
            'average': average,
            'trend': trend
        }
    
    def _prepare_feature_metadata(
        self,
        selected_features: List[str],
        importance_scores: pd.Series,
        method_scores: Dict[str, pd.Series]
    ) -> Dict[str, Any]:
        """Prepare metadata about selected features."""
        metadata = {
            'selection_timestamp': datetime.now().isoformat(),
            'num_features': len(selected_features),
            'feature_categories': self._categorize_features(selected_features),
            'importance_distribution': {
                'top_5': importance_scores.head(5).to_dict(),
                'bottom_5': importance_scores.tail(5).to_dict(),
                'mean_importance': importance_scores.mean(),
                'std_importance': importance_scores.std()
            },
            'method_agreement': self._calculate_method_agreement(method_scores),
            'feature_stability': self._calculate_feature_stability(selected_features)
        }
        
        return metadata
    
    def _categorize_features(self, features: List[str]) -> Dict[str, List[str]]:
        """Categorize features by type."""
        categories = {
            'price': [],
            'volume': [],
            'technical': [],
            'time': [],
            'volatility': [],
            'options': [],
            'seasonal': [],
            'fundamental': [],
            'other': []
        }
        
        category_patterns = {
            'price': ['open', 'high', 'low', 'close', 'returns'],
            'volume': ['volume', 'obv', 'mfi'],
            'technical': ['sma', 'ema', 'rsi', 'macd', 'stochastic', 'cci', 'adx'],
            'time': ['dte', 'theta', 'day', 'week', 'month', 'quarter', 'year'],
            'volatility': ['volatility', 'atr', 'range', 'bb_width', 'iv'],
            'options': ['delta', 'gamma', 'theta', 'vega', 'moneyness'],
            'seasonal': ['seasonal', 'month_sin', 'month_cos'],
            'fundamental': ['pe', 'pb', 'roe', 'eps', 'debt']
        }
        
        for feature in features:
            categorized = False
            for category, patterns in category_patterns.items():
                if any(pattern in feature.lower() for pattern in patterns):
                    categories[category].append(feature)
                    categorized = True
                    break
            
            if not categorized:
                categories['other'].append(feature)
        
        return {k: v for k, v in categories.items() if v}
    
    def _calculate_method_agreement(self, method_scores: Dict[str, pd.Series]) -> Dict[str, float]:
        """Calculate agreement between different feature selection methods."""
        if len(method_scores) < 2:
            return {}
        
        methods = list(method_scores.keys())
        agreement_matrix = np.zeros((len(methods), len(methods)))
        
        for i, method1 in enumerate(methods):
            for j, method2 in enumerate(methods):
                if i >= j:
                    continue
                
                # Get top 20 features from each method
                top1 = set(method_scores[method1].head(20).index)
                top2 = set(method_scores[method2].head(20).index)
                
                # Calculate Jaccard similarity
                similarity = len(top1 & top2) / len(top1 | top2)
                agreement_matrix[i, j] = similarity
                agreement_matrix[j, i] = similarity
        
        # Average agreement for each method
        avg_agreement = {}
        for i, method in enumerate(methods):
            # Exclude self-agreement (diagonal)
            other_indices = [j for j in range(len(methods)) if j != i]
            avg_agreement[method] = agreement_matrix[i, other_indices].mean()
        
        return avg_agreement
    
    def _calculate_feature_stability(self, features: List[str]) -> float:
        """Calculate how stable the feature set is compared to history."""
        if not self.selected_features_history:
            return 1.0  # First selection
        
        # Compare with last 3 selections
        recent_selections = self.selected_features_history[-3:]
        
        stabilities = []
        for prev_features in recent_selections:
            similarity = len(set(features) & set(prev_features)) / len(set(features) | set(prev_features))
            stabilities.append(similarity)
        
        return np.mean(stabilities) if stabilities else 1.0
    
    def _calculate_stability_score(self, features: List[str]) -> float:
        """Calculate overall stability score."""
        stability = self._calculate_feature_stability(features)
        
        # Update history
        self.selected_features_history.append(features)
        
        # Keep only recent history
        if len(self.selected_features_history) > 10:
            self.selected_features_history.pop(0)
        
        return stability
    
    def update_performance(
        self,
        feature_set: List[str],
        performance: float,
        metric: str = 'r2'
    ):
        """Update performance for a feature set."""
        feature_set_key = ','.join(sorted(feature_set))
        self.performance_by_feature_set[feature_set_key] = performance
        
        # Keep only recent performance records
        if len(self.performance_by_feature_set) > 20:
            # Remove oldest
            oldest_key = list(self.performance_by_feature_set.keys())[0]
            del self.performance_by_feature_set[oldest_key]
    
    def detect_feature_drift(self, X: pd.DataFrame) -> Dict[str, Any]:
        """Detect feature drift in new data."""
        if not self.feature_importance_history:
            return {'drift_detected': False, 'drift_score': 0.0}
        
        # Get recent feature importance
        recent_importance = self.feature_importance_history[-1]
        
        # Calculate current feature statistics
        current_stats = {}
        for feature in X.columns:
            if feature in recent_importance.index:
                current_stats[feature] = {
                    'mean': X[feature].mean(),
                    'std': X[feature].std(),
                    'skew': X[feature].skew()
                }
        
        # Compare with historical patterns (simplified)
        drift_score = 0.0
        for feature, stats in current_stats.items():
            # Simple drift detection: check if stats are within 2 std of historical
            # In practice, would use more sophisticated methods
            pass
        
        drift_detected = drift_score > self.config['drift_threshold']
        
        return {
            'drift_detected': drift_detected,
            'drift_score': drift_score,
            'affected_features': []  # Would list features with significant drift
        }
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
