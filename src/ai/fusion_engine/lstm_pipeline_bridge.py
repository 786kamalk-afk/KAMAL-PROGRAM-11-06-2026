import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
LSTM Pipeline Bridge
Connects existing LSTM models to the fusion engine
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Any, Tuple
import logging
from datetime import datetime, timedelta
import importlib
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)

# Import from your existing LSTM models
try:
    from src\1 import BaseLSTM
    from src\1 import EquityLSTM
    from src\1 import CommodityLSTM
    from src\1 import OptionsLSTM
    from src\1 import AdaptiveLSTM
    from src\1 import InferenceEngine
    from src\1 import MarketRegimeDetector
    from src\1 import CorrelationEngine
    from src\1 import AnomalyDetector
    from src\1 import PerformanceAnalyzer
    IMPORT_SUCCESS = True
except ImportError as e:
    logger.warning(f"Some LSTM imports failed: {e}")
    IMPORT_SUCCESS = False

# Import fusion engine components
from src\1 import DecisionFuser, ModelSignal, SignalType, ModelSource
from src\1 import ConfidenceCalculator
from src\1 import FusionContextManager
class LSTMFusionBridge:
    def enrich(self, fusion_context, lstm_output):
        fusion_context["lstm_trend"] = lstm_output["trend"]
        fusion_context["lstm_confidence"] = lstm_output["confidence"]
        return fusion_context

class LSTMPipelineBridge:
    """
    Bridges LSTM models to fusion engine
    Converts LSTM predictions to fusion-ready signals
    """
    
    def __init__(self, 
                 config_path: Optional[str] = None,
                 enable_all_models: bool = True):
        
        self.config = self._load_config(config_path)
        self.enable_all_models = enable_all_models
        
        # Initialize LSTM models (if available)
        self.lstm_models = {}
        self.inference_engine = None
        self.regime_detector = None
        self.correlation_engine = None
        self.anomaly_detector = None
        self.performance_analyzer = None
        
        # Initialize fusion components
        self.fusion_engine = DecisionFuser()
        self.confidence_calc = ConfidenceCalculator()
        self.context_manager = FusionContextManager()
        
        # Load LSTM models
        self._initialize_lstm_models()
        
        # Performance tracking
        self.prediction_history = []
        self.model_performance = {}
        
        logger.info("LSTMPipelineBridge initialized")
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load bridge configuration"""
        default_config = {
            "models_to_load": [
                "equity_lstm",
                "commodity_lstm", 
                "options_lstm",
                "adaptive_lstm"
            ],
            "prediction_horizon": 10,
            "confidence_threshold": 0.6,
            "enable_online_learning": True,
            "update_frequency": "5min",
            "cache_predictions": True,
            "cache_size": 1000
        }
        
        return default_config
    
    def _initialize_lstm_models(self):
        """Initialize all LSTM models"""
        if not IMPORT_SUCCESS:
            logger.error("Failed to import LSTM models. Check module paths.")
            return
        
        try:
            # Initialize core LSTM models
            model_classes = {
                "equity_lstm": EquityLSTM,
                "commodity_lstm": CommodityLSTM,
                "options_lstm": OptionsLSTM,
                "adaptive_lstm": AdaptiveLSTM
            }
            
            for model_name, model_class in model_classes.items():
                if model_name in self.config["models_to_load"]:
                    try:
                        model = model_class()
                        self.lstm_models[model_name] = model
                        logger.info(f"Loaded {model_name}")
                    except Exception as e:
                        logger.warning(f"Failed to load {model_name}: {e}")
            
            # Initialize utility models
            try:
                self.inference_engine = InferenceEngine()
                logger.info("Loaded InferenceEngine")
            except Exception as e:
                logger.warning(f"Failed to load InferenceEngine: {e}")
            
            try:
                self.regime_detector = MarketRegimeDetector()
                logger.info("Loaded MarketRegimeDetector")
            except Exception as e:
                logger.warning(f"Failed to load MarketRegimeDetector: {e}")
            
            try:
                self.correlation_engine = CorrelationEngine()
                logger.info("Loaded CorrelationEngine")
            except Exception as e:
                logger.warning(f"Failed to load CorrelationEngine: {e}")
            
            try:
                self.anomaly_detector = AnomalyDetector()
                logger.info("Loaded AnomalyDetector")
            except Exception as e:
                logger.warning(f"Failed to load AnomalyDetector: {e}")
            
            try:
                self.performance_analyzer = PerformanceAnalyzer()
                logger.info("Loaded PerformanceAnalyzer")
            except Exception as e:
                logger.warning(f"Failed to load PerformanceAnalyzer: {e}")
            
        except Exception as e:
            logger.error(f"Error initializing LSTM models: {e}")
    
    def get_lstm_predictions(self, 
                           symbol: str,
                           data: pd.DataFrame,
                           model_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Get predictions from all LSTM models for a symbol
        """
        if not self.lstm_models:
            logger.warning("No LSTM models loaded")
            return {}
        
        predictions = {}
        
        # Determine which models to use
        if model_types is None:
            model_types = list(self.lstm_models.keys())
        
        for model_type in model_types:
            if model_type in self.lstm_models:
                try:
                    model = self.lstm_models[model_type]
                    
                    # Get prediction based on model type
                    if model_type == "equity_lstm":
                        pred_result = self._get_equity_prediction(model, symbol, data)
                    elif model_type == "commodity_lstm":
                        pred_result = self._get_commodity_prediction(model, symbol, data)
                    elif model_type == "options_lstm":
                        pred_result = self._get_options_prediction(model, symbol, data)
                    elif model_type == "adaptive_lstm":
                        pred_result = self._get_adaptive_prediction(model, symbol, data)
                    else:
                        pred_result = self._get_general_prediction(model, symbol, data)
                    
                    if pred_result:
                        predictions[model_type] = pred_result
                        
                except Exception as e:
                    logger.error(f"Error getting prediction from {model_type}: {e}")
        
        return predictions
    
    def _get_equity_prediction(self, model, symbol: str, data: pd.DataFrame) -> Dict[str, Any]:
        """Get prediction from Equity LSTM"""
        try:
            # Prepare features for equity prediction
            features = self._prepare_equity_features(data)
            
            # Get prediction
            prediction = model.predict(features)
            
            # Calculate confidence
            confidence = self._calculate_prediction_confidence(prediction, model_type="equity")
            
            # Convert to signal
            signal = self._prediction_to_signal(prediction, confidence, "equity")
            
            return {
                "prediction": prediction,
                "confidence": confidence,
                "signal": signal,
                "model_type": "equity_lstm",
                "timestamp": datetime.now(),
                "features_used": list(features.keys()) if isinstance(features, dict) else [],
                "metadata": {
                    "symbol": symbol,
                    "asset_class": "equity",
                    "prediction_horizon": self.config["prediction_horizon"]
                }
            }
            
        except Exception as e:
            logger.error(f"Error in equity prediction: {e}")
            return None
    
    def _get_commodity_prediction(self, model, symbol: str, data: pd.DataFrame) -> Dict[str, Any]:
        """Get prediction from Commodity LSTM"""
        try:
            # Prepare features for commodity prediction
            features = self._prepare_commodity_features(data)
            
            # Get prediction
            prediction = model.predict(features)
            
            # Calculate confidence
            confidence = self._calculate_prediction_confidence(prediction, model_type="commodity")
            
            # Convert to signal
            signal = self._prediction_to_signal(prediction, confidence, "commodity")
            
            return {
                "prediction": prediction,
                "confidence": confidence,
                "signal": signal,
                "model_type": "commodity_lstm",
                "timestamp": datetime.now(),
                "features_used": list(features.keys()) if isinstance(features, dict) else [],
                "metadata": {
                    "symbol": symbol,
                    "asset_class": "commodity",
                    "prediction_horizon": self.config["prediction_horizon"]
                }
            }
            
        except Exception as e:
            logger.error(f"Error in commodity prediction: {e}")
            return None
    
    def _get_options_prediction(self, model, symbol: str, data: pd.DataFrame) -> Dict[str, Any]:
        """Get prediction from Options LSTM"""
        try:
            # Prepare features for options prediction
            features = self._prepare_options_features(data)
            
            # Get prediction
            prediction = model.predict(features)
            
            # Calculate confidence
            confidence = self._calculate_prediction_confidence(prediction, model_type="options")
            
            # Convert to signal
            signal = self._prediction_to_signal(prediction, confidence, "options")
            
            return {
                "prediction": prediction,
                "confidence": confidence,
                "signal": signal,
                "model_type": "options_lstm",
                "timestamp": datetime.now(),
                "features_used": list(features.keys()) if isinstance(features, dict) else [],
                "metadata": {
                    "symbol": symbol,
                    "asset_class": "options",
                    "prediction_horizon": self.config["prediction_horizon"]
                }
            }
            
        except Exception as e:
            logger.error(f"Error in options prediction: {e}")
            return None
    
    def _get_adaptive_prediction(self, model, symbol: str, data: pd.DataFrame) -> Dict[str, Any]:
        """Get prediction from Adaptive LSTM"""
        try:
            # Prepare features for adaptive prediction
            features = self._prepare_adaptive_features(data)
            
            # Get prediction
            prediction = model.predict(features)
            
            # Calculate confidence
            confidence = self._calculate_prediction_confidence(prediction, model_type="adaptive")
            
            # Convert to signal
            signal = self._prediction_to_signal(prediction, confidence, "adaptive")
            
            return {
                "prediction": prediction,
                "confidence": confidence,
                "signal": signal,
                "model_type": "adaptive_lstm",
                "timestamp": datetime.now(),
                "features_used": list(features.keys()) if isinstance(features, dict) else [],
                "metadata": {
                    "symbol": symbol,
                    "asset_class": "adaptive",
                    "prediction_horizon": self.config["prediction_horizon"]
                }
            }
            
        except Exception as e:
            logger.error(f"Error in adaptive prediction: {e}")
            return None
    
    def _get_general_prediction(self, model, symbol: str, data: pd.DataFrame) -> Dict[str, Any]:
        """Get prediction from any LSTM model"""
        try:
            # Generic prediction method
            if hasattr(model, 'predict'):
                prediction = model.predict(data)
                
                # Calculate confidence
                confidence = self._calculate_prediction_confidence(prediction, model_type="general")
                
                # Convert to signal
                signal = self._prediction_to_signal(prediction, confidence, "general")
                
                return {
                    "prediction": prediction,
                    "confidence": confidence,
                    "signal": signal,
                    "model_type": type(model).__name__.lower(),
                    "timestamp": datetime.now(),
                    "metadata": {
                        "symbol": symbol,
                        "asset_class": "general"
                    }
                }
            
        except Exception as e:
            logger.error(f"Error in general prediction: {e}")
        
        return None
    
    def _prepare_equity_features(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Prepare features for equity prediction"""
        # This would extract features from data
        # For now, return simplified features
        features = {}
        
        if len(data) > 0:
            latest = data.iloc[-1]
            
            features = {
                'price': float(latest['Close']) if 'Close' in latest else 0,
                'volume': float(latest['Volume']) if 'Volume' in latest else 0,
                'returns_1d': 0.0,
                'volatility_20d': 0.02,
                'rsi': 50.0,
                'macd': 0.0
            }
            
            # Calculate returns if enough data
            if len(data) > 1:
                prev_close = data.iloc[-2]['Close'] if 'Close' in data.iloc[-2] else features['price']
                if prev_close > 0:
                    features['returns_1d'] = (features['price'] - prev_close) / prev_close
        
        return features
    
    def _prepare_commodity_features(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Prepare features for commodity prediction"""
        features = self._prepare_equity_features(data)
        
        # Add commodity-specific features
        features['commodity_type'] = 'unknown'
        features['seasonality_factor'] = self._calculate_seasonality_factor()
        features['inventory_level'] = 0.5  # Placeholder
        
        return features
    
    def _prepare_options_features(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Prepare features for options prediction"""
        features = self._prepare_equity_features(data)
        
        # Add options-specific features
        features['implied_volatility'] = 0.2
        features['option_volume'] = 1000
        features['put_call_ratio'] = 0.7
        features['skew'] = 0.0
        
        return features
    
    def _prepare_adaptive_features(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Prepare features for adaptive prediction"""
        features = self._prepare_equity_features(data)
        
        # Add adaptive features
        features['market_regime'] = self._get_current_regime()
        features['volatility_regime'] = 'normal'
        features['trend_strength'] = 0.0
        
        return features
    
    def _calculate_prediction_confidence(self, 
                                       prediction: Any, 
                                       model_type: str) -> float:
        """Calculate confidence score for a prediction"""
        try:
            # Base confidence
            confidence = 0.5
            
            # Adjust based on model type
            model_confidence_base = {
                'equity': 0.6,
                'commodity': 0.55,
                'options': 0.5,
                'adaptive': 0.65,
                'general': 0.5
            }
            
            confidence = model_confidence_base.get(model_type, 0.5)
            
            # Adjust based on prediction characteristics
            if isinstance(prediction, (np.ndarray, list)):
                # Check prediction stability
                if len(prediction) > 1:
                    std_dev = np.std(prediction)
                    if std_dev < 0.01:  # Stable prediction
                        confidence *= 1.2
                    elif std_dev > 0.05:  # Unstable prediction
                        confidence *= 0.8
            
            # Adjust based on model performance history
            if model_type in self.model_performance:
                perf = self.model_performance[model_type].get('recent_accuracy', 0.5)
                confidence *= (0.3 + 0.7 * perf)  # Weight by performance
            
            # Ensure confidence in range
            confidence = max(0.1, min(0.95, confidence))
            
            return confidence
            
        except Exception as e:
            logger.error(f"Error calculating confidence: {e}")
            return 0.5
    
    def _prediction_to_signal(self, 
                            prediction: Any, 
                            confidence: float,
                            model_type: str) -> str:
        """Convert prediction to trading signal"""
        try:
            # Extract numeric prediction
            if isinstance(prediction, (np.ndarray, list)):
                pred_value = float(prediction[-1] if len(prediction) > 0 else prediction[0])
            elif isinstance(prediction, dict) and 'prediction' in prediction:
                pred_value = float(prediction['prediction'])
            else:
                pred_value = float(prediction)
            
            # Determine signal based on prediction value
            # Assuming prediction is price change or direction
            
            # For demonstration: positive = BUY, negative = SELL
            if pred_value > 0.02:  # Strong positive
                signal = "STRONG_BUY"
            elif pred_value > 0.005:  # Moderate positive
                signal = "BUY"
            elif pred_value < -0.02:  # Strong negative
                signal = "STRONG_SELL"
            elif pred_value < -0.005:  # Moderate negative
                signal = "SELL"
            else:
                signal = "HOLD"
            
            # Adjust signal based on confidence
            if confidence < 0.4:
                signal = "HOLD"  # Low confidence -> HOLD
            
            return signal
            
        except Exception as e:
            logger.error(f"Error converting prediction to signal: {e}")
            return "HOLD"
    
    def _calculate_seasonality_factor(self) -> float:
        """Calculate seasonality factor"""
        month = datetime.now().month
        
        # Simple seasonality factors
        seasonality_factors = {
            1: 0.7,   # January effect
            2: 0.6,
            3: 0.5,
            4: 0.6,
            5: 0.4,   # "Sell in May"
            6: 0.4,
            7: 0.5,
            8: 0.5,
            9: 0.6,
            10: 0.3,  # October effect
            11: 0.7,
            12: 0.8   # December rally
        }
        
        return seasonality_factors.get(month, 0.5)
    
    def _get_current_regime(self) -> str:
        """Get current market regime"""
        if self.regime_detector:
            try:
                regime = self.regime_detector.get_current_regime()
                return regime
            except:
                pass
        
        # Fallback: simple regime detection
        return "normal"
    
    def convert_to_model_signal(self, 
                               prediction_data: Dict[str, Any]) -> Optional[ModelSignal]:
        """
        Convert LSTM prediction to ModelSignal for fusion engine
        """
        try:
            model_type = prediction_data.get("model_type", "")
            confidence = prediction_data.get("confidence", 0.5)
            signal_str = prediction_data.get("signal", "HOLD")
            
            # Map model type to ModelSource
            source_map = {
                "equity_lstm": ModelSource.LSTM_EQUITY,
                "commodity_lstm": ModelSource.LSTM_COMMODITY,
                "options_lstm": ModelSource.LSTM_OPTIONS,
                "adaptive_lstm": ModelSource.LSTM_EQUITY,  # Map to equity for now
            }
            
            source = source_map.get(model_type, ModelSource.LSTM_EQUITY)
            
            # Convert signal string to SignalType
            try:
                signal = SignalType(signal_str)
            except ValueError:
                signal = SignalType.HOLD
            
            # Create ModelSignal
            model_signal = ModelSignal(
                source=source,
                signal=signal,
                confidence=confidence,
                price_target=prediction_data.get("prediction", [0])[-1] if isinstance(prediction_data.get("prediction"), list) else None,
                stop_loss=None,
                time_horizon=f"{self.config['prediction_horizon']}_period",
                reasoning=f"LSTM {model_type} prediction",
                metadata=prediction_data.get("metadata", {})
            )
            
            return model_signal
            
        except Exception as e:
            logger.error(f"Error converting to ModelSignal: {e}")
            return None
    
    def get_fused_decision(self,
                          symbol: str,
                          data: pd.DataFrame,
                          additional_signals: Optional[List[ModelSignal]] = None) -> Dict[str, Any]:
        """
        Get fused decision for a symbol using all LSTM models
        """
        try:
            # Get predictions from all LSTM models
            lstm_predictions = self.get_lstm_predictions(symbol, data)
            
            # Convert to ModelSignals
            model_signals = []
            
            for model_type, pred_data in lstm_predictions.items():
                model_signal = self.convert_to_model_signal(pred_data)
                if model_signal and model_signal.confidence >= self.config["confidence_threshold"]:
                    model_signals.append(model_signal)
            
            # Add additional signals if provided
            if additional_signals:
                model_signals.extend(additional_signals)
            
            # Register signals with fusion engine
            for signal in model_signals:
                self.fusion_engine.register_signal(signal)
            
            # Get market context
            market_context = self.context_manager.get_current_context()
            
            # Fuse decisions
            fused_decision = self.fusion_engine.fuse_decisions()
            
            # Clear signals for next iteration
            self.fusion_engine.clear_signals()
            
            # Record prediction
            self._record_prediction(symbol, lstm_predictions, fused_decision)
            
            return {
                "symbol": symbol,
                "fused_decision": fused_decision.to_dict(),
                "lstm_predictions": lstm_predictions,
                "model_signals": [s.__dict__ for s in model_signals],
                "market_context": market_context,
                "timestamp": datetime.now()
            }
            
        except Exception as e:
            logger.error(f"Error getting fused decision: {e}")
            return {}
    
    def _record_prediction(self,
                          symbol: str,
                          lstm_predictions: Dict[str, Any],
                          fused_decision: Any):
        """Record prediction for performance tracking"""
        prediction_record = {
            "symbol": symbol,
            "timestamp": datetime.now(),
            "lstm_predictions": lstm_predictions,
            "fused_signal": fused_decision.final_signal.value,
            "fused_confidence": fused_decision.confidence
        }
        
        self.prediction_history.append(prediction_record)
        
        # Keep only recent history
        if len(self.prediction_history) > self.config["cache_size"]:
            self.prediction_history = self.prediction_history[-self.config["cache_size"]:]
    
    def update_model_performance(self,
                               symbol: str,
                               actual_price: float,
                               prediction_time: datetime):
        """Update model performance based on actual outcomes"""
        # Find prediction record
        for record in self.prediction_history:
            if record["symbol"] == symbol and record["timestamp"] == prediction_time:
                # Calculate prediction accuracy
                for model_type, pred_data in record["lstm_predictions"].items():
                    predicted_price = pred_data.get("prediction", [0])[-1]
                    if isinstance(predicted_price, (list, np.ndarray)):
                        predicted_price = predicted_price[-1] if len(predicted_price) > 0 else 0
                    
                    error = abs(predicted_price - actual_price) / actual_price if actual_price > 0 else 1.0
                    accuracy = 1.0 - min(error, 1.0)
                    
                    # Update performance tracking
                    if model_type not in self.model_performance:
                        self.model_performance[model_type] = {
                            "total_predictions": 0,
                            "correct_predictions": 0,
                            "recent_accuracy": 0.5,
                            "error_history": []
                        }
                    
                    perf = self.model_performance[model_type]
                    perf["total_predictions"] += 1
                    perf["error_history"].append(error)
                    
                    # Keep only recent errors
                    if len(perf["error_history"]) > 100:
                        perf["error_history"] = perf["error_history"][-50:]
                    
                    # Update accuracy (exponential moving average)
                    perf["recent_accuracy"] = 0.9 * perf["recent_accuracy"] + 0.1 * accuracy
                    
                    # Check if prediction was correct (within 2%)
                    if error < 0.02:
                        perf["correct_predictions"] += 1
                
                break
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get performance report for all models"""
        report = {
            "total_predictions": len(self.prediction_history),
            "model_performance": {},
            "active_models": list(self.lstm_models.keys()),
            "timestamp": datetime.now().isoformat()
        }
        
        for model_type, perf in self.model_performance.items():
            total = perf["total_predictions"]
            correct = perf["correct_predictions"]
            
            report["model_performance"][model_type] = {
                "total_predictions": total,
                "correct_predictions": correct,
                "accuracy": correct / total if total > 0 else 0,
                "recent_accuracy": perf["recent_accuracy"],
                "avg_error": np.mean(perf["error_history"]) if perf["error_history"] else 0,
                "std_error": np.std(perf["error_history"]) if perf["error_history"] else 0
            }
        
        return report
    
    def get_model_status(self) -> Dict[str, Any]:
        """Get status of all models"""
        status = {
            "lstm_models_loaded": list(self.lstm_models.keys()),
            "total_models": len(self.lstm_models),
            "inference_engine_loaded": self.inference_engine is not None,
            "regime_detector_loaded": self.regime_detector is not None,
            "correlation_engine_loaded": self.correlation_engine is not None,
            "anomaly_detector_loaded": self.anomaly_detector is not None,
            "performance_analyzer_loaded": self.performance_analyzer is not None,
            "fusion_engine_ready": True,
            "prediction_history_size": len(self.prediction_history),
            "config": self.config
        }
        
        return status

# Utility function for easy integration
def create_lstm_bridge(config_path: Optional[str] = None) -> LSTMPipelineBridge:
    """Create and initialize LSTM pipeline bridge"""
    return LSTMPipelineBridge(config_path)

# Example usage
if __name__ == "__main__":
    # Initialize bridge
    bridge = LSTMPipelineBridge()
    
    # Check status
    status = bridge.get_model_status()
    print(f"LSTM Models Loaded: {status['lstm_models_loaded']}")
    
    # Example: Get fused decision for a symbol
    # (In practice, you would load real data)
    import pandas as pd
    
    # Create sample data
    dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
    sample_data = pd.DataFrame({
        'Open': np.random.normal(100, 2, 100),
        'High': np.random.normal(102, 2, 100),
        'Low': np.random.normal(98, 2, 100),
        'Close': np.random.normal(100, 2, 100),
        'Volume': np.random.lognormal(10, 1, 100)
    }, index=dates)
    
    # Get fused decision
    result = bridge.get_fused_decision("AAPL", sample_data)
    
    if result:
        print(f"Fused Decision: {result['fused_decision']['signal']}")
        print(f"Confidence: {result['fused_decision']['confidence']:.2f}")
        print(f"Models used: {list(result['lstm_predictions'].keys())}")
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
