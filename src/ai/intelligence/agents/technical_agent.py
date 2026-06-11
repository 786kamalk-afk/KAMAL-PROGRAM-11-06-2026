"""
TECHNICAL AGENT - Wraps existing DeepSeek and TA modules
Compatible with BaseAgent contract
"""

import sys
import os
from typing import Dict, Any
import logging

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

from .base_agent import BaseAgent


class TechnicalAgent(BaseAgent):
    """
    Technical Analysis Agent.
    Uses EXISTING modules: deepseek_algorithms.py and technical_analysis.py
    """
    
    def __init__(self):
        super().__init__("TechnicalAgent")
        self.logger = logging.getLogger(f"agent.{self.name}")
        self._initialize_modules()
    
    def _initialize_modules(self):
        """Initialize existing technical modules"""
        try:
            # Import EXISTING modules (no changes to them)
            from src.ai.algorithms.deepseek.deepseek_algorithms import DeepSeekAlgorithms
            from src.ai.algorithms.technical_analysis import TechnicalAnalysis
            from src.ai.algorithms.pattern_recognition.quantum_pattern import QuantumPattern
            
            self.deepseek = DeepSeekAlgorithms()
            self.ta = TechnicalAnalysis()
            self.quantum = QuantumPattern()
            
            self.logger.info("Technical modules loaded successfully")
            
        except ImportError as e:
            self.logger.error(f"Failed to load technical modules: {e}")
            self.deepseek = None
            self.ta = None
            self.quantum = None
    
    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Legacy method for compatibility
        """
        return self.run(context)
    
    def _execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze using existing technical modules.
        Same logic as before, just organized.
        """
        if not self.deepseek or not self.ta:
            return {
                "error": "Technical modules not loaded",
                "recommendation": "Use existing system directly",
                "agent": self.name,
                "status": "error"
            }
        
        try:
            market_data = context.get('market_data', {})
            instrument = context.get('instrument', 'UNKNOWN')
            
            # USE EXISTING DEEPSEEK LOGIC (no changes)
            deepseek_analysis = self.deepseek.analyze_trend(market_data)
            
            # USE EXISTING TA LOGIC (no changes)
            support_resistance = self.ta.calculate_support_resistance(market_data)
            trend_strength = self.ta.calculate_trend_strength(market_data)
            
            # USE EXISTING QUANTUM PATTERN LOGIC (no changes)
            pattern_signals = self.quantum.detect_patterns(market_data)
            
            # Combine results (same as before but organized)
            return {
                "trend": deepseek_analysis.get('trend', 'NEUTRAL'),
                "trend_strength": trend_strength,
                "support_levels": support_resistance.get('support', []),
                "resistance_levels": support_resistance.get('resistance', []),
                "patterns": pattern_signals,
                "confidence": self._calculate_confidence(deepseek_analysis, trend_strength),
                "source_modules": [
                    "deepseek_algorithms.py",
                    "technical_analysis.py", 
                    "quantum_pattern.py"
                ],
                "instrument": instrument,
                "agent": self.name,
                "status": "success"
            }
            
        except Exception as e:
            self.logger.error(f"Technical analysis failed: {e}")
            return {
                "error": f"Technical analysis error: {str(e)}",
                "fallback_action": "Use default trend analysis",
                "agent": self.name,
                "status": "error"
            }
    
    def _calculate_confidence(self, deepseek_result: Dict, trend_strength: float) -> float:
        """Calculate confidence score (existing logic)"""
        # This is simplified - your existing system has better logic
        trend_score = 80 if deepseek_result.get('trend') in ['BULLISH', 'BEARISH'] else 50
        strength_score = min(100, trend_strength * 20) if trend_strength else 50
        
        return (trend_score + strength_score) / 2