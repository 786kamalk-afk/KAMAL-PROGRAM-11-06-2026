import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
"""
Instrument-specific decision fusion
"""
from typing import Dict, List, Optional, Any
import logging
from src\1 import CommodityFNOAdapter, InstrumentType
from src\1 import EnhancedDecisionFuser

logger = logging.getLogger(__name__)

class InstrumentSpecificFuser:
    """Instrument-specific fusion engine"""
    
    def __init__(self):
        self.base_fuser = EnhancedDecisionFuser()
        self.commodity_adapter = CommodityFNOAdapter()
        
        # Instrument-specific configurations
        self.instrument_configs = {
            InstrumentType.EQUITY: {
                'position_size_multiplier': 1.0,
                'volatility_multiplier': 1.0,
                'max_position_pct': 10.0,
                'enable_shorting': True
            },
            InstrumentType.COMMODITY: {
                'position_size_multiplier': 0.7,
                'volatility_multiplier': 1.5,
                'max_position_pct': 7.0,
                'enable_shorting': True,
                'check_trading_hours': True
            },
            InstrumentType.FUTURES: {
                'position_size_multiplier': 0.6,
                'volatility_multiplier': 1.8,
                'max_position_pct': 5.0,
                'enable_shorting': True,
                'check_expiry': True,
                'basis_adjustment': True
            },
            InstrumentType.OPTIONS: {
                'position_size_multiplier': 0.4,
                'volatility_multiplier': 2.0,
                'max_position_pct': 3.0,
                'enable_shorting': True,
                'greeks_adjustment': True,
                'theta_adjustment': True
            },
            InstrumentType.CURRENCY: {
                'position_size_multiplier': 1.5,  # Higher leverage
                'volatility_multiplier': 1.2,
                'max_position_pct': 15.0,
                'enable_shorting': True,
                'check_economic_events': True
            },
            InstrumentType.INDEX: {
                'position_size_multiplier': 0.8,
                'volatility_multiplier': 1.3,
                'max_position_pct': 8.0,
                'enable_shorting': True
            }
        }
    
    def detect_instrument_type(self, symbol: str) -> InstrumentType:
        """Detect instrument type from symbol"""
        symbol_upper = symbol.upper()
        
        # Check for options
        if any(x in symbol_upper for x in ['CE', 'PE', 'CA', 'PA']):
            return InstrumentType.OPTIONS
        
        # Check for futures
        if any(x in symbol_upper for x in ['FUT', 'FUTURES', '_F']):
            return InstrumentType.FUTURES
        
        # Check for commodities
        commodity_keywords = ['GOLD', 'SILVER', 'CRUDEOIL', 'CRUDE', 'NATURALGAS',
                            'COPPER', 'ZINC', 'LEAD', 'ALUMINIUM', 'ALUM']
        if any(keyword in symbol_upper for keyword in commodity_keywords):
            return InstrumentType.COMMODITY
        
        # Check for indices
        index_keywords = ['NIFTY', 'SENSEX', 'BANKNIFTY', 'FINNIFTY', 'MIDCAPNIFTY',
                         'S&P', 'NASDAQ', 'DOW', 'FTSE', 'DAX']
        if any(keyword in symbol_upper for keyword in index_keywords):
            return InstrumentType.INDEX
        
        # Check for currencies
        currency_pairs = ['USDINR', 'EURINR', 'GBPINR', 'JPYINR', 'EURUSD',
                         'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD']
        if any(pair in symbol_upper for pair in currency_pairs):
            return InstrumentType.CURRENCY
        
        # Default to equity
        return InstrumentType.EQUITY
    
    def fuse_for_instrument(self,
                          symbol: str,
                          market_data: pd.DataFrame,
                          signals: List[Dict],
                          additional_context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Fuse decisions for specific instrument type
        """
        # Detect instrument type
        instrument_type = self.detect_instrument_type(symbol)
        logger.info(f"Detected {instrument_type.value} for {symbol}")
        
        # Get instrument-specific config
        config = self.instrument_configs.get(instrument_type, 
                                           self.instrument_configs[InstrumentType.EQUITY])
        
        # Register signals with base fuser
        self._register_signals(signals, market_data)
        
        # Fuse decisions with base logic
        fused_decision = self.base_fuser.fuse_with_trading_context(
            symbol=symbol,
            market_data=market_data,
            additional_context=additional_context
        )
        
        # Apply instrument-specific adjustments
        adapted_decision = self.commodity_adapter.adapt_for_instrument(
            symbol=symbol,
            fused_decision=fused_decision.to_dict(),
            market_data=market_data,
            instrument_type=instrument_type
        )
        
        # Apply config-based adjustments
        adapted_decision = self._apply_config_adjustments(
            adapted_decision, config, instrument_type
        )
        
        # Add instrument metadata
        adapted_decision['instrument_type'] = instrument_type.value
        adapted_decision['instrument_config'] = config
        
        return adapted_decision
    
    def _register_signals(self, signals: List[Dict], market_data: pd.DataFrame):
        """Register signals with base fuser"""
        from src\1 import ModelSignal, ModelSource, SignalType
        
        for signal in signals:
            model_signal = ModelSignal(
                source=ModelSource(signal['source']),
                signal=SignalType(signal['signal']),
                confidence=signal['confidence'],
                price_target=signal.get('price_target'),
                stop_loss=signal.get('stop_loss'),
                reasoning=signal.get('reasoning', ''),
                metadata=signal.get('metadata', {})
            )
            
            self.base_fuser.register_signal(model_signal, market_data)
    
    def _apply_config_adjustments(self,
                                decision: Dict[str, Any],
                                config: Dict[str, Any],
                                instrument_type: InstrumentType) -> Dict[str, Any]:
        """Apply instrument-specific configuration adjustments"""
        
        # Position sizing adjustment
        if 'recommended_position_size' in decision:
            decision['recommended_position_size'] *= config.get('position_size_multiplier', 1.0)
            # Apply max position limit
            max_pct = config.get('max_position_pct', 10.0)
            if decision['recommended_position_size'] > max_pct:
                decision['recommended_position_size'] = max_pct
        
        # Volatility adjustment for stops
        if 'stop_loss' in decision and 'entry_price' in decision:
            vol_multiplier = config.get('volatility_multiplier', 1.0)
            
            if decision.get('signal') in ['BUY', 'STRONG_BUY']:
                # Calculate new stop with volatility multiplier
                current_stop_pct = (decision['entry_price'] - decision['stop_loss']) / decision['entry_price']
                new_stop_pct = current_stop_pct * vol_multiplier
                decision['stop_loss'] = decision['entry_price'] * (1 - new_stop_pct)
            else:
                current_stop_pct = (decision['stop_loss'] - decision['entry_price']) / decision['entry_price']
                new_stop_pct = current_stop_pct * vol_multiplier
                decision['stop_loss'] = decision['entry_price'] * (1 + new_stop_pct)
        
        # Risk adjustment
        if 'risk_adjustment_factor' in decision:
            decision['risk_adjustment_factor'] *= config.get('risk_multiplier', 1.0)
        
        # Check shorting enabled
        if decision.get('signal') in ['SELL', 'STRONG_SELL']:
            if not config.get('enable_shorting', True):
                decision['signal'] = 'HOLD'
                decision['reasoning_summary'] += ' Shorting disabled for this instrument.'
        
        return decision
    
    def get_instrument_risk_profile(self, symbol: str) -> Dict[str, Any]:
        """Get risk profile for specific instrument"""
        instrument_type = self.detect_instrument_type(symbol)
        config = self.instrument_configs.get(instrument_type)
        
        # Calculate additional risk metrics
        risk_profile = {
            'instrument_type': instrument_type.value,
            'config': config,
            'risk_level': self._calculate_risk_level(instrument_type),
            'recommended_max_allocation': config.get('max_position_pct', 10.0),
            'leverage_factor': 1.0 / config.get('position_size_multiplier', 1.0),
            'volatility_adjustment': config.get('volatility_multiplier', 1.0),
            'liquidity_considerations': self._get_liquidity_considerations(instrument_type),
            'regulatory_considerations': self._get_regulatory_considerations(instrument_type)
        }
        
        # Special considerations
        if instrument_type == InstrumentType.OPTIONS:
            risk_profile['time_decay_risk'] = 'HIGH'
            risk_profile['volatility_risk'] = 'VERY_HIGH'
        elif instrument_type == InstrumentType.COMMODITY:
            risk_profile['storage_risk'] = 'MEDIUM'
            risk_profile['seasonality_risk'] = 'HIGH'
        elif instrument_type == InstrumentType.FUTURES:
            risk_profile['rollover_risk'] = 'MEDIUM'
            risk_profile['basis_risk'] = 'MEDIUM'
        
        return risk_profile
    
    def _calculate_risk_level(self, instrument_type: InstrumentType) -> str:
        """Calculate risk level for instrument type"""
        risk_levels = {
            InstrumentType.EQUITY: 'MEDIUM',
            InstrumentType.INDEX: 'MEDIUM',
            InstrumentType.COMMODITY: 'HIGH',
            InstrumentType.FUTURES: 'HIGH',
            InstrumentType.OPTIONS: 'VERY_HIGH',
            InstrumentType.CURRENCY: 'MEDIUM_HIGH'
        }
        return risk_levels.get(instrument_type, 'UNKNOWN')
    
    def _get_liquidity_considerations(self, instrument_type: InstrumentType) -> List[str]:
        """Get liquidity considerations for instrument type"""
        considerations = {
            InstrumentType.EQUITY: ['Check average daily volume', 'Monitor bid-ask spread'],
            InstrumentType.OPTIONS: ['Check OI and volume', 'ATM options more liquid'],
            InstrumentType.FUTURES: ['Near-month most liquid', 'Check rollover volume'],
            InstrumentType.COMMODITY: ['Trading hours affect liquidity', 'Check global market hours'],
            InstrumentType.CURRENCY: ['24/5 market', 'Major pairs most liquid']
        }
        return considerations.get(instrument_type, [])
    
    def _get_regulatory_considerations(self, instrument_type: InstrumentType) -> List[str]:
        """Get regulatory considerations for instrument type"""
        considerations = {
            InstrumentType.OPTIONS: ['SEBI position limits apply', 'Margin requirements higher'],
            InstrumentType.FUTURES: ['Daily price limits', 'Position reporting required'],
            InstrumentType.COMMODITY: ['MCX/ICE regulations', 'Delivery obligations'],
            InstrumentType.CURRENCY: ['RBI regulations', 'Import/export implications']
        }
        return considerations.get(instrument_type, [])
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
