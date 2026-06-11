import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
import math
import random

# -*- coding: utf-8 -*-
"""
Live Fusion Handler
Real-time signal engine (production loop)
"""
import asyncio
import time
import threading
from typing import Dict, List, Optional, Any, Callable
import logging
from datetime import datetime, timedelta
from dataclasses import dataclass
import queue
import json

from src\1 import DecisionFuser, ModelSignal, SignalType, ModelSource
from src\1 import FusionContextManager
from src\1 import FusionLogger
from src\1 import RegimeAdapter
from src\1 import WeightOptimizer

logger = logging.getLogger(__name__)

@dataclass
class LiveConfig:
    """Live trading configuration"""
    symbols: List[str]
    update_interval: int = 60  # seconds
    max_concurrent_trades: int = 5
    risk_per_trade: float = 0.02  # 2% risk per trade
    max_daily_loss: float = 0.05  # 5% max daily loss
    enable_auto_trading: bool = False
    notification_handlers: List[Callable] = None
    data_providers: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.notification_handlers is None:
            self.notification_handlers = []
        if self.data_providers is None:
            self.data_providers = {}

class LiveFusionHandler:
    """
    Real-time fusion handler for live trading
    """
    
    def __init__(self, 
                 config: LiveConfig,
                 broker_interface: Optional[Any] = None):
        
        self.config = config
        self.broker_interface = broker_interface
        
        # Initialize components
        self.fusion_engine = DecisionFuser()
        self.context_manager = FusionContextManager()
        self.weight_optimizer = WeightOptimizer()
        self.regime_adapter = RegimeAdapter()
        self.logger = FusionLogger(log_dir="./logs/live_trading")
        
        # Live trading state
        self.is_running = False
        self.trading_paused = False
        self.current_positions: Dict[str, Dict] = {}
        self.pending_orders = queue.Queue()
        self.signal_queue = queue.Queue()
        
        # Performance tracking
        self.daily_pnl = 0.0
        self.total_pnl = 0.0
        self.trades_today = 0
        self.max_daily_loss = config.max_daily_loss
        
        # Threading
        self.main_thread = None
        self.signal_thread = None
        self.order_thread = None
        
        # Model registries
        self.model_registry: Dict[str, Any] = {}
        self.data_sources: Dict[str, Any] = {}
        
        # Event callbacks
        self.on_signal_callbacks: List[Callable] = []
        self.on_trade_callbacks: List[Callable] = []
        self.on_error_callbacks: List[Callable] = []
        
        logger.info(f"LiveFusionHandler initialized for {len(config.symbols)} symbols")
    
    def start(self):
        """Start the live fusion handler"""
        if self.is_running:
            logger.warning("Live handler already running")
            return
        
        self.is_running = True
        self.trading_paused = False
        
        # Start main loop in separate thread
        self.main_thread = threading.Thread(target=self._main_loop, daemon=True)
        self.main_thread.start()
        
        # Start signal processing thread
        self.signal_thread = threading.Thread(target=self._signal_processor, daemon=True)
        self.signal_thread.start()
        
        # Start order processing thread if auto trading enabled
        if self.config.enable_auto_trading and self.broker_interface:
            self.order_thread = threading.Thread(target=self._order_processor, daemon=True)
            self.order_thread.start()
        
        logger.info("Live fusion handler started")
    
    def stop(self):
        """Stop the live fusion handler"""
        self.is_running = False
        self.trading_paused = True
        
        # Wait for threads to finish
        if self.main_thread:
            self.main_thread.join(timeout=5)
        if self.signal_thread:
            self.signal_thread.join(timeout=5)
        if self.order_thread:
            self.order_thread.join(timeout=5)
        
        logger.info("Live fusion handler stopped")
    
    def pause_trading(self):
        """Pause trading operations"""
        self.trading_paused = True
        logger.info("Trading paused")
    
    def resume_trading(self):
        """Resume trading operations"""
        self.trading_paused = False
        logger.info("Trading resumed")
    
    def register_model(self, model_id: str, model: Any):
        """Register a model for live predictions"""
        self.model_registry[model_id] = model
        logger.info(f"Registered model: {model_id}")
    
    def register_data_source(self, source_id: str, data_source: Any):
        """Register a data source"""
        self.data_sources[source_id] = data_source
        logger.info(f"Registered data source: {source_id}")
    
    def register_callback(self, event_type: str, callback: Callable):
        """Register event callback"""
        if event_type == 'signal':
            self.on_signal_callbacks.append(callback)
        elif event_type == 'trade':
            self.on_trade_callbacks.append(callback)
        elif event_type == 'error':
            self.on_error_callbacks.append(callback)
        else:
            logger.warning(f"Unknown event type: {event_type}")
    
    def _main_loop(self):
        """Main processing loop"""
        logger.info("Main loop started")
        
        last_update_time = time.time()
        
        while self.is_running:
            try:
                current_time = time.time()
                
                # Check if it's time for an update
                if current_time - last_update_time >= self.config.update_interval:
                    self._process_update_cycle()
                    last_update_time = current_time
                
                # Check daily reset
                self._check_daily_reset()
                
                # Process any pending tasks
                self._process_pending_tasks()
                
                # Sleep to prevent CPU overload
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                self._notify_error(f"Main loop error: {e}")
                time.sleep(5)  # Wait before retrying
        
        logger.info("Main loop stopped")
    
    def _process_update_cycle(self):
        """Process one update cycle"""
        logger.debug("Starting update cycle")
        
        # Update market context
        self._update_market_context()
        
        # Process each symbol
        for symbol in self.config.symbols:
            if not self.is_running:
                break
            
            try:
                self._process_symbol(symbol)
            except Exception as e:
                logger.error(f"Error processing symbol {symbol}: {e}")
                self._notify_error(f"Symbol processing error for {symbol}: {e}")
    
    def _update_market_context(self):
        """Update market context with live data"""
        try:
            # Collect live market data
            market_data = self._collect_live_market_data()
            
            # Collect news sentiment if available
            news_sentiment = self._collect_news_sentiment()
            
            # Calculate technical indicators
            technical_indicators = self._calculate_live_technical_indicators()
            
            # Update context manager
            self.context_manager.update_context(
                market_data=market_data,
                news_sentiment=news_sentiment,
                technical_indicators=technical_indicators
            )
            
            logger.debug("Market context updated")
            
        except Exception as e:
            logger.error(f"Error updating market context: {e}")
    
    def _collect_live_market_data(self) -> Dict[str, Any]:
        """Collect live market data from data sources"""
        market_data = {}
        
        try:
            # Collect data from all registered data sources
            for source_id, source in self.data_sources.items():
                try:
                    if hasattr(source, 'get_market_data'):
                        data = source.get_market_data()
                        market_data.update(data)
                except Exception as e:
                    logger.warning(f"Error collecting data from {source_id}: {e}")
            
            # Add timestamp
            market_data['timestamp'] = datetime.now().isoformat()
            
            # Add default values if missing
            if 'price_change_1h' not in market_data:
                market_data['price_change_1h'] = 0.0
            if 'volume_ratio' not in market_data:
                market_data['volume_ratio'] = 1.0
            
        except Exception as e:
            logger.error(f"Error in collect_live_market_data: {e}")
        
        return market_data
    
    def _collect_news_sentiment(self) -> Dict[str, Any]:
        """Collect news sentiment data"""
        # This would integrate with news APIs
        # For now, return empty dict
        return {}
    
    def _calculate_live_technical_indicators(self) -> Dict[str, Any]:
        """Calculate live technical indicators"""
        # This would calculate indicators from live data
        # For now, return default values
        return {
            'rsi': 50.0,
            'macd': 0.0,
            'bollinger_position': 0.5,
            'atr': 0.02
        }
    
    def _process_symbol(self, symbol: str):
        """Process a single symbol"""
        # Get current market data for symbol
        symbol_data = self._get_symbol_data(symbol)
        
        if not symbol_data:
            logger.warning(f"No data available for {symbol}")
            return
        
        # Get current price
        current_price = symbol_data.get('price', 0.0)
        
        # Collect model signals
        model_signals = self._collect_model_signals(symbol, current_price, symbol_data)
        
        if not model_signals:
            logger.debug(f"No model signals for {symbol}")
            return
        
        # Register signals with fusion engine
        for signal in model_signals:
            self.fusion_engine.register_signal(signal)
        
        # Get market context
        market_context = self.context_manager.get_current_context()
        
        # Fuse decisions
        fused_decision = self.fusion_engine.fuse_decisions()
        
        # Log the decision
        decision_id = self.logger.log_decision(
            fused_decision=fused_decision.to_dict(),
            model_signals={s.source.value: s.__dict__ for s in model_signals},
            market_context=market_context,
            metadata={
                "symbol": symbol,
                "price": current_price,
                "timestamp": datetime.now().isoformat()
            }
        )
        
        # Create signal package
        signal_package = {
            "symbol": symbol,
            "decision": fused_decision,
            "decision_id": decision_id,
            "timestamp": datetime.now(),
            "market_context": market_context,
            "model_signals": model_signals
        }
        
        # Put signal in queue for processing
        self.signal_queue.put(signal_package)
        
        # Notify callbacks
        self._notify_signal(signal_package)
        
        # Clear signals for next iteration
        self.fusion_engine.clear_signals()
        
        logger.debug(f"Processed {symbol}: {fused_decision.final_signal.value}")
    
    def _get_symbol_data(self, symbol: str) -> Dict[str, Any]:
        """Get live data for a symbol"""
        try:
            # Try to get data from registered data sources
            for source_id, source in self.data_sources.items():
                try:
                    if hasattr(source, 'get_symbol_data'):
                        data = source.get_symbol_data(symbol)
                        if data:
                            return data
                except Exception as e:
                    logger.debug(f"Source {source_id} failed for {symbol}: {e}")
            
            # Fallback: return minimal data
            return {
                'symbol': symbol,
                'price': 100.0,  # Default price
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting symbol data for {symbol}: {e}")
            return {}
    
    def _collect_model_signals(self, 
                              symbol: str, 
                              current_price: float,
                              symbol_data: Dict[str, Any]) -> List[ModelSignal]:
        """Collect signals from all registered models"""
        signals = []
        
        for model_id, model in self.model_registry.items():
            try:
                if hasattr(model, 'generate_signal'):
                    signal_data = model.generate_signal(symbol, current_price, symbol_data)
                    
                    if signal_data:
                        # Convert to ModelSignal
                        model_signal = self._convert_to_model_signal(model_id, signal_data)
                        if model_signal:
                            signals.append(model_signal)
                
            except Exception as e:
                logger.error(f"Error getting signal from model {model_id}: {e}")
        
        return signals
    
    def _convert_to_model_signal(self, 
                                model_id: str, 
                                signal_data: Dict[str, Any]) -> Optional[ModelSignal]:
        """Convert model output to ModelSignal"""
        try:
            # Map model ID to ModelSource
            source_map = {
                'groq_llm': ModelSource.GROQ_LLM,
                'lstm_equity': ModelSource.LSTM_EQUITY,
                'lstm_commodity': ModelSource.LSTM_COMMODITY,
                'lstm_options': ModelSource.LSTM_OPTIONS,
                'sentiment': ModelSource.SENTIMENT,
                'technical': ModelSource.TECHNICAL
            }
            
            source = source_map.get(model_id, ModelSource.GROQ_LLM)
            
            # Get signal type
            signal_str = signal_data.get('signal', 'HOLD')
            try:
                signal = SignalType(signal_str)
            except ValueError:
                signal = SignalType.HOLD
            
            # Get confidence
            confidence = float(signal_data.get('confidence', 0.5))
            confidence = max(0.0, min(1.0, confidence))
            
            # Create ModelSignal
            return ModelSignal(
                source=source,
                signal=signal,
                confidence=confidence,
                price_target=signal_data.get('price_target'),
                stop_loss=signal_data.get('stop_loss'),
                time_horizon=signal_data.get('time_horizon', 'short_term'),
                reasoning=signal_data.get('reasoning', ''),
                metadata=signal_data.get('metadata', {})
            )
            
        except Exception as e:
            logger.error(f"Error converting signal from {model_id}: {e}")
            return None
    
    def _signal_processor(self):
        """Process signals from queue"""
        logger.info("Signal processor started")
        
        while self.is_running:
            try:
                # Get signal from queue (with timeout)
                try:
                    signal_package = self.signal_queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                # Process the signal
                self._process_signal(signal_package)
                
                # Mark task as done
                self.signal_queue.task_done()
                
            except Exception as e:
                logger.error(f"Error in signal processor: {e}")
                self._notify_error(f"Signal processor error: {e}")
        
        logger.info("Signal processor stopped")
    
    def _process_signal(self, signal_package: Dict[str, Any]):
        """Process a single signal"""
        symbol = signal_package["symbol"]
        decision = signal_package["decision"]
        decision_id = signal_package["decision_id"]
        
        # Check if trading is paused
        if self.trading_paused:
            logger.debug(f"Trading paused, skipping signal for {symbol}")
            return
        
        # Check daily loss limit
        if self.daily_pnl <= -self.max_daily_loss:
            logger.warning(f"Daily loss limit reached ({self.daily_pnl:.2%}), skipping signal")
            return
        
        # Check max concurrent trades
        if len(self.current_positions) >= self.config.max_concurrent_trades:
            logger.debug(f"Max concurrent trades reached ({len(self.current_positions)}), skipping signal")
            return
        
        # Check if we already have a position in this symbol
        if symbol in self.current_positions:
            self._manage_existing_position(symbol, decision, decision_id)
        else:
            self._evaluate_new_position(symbol, decision, decision_id)
    
    def _manage_existing_position(self, 
                                 symbol: str,
                                 decision: Any,
                                 decision_id: str):
        """Manage existing position based on new signal"""
        position = self.current_positions[symbol]
        current_signal = position.get('signal', 'HOLD')
        new_signal = decision.final_signal.value
        
        # Determine if we should close or adjust the position
        should_close = False
        should_adjust = False
        
        if current_signal in ['BUY', 'STRONG_BUY'] and new_signal in ['SELL', 'STRONG_SELL']:
            should_close = True  # Signal reversal
        elif current_signal in ['SELL', 'STRONG_SELL'] and new_signal in ['BUY', 'STRONG_BUY']:
            should_close = True  # Signal reversal
        elif new_signal == 'HOLD' and decision.confidence < 0.3:
            should_close = True  # Low confidence HOLD
        elif decision.confidence > 0.8 and new_signal != current_signal:
            should_adjust = True  # High confidence signal change
        
        if should_close:
            self._close_position(symbol, "Signal reversal")
        elif should_adjust:
            self._adjust_position(symbol, decision, decision_id)
    
    def _evaluate_new_position(self, 
                              symbol: str,
                              decision: Any,
                              decision_id: str):
        """Evaluate and potentially open a new position"""
        if decision.final_signal == SignalType.HOLD:
            return  # No action for HOLD
        
        # Check signal strength
        if decision.confidence < 0.6:
            logger.debug(f"Signal confidence too low ({decision.confidence:.2f}) for {symbol}")
            return
        
        # Check market regime suitability
        market_context = self.context_manager.get_current_context()
        regime = market_context.get('regime', 'normal')
        
        # Some regimes are less suitable for trading
        if regime in ['volatile', 'reversal'] and decision.confidence < 0.7:
            logger.debug(f"Market regime {regime} requires higher confidence for {symbol}")
            return
        
        # Calculate position size
        position_size = self._calculate_position_size(symbol, decision)
        
        # Create order if auto trading enabled
        if self.config.enable_auto_trading:
            order = self._create_order(symbol, decision, position_size, decision_id)
            if order:
                self.pending_orders.put(order)
        
        logger.info(f"New position evaluated for {symbol}: {decision.final_signal.value} "
                   f"(confidence: {decision.confidence:.2f})")
    
    def _calculate_position_size(self, 
                               symbol: str,
                               decision: Any) -> float:
        """Calculate position size based on risk and confidence"""
        # Base position size from config
        base_size = self.config.risk_per_trade
        
        # Adjust based on confidence
        confidence_multiplier = decision.confidence
        
        # Adjust based on market regime
        market_context = self.context_manager.get_current_context()
        regime = market_context.get('regime', 'normal')
        
        regime_multipliers = {
            'bull': 1.2,
            'bear': 0.8,
            'range': 0.7,
            'volatile': 0.5,
            'reversal': 0.6,
            'normal': 1.0
        }
        
        regime_multiplier = regime_multipliers.get(regime, 1.0)
        
        # Final position size
        position_size = base_size * confidence_multiplier * regime_multiplier
        
        # Ensure minimum and maximum bounds
        position_size = max(0.01, min(position_size, 0.1))  # 1% to 10%
        
        return position_size
    
    def _create_order(self, 
                     symbol: str,
                     decision: Any,
                     position_size: float,
                     decision_id: str) -> Optional[Dict[str, Any]]:
        """Create an order for execution"""
        try:
            # Get current price
            symbol_data = self._get_symbol_data(symbol)
            current_price = symbol_data.get('price', 0.0)
            
            if current_price <= 0:
                logger.error(f"Invalid price for {symbol}: {current_price}")
                return None
            
            # Determine order type and parameters
            signal = decision.final_signal.value
            
            order = {
                "symbol": symbol,
                "order_type": "MARKET",  # or "LIMIT" based on config
                "side": "BUY" if signal in ['BUY', 'STRONG_BUY'] else "SELL",
                "quantity": self._calculate_quantity(symbol, current_price, position_size),
                "price": current_price,
                "decision_id": decision_id,
                "timestamp": datetime.now().isoformat(),
                "metadata": {
                    "confidence": decision.confidence,
                    "signal": signal,
                    "regime": self.context_manager.get_current_context().get('regime', 'normal'),
                    "stop_loss": decision.stop_loss,
                    "take_profit": decision.price_target
                }
            }
            
            return order
            
        except Exception as e:
            logger.error(f"Error creating order for {symbol}: {e}")
            return None
    
    def _calculate_quantity(self, 
                           symbol: str,
                           price: float,
                           position_size: float) -> float:
        """Calculate quantity based on position size and price"""
        # This would use account equity from broker
        # For now, use a fixed account size
        account_equity = 10000.0  # Example
        position_value = account_equity * position_size
        quantity = position_value / price
        
        # Round to appropriate lot size
        quantity = round(quantity, 2)  # Adjust based on symbol requirements
        
        return quantity
    
    def _order_processor(self):
        """Process orders from queue"""
        logger.info("Order processor started")
        
        while self.is_running:
            try:
                # Get order from queue
                try:
                    order = self.pending_orders.get(timeout=1)
                except queue.Empty:
                    continue
                
                # Execute order through broker
                if self.broker_interface and hasattr(self.broker_interface, 'execute_order'):
                    try:
                        result = self.broker_interface.execute_order(order)
                        
                        if result.get('success', False):
                            # Update positions
                            self._update_positions_from_order(order, result)
                            
                            # Notify callbacks
                            self._notify_trade({
                                "order": order,
                                "result": result,
                                "type": "open"
                            })
                            
                            logger.info(f"Order executed for {order['symbol']}: {order['side']} "
                                       f"{order['quantity']} @ {order['price']}")
                        else:
                            logger.error(f"Order failed for {order['symbol']}: {result.get('error', 'Unknown error')}")
                            self._notify_error(f"Order failed for {order['symbol']}: {result.get('error')}")
                    
                    except Exception as e:
                        logger.error(f"Error executing order: {e}")
                        self._notify_error(f"Order execution error: {e}")
                
                # Mark task as done
                self.pending_orders.task_done()
                
            except Exception as e:
                logger.error(f"Error in order processor: {e}")
                self._notify_error(f"Order processor error: {e}")
        
        logger.info("Order processor stopped")
    
    def _update_positions_from_order(self, 
                                    order: Dict[str, Any],
                                    result: Dict[str, Any]):
        """Update positions after order execution"""
        symbol = order['symbol']
        
        self.current_positions[symbol] = {
            'symbol': symbol,
            'side': order['side'],
            'quantity': order['quantity'],
            'entry_price': order['price'],
            'entry_time': datetime.now(),
            'decision_id': order['decision_id'],
            'signal': order['metadata']['signal'],
            'confidence': order['metadata']['confidence'],
            'stop_loss': order['metadata']['stop_loss'],
            'take_profit': order['metadata']['take_profit'],
            'order_id': result.get('order_id', '')
        }
        
        self.trades_today += 1
    
    def _close_position(self, symbol: str, reason: str):
        """Close an existing position"""
        if symbol not in self.current_positions:
            return
        
        position = self.current_positions[symbol]
        
        # Create close order
        close_order = {
            "symbol": symbol,
            "order_type": "MARKET",
            "side": "SELL" if position['side'] == "BUY" else "BUY",
            "quantity": position['quantity'],
            "price": 0.0,  # Will be filled with current price
            "position_id": position.get('order_id', ''),
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        }
        
        # Put in order queue
        self.pending_orders.put(close_order)
    
    def _adjust_position(self, 
                        symbol: str,
                        decision: Any,
                        decision_id: str):
        """Adjust an existing position"""
        # This could involve partial closing, adding to position, etc.
        # For now, just close and reopen
        self._close_position(symbol, "Position adjustment")
        
        # Small delay before reopening
        time.sleep(1)
        
        # Re-evaluate new position
        self._evaluate_new_position(symbol, decision, decision_id)
    
    def _check_daily_reset(self):
        """Check and perform daily reset if needed"""
        now = datetime.now()
        
        # Reset at market close (4 PM) or midnight
        reset_time = now.replace(hour=16, minute=0, second=0, microsecond=0)
        midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
        
        if now >= reset_time or now >= midnight:
            if now.hour == reset_time.hour and now.minute == 0:
                self._perform_daily_reset()
    
    def _perform_daily_reset(self):
        """Perform daily reset of statistics"""
        logger.info("Performing daily reset")
        
        # Reset daily statistics
        self.daily_pnl = 0.0
        self.trades_today = 0
        
        # Close all positions at market close
        if self.config.enable_auto_trading:
            for symbol in list(self.current_positions.keys()):
                self._close_position(symbol, "End of day close")
        
        logger.info("Daily reset complete")
    
    def _process_pending_tasks(self):
        """Process any pending tasks"""
        # This method can be extended for additional tasks
        pass
    
    def _notify_signal(self, signal_package: Dict[str, Any]):
        """Notify signal callbacks"""
        for callback in self.on_signal_callbacks:
            try:
                callback(signal_package)
            except Exception as e:
                logger.error(f"Error in signal callback: {e}")
    
    def _notify_trade(self, trade_data: Dict[str, Any]):
        """Notify trade callbacks"""
        for callback in self.on_trade_callbacks:
            try:
                callback(trade_data)
            except Exception as e:
                logger.error(f"Error in trade callback: {e}")
    
    def _notify_error(self, error_message: str):
        """Notify error callbacks"""
        for callback in self.on_error_callbacks:
            try:
                callback(error_message)
            except Exception as e:
                logger.error(f"Error in error callback: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of live handler"""
        return {
            "is_running": self.is_running,
            "trading_paused": self.trading_paused,
            "symbols": self.config.symbols,
            "update_interval": self.config.update_interval,
            "current_positions": len(self.current_positions),
            "pending_signals": self.signal_queue.qsize(),
            "pending_orders": self.pending_orders.qsize(),
            "daily_pnl": self.daily_pnl,
            "total_pnl": self.total_pnl,
            "trades_today": self.trades_today,
            "registered_models": list(self.model_registry.keys()),
            "registered_data_sources": list(self.data_sources.keys()),
            "callbacks_registered": {
                "signal": len(self.on_signal_callbacks),
                "trade": len(self.on_trade_callbacks),
                "error": len(self.on_error_callbacks)
            }
        }
    
    def get_performance_summary(self, 
                               days_back: int = 7) -> Dict[str, Any]:
        """Get performance summary"""
        try:
            performance_report = self.logger.get_performance_report(days_back=days_back)
            
            return {
                "performance_report": performance_report,
                "live_status": self.get_status(),
                "current_context": self.context_manager.get_current_context(),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting performance summary: {e}")
            return {"error": str(e)}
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
