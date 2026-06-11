import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Backtest Fusion - Offline fusion performance testing with historical data
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any, Union
import logging
from datetime import datetime, timedelta
from pathlib import Path
import json
import warnings
from dataclasses import dataclass, field
from enum import Enum
import copy

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)

# Import fusion engine components
from src\1 import DecisionFuser, ModelSource, ModelSignal, SignalType, FusedDecision
from src\1 import FusionContextManager, MarketRegime
from src\1 import RegimeAdapter
from src\1 import FusionLogger
from src\1 import ConfidenceCalculator
from src\1 import WeightOptimizer

class TradeDirection(Enum):
    LONG = "LONG"
    SHORT = "SHORT"

class ExitReason(Enum):
    TAKE_PROFIT = "TAKE_PROFIT"
    STOP_LOSS = "STOP_LOSS"
    TRAILING_STOP = "TRAILING_STOP"
    TIME_EXIT = "TIME_EXIT"
    SIGNAL_REVERSAL = "SIGNAL_REVERSAL"
    MANUAL_CLOSE = "MANUAL_CLOSE"

@dataclass
class BacktestConfig:
    """Backtest configuration parameters"""
    # Time period
    start_date: datetime
    end_date: datetime
    
    # Capital and risk
    initial_capital: float = 100000.0
    risk_per_trade: float = 0.02  # 2% risk per trade
    max_position_size: float = 0.1  # 10% max position
    
    # Commission and slippage
    commission_rate: float = 0.001  # 0.1% commission
    slippage_percent: float = 0.0005  # 0.05% slippage
    
    # Risk management
    stop_loss_pct: float = 0.02  # 2% stop loss
    take_profit_pct: float = 0.04  # 4% take profit
    trailing_stop_pct: float = 0.015  # 1.5% trailing stop
    max_holding_days: int = 10  # Maximum holding period
    
    # Trading rules
    enable_shorting: bool = True
    allow_multiple_positions: bool = False
    require_confirmation: bool = True  # Require multiple signals
    
    # Backtest settings
    data_frequency: str = "daily"  # daily, hourly, minute
    warmup_period: int = 20  # Days for indicator calculation
    cash_buffer: float = 0.1  # 10% cash buffer
    
    # Fusion settings
    min_confidence: float = 0.6
    use_regime_adjustments: bool = True
    enable_learning: bool = True
    
    def __post_init__(self):
        if self.start_date >= self.end_date:
            raise ValueError("start_date must be before end_date")
        if self.risk_per_trade <= 0 or self.risk_per_trade > 0.5:
            raise ValueError("risk_per_trade must be between 0 and 0.5")
        if not 0 < self.max_position_size <= 1:
            raise ValueError("max_position_size must be between 0 and 1")

@dataclass
class Trade:
    """Individual trade record"""
    symbol: str
    entry_date: datetime
    exit_date: Optional[datetime] = None
    direction: TradeDirection = TradeDirection.LONG
    entry_price: float = 0.0
    exit_price: Optional[float] = None
    quantity: float = 0.0
    commission: float = 0.0
    
    # Performance metrics
    pnl: float = 0.0
    pnl_percent: float = 0.0
    max_favorable: float = 0.0  # Maximum favorable excursion
    max_adverse: float = 0.0    # Maximum adverse excursion
    
    # Trade metadata
    entry_signal: str = ""
    exit_reason: Optional[ExitReason] = None
    entry_confidence: float = 0.0
    market_regime: str = ""
    
    # Risk metrics
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    trailing_stop: Optional[float] = None
    
    # Statistics
    holding_days: int = 0
    peak_profit: float = 0.0
    max_drawdown: float = 0.0
    
    def is_open(self) -> bool:
        return self.exit_date is None
    
    def update_stats(self, current_price: float):
        """Update trade statistics with current price"""
        if self.direction == TradeDirection.LONG:
            current_pnl = (current_price - self.entry_price) * self.quantity
            current_return = (current_price - self.entry_price) / self.entry_price
        else:  # SHORT
            current_pnl = (self.entry_price - current_price) * self.quantity
            current_return = (self.entry_price - current_price) / self.entry_price
        
        # Update max favorable/adverse
        if current_return > self.max_favorable:
            self.max_favorable = current_return
        if current_return < self.max_adverse:
            self.max_adverse = current_return
        
        # Update peak profit and drawdown
        if current_return > self.peak_profit:
            self.peak_profit = current_return
        self.max_drawdown = self.peak_profit - current_return
        
        return current_pnl, current_return

@dataclass
class BacktestResult:
    """Comprehensive backtest results"""
    # Performance metrics
    total_return: float
    annual_return: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    calmar_ratio: float
    
    # Trade statistics
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    profit_factor: float
    avg_win: float
    avg_loss: float
    avg_trade: float
    
    # Risk metrics
    volatility: float
    downside_volatility: float
    value_at_risk: float
    expected_shortfall: float
    
    # Fusion performance
    signal_accuracy: Dict[str, float]
    regime_performance: Dict[str, Dict[str, float]]
    confidence_calibration: Dict[str, Any]
    
    # Time series
    equity_curve: pd.DataFrame
    drawdown_curve: pd.DataFrame
    monthly_returns: pd.DataFrame
    
    # Detailed records
    trades: List[Trade]
    daily_metrics: pd.DataFrame
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'performance': {
                'total_return': self.total_return,
                'annual_return': self.annual_return,
                'sharpe_ratio': self.sharpe_ratio,
                'sortino_ratio': self.sortino_ratio,
                'max_drawdown': self.max_drawdown,
                'calmar_ratio': self.calmar_ratio
            },
            'trades': {
                'total_trades': self.total_trades,
                'winning_trades': self.winning_trades,
                'losing_trades': self.losing_trades,
                'win_rate': self.win_rate,
                'profit_factor': self.profit_factor,
                'avg_win': self.avg_win,
                'avg_loss': self.avg_loss,
                'avg_trade': self.avg_trade
            },
            'risk': {
                'volatility': self.volatility,
                'downside_volatility': self.downside_volatility,
                'value_at_risk': self.value_at_risk,
                'expected_shortfall': self.expected_shortfall
            },
            'fusion_performance': {
                'signal_accuracy': self.signal_accuracy,
                'regime_performance': self.regime_performance,
                'confidence_calibration': self.confidence_calibration
            }
        }
    
    def generate_report(self) -> str:
        """Generate formatted report"""
        report = []
        report.append("=" * 80)
        report.append("BACKTEST RESULTS")
        report.append("=" * 80)
        
        report.append("\nPERFORMANCE METRICS:")
        report.append(f"  Total Return: {self.total_return:+.2%}")
        report.append(f"  Annual Return: {self.annual_return:+.2%}")
        report.append(f"  Sharpe Ratio: {self.sharpe_ratio:.3f}")
        report.append(f"  Sortino Ratio: {self.sortino_ratio:.3f}")
        report.append(f"  Max Drawdown: {self.max_drawdown:.2%}")
        report.append(f"  Calmar Ratio: {self.calmar_ratio:.3f}")
        
        report.append("\nTRADE STATISTICS:")
        report.append(f"  Total Trades: {self.total_trades}")
        report.append(f"  Winning Trades: {self.winning_trades}")
        report.append(f"  Losing Trades: {self.losing_trades}")
        report.append(f"  Win Rate: {self.win_rate:.2%}")
        report.append(f"  Profit Factor: {self.profit_factor:.3f}")
        report.append(f"  Avg Win: {self.avg_win:+.2%}")
        report.append(f"  Avg Loss: {self.avg_loss:.2%}")
        report.append(f"  Avg Trade: {self.avg_trade:+.2%}")
        
        report.append("\nRISK METRICS:")
        report.append(f"  Volatility: {self.volatility:.2%}")
        report.append(f"  Downside Volatility: {self.downside_volatility:.2%}")
        report.append(f"  Value at Risk (95%): {self.value_at_risk:.2%}")
        report.append(f"  Expected Shortfall: {self.expected_shortfall:.2%}")
        
        report.append("\nFUSION PERFORMANCE:")
        report.append("  Signal Accuracy:")
        for signal, accuracy in self.signal_accuracy.items():
            report.append(f"    {signal}: {accuracy:.2%}")
        
        report.append("\n" + "=" * 80)
        return "\n".join(report)

class HistoricalDataProvider:
    """Provides historical data for backtesting"""
    
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = Path(data_dir) if data_dir else None
        self.data_cache: Dict[str, pd.DataFrame] = {}
        
    def load_symbol_data(self, 
                        symbol: str, 
                        start_date: datetime, 
                        end_date: datetime,
                        columns: List[str] = None) -> Optional[pd.DataFrame]:
        """Load historical data for a symbol"""
        try:
            # Check cache first
            cache_key = f"{symbol}_{start_date.date()}_{end_date.date()}"
            if cache_key in self.data_cache:
                return self.data_cache[cache_key].copy()
            
            # Try to load from file
            if self.data_dir:
                file_patterns = [
                    f"{symbol}.csv",
                    f"{symbol.lower()}.csv",
                    f"{symbol}_daily.csv"
                ]
                
                for pattern in file_patterns:
                    file_path = self.data_dir / pattern
                    if file_path.exists():
                        df = pd.read_csv(file_path)
                        df['Date'] = pd.to_datetime(df['Date'])
                        df.set_index('Date', inplace=True)
                        
                        # Filter by date range
                        mask = (df.index >= start_date) & (df.index <= end_date)
                        df = df[mask].copy()
                        
                        if df.empty:
                            logger.warning(f"No data for {symbol} in specified range")
                            return None
                        
                        # Ensure required columns
                        required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
                        for col in required_cols:
                            if col not in df.columns:
                                df[col] = np.nan
                        
                        # Cache the data
                        self.data_cache[cache_key] = df.copy()
                        return df
            
            # If no file found, generate synthetic data for testing
            logger.info(f"Generating synthetic data for {symbol}")
            return self._generate_synthetic_data(symbol, start_date, end_date)
            
        except Exception as e:
            logger.error(f"Error loading data for {symbol}: {e}")
            return None
    
    def _generate_synthetic_data(self, 
                               symbol: str,
                               start_date: datetime,
                               end_date: datetime) -> pd.DataFrame:
        """Generate synthetic price data for testing"""
        # Create date range
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Generate random walk with drift
        np.random.seed(hash(symbol) % 10000)
        n_days = len(dates)
        
        # Base parameters
        base_price = 100.0
        daily_vol = 0.02  # 2% daily volatility
        drift = 0.0002    # Slight upward drift
        
        # Generate returns
        returns = np.random.normal(drift, daily_vol, n_days)
        prices = base_price * np.exp(np.cumsum(returns))
        
        # Create OHLC data
        df = pd.DataFrame(index=dates)
        df['Close'] = prices
        
        # Add some randomness to OHLC
        df['Open'] = df['Close'].shift(1) * (1 + np.random.normal(0, 0.005, n_days))
        df['High'] = df[['Open', 'Close']].max(axis=1) * (1 + np.abs(np.random.normal(0, 0.01, n_days)))
        df['Low'] = df[['Open', 'Close']].min(axis=1) * (1 - np.abs(np.random.normal(0, 0.01, n_days)))
        df['Volume'] = np.random.lognormal(14, 1, n_days)
        
        # Handle NaN values
        df.fillna(method='bfill', inplace=True)
        df.fillna(method='ffill', inplace=True)
        
        return df

class BacktestFusion:
    """
    Main backtesting engine for fusion strategies
    """
    
    def __init__(self, 
                 config: BacktestConfig,
                 data_provider: HistoricalDataProvider,
                 log_dir: str = "./logs/backtest"):
        
        self.config = config
        self.data_provider = data_provider
        self.log_dir = Path(log_dir)
        
        # Create directories
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize fusion components
        self.fusion_engine = DecisionFuser()
        self.context_manager = FusionContextManager()
        self.regime_adapter = RegimeAdapter()
        self.confidence_calc = ConfidenceCalculator()
        self.weight_optimizer = WeightOptimizer()
        self.fusion_logger = FusionLogger(log_dir=str(self.log_dir / "fusion_logs"))
        
        # Backtest state
        self.current_date = config.start_date
        self.cash = config.initial_capital
        self.portfolio_value = config.initial_capital
        self.positions: Dict[str, Trade] = {}
        self.trade_history: List[Trade] = []
        self.daily_metrics: List[Dict] = []
        
        # Performance tracking
        self.equity_curve = []
        self.drawdown_curve = []
        self.peak_equity = config.initial_capital
        
        # Data cache
        self.symbol_data: Dict[str, pd.DataFrame] = {}
        
        logger.info(f"BacktestFusion initialized: {config.start_date.date()} to {config.end_date.date()}")
        logger.info(f"Initial capital: ${config.initial_capital:,.2f}")
    
    def load_symbol_data(self, symbols: List[str]):
        """Load data for all symbols"""
        logger.info(f"Loading data for {len(symbols)} symbols...")
        
        for symbol in symbols:
            data = self.data_provider.load_symbol_data(
                symbol=symbol,
                start_date=self.config.start_date - timedelta(days=self.config.warmup_period),
                end_date=self.config.end_date
            )
            
            if data is not None and not data.empty:
                self.symbol_data[symbol] = data
                logger.debug(f"Loaded {len(data)} days of data for {symbol}")
            else:
                logger.warning(f"Failed to load data for {symbol}")
        
        logger.info(f"Data loading complete. Loaded {len(self.symbol_data)} symbols")
    
    def run(self, 
           symbols: List[str],
           progress_callback=None) -> BacktestResult:
        """
        Run the backtest
        """
        # Load data
        self.load_symbol_data(symbols)
        
        if not self.symbol_data:
            raise ValueError("No data loaded for backtesting")
        
        logger.info("Starting backtest...")
        
        # Initialize date range
        dates = self._get_trading_dates()
        total_days = len(dates)
        
        # Main backtest loop
        for i, current_date in enumerate(dates):
            self.current_date = current_date
            
            # Update progress
            if progress_callback and i % 10 == 0:
                progress = (i + 1) / total_days
                progress_callback(progress, f"Processing {current_date.date()}")
            
            # Update market context
            self._update_market_context()
            
            # Update existing positions
            self._update_positions()
            
            # Generate and process signals for each symbol
            for symbol in symbols:
                if symbol not in self.symbol_data:
                    continue
                
                # Check if we can trade this symbol
                if not self._can_trade_symbol(symbol):
                    continue
                
                # Generate signals
                signals = self._generate_signals(symbol)
                
                if not signals:
                    continue
                
                # Fuse signals
                decision = self._fuse_signals(signals, symbol)
                
                if not decision:
                    continue
                
                # Execute trading logic
                self._process_trading_decision(symbol, decision)
            
            # Record daily metrics
            self._record_daily_metrics()
            
            # Check stop conditions
            if self._should_stop_backtest():
                logger.warning("Backtest stopped due to stop condition")
                break
        
        # Close all open positions at end
        self._close_all_positions()
        
        # Generate results
        results = self._generate_results()
        
        logger.info("Backtest completed successfully")
        logger.info(results.generate_report())
        
        return results
    
    def _get_trading_dates(self) -> List[datetime]:
        """Get list of trading dates within backtest period"""
        all_dates = []
        
        for symbol, data in self.symbol_data.items():
            symbol_dates = data.index.tolist()
            all_dates.extend(symbol_dates)
        
        # Get unique dates within backtest period
        unique_dates = sorted(set(all_dates))
        mask = (pd.Series(unique_dates) >= self.config.start_date) & \
               (pd.Series(unique_dates) <= self.config.end_date)
        
        trading_dates = [d for d, m in zip(unique_dates, mask) if m]
        
        logger.info(f"Found {len(trading_dates)} trading days")
        return trading_dates
    
    def _update_market_context(self):
        """Update market context for current date"""
        try:
            # Calculate market metrics from all symbols
            market_metrics = self._calculate_market_metrics()
            
            # Update context manager
            self.context_manager.update_context(
                market_data=market_metrics,
                technical_indicators=self._calculate_technical_indicators()
            )
            
        except Exception as e:
            logger.error(f"Error updating market context: {e}")
    
    def _calculate_market_metrics(self) -> Dict[str, Any]:
        """Calculate overall market metrics"""
        if not self.symbol_data:
            return {}
        
        metrics = {
            'price_change_1d': 0.0,
            'volume_ratio': 1.0,
            'advancers': 0,
            'decliners': 0,
            'avg_volatility': 0.0
        }
        
        try:
            price_changes = []
            volume_ratios = []
            advancers = 0
            decliners = 0
            
            for symbol, data in self.symbol_data.items():
                if self.current_date in data.index:
                    idx = data.index.get_loc(self.current_date)
                    if idx > 0:
                        prev_date = data.index[idx - 1]
                        
                        current_close = data.loc[self.current_date, 'Close']
                        prev_close = data.loc[prev_date, 'Close']
                        
                        if prev_close > 0:
                            price_change = (current_close - prev_close) / prev_close
                            price_changes.append(price_change)
                            
                            if price_change > 0:
                                advancers += 1
                            elif price_change < 0:
                                decliners += 1
                        
                        # Volume ratio
                        current_volume = data.loc[self.current_date, 'Volume']
                        if idx >= 20:
                            avg_volume = data.iloc[idx-20:idx]['Volume'].mean()
                            if avg_volume > 0:
                                volume_ratio = current_volume / avg_volume
                                volume_ratios.append(volume_ratio)
            
            if price_changes:
                metrics['price_change_1d'] = np.mean(price_changes)
                metrics['advancers'] = advancers
                metrics['decliners'] = decliners
                metrics['avg_volatility'] = np.std(price_changes)
            
            if volume_ratios:
                metrics['volume_ratio'] = np.mean(volume_ratios)
            
        except Exception as e:
            logger.debug(f"Error calculating market metrics: {e}")
        
        return metrics
    
    def _calculate_technical_indicators(self) -> Dict[str, Any]:
        """Calculate technical indicators for market"""
        # Simplified implementation
        return {
            'rsi': 50.0,  # Would be calculated from market data
            'macd': 0.0,
            'atr': 0.02,
            'bollinger_position': 0.5
        }
    
    def _can_trade_symbol(self, symbol: str) -> bool:
        """Check if we can trade a symbol on current date"""
        # Check if we have data for this date
        if symbol not in self.symbol_data:
            return False
        
        data = self.symbol_data[symbol]
        if self.current_date not in data.index:
            return False
        
        # Check if we already have a position
        if symbol in self.positions and not self.config.allow_multiple_positions:
            return False
        
        return True
    
    def _generate_signals(self, symbol: str) -> List[ModelSignal]:
        """Generate model signals for a symbol"""
        signals = []
        
        try:
            # Get current price and data
            data = self.symbol_data[symbol]
            if self.current_date not in data.index:
                return []
            
            current_price = float(data.loc[self.current_date, 'Close'])
            
            # Generate mock signals (in real implementation, these would come from actual models)
            
            # 1. Trend-following signal
            trend_signal = self._generate_trend_signal(symbol, current_price)
            if trend_signal:
                signals.append(trend_signal)
            
            # 2. Mean-reversion signal
            mean_reversion_signal = self._generate_mean_reversion_signal(symbol, current_price)
            if mean_reversion_signal:
                signals.append(mean_reversion_signal)
            
            # 3. Breakout signal
            breakout_signal = self._generate_breakout_signal(symbol, current_price)
            if breakout_signal:
                signals.append(breakout_signal)
            
            # 4. Volume-based signal
            volume_signal = self._generate_volume_signal(symbol, current_price)
            if volume_signal:
                signals.append(volume_signal)
            
        except Exception as e:
            logger.error(f"Error generating signals for {symbol}: {e}")
        
        return signals
    
    def _generate_trend_signal(self, symbol: str, current_price: float) -> Optional[ModelSignal]:
        """Generate trend-following signal"""
        try:
            data = self.symbol_data[symbol]
            idx = data.index.get_loc(self.current_date)
            
            if idx < 20:  # Need enough data
                return None
            
            # Calculate moving averages
            closes = data.iloc[idx-20:idx+1]['Close'].values
            sma_10 = np.mean(closes[-10:])
            sma_20 = np.mean(closes)
            
            # Determine signal
            if current_price > sma_10 > sma_20:
                signal_type = SignalType.BUY
                confidence = min(0.7 + (current_price / sma_20 - 1) * 10, 0.95)
            elif current_price < sma_10 < sma_20:
                signal_type = SignalType.SELL
                confidence = min(0.7 + (sma_20 / current_price - 1) * 10, 0.95)
            else:
                signal_type = SignalType.HOLD
                confidence = 0.5
            
            return ModelSignal(
                source=ModelSource.LSTM_EQUITY,
                signal=signal_type,
                confidence=confidence,
                price_target=current_price * (1 + 0.05 if signal_type == SignalType.BUY else -0.05),
                stop_loss=current_price * (1 - 0.02 if signal_type == SignalType.BUY else 0.02),
                reasoning=f"Trend following: Price ${current_price:.2f}, SMA10 ${sma_10:.2f}, SMA20 ${sma_20:.2f}",
                metadata={'method': 'trend_following'}
            )
            
        except Exception as e:
            logger.debug(f"Error generating trend signal: {e}")
            return None
    
    def _generate_mean_reversion_signal(self, symbol: str, current_price: float) -> Optional[ModelSignal]:
        """Generate mean-reversion signal"""
        try:
            data = self.symbol_data[symbol]
            idx = data.index.get_loc(self.current_date)
            
            if idx < 20:
                return None
            
            # Calculate Bollinger Bands
            closes = data.iloc[idx-20:idx+1]['Close'].values
            middle_band = np.mean(closes)
            std_dev = np.std(closes)
            
            upper_band = middle_band + 2 * std_dev
            lower_band = middle_band - 2 * std_dev
            
            # Determine signal
            if current_price >= upper_band:
                signal_type = SignalType.SELL
                confidence = min(0.6 + (current_price / upper_band - 1) * 20, 0.9)
            elif current_price <= lower_band:
                signal_type = SignalType.BUY
                confidence = min(0.6 + (lower_band / current_price - 1) * 20, 0.9)
            else:
                signal_type = SignalType.HOLD
                confidence = 0.5
            
            return ModelSignal(
                source=ModelSource.TECHNICAL,
                signal=signal_type,
                confidence=confidence,
                price_target=middle_band,
                stop_loss=upper_band if signal_type == SignalType.SELL else lower_band,
                reasoning=f"Mean reversion: Price ${current_price:.2f}, BB Upper ${upper_band:.2f}, Lower ${lower_band:.2f}",
                metadata={'method': 'mean_reversion'}
            )
            
        except Exception as e:
            logger.debug(f"Error generating mean reversion signal: {e}")
            return None
    
    def _generate_breakout_signal(self, symbol: str, current_price: float) -> Optional[ModelSignal]:
        """Generate breakout signal"""
        try:
            data = self.symbol_data[symbol]
            idx = data.index.get_loc(self.current_date)
            
            if idx < 10:
                return None
            
            # Calculate recent high/low
            recent_high = data.iloc[idx-10:idx]['High'].max()
            recent_low = data.iloc[idx-10:idx]['Low'].min()
            
            # Determine signal
            if current_price > recent_high:
                signal_type = SignalType.BUY
                confidence = min(0.65 + (current_price / recent_high - 1) * 15, 0.85)
            elif current_price < recent_low:
                signal_type = SignalType.SELL
                confidence = min(0.65 + (recent_low / current_price - 1) * 15, 0.85)
            else:
                signal_type = SignalType.HOLD
                confidence = 0.5
            
            return ModelSignal(
                source=ModelSource.LSTM_COMMODITY,
                signal=signal_type,
                confidence=confidence,
                price_target=current_price * (1 + 0.08 if signal_type == SignalType.BUY else -0.08),
                stop_loss=recent_low if signal_type == SignalType.BUY else recent_high,
                reasoning=f"Breakout: Price ${current_price:.2f}, Recent High ${recent_high:.2f}, Low ${recent_low:.2f}",
                metadata={'method': 'breakout'}
            )
            
        except Exception as e:
            logger.debug(f"Error generating breakout signal: {e}")
            return None
    
    def _generate_volume_signal(self, symbol: str, current_price: float) -> Optional[ModelSignal]:
        """Generate volume-based signal"""
        try:
            data = self.symbol_data[symbol]
            idx = data.index.get_loc(self.current_date)
            
            if idx < 20:
                return None
            
            # Calculate volume indicators
            current_volume = data.iloc[idx]['Volume']
            avg_volume = data.iloc[idx-20:idx]['Volume'].mean()
            
            volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1.0
            
            # Price change
            if idx > 0:
                prev_close = data.iloc[idx-1]['Close']
                price_change = (current_price - prev_close) / prev_close
            else:
                price_change = 0
            
            # Determine signal
            if volume_ratio > 1.5 and price_change > 0.01:
                signal_type = SignalType.BUY
                confidence = min(0.6 + (volume_ratio - 1.5) * 0.2, 0.8)
            elif volume_ratio > 1.5 and price_change < -0.01:
                signal_type = SignalType.SELL
                confidence = min(0.6 + (volume_ratio - 1.5) * 0.2, 0.8)
            else:
                signal_type = SignalType.HOLD
                confidence = 0.5
            
            return ModelSignal(
                source=ModelSource.SENTIMENT,
                signal=signal_type,
                confidence=confidence,
                reasoning=f"Volume spike: Volume ratio {volume_ratio:.2f}, Price change {price_change:.2%}",
                metadata={'method': 'volume_analysis'}
            )
            
        except Exception as e:
            logger.debug(f"Error generating volume signal: {e}")
            return None
    
    def _fuse_signals(self, signals: List[ModelSignal], symbol: str) -> Optional[FusedDecision]:
        """Fuse multiple signals into one decision"""
        if not signals:
            return None
        
        # Register all signals
        for signal in signals:
            self.fusion_engine.register_signal(signal)
        
        # Get market context
        market_context = self.context_manager.get_current_context()
        
        # Fuse decisions
        decision = self.fusion_engine.fuse_decisions()
        
        # Apply regime adjustments if enabled
        if self.config.use_regime_adjustments:
            regime = market_context.get('regime', 'normal')
            adjusted_decision = self.regime_adapter.adjust_decision(
                decision.to_dict(),
                regime
            )
            decision = FusedDecision(**adjusted_decision)
        
        # Log the decision
        self.fusion_logger.log_decision(
            fused_decision=decision.to_dict(),
            model_signals={s.source.value: s.__dict__ for s in signals},
            market_context=market_context,
            metadata={
                'symbol': symbol,
                'date': self.current_date.isoformat(),
                'price': self._get_current_price(symbol)
            }
        )
        
        # Clear signals for next iteration
        self.fusion_engine.clear_signals()
        
        return decision
    
    def _process_trading_decision(self, symbol: str, decision: FusedDecision):
        """Process trading decision for a symbol"""
        # Check minimum confidence
        if decision.confidence < self.config.min_confidence:
            return
        
        # Get current price
        current_price = self._get_current_price(symbol)
        if current_price <= 0:
            return
        
        # Check if we have an existing position
        if symbol in self.positions:
            self._manage_existing_position(symbol, decision, current_price)
        else:
            self._evaluate_new_position(symbol, decision, current_price)
    
    def _manage_existing_position(self, symbol: str, decision: FusedDecision, current_price: float):
        """Manage existing position based on new signal"""
        position = self.positions[symbol]
        
        # Check exit conditions
        exit_reason = self._check_exit_conditions(position, current_price)
        
        if exit_reason:
            self._close_position(symbol, current_price, exit_reason)
            return
        
        # Check for signal reversal
        current_direction = position.direction
        new_signal = decision.final_signal.value
        
        should_reverse = False
        if current_direction == TradeDirection.LONG and new_signal in ['SELL', 'STRONG_SELL']:
            should_reverse = True
        elif current_direction == TradeDirection.SHORT and new_signal in ['BUY', 'STRONG_BUY']:
            should_reverse = True
        
        if should_reverse and decision.confidence > 0.7:
            self._close_position(symbol, current_price, ExitReason.SIGNAL_REVERSAL)
    
    def _evaluate_new_position(self, symbol: str, decision: FusedDecision, current_price: float):
        """Evaluate opening a new position"""
        if decision.final_signal == SignalType.HOLD:
            return
        
        # Check if we have enough cash
        position_size = self._calculate_position_size(decision.confidence)
        position_value = self.portfolio_value * position_size
        
        if position_value > self.cash * (1 - self.config.cash_buffer):
            logger.debug(f"Insufficient cash for {symbol}: need ${position_value:.2f}, have ${self.cash:.2f}")
            return
        
        # Determine direction
        if decision.final_signal in [SignalType.BUY, SignalType.STRONG_BUY]:
            direction = TradeDirection.LONG
        elif decision.final_signal in [SignalType.SELL, SignalType.STRONG_SELL] and self.config.enable_shorting:
            direction = TradeDirection.SHORT
        else:
            return
        
        # Calculate quantity
        quantity = position_value / current_price
        
        # Calculate stop loss and take profit
        if direction == TradeDirection.LONG:
            stop_loss = current_price * (1 - self.config.stop_loss_pct)
            take_profit = current_price * (1 + self.config.take_profit_pct)
            trailing_stop = current_price * (1 - self.config.trailing_stop_pct)
        else:  # SHORT
            stop_loss = current_price * (1 + self.config.stop_loss_pct)
            take_profit = current_price * (1 - self.config.take_profit_pct)
            trailing_stop = current_price * (1 + self.config.trailing_stop_pct)
        
        # Create trade
        trade = Trade(
            symbol=symbol,
            entry_date=self.current_date,
            direction=direction,
            entry_price=current_price,
            quantity=quantity,
            commission=position_value * self.config.commission_rate,
            entry_signal=decision.final_signal.value,
            entry_confidence=decision.confidence,
            market_regime=self.context_manager.get_current_context().get('regime', 'normal'),
            stop_loss=stop_loss,
            take_profit=take_profit,
            trailing_stop=trailing_stop
        )
        
        # Deduct from cash
        self.cash -= position_value + trade.commission
        
        # Add to positions
        self.positions[symbol] = trade
        
        logger.debug(f"Opened {direction.value} position in {symbol}: "
                    f"{quantity:.2f} shares at ${current_price:.2f}, "
                    f"Value: ${position_value:.2f}")
    
    def _calculate_position_size(self, confidence: float) -> float:
        """Calculate position size based on confidence"""
        base_size = self.config.risk_per_trade
        confidence_multiplier = confidence
        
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
        
        position_size = base_size * confidence_multiplier * regime_multiplier
        
        # Apply limits
        position_size = max(0.01, min(position_size, self.config.max_position_size))
        
        return position_size
    
    def _check_exit_conditions(self, position: Trade, current_price: float) -> Optional[ExitReason]:
        """Check if position should be exited"""
        # Check stop loss
        if position.direction == TradeDirection.LONG:
            if current_price <= position.stop_loss:
                return ExitReason.STOP_LOSS
            if position.take_profit and current_price >= position.take_profit:
                return ExitReason.TAKE_PROFIT
            if position.trailing_stop and current_price <= position.trailing_stop:
                return ExitReason.TRAILING_STOP
        else:  # SHORT
            if current_price >= position.stop_loss:
                return ExitReason.STOP_LOSS
            if position.take_profit and current_price <= position.take_profit:
                return ExitReason.TAKE_PROFIT
            if position.trailing_stop and current_price >= position.trailing_stop:
                return ExitReason.TRAILING_STOP
        
        # Check maximum holding period
        holding_days = (self.current_date - position.entry_date).days
        if holding_days >= self.config.max_holding_days:
            return ExitReason.TIME_EXIT
        
        return None
    
    def _update_positions(self):
        """Update all open positions"""
        for symbol in list(self.positions.keys()):
            position = self.positions[symbol]
            
            # Get current price
            current_price = self._get_current_price(symbol)
            if current_price <= 0:
                continue
            
            # Update position stats
            position.update_stats(current_price)
            
            # Update trailing stop for long positions
            if position.direction == TradeDirection.LONG:
                new_trailing_stop = current_price * (1 - self.config.trailing_stop_pct)
                if new_trailing_stop > position.trailing_stop:
                    position.trailing_stop = new_trailing_stop
            else:  # SHORT
                new_trailing_stop = current_price * (1 + self.config.trailing_stop_pct)
                if new_trailing_stop < position.trailing_stop:
                    position.trailing_stop = new_trailing_stop
    
    def _close_position(self, symbol: str, exit_price: float, reason: ExitReason):
        """Close an existing position"""
        if symbol not in self.positions:
            return
        
        position = self.positions[symbol]
        
        # Calculate PnL
        if position.direction == TradeDirection.LONG:
            pnl = (exit_price - position.entry_price) * position.quantity
        else:  # SHORT
            pnl = (position.entry_price - exit_price) * position.quantity
        
        # Apply commission
        exit_value = exit_price * position.quantity
        exit_commission = exit_value * self.config.commission_rate
        pnl -= exit_commission
        
        # Apply slippage
        slippage_cost = exit_value * self.config.slippage_percent
        pnl -= slippage_cost
        
        # Update position
        position.exit_date = self.current_date
        position.exit_price = exit_price
        position.pnl = pnl
        position.pnl_percent = pnl / (position.entry_price * position.quantity)
        position.exit_reason = reason
        position.holding_days = (position.exit_date - position.entry_date).days
        
        # Return cash to account
        self.cash += (position.entry_price * position.quantity) + pnl
        
        # Add to trade history
        self.trade_history.append(position)
        
        # Remove from active positions
        del self.positions[symbol]
        
        # Log outcome
        outcome = 'win' if pnl > 0 else 'loss' if pnl < 0 else 'breakeven'
        realized_confidence = 1.0 if (pnl > 0 and position.entry_signal in ['BUY', 'STRONG_BUY']) or \
                                   (pnl > 0 and position.entry_signal in ['SELL', 'STRONG_SELL']) else 0.0
        
        self.fusion_logger.log_outcome(
            decision_id=f"backtest_{int(position.entry_date.timestamp())}",
            outcome=outcome,
            pnl=pnl,
            holding_period=position.holding_days * 24,
            market_move=(exit_price - position.entry_price) / position.entry_price * 100,
            realized_confidence=realized_confidence,
            notes=f"Closed: {reason.value}"
        )
        
        logger.debug(f"Closed {position.direction.value} position in {symbol}: "
                    f"PnL ${pnl:.2f} ({position.pnl_percent:.2%}), Reason: {reason.value}")
    
    def _close_all_positions(self):
        """Close all open positions at current prices"""
        for symbol in list(self.positions.keys()):
            current_price = self._get_current_price(symbol)
            if current_price > 0:
                self._close_position(symbol, current_price, ExitReason.MANUAL_CLOSE)
    
    def _get_current_price(self, symbol: str) -> float:
        """Get current price for a symbol"""
        if symbol not in self.symbol_data:
            return 0.0
        
        data = self.symbol_data[symbol]
        if self.current_date in data.index:
            return float(data.loc[self.current_date, 'Close'])
        
        return 0.0
    
    def _record_daily_metrics(self):
        """Record daily performance metrics"""
        # Calculate portfolio value
        positions_value = 0.0
        for symbol, position in self.positions.items():
            current_price = self._get_current_price(symbol)
            if current_price > 0:
                positions_value += current_price * position.quantity
        
        portfolio_value = self.cash + positions_value
        
        # Update equity curve
        self.equity_curve.append({
            'date': self.current_date,
            'equity': portfolio_value,
            'cash': self.cash,
            'positions_value': positions_value
        })
        
        # Update drawdown
        if portfolio_value > self.peak_equity:
            self.peak_equity = portfolio_value
        
        drawdown = (self.peak_equity - portfolio_value) / self.peak_equity
        self.drawdown_curve.append({
            'date': self.current_date,
            'drawdown': drawdown,
            'peak_equity': self.peak_equity
        })
        
        # Update portfolio value
        self.portfolio_value = portfolio_value
    
    def _should_stop_backtest(self) -> bool:
        """Check if backtest should stop"""
        # Stop if portfolio value drops below 50% of initial
        if self.portfolio_value < self.config.initial_capital * 0.5:
            return True
        
        # Stop if maximum drawdown exceeds 30%
        current_drawdown = (self.peak_equity - self.portfolio_value) / self.peak_equity
        if current_drawdown > 0.3:
            return True
        
        return False
    
    def _generate_results(self) -> BacktestResult:
        """Generate comprehensive backtest results"""
        # Create DataFrames
        equity_df = pd.DataFrame(self.equity_curve)
        equity_df.set_index('date', inplace=True)
        
        drawdown_df = pd.DataFrame(self.drawdown_curve)
        drawdown_df.set_index('date', inplace=True)
        
        # Calculate returns
        equity_df['returns'] = equity_df['equity'].pct_change()
        equity_df['cumulative_returns'] = (1 + equity_df['returns']).cumprod() - 1
        
        # Performance metrics
        total_return = (self.portfolio_value - self.config.initial_capital) / self.config.initial_capital
        
        # Annualized return
        days = (self.config.end_date - self.config.start_date).days
        years = days / 365.25
        annual_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0
        
        # Sharpe ratio
        risk_free_rate = 0.02  # 2% annual
        excess_returns = equity_df['returns'] - risk_free_rate/252
        sharpe_ratio = np.sqrt(252) * excess_returns.mean() / excess_returns.std() if excess_returns.std() > 0 else 0
        
        # Sortino ratio
        downside_returns = equity_df['returns'][equity_df['returns'] < 0]
        downside_std = downside_returns.std() if len(downside_returns) > 0 else 0
        sortino_ratio = np.sqrt(252) * (equity_df['returns'].mean() - risk_free_rate/252) / downside_std if downside_std > 0 else 0
        
        # Maximum drawdown
        max_drawdown = drawdown_df['drawdown'].max()
        
        # Calmar ratio
        calmar_ratio = annual_return / max_drawdown if max_drawdown > 0 else 0
        
        # Trade statistics
        total_trades = len(self.trade_history)
        winning_trades = len([t for t in self.trade_history if t.pnl > 0])
        losing_trades = len([t for t in self.trade_history if t.pnl < 0])
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # Profit factor
        gross_profit = sum(t.pnl for t in self.trade_history if t.pnl > 0)
        gross_loss = abs(sum(t.pnl for t in self.trade_history if t.pnl < 0))
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
        
        # Average win/loss
        winning_pnls = [t.pnl_percent for t in self.trade_history if t.pnl > 0]
        losing_pnls = [t.pnl_percent for t in self.trade_history if t.pnl < 0]
        
        avg_win = np.mean(winning_pnls) if winning_pnls else 0
        avg_loss = np.mean(losing_pnls) if losing_pnls else 0
        avg_trade = np.mean([t.pnl_percent for t in self.trade_history]) if self.trade_history else 0
        
        # Risk metrics
        volatility = equity_df['returns'].std() * np.sqrt(252)
        downside_volatility = downside_std * np.sqrt(252) if downside_std > 0 else 0
        
        # Value at Risk (95%)
        var_95 = np.percentile(equity_df['returns'].dropna(), 5) * np.sqrt(252)
        
        # Expected Shortfall
        es_95 = equity_df['returns'][equity_df['returns'] <= np.percentile(equity_df['returns'].dropna(), 5)].mean() * np.sqrt(252)
        
        # Fusion performance
        performance_report = self.fusion_logger.get_performance_report(days_back=days)
        
        signal_accuracy = {}
        for signal, stats in performance_report.get('signal_performance', {}).items():
            if 'accuracy' in stats:
                signal_accuracy[signal] = stats['accuracy']
        
        regime_performance = performance_report.get('regime_performance', {})
        confidence_calibration = performance_report.get('confidence_calibration', {})
        
        # Monthly returns
        monthly_returns = equity_df['returns'].resample('M').apply(lambda x: (1 + x).prod() - 1)
        
        # Daily metrics
        daily_metrics = equity_df[['equity', 'returns', 'cumulative_returns']].copy()
        daily_metrics['drawdown'] = drawdown_df['drawdown']
        
        return BacktestResult(
            total_return=total_return,
            annual_return=annual_return,
            sharpe_ratio=sharpe_ratio,
            sortino_ratio=sortino_ratio,
            max_drawdown=max_drawdown,
            calmar_ratio=calmar_ratio,
            
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            win_rate=win_rate,
            profit_factor=profit_factor,
            avg_win=avg_win,
            avg_loss=avg_loss,
            avg_trade=avg_trade,
            
            volatility=volatility,
            downside_volatility=downside_volatility,
            value_at_risk=var_95,
            expected_shortfall=es_95,
            
            signal_accuracy=signal_accuracy,
            regime_performance=regime_performance,
            confidence_calibration=confidence_calibration,
            
            equity_curve=equity_df.reset_index(),
            drawdown_curve=drawdown_df.reset_index(),
            monthly_returns=monthly_returns.reset_index(),
            
            trades=self.trade_history,
            daily_metrics=daily_metrics.reset_index()
        )
    
    def export_results(self, 
                      export_dir: str = "./exports/backtest",
                      formats: List[str] = ['json', 'csv']):
        """Export backtest results"""
        export_path = Path(export_dir)
        export_path.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Generate results
        results = self._generate_results()
        
        for fmt in formats:
            if fmt.lower() == 'json':
                # Export summary
                summary_file = export_path / f"summary_{timestamp}.json"
                with open(summary_file, 'w') as f:
                    json.dump(results.to_dict(), f, indent=2)
                
                # Export trades
                trades_file = export_path / f"trades_{timestamp}.json"
                trades_data = [t.__dict__ for t in results.trades]
                # Convert datetime objects
                for trade in trades_data:
                    for key, value in trade.items():
                        if isinstance(value, datetime):
                            trade[key] = value.isoformat()
                        elif isinstance(value, ExitReason):
                            trade[key] = value.value
                        elif isinstance(value, TradeDirection):
                            trade[key] = value.value
                
                with open(trades_file, 'w') as f:
                    json.dump(trades_data, f, indent=2, default=str)
                
                logger.info(f"Exported JSON results to {export_path}")
            
            elif fmt.lower() == 'csv':
                # Export equity curve
                equity_file = export_path / f"equity_curve_{timestamp}.csv"
                results.equity_curve.to_csv(equity_file, index=False)
                
                # Export trades
                trades_df = pd.DataFrame([t.__dict__ for t in results.trades])
                trades_file = export_path / f"trades_{timestamp}.csv"
                trades_df.to_csv(trades_file, index=False)
                
                # Export monthly returns
                monthly_file = export_path / f"monthly_returns_{timestamp}.csv"
                results.monthly_returns.to_csv(monthly_file, index=False)
                
                logger.info(f"Exported CSV results to {export_path}")
        
        # Export report as text
        report_file = export_path / f"report_{timestamp}.txt"
        with open(report_file, 'w') as f:
            f.write(results.generate_report())
        
        logger.info(f"Backtest results exported to {export_path}")

# Example usage
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Create backtest configuration
    config = BacktestConfig(
        start_date=datetime(2023, 1, 1),
        end_date=datetime(2023, 12, 31),
        initial_capital=100000.0,
        risk_per_trade=0.02,
        max_position_size=0.1
    )
    
    # Create data provider
    data_provider = HistoricalDataProvider()
    
    # Create backtest engine
    backtest = BacktestFusion(config, data_provider)
    
    # Run backtest
    symbols = ["AAPL", "MSFT", "GOOGL", "AMZN"]
    
    try:
        results = backtest.run(symbols)
        
        # Print results
        print(results.generate_report())
        
        # Export results
        backtest.export_results()
        
    except Exception as e:
        logger.error(f"Backtest failed: {e}")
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
