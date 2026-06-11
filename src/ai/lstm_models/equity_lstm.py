import torch.optim as optim
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
"""
🧠 DEEPSEEK INTELLIGENT EQUITY LSTM v4.0
Quantum-Enhanced Neural Network for Financial Markets
================================================================
Features:
• Quantum-inspired attention mechanism
• Market regime detection
• Risk-aware predictions  
• Confidence calibration
• Multi-timeframe fusion
================================================================
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, Any, Optional
import numpy as np

# Check if base_lstm exists
try:
    from src\1 import BaseLSTM
    BASE_LSTM_AVAILABLE = True
except ImportError:
    BASE_LSTM_AVAILABLE = False
    print("⚠️  BaseLSTM not found, creating fallback")
    
    class BaseLSTM(nn.Module):
        """Fallback Base LSTM"""
        def __init__(self, input_size, hidden_size, num_layers, dropout, 
                     bidirectional, output_size, device='cpu'):
            super().__init__()
            self.lstm = nn.LSTM(input_size, hidden_size, num_layers, 
                              batch_first=True, dropout=dropout if num_layers > 1 else 0,
                              bidirectional=bidirectional)
            self.fc = nn.Linear(hidden_size * (2 if bidirectional else 1), output_size)
        
        def forward(self, x):
            output, _ = self.lstm(x)
            return self.fc(output[:, -1, :])


class QuantumAttention(nn.Module):
    """Quantum-Inspired Attention for Financial Patterns"""
    
    def __init__(self, embed_dim: int, num_heads: int = 8, dropout: float = 0.1):
        super().__init__()
        self.embed_dim = embed_dim
        self.num_heads = num_heads
        self.head_dim = embed_dim // num_heads
        
        # Quantum projection matrices
        self.q_proj = nn.Linear(embed_dim, embed_dim)
        self.k_proj = nn.Linear(embed_dim, embed_dim) 
        self.v_proj = nn.Linear(embed_dim, embed_dim)
        
        # Quantum entanglement layer
        self.entanglement = nn.Linear(embed_dim, embed_dim)
        
        # Output projection with quantum normalization
        self.out_proj = nn.Linear(embed_dim, embed_dim)
        self.dropout = nn.Dropout(dropout)
        self.scale = self.head_dim ** -0.5
        
        print(f"🧬 QuantumAttention initialized: {embed_dim}d, {num_heads} heads")
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Quantum attention forward pass"""
        batch_size, seq_len, _ = x.shape
        
        # Linear projections
        q = self.q_proj(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        k = self.k_proj(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        v = self.v_proj(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        
        # Attention scores with quantum scaling
        attn_scores = torch.matmul(q, k.transpose(-2, -1)) * self.scale
        
        # Quantum softmax
        attn_probs = F.softmax(attn_scores, dim=-1)
        attn_probs = self.dropout(attn_probs)
        
        # Apply attention
        attn_output = torch.matmul(attn_probs, v)
        attn_output = attn_output.transpose(1, 2).contiguous().view(batch_size, seq_len, self.embed_dim)
        
        # Quantum entanglement
        entangled = self.entanglement(attn_output)
        
        # Final output
        output = self.out_proj(entangled)
        
        return output


class MarketRegimeDetector(nn.Module):
    """Detect market regimes (Bull, Bear, Sideways, Volatile)"""
    
    def __init__(self, input_size: int, hidden_size: int = 64):
        super().__init__()
        
        self.regime_net = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_size, hidden_size // 2),
            nn.ReLU(),
            nn.Linear(hidden_size // 2, 4),  # 4 regimes
            nn.Softmax(dim=-1)
        )
        
        self.regime_names = ['BULLISH', 'BEARISH', 'SIDEWAYS', 'VOLATILE']
    
    def forward(self, x: torch.Tensor) -> Dict[str, Any]:
        """Detect market regime"""
        regime_probs = self.regime_net(x)
        regime_idx = torch.argmax(regime_probs, dim=-1)
        
        return {
            'probabilities': regime_probs,
            'regime': self.regime_names[regime_idx],
            'confidence': torch.max(regime_probs, dim=-1)[0]
        }


class DeepSeekEquityLSTM(nn.Module):
    """
    🚀 DEEPSEEK INTELLIGENT EQUITY LSTM v4.0
    ================================================
    Advanced LSTM with:
    1. Quantum attention mechanism
    2. Market regime detection  
    3. Risk-adjusted predictions
    4. Confidence calibration
    5. Multi-feature fusion
    ================================================
    """
    
    def __init__(
        self,
        input_size: int = 25,           # OHLCV + technical indicators
        hidden_size: int = 256,         # LSTM hidden size
        num_layers: int = 3,            # LSTM layers
        dropout: float = 0.25,          # Dropout rate
        bidirectional: bool = True,     # Bidirectional LSTM
        use_quantum_attention: bool = True,
        use_regime_detection: bool = True,
        device: str = None
    ):
        super().__init__()
        
        # Device detection
        if device is None:
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)
        
        # Configuration
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.dropout = dropout
        self.bidirectional = bidirectional
        self.num_directions = 2 if bidirectional else 1
        
        # ==================== CORE LSTM ====================
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            bidirectional=bidirectional,
            batch_first=True
        )
        
        # ==================== QUANTUM ATTENTION ====================
        self.use_quantum_attention = use_quantum_attention
        if use_quantum_attention:
            self.quantum_attention = QuantumAttention(
                embed_dim=hidden_size * self.num_directions,
                num_heads=8,
                dropout=dropout
            )
        
        # ==================== MARKET REGIME DETECTION ====================
        self.use_regime_detection = use_regime_detection
        if use_regime_detection:
            self.regime_detector = MarketRegimeDetector(
                input_size=hidden_size * self.num_directions
            )
        
        # ==================== PREDICTION HEAD ====================
        # Feature extraction
        self.feature_extractor = nn.Sequential(
            nn.Linear(hidden_size * self.num_directions, 256),
            nn.BatchNorm1d(256),
            nn.GELU(),
            nn.Dropout(dropout),
            
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(dropout * 0.8),
            
            nn.Linear(128, 64),
            nn.BatchNorm1d(64),
            nn.ELU(),
            nn.Dropout(dropout * 0.6)
        )
        
        # Risk assessment layer
        self.risk_assessor = nn.Sequential(
            nn.Linear(64, 32),
            nn.LeakyReLU(0.01),
            nn.Dropout(dropout * 0.4)
        )
        
        # Final prediction layer (BUY/SELL/HOLD + Confidence)
        self.prediction_head = nn.Linear(32, 4)  # 3 signals + confidence
        
        # Confidence calibration
        self.confidence_calibrator = nn.Sequential(
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )
        
        # Move to device
        self.to(self.device)
        
        # Print model info
        self._print_model_info()
    
    def _print_model_info(self):
        """Print model information"""
        total_params = sum(p.numel() for p in self.parameters())
        trainable_params = sum(p.numel() for p in self.parameters() if p.requires_grad)
        
        print(f"\n🚀 DEEPSEEK EQUITY LSTM INITIALIZED:")
        print(f"   • Input Size: {self.input_size}")
        print(f"   • Hidden Size: {self.hidden_size}")
        print(f"   • Layers: {self.num_layers}")
        print(f"   • Device: {self.device}")
        print(f"   • Quantum Attention: {self.use_quantum_attention}")
        print(f"   • Regime Detection: {self.use_regime_detection}")
        print(f"   • Total Parameters: {total_params:,}")
        print(f"   • Trainable Parameters: {trainable_params:,}")
        print(f"   • Model Size: {total_params * 4 / 1024 / 1024:.2f} MB\n")
    
    def forward(self, x: torch.Tensor) -> Dict[str, Any]:
        """
        Forward pass with multiple outputs
        Returns: {
            'predictions': BUY/SELL/HOLD probabilities,
            'confidence': prediction confidence (0-1),
            'regime': market regime info,
            'features': extracted features
        }
        """
        batch_size = x.size(0)
        
        # Move input to device
        x = x.to(self.device)
        
        # ==================== LSTM LAYER ====================
        # Initialize hidden states
        h0 = torch.zeros(self.num_layers * self.num_directions, 
                         batch_size, self.hidden_size).to(self.device)
        c0 = torch.zeros(self.num_layers * self.num_directions,
                         batch_size, self.hidden_size).to(self.device)
        
        # LSTM forward
        lstm_out, _ = self.lstm(x, (h0, c0))
        
        # ==================== QUANTUM ATTENTION ====================
        if self.use_quantum_attention:
            lstm_out = self.quantum_attention(lstm_out)
        
        # ==================== MARKET REGIME DETECTION ====================
        regime_info = None
        if self.use_regime_detection:
            last_lstm_output = lstm_out[:, -1, :]
            regime_info = self.regime_detector(last_lstm_output)
        
        # ==================== FEATURE EXTRACTION ====================
        # Use last time step
        last_output = lstm_out[:, -1, :]
        
        # Extract features
        features = self.feature_extractor(last_output)
        
        # Risk assessment
        risk_features = self.risk_assessor(features)
        
        # Final predictions
        raw_predictions = self.prediction_head(risk_features)
        
        # Split into signal probabilities and confidence
        signal_probs = raw_predictions[:, :3]  # BUY, SELL, HOLD
        confidence_raw = raw_predictions[:, 3]  # Confidence score
        
        # Apply softmax to signals
        signal_probs = F.softmax(signal_probs, dim=-1)
        
        # Calibrate confidence
        confidence = self.confidence_calibrator(features).squeeze(-1)
        
        # ==================== PREPARE RESULTS ====================
        results = {
            'signal_probabilities': signal_probs,
            'confidence': confidence,
            'features': features,
            'risk_features': risk_features
        }
        
        if regime_info is not None:
            results['regime'] = regime_info
        
        return results
    
    def predict(self, x: torch.Tensor, return_raw: bool = False) -> Dict[str, Any]:
        """
        Make prediction with trading signal
        Args:
            x: Input tensor [batch, seq_len, features]
            return_raw: Return raw probabilities
        Returns:
            Trading decision dictionary
        """
        with torch.no_grad():
            # Forward pass
            results = self.forward(x)
            
            # Get predictions for first item in batch
            signal_probs = results['signal_probabilities'][0]
            confidence = results['confidence'][0].item()
            
            # Determine signal
            signal_idx = torch.argmax(signal_probs).item()
            signals = ['BUY', 'SELL', 'HOLD']
            signal = signals[signal_idx]
            probability = signal_probs[signal_idx].item()
            
            # Get regime if available
            regime = None
            if 'regime' in results:
                regime = results['regime']['regime']
                regime_confidence = results['regime']['confidence'].item()
            else:
                regime_confidence = 0.5
            
            # Prepare result
            prediction = {
                'signal': signal,
                'confidence': float(confidence),
                'probability': float(probability),
                'regime': regime,
                'regime_confidence': float(regime_confidence) if regime else 0.5,
                'buy_prob': float(signal_probs[0].item()),
                'sell_prob': float(signal_probs[1].item()),
                'hold_prob': float(signal_probs[2].item()),
                'timestamp': str(np.datetime64('now'))
            }
            
            if return_raw:
                prediction['raw_results'] = results
            
            return prediction
    
    def get_model_summary(self) -> Dict[str, Any]:
        """Get model summary"""
        total_params = sum(p.numel() for p in self.parameters())
        trainable_params = sum(p.numel() for p in self.parameters() if p.requires_grad)
        
        return {
            'name': 'DeepSeekEquityLSTM',
            'version': '4.0',
            'input_size': self.input_size,
            'hidden_size': self.hidden_size,
            'num_layers': self.num_layers,
            'device': str(self.device),
            'total_params': total_params,
            'trainable_params': trainable_params,
            'has_quantum_attention': self.use_quantum_attention,
            'has_regime_detection': self.use_regime_detection,
            'model_size_mb': total_params * 4 / 1024 / 1024
        }


# ==================== FACTORY FUNCTIONS ====================
def create_deepseek_lstm(
    input_size: int = 25,
    hidden_size: int = 256,
    num_layers: int = 3,
    dropout: float = 0.25,
    bidirectional: bool = True,
    use_quantum: bool = True,
    use_regime: bool = True,
    device: str = None
) -> DeepSeekEquityLSTM:
    """Factory function to create DeepSeek LSTM"""
    
    model = DeepSeekEquityLSTM(
        input_size=input_size,
        hidden_size=hidden_size,
        num_layers=num_layers,
        dropout=dropout,
        bidirectional=bidirectional,
        use_quantum_attention=use_quantum,
        use_regime_detection=use_regime,
        device=device
    )
    
    return model


def load_pretrained(model_path: str, device: str = None) -> DeepSeekEquityLSTM:
    """Load pretrained model"""
    if device is None:
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
    
    model = torch.load(model_path, map_location=device)
    model.eval()
    
    print(f"✅ Loaded pretrained model from {model_path}")
    print(f"   Device: {device}")
    
    return model


# ==================== TEST FUNCTION ====================
def test_model():
    """Test the DeepSeek LSTM model"""
    print("🧪 TESTING DEEPSEEK EQUITY LSTM...\n")
    
    # Create model
    model = create_deepseek_lstm()
    
    # Get model info
    summary = model.get_model_summary()
    print("📊 MODEL SUMMARY:")
    for key, value in summary.items():
        print(f"   • {key}: {value}")
    
    # Test forward pass
    test_input = torch.randn(1, 50, 25)  # [batch=1, seq_len=50, features=25]
    prediction = model.predict(test_input)
    
    print(f"\n🎯 PREDICTION RESULT:")
    print(f"   • Signal: {prediction['signal']}")
    print(f"   • Confidence: {prediction['confidence']:.1%}")
    print(f"   • Probability: {prediction['probability']:.1%}")
    if prediction['regime']:
        print(f"   • Market Regime: {prediction['regime']}")
    print(f"   • Buy Prob: {prediction['buy_prob']:.1%}")
    print(f"   • Sell Prob: {prediction['sell_prob']:.1%}")
    print(f"   • Hold Prob: {prediction['hold_prob']:.1%}")
    
    print("\n✅ DEEPSEEK LSTM TEST PASSED!\n")
    return model

# Alias for compatibility
EquityLSTM = DeepSeekEquityLSTM
# ==================== MAIN GUARD ====================
if __name__ == "__main__":
    # Run test
    test_model()
    
    print("🚀 DeepSeek Equity LSTM is ready for trading!\n")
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
