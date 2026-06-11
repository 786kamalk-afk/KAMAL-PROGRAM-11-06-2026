import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
# fusion_logger.py
import logging
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from dataclasses import dataclass, asdict
import threading
from enum import Enum

class LogLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

@dataclass
class FusionLogEntry:
    timestamp: datetime
    level: str
    component: str
    message: str
    data: Dict[str, Any]
    correlation_id: Optional[str] = None
    session_id: Optional[str] = None

class FusionLogger:
    """Enhanced logger for fusion engine with decision tracking"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, log_dir: str = "logs/fusion"):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialize(log_dir)
        return cls._instance
    
    def _initialize(self, log_dir: str):
        """Initialize logger with directory"""
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Multiple log files for different purposes
        self.decision_log = self.log_dir / "decisions.jsonl"
        self.outcome_log = self.log_dir / "outcomes.jsonl"
        self.performance_log = self.log_dir / "performance.jsonl"
        self.error_log = self.log_dir / "errors.jsonl"
        
        # Buffer for quick access
        self.decision_buffer = []
        self.outcome_buffer = []
        self.max_buffer_size = 1000
        
        # Setup Python logging
        self.setup_python_logging()
        
        logging.info(f"FusionLogger initialized at {self.log_dir}")
    
    def setup_python_logging(self):
        """Setup standard Python logging"""
        log_file = self.log_dir / "fusion_engine.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger("fusion_engine")
    
    def log_decision(self, 
                    fused_decision: Dict[str, Any],
                    model_signals: Dict[str, Any],
                    market_context: Dict[str, Any],
                    metadata: Dict[str, Any]) -> str:
        """
        Log fusion decision
        
        Returns:
            str: Decision ID for tracking
        """
        decision_id = f"dec_{int(datetime.utcnow().timestamp())}_{hash(str(fused_decision)) % 10000:04d}"
        
        decision_entry = {
            "decision_id": decision_id,
            "timestamp": datetime.utcnow().isoformat(),
            "fused_decision": fused_decision,
            "model_signals": model_signals,
            "market_context": market_context,
            "metadata": metadata
        }
        
        # Write to JSONL file
        self._write_jsonl(self.decision_log, decision_entry)
        
        # Add to buffer
        with self._lock:
            self.decision_buffer.append(decision_entry)
            if len(self.decision_buffer) > self.max_buffer_size:
                self.decision_buffer.pop(0)
        
        # Log to Python logger
        signal_type = fused_decision.get('final_signal', {}).get('value', 'UNKNOWN')
        confidence = fused_decision.get('confidence', 0.0)
        self.logger.info(f"Decision {decision_id}: {signal_type} (confidence: {confidence:.2%})")
        
        return decision_id
    
    def log_outcome(self,
                   decision_id: str,
                   outcome: str,
                   pnl: float,
                   holding_period: float,
                   market_move: float,
                   realized_confidence: float,
                   notes: str = "",
                   metadata: Dict[str, Any] = None):
        """Log trade outcome for a decision"""
        outcome_entry = {
            "decision_id": decision_id,
            "timestamp": datetime.utcnow().isoformat(),
            "outcome": outcome,  # win/loss/breakeven
            "pnl": pnl,
            "holding_period_hours": holding_period,
            "market_move_percent": market_move,
            "realized_confidence": realized_confidence,
            "notes": notes,
            "metadata": metadata or {}
        }
        
        # Write to JSONL file
        self._write_jsonl(self.outcome_log, outcome_entry)
        
        # Add to buffer
        with self._lock:
            self.outcome_buffer.append(outcome_entry)
            if len(self.outcome_buffer) > self.max_buffer_size:
                self.outcome_buffer.pop(0)
        
        # Log to Python logger
        self.logger.info(f"Outcome for {decision_id}: {outcome} (PnL: ${pnl:.2f})")
    
    def log_performance(self,
                       component: str,
                       execution_time: float,
                       data_size: int = None,
                       metadata: Dict[str, Any] = None):
        """Log performance metrics"""
        perf_entry = {
            "component": component,
            "timestamp": datetime.utcnow().isoformat(),
            "execution_time_ms": execution_time * 1000,
            "data_size": data_size,
            "metadata": metadata or {}
        }
        
        self._write_jsonl(self.performance_log, perf_entry)
    
    def log_error(self,
                 component: str,
                 error: Exception,
                 context: Dict[str, Any] = None):
        """Log error with context"""
        error_entry = {
            "component": component,
            "timestamp": datetime.utcnow().isoformat(),
            "error_type": type(error).__name__,
            "error_message": str(error),
            "context": context or {},
            "stack_trace": self._get_stack_trace()
        }
        
        self._write_jsonl(self.error_log, error_entry)
        self.logger.error(f"Error in {component}: {error}", exc_info=True)
    
    def get_recent_decisions(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent decisions from buffer"""
        with self._lock:
            return self.decision_buffer[-limit:] if self.decision_buffer else []
    
    def get_decision_outcomes(self, decision_id: str) -> Optional[Dict[str, Any]]:
        """Get outcome for specific decision"""
        with self._lock:
            for outcome in self.outcome_buffer:
                if outcome.get("decision_id") == decision_id:
                    return outcome
        return None
    
    def get_performance_report(self, 
                              days_back: int = 30,
                              include_details: bool = False) -> Dict[str, Any]:
        """
        Generate performance report
        
        Returns:
            Dict with performance metrics including:
            - signal_performance: Performance by signal type
            - regime_performance: Performance by market regime
            - confidence_calibration: How well confidence predicts success
            - component_performance: Performance by component
        """
        try:
            # Load decision and outcome data
            decisions_df = self._load_jsonl_to_dataframe(self.decision_log, days_back)
            outcomes_df = self._load_jsonl_to_dataframe(self.outcome_log, days_back)
            
            if decisions_df.empty or outcomes_df.empty:
                return {"error": "Insufficient data for performance report"}
            
            # Merge decisions with outcomes
            merged_df = pd.merge(
                decisions_df, 
                outcomes_df, 
                on="decision_id", 
                how="inner",
                suffixes=('_decision', '_outcome')
            )
            
            if merged_df.empty:
                return {"error": "No matched decisions and outcomes"}
            
            # Calculate performance metrics
            report = {
                "summary": {
                    "total_decisions": len(decisions_df),
                    "total_outcomes": len(outcomes_df),
                    "matched_decisions": len(merged_df),
                    "period_days": days_back
                },
                "signal_performance": self._calculate_signal_performance(merged_df),
                "regime_performance": self._calculate_regime_performance(merged_df),
                "confidence_calibration": self._calculate_confidence_calibration(merged_df),
                "component_performance": self._calculate_component_performance(merged_df)
            }
            
            if include_details:
                report["details"] = {
                    "recent_decisions": decisions_df.tail(10).to_dict('records'),
                    "recent_outcomes": outcomes_df.tail(10).to_dict('records')
                }
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating performance report: {e}")
            return {"error": str(e)}
    
    def _calculate_signal_performance(self, merged_df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate performance by signal type"""
        if merged_df.empty:
            return {}
        
        try:
            # Extract signal type from fused_decision
            merged_df['signal_type'] = merged_df['fused_decision'].apply(
                lambda x: x.get('final_signal', {}).get('value', 'UNKNOWN') if isinstance(x, dict) else 'UNKNOWN'
            )
            
            # Group by signal type
            performance_by_signal = {}
            
            for signal in merged_df['signal_type'].unique():
                signal_df = merged_df[merged_df['signal_type'] == signal]
                
                if len(signal_df) < 3:  # Need minimum samples
                    continue
                
                wins = len(signal_df[signal_df['outcome'] == 'win'])
                losses = len(signal_df[signal_df['outcome'] == 'loss'])
                total = wins + losses
                
                if total > 0:
                    performance_by_signal[signal] = {
                        "total_signals": len(signal_df),
                        "win_rate": wins / total,
                        "avg_pnl": signal_df['pnl'].mean(),
                        "avg_confidence": signal_df['fused_decision'].apply(
                            lambda x: x.get('confidence', 0) if isinstance(x, dict) else 0
                        ).mean(),
                        "avg_holding_period": signal_df['holding_period_hours'].mean(),
                        "total_pnl": signal_df['pnl'].sum(),
                        "sharpe_ratio": self._calculate_sharpe_ratio(signal_df['pnl'])
                    }
            
            return performance_by_signal
            
        except Exception as e:
            self.logger.error(f"Error calculating signal performance: {e}")
            return {}
    
    def _calculate_regime_performance(self, merged_df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate performance by market regime"""
        if merged_df.empty:
            return {}
        
        try:
            # Extract regime from fused_decision
            merged_df['regime'] = merged_df['fused_decision'].apply(
                lambda x: x.get('market_regime', 'UNKNOWN') if isinstance(x, dict) else 'UNKNOWN'
            )
            
            # Group by regime
            performance_by_regime = {}
            
            for regime in merged_df['regime'].unique():
                regime_df = merged_df[merged_df['regime'] == regime]
                
                if len(regime_df) < 3:
                    continue
                
                wins = len(regime_df[regime_df['outcome'] == 'win'])
                losses = len(regime_df[regime_df['outcome'] == 'loss'])
                total = wins + losses
                
                if total > 0:
                    performance_by_regime[regime] = {
                        "total_decisions": len(regime_df),
                        "win_rate": wins / total,
                        "avg_pnl": regime_df['pnl'].mean(),
                        "total_pnl": regime_df['pnl'].sum(),
                        "avg_confidence": regime_df['fused_decision'].apply(
                            lambda x: x.get('confidence', 0) if isinstance(x, dict) else 0
                        ).mean()
                    }
            
            return performance_by_regime
            
        except Exception as e:
            self.logger.error(f"Error calculating regime performance: {e}")
            return {}
    
    def _calculate_confidence_calibration(self, merged_df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate how well confidence predicts success"""
        if merged_df.empty:
            return {}
        
        try:
            # Extract confidence
            merged_df['confidence'] = merged_df['fused_decision'].apply(
                lambda x: x.get('confidence', 0) if isinstance(x, dict) else 0
            )
            
            # Bin confidence
            merged_df['confidence_bin'] = pd.cut(
                merged_df['confidence'], 
                bins=[0, 0.3, 0.5, 0.7, 0.9, 1.0],
                labels=['0-0.3', '0.3-0.5', '0.5-0.7', '0.7-0.9', '0.9-1.0']
            )
            
            calibration = {}
            
            for bin_label in merged_df['confidence_bin'].cat.categories:
                bin_df = merged_df[merged_df['confidence_bin'] == bin_label]
                
                if len(bin_df) < 3:
                    continue
                
                success_rate = len(bin_df[bin_df['outcome'] == 'win']) / len(bin_df)
                avg_confidence = bin_df['confidence'].mean()
                
                calibration[str(bin_label)] = {
                    "avg_confidence": avg_confidence,
                    "success_rate": success_rate,
                    "calibration_error": abs(avg_confidence - success_rate),
                    "samples": len(bin_df)
                }
            
            # Overall calibration
            overall_success = len(merged_df[merged_df['outcome'] == 'win']) / len(merged_df)
            overall_confidence = merged_df['confidence'].mean()
            
            calibration['overall'] = {
                "avg_confidence": overall_confidence,
                "success_rate": overall_success,
                "calibration_error": abs(overall_confidence - overall_success),
                "samples": len(merged_df)
            }
            
            return calibration
            
        except Exception as e:
            self.logger.error(f"Error calculating confidence calibration: {e}")
            return {}
    
    def _calculate_component_performance(self, merged_df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate performance by model component"""
        if merged_df.empty:
            return {}
        
        try:
            component_performance = {}
            
            # Analyze model signals
            for idx, row in merged_df.iterrows():
                model_signals = row.get('model_signals', {})
                
                if not isinstance(model_signals, dict):
                    continue
                
                for component, signal_data in model_signals.items():
                    if component not in component_performance:
                        component_performance[component] = {
                            "total_signals": 0,
                            "correct_signals": 0,
                            "total_confidence": 0,
                            "outcomes": []
                        }
                    
                    component_performance[component]["total_signals"] += 1
                    component_performance[component]["total_confidence"] += signal_data.get('confidence', 0)
                    component_performance[component]["outcomes"].append(row['outcome'])
            
            # Calculate metrics for each component
            for component, data in component_performance.items():
                if data["total_signals"] > 0:
                    data["avg_confidence"] = data["total_confidence"] / data["total_signals"]
                    data["win_rate"] = data["outcomes"].count('win') / len(data["outcomes"]) if data["outcomes"] else 0
                    data["accuracy"] = data["win_rate"]  # Simplified
                    del data["outcomes"]  # Clean up
            
            return component_performance
            
        except Exception as e:
            self.logger.error(f"Error calculating component performance: {e}")
            return {}
    
    def _calculate_sharpe_ratio(self, pnl_series: pd.Series) -> float:
        """Calculate Sharpe ratio from PnL series"""
        if len(pnl_series) < 2:
            return 0
        
        returns = pnl_series.pct_change().dropna()
        if len(returns) < 2:
            return 0
        
        avg_return = returns.mean()
        std_return = returns.std()
        
        if std_return == 0:
            return 0
        
        # Annualize (assuming daily data)
        sharpe = (avg_return / std_return) * np.sqrt(252)
        return float(sharpe)
    
    def _load_jsonl_to_dataframe(self, filepath: Path, days_back: int = None) -> pd.DataFrame:
        """Load JSONL file into DataFrame with optional date filtering"""
        try:
            if not filepath.exists():
                return pd.DataFrame()
            
            # Read lines
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Parse JSON
            data = []
            for line in lines:
                try:
                    entry = json.loads(line.strip())
                    
                    # Filter by date if requested
                    if days_back:
                        entry_date = datetime.fromisoformat(entry.get('timestamp', '').replace('Z', '+00:00'))
                        cutoff_date = datetime.utcnow() - timedelta(days=days_back)
                        if entry_date >= cutoff_date:
                            data.append(entry)
                    else:
                        data.append(entry)
                        
                except json.JSONDecodeError:
                    continue
            
            return pd.DataFrame(data) if data else pd.DataFrame()
            
        except Exception as e:
            self.logger.error(f"Error loading JSONL file {filepath}: {e}")
            return pd.DataFrame()
    
    def _write_jsonl(self, filepath: Path, data: Dict[str, Any]):
        """Write data to JSONL file thread-safely"""
        try:
            with self._lock:
                with open(filepath, 'a', encoding='utf-8') as f:
                    json.dump(data, f)
                    f.write('\n')
        except Exception as e:
            self.logger.error(f"Error writing to {filepath}: {e}")
    
    def _get_stack_trace(self) -> str:
        """Get current stack trace as string"""
        import traceback
        return traceback.format_exc()
    
    def clear_logs(self, days_older_than: int = 30):
        """Clear old log entries"""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days_older_than)
            
            for log_file in [self.decision_log, self.outcome_log, self.performance_log, self.error_log]:
                if log_file.exists():
                    # Read and filter
                    with open(log_file, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                    
                    # Keep only recent entries
                    recent_lines = []
                    for line in lines:
                        try:
                            entry = json.loads(line.strip())
                            entry_date = datetime.fromisoformat(entry.get('timestamp', '').replace('Z', '+00:00'))
                            if entry_date >= cutoff_date:
                                recent_lines.append(line)
                        except:
                            continue
                    
                    # Write back
                    with open(log_file, 'w', encoding='utf-8') as f:
                        f.writelines(recent_lines)
            
            self.logger.info(f"Cleared logs older than {days_older_than} days")
            
        except Exception as e:
            self.logger.error(f"Error clearing logs: {e}")



    def log(self, *args, **kwargs):
        pass
# Factory function for easy access
def get_fusion_logger(log_dir: str = "logs/fusion") -> FusionLogger:
    """Get or create FusionLogger instance"""
    return FusionLogger(log_dir)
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
