import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Comprehensive model performance analysis and diagnostics.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import json
import warnings
warnings.filterwarnings('ignore')

class ModelPerformanceAnalyzer:
    """
    Analyze model performance with detailed diagnostics.
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or self._default_config()
        self.performance_history = {}
        self.error_analysis = {}
        self.feature_contributions = {}
        
    def _default_config(self) -> Dict:
        """Default performance analysis configuration."""
        return {
            'metrics': ['mse', 'rmse', 'mae', 'r2', 'mape', 'direction_accuracy'],
            'rolling_window': 20,
            'significance_level': 0.05,
            'error_distribution_bins': 20,
            'residual_analysis': True,
            'feature_contribution_analysis': True,
            'regime_performance_tracking': True,
            'outlier_detection': True,
            'performance_decay_monitoring': True,
            'compare_with_benchmarks': True,
            'benchmarks': ['buy_hold', 'random', 'ma_crossover'],
            'save_plots': True,
            'plot_format': 'png',
            'report_frequency': 'daily'
        }
    
    def analyze_performance(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        model_name: str,
        X_test: Optional[np.ndarray] = None,
        feature_names: Optional[List[str]] = None,
        timestamps: Optional[pd.DatetimeIndex] = None,
        market_regime: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive performance analysis.
        """
        analysis = {
            'model_name': model_name,
            'analysis_timestamp': datetime.now().isoformat(),
            'sample_size': len(y_true)
        }
        
        # 1. Calculate metrics
        metrics = self._calculate_metrics(y_true, y_pred)
        analysis['metrics'] = metrics
        
        # 2. Error analysis
        errors = self._analyze_errors(y_true, y_pred)
        analysis['error_analysis'] = errors
        
        # 3. Direction accuracy
        direction_stats = self._analyze_direction_accuracy(y_true, y_pred)
        analysis['direction_analysis'] = direction_stats
        
        # 4. Residual analysis
        if self.config['residual_analysis']:
            residuals = self._analyze_residuals(y_true, y_pred)
            analysis['residual_analysis'] = residuals
        
        # 5. Feature contribution analysis
        if self.config['feature_contribution_analysis'] and X_test is not None and feature_names:
            feature_contrib = self._analyze_feature_contributions(
                X_test, y_true, y_pred, feature_names
            )
            analysis['feature_contributions'] = feature_contrib
        
        # 6. Regime-specific performance
        if self.config['regime_performance_tracking'] and market_regime:
            regime_perf = self._analyze_regime_performance(
                y_true, y_pred, market_regime
            )
            analysis['regime_performance'] = regime_perf
        
        # 7. Outlier detection in predictions
        if self.config['outlier_detection']:
            outliers = self._detect_prediction_outliers(y_true, y_pred)
            analysis['outliers'] = outliers
        
        # 8. Performance over time
        if timestamps is not None and len(timestamps) == len(y_true):
            time_perf = self._analyze_performance_over_time(
                y_true, y_pred, timestamps
            )
            analysis['time_analysis'] = time_perf
        
        # 9. Compare with benchmarks
        if self.config['compare_with_benchmarks']:
            benchmark_comparison = self._compare_with_benchmarks(
                y_true, y_pred, timestamps
            )
            analysis['benchmark_comparison'] = benchmark_comparison
        
        # 10. Performance decay monitoring
        if self.config['performance_decay_monitoring']:
            decay_metrics = self._monitor_performance_decay(
                y_true, y_pred, model_name
            )
            analysis['performance_decay'] = decay_metrics
        
        # 11. Generate insights
        insights = self._generate_insights(analysis)
        analysis['insights'] = insights
        
        # 12. Recommendations
        recommendations = self._generate_recommendations(analysis)
        analysis['recommendations'] = recommendations
        
        # 13. Update history
        self._update_performance_history(model_name, analysis)
        
        return analysis
    
    def _calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """Calculate various performance metrics."""
        from sklearn.metrics import (
            mean_squared_error, mean_absolute_error, r2_score,
            mean_absolute_percentage_error
        )
        
        metrics = {}
        
        # Basic regression metrics
        if 'mse' in self.config['metrics']:
            metrics['mse'] = mean_squared_error(y_true, y_pred)
        
        if 'rmse' in self.config['metrics']:
            metrics['rmse'] = np.sqrt(mean_squared_error(y_true, y_pred))
        
        if 'mae' in self.config['metrics']:
            metrics['mae'] = mean_absolute_error(y_true, y_pred)
        
        if 'r2' in self.config['metrics']:
            metrics['r2'] = r2_score(y_true, y_pred)
        
        if 'mape' in self.config['metrics']:
            try:
                metrics['mape'] = mean_absolute_percentage_error(y_true, y_pred) * 100
            except:
                # Handle zero values
                mask = y_true != 0
                if mask.any():
                    metrics['mape'] = mean_absolute_percentage_error(
                        y_true[mask], y_pred[mask]
                    ) * 100
                else:
                    metrics['mape'] = np.nan
        
        # Additional custom metrics
        if 'direction_accuracy' in self.config['metrics']:
            if len(y_true) > 1:
                true_dir = np.diff(y_true) > 0
                pred_dir = np.diff(y_pred) > 0
                metrics['direction_accuracy'] = np.mean(true_dir == pred_dir)
            else:
                metrics['direction_accuracy'] = np.nan
        
        # Profit/loss if trading signals were generated
        if len(y_true) > 1:
            # Simulate simple trading based on predictions
            signals = np.where(np.diff(y_pred) > 0, 1, -1)
            returns = np.diff(y_true) / y_true[:-1]
            strategy_returns = signals * returns
            
            metrics['strategy_return'] = np.prod(1 + strategy_returns) - 1
            metrics['sharpe_ratio'] = self._calculate_sharpe_ratio(strategy_returns)
            metrics['max_drawdown'] = self._calculate_max_drawdown(strategy_returns)
            metrics['win_rate'] = np.mean(strategy_returns > 0)
            metrics['profit_factor'] = (
                abs(strategy_returns[strategy_returns > 0].sum()) / 
                abs(strategy_returns[strategy_returns < 0].sum())
                if strategy_returns[strategy_returns < 0].sum() != 0 else np.inf
            )
        
        return metrics
    
    def _analyze_errors(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
        """Analyze prediction errors in detail."""
        errors = y_pred - y_true
        abs_errors = np.abs(errors)
        rel_errors = abs_errors / np.abs(y_true)
        
        error_stats = {
            'mean_error': float(np.mean(errors)),
            'std_error': float(np.std(errors)),
            'mean_abs_error': float(np.mean(abs_errors)),
            'median_abs_error': float(np.median(abs_errors)),
            'max_error': float(np.max(abs_errors)),
            'min_error': float(np.min(abs_errors)),
            'error_skewness': float(pd.Series(errors).skew()),
            'error_kurtosis': float(pd.Series(errors).kurtosis()),
            'error_distribution': self._get_error_distribution(errors),
            'largest_errors': self._get_largest_errors(y_true, y_pred, errors, n=10)
        }
        
        # Error by magnitude
        magnitude_bins = pd.qcut(y_true, q=4, labels=['Very Low', 'Low', 'High', 'Very High'])
        error_by_magnitude = {}
        for bin_label in ['Very Low', 'Low', 'High', 'Very High']:
            mask = magnitude_bins == bin_label
            if mask.any():
                error_by_magnitude[bin_label] = {
                    'mean_error': float(np.mean(errors[mask])),
                    'std_error': float(np.std(errors[mask])),
                    'count': int(mask.sum())
                }
        
        error_stats['error_by_magnitude'] = error_by_magnitude
        
        return error_stats
    
    def _analyze_direction_accuracy(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
        """Analyze direction prediction accuracy."""
        if len(y_true) <= 1:
            return {}
        
        true_changes = np.diff(y_true)
        pred_changes = np.diff(y_pred)
        
        # Direction accuracy
        correct_directions = (true_changes > 0) == (pred_changes > 0)
        direction_accuracy = np.mean(correct_directions)
        
        # Confusion matrix
        true_up = true_changes > 0
        pred_up = pred_changes > 0
        
        tp = np.sum(true_up & pred_up)  # True Positive
        fp = np.sum(~true_up & pred_up)  # False Positive
        tn = np.sum(~true_up & ~pred_up)  # True Negative
        fn = np.sum(true_up & ~pred_up)  # False Negative
        
        # Additional stats
        up_capture = np.sum(pred_changes[true_up]) / np.sum(true_changes[true_up]) if np.sum(true_changes[true_up]) != 0 else 0
        down_capture = np.sum(pred_changes[~true_up]) / np.sum(true_changes[~true_up]) if np.sum(true_changes[~true_up]) != 0 else 0
        
        return {
            'direction_accuracy': float(direction_accuracy),
            'confusion_matrix': {
                'true_positive': int(tp),
                'false_positive': int(fp),
                'true_negative': int(tn),
                'false_negative': int(fn)
            },
            'precision': tp / (tp + fp) if (tp + fp) > 0 else 0,
            'recall': tp / (tp + fn) if (tp + fn) > 0 else 0,
            'f1_score': 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) > 0 else 0,
            'up_capture_ratio': float(up_capture),
            'down_capture_ratio': float(down_capture),
            'total_captured_move': float(np.sum(pred_changes) / np.sum(true_changes)) if np.sum(true_changes) != 0 else 0
        }
    
    def _analyze_residuals(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
        """Analyze residuals for model diagnostics."""
        residuals = y_pred - y_true
        
        # Normality tests
        from scipy import stats
        shapiro_stat, shapiro_p = stats.shapiro(residuals[:5000])  # Shapiro-Wilk limit
        jarque_bera_stat, jarque_bera_p = stats.jarque_bera(residuals)
        
        # Autocorrelation
        from statsmodels.tsa.stattools import acf
        resid_acf = acf(residuals, nlags=10)
        
        # Heteroscedasticity (Breusch-Pagan test would be here)
        # For simplicity, calculate correlation between residuals and predictions
        hetero_corr = np.corrcoef(np.abs(residuals), y_pred)[0, 1]
        
        return {
            'residual_mean': float(np.mean(residuals)),
            'residual_std': float(np.std(residuals)),
            'residual_skewness': float(stats.skew(residuals)),
            'residual_kurtosis': float(stats.kurtosis(residuals)),
            'normality_tests': {
                'shapiro_wilk': {'statistic': float(shapiro_stat), 'p_value': float(shapiro_p)},
                'jarque_bera': {'statistic': float(jarque_bera_stat), 'p_value': float(jarque_bera_p)}
            },
            'autocorrelation': {
                f'lag_{i}': float(resid_acf[i]) for i in range(1, min(6, len(resid_acf)))
            },
            'heteroscedasticity': {
                'correlation_with_predictions': float(hetero_corr),
                'is_homoscedastic': abs(hetero_corr) < 0.1
            },
            'residual_stationarity': self._check_residual_stationarity(residuals)
        }
    
    def _analyze_feature_contributions(
        self,
        X_test: np.ndarray,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        feature_names: List[str]
    ) -> Dict[str, Any]:
        """Analyze feature contributions to predictions."""
        # Use simple linear model for interpretability
        from sklearn.linear_model import LinearRegression
        
        # Fit linear model to approximate feature importance
        lin_model = LinearRegression()
        lin_model.fit(X_test, y_pred)
        
        feature_contributions = pd.Series(
            lin_model.coef_,
            index=feature_names[:len(lin_model.coef_)]
        ).sort_values(key=abs, ascending=False)
        
        # Calculate permutation importance
        from sklearn.inspection import permutation_importance
        # Note: This can be slow for large datasets
        
        # Calculate feature correlation with errors
        errors = y_pred - y_true
        error_correlations = {}
        for i, feature in enumerate(feature_names):
            if i < X_test.shape[1]:
                corr = np.corrcoef(X_test[:, i], errors)[0, 1]
                error_correlations[feature] = float(corr)
        
        return {
            'linear_coefficients': feature_contributions.to_dict(),
            'absolute_contributions': feature_contributions.abs().to_dict(),
            'error_correlations': error_correlations,
            'top_positive_features': feature_contributions.head(5).to_dict(),
            'top_negative_features': feature_contributions.tail(5).to_dict(),
            'most_volatile_features': self._identify_volatile_features(X_test, feature_names)
        }
    
    def _analyze_regime_performance(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        regime: str
    ) -> Dict[str, Any]:
        """Analyze performance in specific market regime."""
        # This would use regime labels for each prediction
        # For now, return placeholder
        return {
            'regime': regime,
            'sample_size': len(y_true),
            'notes': 'Regime-specific analysis requires regime labels for each prediction'
        }
    
    def _detect_prediction_outliers(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
        """Detect outliers in predictions."""
        errors = y_pred - y_true
        abs_errors = np.abs(errors)
        
        # Use IQR method for outlier detection
        q1 = np.percentile(abs_errors, 25)
        q3 = np.percentile(abs_errors, 75)
        iqr = q3 - q1
        outlier_threshold = q3 + 1.5 * iqr
        
        outliers_mask = abs_errors > outlier_threshold
        num_outliers = np.sum(outliers_mask)
        
        if num_outliers > 0:
            outlier_indices = np.where(outliers_mask)[0]
            outlier_details = []
            
            for idx in outlier_indices[:10]:  # Limit to first 10
                outlier_details.append({
                    'index': int(idx),
                    'true_value': float(y_true[idx]),
                    'predicted_value': float(y_pred[idx]),
                    'error': float(errors[idx]),
                    'abs_error': float(abs_errors[idx])
                })
            
            # Analyze outlier patterns
            outlier_analysis = {
                'count': int(num_outliers),
                'percentage': float(num_outliers / len(y_true) * 100),
                'mean_error_outliers': float(np.mean(abs_errors[outliers_mask])),
                'mean_error_non_outliers': float(np.mean(abs_errors[~outliers_mask])),
                'details': outlier_details,
                'common_characteristics': self._analyze_outlier_patterns(
                    y_true, y_pred, outliers_mask
                )
            }
        else:
            outlier_analysis = {
                'count': 0,
                'percentage': 0.0,
                'message': 'No outliers detected'
            }
        
        return outlier_analysis
    
    def _analyze_performance_over_time(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        timestamps: pd.DatetimeIndex
    ) -> Dict[str, Any]:
        """Analyze how performance changes over time."""
        # Create DataFrame with dates
        df = pd.DataFrame({
            'date': timestamps,
            'true': y_true,
            'pred': y_pred,
            'error': y_pred - y_true,
            'abs_error': np.abs(y_pred - y_true)
        })
        
        # Resample by different time periods
        performance_by_period = {}
        
        for period in ['D', 'W', 'M']:
            resampled = df.set_index('date').resample(period)
            
            period_stats = {
                'mean_abs_error': resampled['abs_error'].mean().tolist(),
                'direction_accuracy': self._calculate_rolling_direction_accuracy(
                    resampled['true'].mean(), resampled['pred'].mean()
                ),
                'r2_score': self._calculate_rolling_r2(
                    resampled['true'].mean(), resampled['pred'].mean()
                )
            }
            
            performance_by_period[period] = period_stats
        
        # Rolling performance
        window = self.config['rolling_window']
        rolling_mae = df['abs_error'].rolling(window=window).mean()
        rolling_r2 = self._calculate_rolling_r2(df['true'], df['pred'], window)
        
        # Performance trends
        trend_analysis = self._analyze_performance_trends(rolling_mae, rolling_r2)
        
        return {
            'performance_by_period': performance_by_period,
            'rolling_mae': rolling_mae.dropna().tolist(),
            'rolling_r2': rolling_r2.dropna().tolist(),
            'trend_analysis': trend_analysis,
            'best_period': min(performance_by_period.keys(), 
                              key=lambda x: performance_by_period[x]['mean_abs_error'][-1]),
            'worst_period': max(performance_by_period.keys(), 
                               key=lambda x: performance_by_period[x]['mean_abs_error'][-1])
        }
    
    def _compare_with_benchmarks(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        timestamps: Optional[pd.DatetimeIndex] = None
    ) -> Dict[str, Any]:
        """Compare model performance with benchmarks."""
        benchmark_results = {}
        
        # 1. Buy and Hold
        if 'buy_hold' in self.config['benchmarks']:
            if timestamps is not None and len(y_true) > 1:
                buy_hold_return = (y_true[-1] - y_true[0]) / y_true[0]
                benchmark_results['buy_hold'] = {
                    'return': float(buy_hold_return),
                    'sharpe_ratio': self._calculate_sharpe_ratio(np.diff(y_true) / y_true[:-1])
                }
        
        # 2. Random prediction
        if 'random' in self.config['benchmarks']:
            np.random.seed(42)
            random_pred = np.random.normal(np.mean(y_true), np.std(y_true), len(y_true))
            random_metrics = self._calculate_metrics(y_true, random_pred)
            benchmark_results['random'] = random_metrics
        
        # 3. Moving Average Crossover
        if 'ma_crossover' in self.config['benchmarks'] and len(y_true) > 50:
            ma_short = pd.Series(y_true).rolling(10).mean()
            ma_long = pd.Series(y_true).rolling(30).mean()
            ma_signals = np.where(ma_short > ma_long, 1, -1)
            
            if len(y_true) > 1:
                returns = np.diff(y_true) / y_true[:-1]
                ma_returns = ma_signals[:-1] * returns
                
                benchmark_results['ma_crossover'] = {
                    'return': float(np.prod(1 + ma_returns) - 1),
                    'sharpe_ratio': self._calculate_sharpe_ratio(ma_returns),
                    'win_rate': float(np.mean(ma_returns > 0))
                }
        
        # Calculate model performance for comparison
        model_return = 0
        if len(y_true) > 1:
            # Simple trading based on prediction direction
            signals = np.where(np.diff(y_pred) > 0, 1, -1)
            returns = np.diff(y_true) / y_true[:-1]
            model_returns = signals * returns
            model_return = np.prod(1 + model_returns) - 1
        
        # Comparison summary
        comparison = {}
        for benchmark, results in benchmark_results.items():
            if 'return' in results:
                comparison[benchmark] = {
                    'outperformance': float(model_return - results['return']),
                    'relative_performance': float(model_return / results['return'] 
                                                if results['return'] != 0 else np.inf)
                }
        
        return {
            'benchmark_results': benchmark_results,
            'comparison': comparison,
            'model_outperforms': all(
                comp['outperformance'] > 0 
                for comp in comparison.values() 
                if 'outperformance' in comp
            )
        }
    
    def _monitor_performance_decay(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        model_name: str
    ) -> Dict[str, Any]:
        """Monitor if model performance is decaying over time."""
        if model_name not in self.performance_history:
            return {'decay_detected': False, 'decay_score': 0.0}
        
        # Get recent performance metrics
        recent_perf = self.performance_history[model_name][-5:]  # Last 5 periods
        
        if len(recent_perf) < 3:
            return {'decay_detected': False, 'decay_score': 0.0}
        
        # Calculate current performance
        current_metrics = self._calculate_metrics(y_true, y_pred)
        current_r2 = current_metrics.get('r2', 0)
        
        # Calculate decay score
        decay_scores = []
        for period in ['r2', 'direction_accuracy', 'mae']:
            if period in current_metrics:
                # Get historical values for this metric
                historical_values = [
                    perf.get('metrics', {}).get(period, 0)
                    for perf in recent_perf
                ]
                
                if len(historical_values) >= 3:
                    # Calculate trend
                    from scipy import stats
                    slope, _, _, _, _ = stats.linregress(
                        range(len(historical_values)), historical_values
                    )
                    
                    if period == 'mae':  # Higher is worse
                        decay_scores.append(slope)  # Positive slope = decay
                    else:  # Higher is better
                        decay_scores.append(-slope)  # Negative slope = decay
        
        decay_score = np.mean(decay_scores) if decay_scores else 0.0
        decay_detected = decay_score > 0.05  # 5% decay threshold
        
        return {
            'decay_detected': decay_detected,
            'decay_score': float(decay_score),
            'current_r2': float(current_r2),
            'average_historical_r2': float(np.mean([
                perf.get('metrics', {}).get('r2', 0) 
                for perf in recent_perf
            ])),
            'trend': 'DECLINING' if decay_detected else 'STABLE' if abs(decay_score) < 0.02 else 'IMPROVING'
        }
    
    def _generate_insights(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate insights from performance analysis."""
        insights = []
        
        metrics = analysis.get('metrics', {})
        error_analysis = analysis.get('error_analysis', {})
        direction_analysis = analysis.get('direction_analysis', {})
        
        # Insight 1: Overall performance
        r2 = metrics.get('r2', 0)
        if r2 > 0.8:
            insights.append("🎯 Excellent predictive power (R² > 0.8)")
        elif r2 > 0.6:
            insights.append("✅ Good predictive power (R² > 0.6)")
        elif r2 > 0.4:
            insights.append("⚠️ Moderate predictive power (R² > 0.4)")
        else:
            insights.append("❌ Poor predictive power (R² < 0.4)")
        
        # Insight 2: Direction accuracy
        dir_acc = direction_analysis.get('direction_accuracy', 0)
        if dir_acc > 0.7:
            insights.append(f"📈 Strong direction accuracy ({dir_acc:.1%})")
        elif dir_acc > 0.55:
            insights.append(f"📊 Moderate direction accuracy ({dir_acc:.1%})")
        else:
            insights.append(f"📉 Weak direction accuracy ({dir_acc:.1%})")
        
        # Insight 3: Error distribution
        error_skew = error_analysis.get('error_skewness', 0)
        if abs(error_skew) > 1:
            insights.append(f"⚖️ Error distribution is skewed ({error_skew:.2f})")
        
        # Insight 4: Largest errors
        largest_errors = error_analysis.get('largest_errors', [])
        if largest_errors:
            avg_large_error = np.mean([e['abs_error'] for e in largest_errors])
            insights.append(f"🚨 Large errors average {avg_large_error:.2%}")
        
        # Insight 5: Feature contributions
        feature_contrib = analysis.get('feature_contributions', {})
        if feature_contrib:
            top_features = feature_contrib.get('top_positive_features', {})
            if top_features:
                top_feature = list(top_features.keys())[0]
                insights.append(f"🔍 Most influential feature: {top_feature}")
        
        return insights
    
    def _generate_recommendations(self, analysis: Dict[str, Any]) -> List[Dict[str, str]]:
        """Generate recommendations for model improvement."""
        recommendations = []
        
        metrics = analysis.get('metrics', {})
        error_analysis = analysis.get('error_analysis', {})
        residual_analysis = analysis.get('residual_analysis', {})
        outliers = analysis.get('outliers', {})
        
        # Recommendation 1: Based on R²
        r2 = metrics.get('r2', 0)
        if r2 < 0.3:
            recommendations.append({
                'priority': 'HIGH',
                'action': 'Consider retraining with more data or different features',
                'reason': f'Low R² score ({r2:.3f})'
            })
        
        # Recommendation 2: Based on error skewness
        error_skew = error_analysis.get('error_skewness', 0)
        if abs(error_skew) > 0.5:
            recommendations.append({
                'priority': 'MEDIUM',
                'action': 'Apply error transformation or weighted loss function',
                'reason': f'Skewed errors ({error_skew:.2f})'
            })
        
        # Recommendation 3: Based on residuals
        if residual_analysis:
            hetero_corr = residual_analysis.get('heteroscedasticity', {}).get('correlation_with_predictions', 0)
            if abs(hetero_corr) > 0.2:
                recommendations.append({
                    'priority': 'MEDIUM',
                    'action': 'Address heteroscedasticity in model',
                    'reason': f'Errors correlate with predictions ({hetero_corr:.2f})'
                })
        
        # Recommendation 4: Based on outliers
        outlier_percentage = outliers.get('percentage', 0)
        if outlier_percentage > 10:
            recommendations.append({
                'priority': 'HIGH',
                'action': 'Investigate and handle prediction outliers',
                'reason': f'High outlier percentage ({outlier_percentage:.1f}%)'
            })
        
        # Recommendation 5: Based on performance decay
        decay_analysis = analysis.get('performance_decay', {})
        if decay_analysis.get('decay_detected', False):
            recommendations.append({
                'priority': 'HIGH',
                'action': 'Retrain model or update with recent data',
                'reason': 'Performance decay detected'
            })
        
        return recommendations
    
    def _update_performance_history(self, model_name: str, analysis: Dict[str, Any]):
        """Update performance history for the model."""
        if model_name not in self.performance_history:
            self.performance_history[model_name] = []
        
        # Store only essential information
        history_entry = {
            'timestamp': analysis['analysis_timestamp'],
            'metrics': analysis['metrics'],
            'sample_size': analysis['sample_size']
        }
        
        self.performance_history[model_name].append(history_entry)
        
        # Keep only last 50 entries
        if len(self.performance_history[model_name]) > 50:
            self.performance_history[model_name].pop(0)
    
    # Helper methods
    def _calculate_sharpe_ratio(self, returns: np.ndarray, risk_free_rate: float = 0.0) -> float:
        """Calculate Sharpe ratio."""
        if len(returns) == 0 or np.std(returns) == 0:
            return 0.0
        
        excess_returns = returns - risk_free_rate/252  # Daily risk-free rate
        return np.sqrt(252) * np.mean(excess_returns) / np.std(excess_returns)
    
    def _calculate_max_drawdown(self, returns: np.ndarray) -> float:
        """Calculate maximum drawdown."""
        cumulative = np.cumprod(1 + returns)
        running_max = np.maximum.accumulate(cumulative)
        drawdown = (cumulative - running_max) / running_max
        return float(np.min(drawdown))
    
    def _get_error_distribution(self, errors: np.ndarray) -> Dict[str, List]:
        """Get error distribution statistics."""
        hist, bins = np.histogram(errors, bins=self.config['error_distribution_bins'])
        return {
            'histogram': hist.tolist(),
            'bin_edges': bins.tolist(),
            'percentiles': {
                '1%': float(np.percentile(errors, 1)),
                '5%': float(np.percentile(errors, 5)),
                '25%': float(np.percentile(errors, 25)),
                '50%': float(np.percentile(errors, 50)),
                '75%': float(np.percentile(errors, 75)),
                '95%': float(np.percentile(errors, 95)),
                '99%': float(np.percentile(errors, 99))
            }
        }
    
    def _get_largest_errors(self, y_true: np.ndarray, y_pred: np.ndarray, errors: np.ndarray, n: int = 10) -> List[Dict]:
        """Get details of largest errors."""
        abs_errors = np.abs(errors)
        largest_indices = np.argsort(abs_errors)[-n:][::-1]
        
        largest_errors = []
        for idx in largest_indices:
            largest_errors.append({
                'index': int(idx),
                'true_value': float(y_true[idx]),
                'predicted_value': float(y_pred[idx]),
                'error': float(errors[idx]),
                'abs_error': float(abs_errors[idx]),
                'relative_error': float(abs_errors[idx] / abs(y_true[idx])) if y_true[idx] != 0 else float('inf')
            })
        
        return largest_errors
    
    def _check_residual_stationarity(self, residuals: np.ndarray) -> Dict[str, Any]:
        """Check if residuals are stationary."""
        from statsmodels.tsa.stattools import adfuller
        
        try:
            adf_result = adfuller(residuals)
            is_stationary = adf_result[1] < 0.05  # p-value < 0.05
            
            return {
                'is_stationary': is_stationary,
                'adf_statistic': float(adf_result[0]),
                'p_value': float(adf_result[1]),
                'critical_values': {str(k): float(v) for k, v in adf_result[4].items()}
            }
        except:
            return {'is_stationary': False, 'error': 'ADF test failed'}
    
    def _identify_volatile_features(self, X: np.ndarray, feature_names: List[str]) -> Dict[str, float]:
        """Identify features with high volatility."""
        if len(feature_names) == 0 or X.shape[1] == 0:
            return {}
        
        # Calculate coefficient of variation for each feature
        cv_scores = {}
        for i in range(min(X.shape[1], len(feature_names))):
            feature_values = X[:, i]
            if np.std(feature_values) > 0:
                cv = np.std(feature_values) / np.mean(feature_values)
                cv_scores[feature_names[i]] = float(cv)
        
        # Return top 10 most volatile features
        sorted_cv = dict(sorted(cv_scores.items(), key=lambda x: x[1], reverse=True)[:10])
        return sorted_cv
    
    def _analyze_outlier_patterns(self, y_true: np.ndarray, y_pred: np.ndarray, outlier_mask: np.ndarray) -> List[str]:
        """Analyze patterns in prediction outliers."""
        patterns = []
        
        # Check if outliers occur at extremes
        y_true_outliers = y_true[outlier_mask]
        if len(y_true_outliers) > 0:
            if np.mean(y_true_outliers) > np.mean(y_true):
                patterns.append("Outliers tend to occur at high price levels")
            elif np.mean(y_true_outliers) < np.mean(y_true):
                patterns.append("Outliers tend to occur at low price levels")
        
        # Check if outliers are systematic (all over/under predictions)
        errors_outliers = y_pred[outlier_mask] - y_true[outlier_mask]
        if len(errors_outliers) > 0:
            if np.all(errors_outliers > 0):
                patterns.append("All outliers are over-predictions")
            elif np.all(errors_outliers < 0):
                patterns.append("All outliers are under-predictions")
            elif np.mean(errors_outliers) > 0:
                patterns.append("Outliers biased towards over-prediction")
            else:
                patterns.append("Outliers biased towards under-prediction")
        
        return patterns
    
    def _calculate_rolling_direction_accuracy(self, true_series: pd.Series, pred_series: pd.Series) -> List[float]:
        """Calculate rolling direction accuracy."""
        if len(true_series) <= 1:
            return []
        
        true_changes = true_series.diff().dropna() > 0
        pred_changes = pred_series.diff().dropna() > 0
        
        rolling_accuracy = (true_changes == pred_changes).rolling(
            window=self.config['rolling_window']
        ).mean()
        
        return rolling_accuracy.dropna().tolist()
    
    def _calculate_rolling_r2(self, true_series: pd.Series, pred_series: pd.Series, window: int = None) -> pd.Series:
        """Calculate rolling R² score."""
        if window is None:
            window = self.config['rolling_window']
        
        def rolling_r2(window_true, window_pred):
            from sklearn.metrics import r2_score
            return r2_score(window_true, window_pred)
        
        rolling_r2_scores = true_series.rolling(window=window).apply(
            lambda x: rolling_r2(x, pred_series.loc[x.index]), raw=False
        )
        
        return rolling_r2_scores
    
    def _analyze_performance_trends(self, rolling_mae: pd.Series, rolling_r2: pd.Series) -> Dict[str, Any]:
        """Analyze trends in rolling performance metrics."""
        from scipy import stats
        
        trends = {}
        
        # MAE trend
        if len(rolling_mae) >= 3:
            mae_slope, mae_intercept, mae_r_value, mae_p_value, mae_std_err = stats.linregress(
                range(len(rolling_mae)), rolling_mae.values
            )
            trends['mae'] = {
                'slope': float(mae_slope),
                'trend': 'IMPROVING' if mae_slope < 0 else 'DETERIORATING' if mae_slope > 0 else 'STABLE',
                'r_squared': float(mae_r_value**2),
                'p_value': float(mae_p_value)
            }
        
        # R² trend
        if len(rolling_r2) >= 3:
            r2_slope, r2_intercept, r2_r_value, r2_p_value, r2_std_err = stats.linregress(
                range(len(rolling_r2)), rolling_r2.values
            )
            trends['r2'] = {
                'slope': float(r2_slope),
                'trend': 'IMPROVING' if r2_slope > 0 else 'DETERIORATING' if r2_slope < 0 else 'STABLE',
                'r_squared': float(r2_r_value**2),
                'p_value': float(r2_p_value)
            }
        
        return trends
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
