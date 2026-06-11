# src/ai/fusion_engine/fusion_context_manager.py
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass
from enum import Enum

# Technical levels import
try:
    from src.ai.fusion_engine.technical_levels import TechnicalLevelsCalculator
    HAS_TECH_LEVELS = True
except ImportError:
    HAS_TECH_LEVELS = False
    print("Warning: TechnicalLevelsCalculator not found, using fallback")

logger = logging.getLogger(__name__)

class MarketRegime(Enum):
    BULL = "bull"
    BEAR = "bear"
    RANGE_BOUND = "range"
    VOLATILE = "volatile"
    REVERSAL = "reversal"
    NORMAL = "normal"

class InstrumentSegment(Enum):
    EQUITY_FNO = "EQUITY_FNO"
    COMMODITY_FNO = "COMMODITY_FNO"
    CURRENCY_FNO = "CURRENCY_FNO"
    INDEX_FNO = "INDEX_FNO"

@dataclass
class MarketContext:
    """Market context container"""
    regime: MarketRegime
    volatility: float  # 0-1 normalized
    trend_strength: float  # -1 to 1
    volume_profile: str  # high, normal, low
    liquidity: float  # 0-1 normalized
    correlation_structure: str  # high, normal, low
    seasonality_factor: float  # 0-1
    time_of_day: str  # pre_open, open, mid_day, close, after_hours
    day_of_week: str  # mon, tue, wed, thu, fri
    economic_calendar: List[Dict[str, Any]]
    timestamp: datetime
    segment: InstrumentSegment = InstrumentSegment.EQUITY_FNO
    
    # TECHNICAL CONTEXT FIELDS - PHASE-5 STEP-1 ADDITION
    price_location: Optional[str] = None  # AT_SUPPORT, AT_RESISTANCE, MID_RANGE, BREAKOUT_ZONE
    support: Optional[float] = None
    resistance: Optional[float] = None
    trend_bias: Optional[str] = None  # BULLISH, BEARISH, NEUTRAL
    
    # COMMODITY SPECIFIC FIELDS
    rollover_risk: bool = False
    gap_risk: bool = False
    global_session: Optional[str] = None  # US, EUROPE, ASIA
    event_risk: bool = False
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

class FusionContextManager:
    """
    Manages market context for fusion decisions
    PHASE-5 STEP-1: Integrated with TechnicalLevelsCalculator
    Supports: EQUITY_FNO, COMMODITY_FNO, CURRENCY_FNO, INDEX_FNO
    """
    
    def __init__(self, 
                 context_update_frequency: str = "5min",
                 history_length: int = 1000):
        
        self.context_update_frequency = context_update_frequency
        self.history_length = history_length
        self.context_history: List[MarketContext] = []
        self.current_context: Optional[MarketContext] = None
        
        # Context sources
        self.context_sources = {
            'market_data': True,
            'news_sentiment': True,
            'economic_indicators': True,
            'seasonality': True,
            'technical_analysis': True
        }
        
        # PHASE-5 STEP-1A: Technical Levels Calculator
        if HAS_TECH_LEVELS:
            self.tech_levels = TechnicalLevelsCalculator()
        else:
            self.tech_levels = None
            logger.warning("TechnicalLevelsCalculator not available, technical context will be limited")
        
        # Default context
        self._initialize_default_context()
        
        logger.info("FusionContextManager initialized with TechnicalLevelsCalculator")
    
    def _initialize_default_context(self):
        """Initialize default market context"""
        self.current_context = MarketContext(
            regime=MarketRegime.NORMAL,
            volatility=0.2,
            trend_strength=0.0,
            volume_profile="normal",
            liquidity=0.8,
            correlation_structure="normal",
            seasonality_factor=0.5,
            time_of_day=self._get_time_of_day(),
            day_of_week=self._get_day_of_week(),
            economic_calendar=[],
            timestamp=datetime.now(),
            segment=InstrumentSegment.EQUITY_FNO,
            price_location="MID_RANGE",
            support=None,
            resistance=None,
            trend_bias="NEUTRAL",
            rollover_risk=False,
            gap_risk=False,
            global_session=None,
            event_risk=False
        )
    
    def build_technical_context(self, price_df: pd.DataFrame, segment: InstrumentSegment = InstrumentSegment.EQUITY_FNO) -> Dict[str, Any]:
        """
        PHASE-5 STEP-1A: Build technical context using TechnicalLevelsCalculator
        """
        if self.tech_levels is None or price_df.empty:
            return {
                "technical_levels": {},
                "price_location": "MID_RANGE",
                "support": None,
                "resistance": None,
                "trend_bias": "NEUTRAL"
            }
        
        try:
            # Calculate technical levels
            levels = self.tech_levels.calculate_levels(price_df)
            
            # Classify price location
            current_price = price_df['close'].iloc[-1] if 'close' in price_df.columns else price_df.iloc[-1, -1]
            price_location = self.classify_price_location(levels, current_price, segment)
            
            # Commodity-specific adjustments
            if segment == InstrumentSegment.COMMODITY_FNO:
                # Adjust for commodity market hours
                price_location = self._adjust_for_commodity_hours(price_location, levels)
            
            return {
                "technical_levels": levels,
                "price_location": price_location,
                "support": levels.get("nearest_support"),
                "resistance": levels.get("nearest_resistance"),
                "trend_bias": levels.get("trend_bias", "NEUTRAL")
            }
        except Exception as e:
            logger.error(f"Error building technical context: {e}")
            return {
                "technical_levels": {},
                "price_location": "MID_RANGE",
                "support": None,
                "resistance": None,
                "trend_bias": "NEUTRAL"
            }
    
    def _adjust_for_commodity_hours(self, price_location: str, levels: Dict[str, Any]) -> str:
        """Adjust price location for commodity market hours"""
        # Commodities have different session behaviors
        hour = datetime.now().hour
        
        # During US hours (9:30 PM to 4:00 AM IST), commodities are more active
        if 21 <= hour or hour <= 4:
            if price_location == "BREAKOUT_ZONE":
                return "BREAKOUT_ZONE"
            elif price_location == "AT_SUPPORT":
                return "AT_SUPPORT"
            elif price_location == "AT_RESISTANCE":
                return "AT_RESISTANCE"
        
        # During Asian hours, commodities are less active
        if 5 <= hour <= 12:
            if price_location in ["AT_SUPPORT", "AT_RESISTANCE"]:
                return "MID_RANGE"  # Less conviction during Asian hours
        
        return price_location
    
    def classify_price_location(self, levels: Dict[str, Any], current_price: float = None, segment: InstrumentSegment = InstrumentSegment.EQUITY_FNO) -> str:
        """
        Classify price location relative to support/resistance
        """
        if not levels:
            return "MID_RANGE"
        
        support = levels.get("nearest_support")
        resistance = levels.get("nearest_resistance")
        
        if current_price is None:
            current_price = levels.get("current_price", 0)
        
        if support is None or resistance is None or support == resistance:
            return "MID_RANGE"
        
        range_size = resistance - support
        position = (current_price - support) / range_size
        
        # Different thresholds for different segments
        if segment == InstrumentSegment.COMMODITY_FNO:
            # Commodities have wider ranges
            if position < 0.15:
                return "AT_SUPPORT"
            elif position > 0.85:
                return "AT_RESISTANCE"
            elif position > 0.65 or position < 0.35:
                return "BREAKOUT_ZONE"
        else:
            # Equity/Index thresholds
            if position < 0.1:
                return "AT_SUPPORT"
            elif position > 0.9:
                return "AT_RESISTANCE"
            elif position > 0.6 or position < 0.4:
                return "BREAKOUT_ZONE"
        
        return "MID_RANGE"
    
    def update_context(self, 
                      market_data: Optional[Dict[str, Any]] = None,
                      news_sentiment: Optional[Dict[str, Any]] = None,
                      technical_indicators: Optional[Dict[str, Any]] = None,
                      price_df: Optional[pd.DataFrame] = None,
                      segment: InstrumentSegment = InstrumentSegment.EQUITY_FNO,
                      **kwargs) -> MarketContext:
        """
        Update market context with new data
        PHASE-5 STEP-1: Added price_df parameter for technical context
        """
        previous_context = self.current_context
        
        # Collect data from all sources
        context_data = self._collect_context_data(
            market_data, news_sentiment, technical_indicators
        )
        
        # Detect market regime
        regime = self._detect_market_regime(context_data)
        
        # Calculate metrics
        volatility = self._calculate_volatility(context_data)
        trend_strength = self._calculate_trend_strength(context_data)
        volume_profile = self._determine_volume_profile(context_data)
        liquidity = self._assess_liquidity(context_data)
        correlation_structure = self._analyze_correlations(context_data)
        seasonality_factor = self._calculate_seasonality_factor()
        
        # Get time information
        time_of_day = self._get_time_of_day()
        day_of_week = self._get_day_of_week()
        
        # Get economic calendar
        economic_calendar = self._get_economic_calendar()
        
        # PHASE-5 STEP-1: Build technical context
        price_location = "MID_RANGE"
        support = None
        resistance = None
        trend_bias = "NEUTRAL"
        
        if price_df is not None and not price_df.empty:
            tech_context = self.build_technical_context(price_df, segment)
            price_location = tech_context.get("price_location", "MID_RANGE")
            support = tech_context.get("support")
            resistance = tech_context.get("resistance")
            trend_bias = tech_context.get("trend_bias", "NEUTRAL")
        
        # Segment-specific risks
        rollover_risk = False
        gap_risk = False
        global_session = None
        event_risk = kwargs.get('event_risk', False)
        
        if segment == InstrumentSegment.COMMODITY_FNO:
            rollover_risk = self._check_rollover_risk()
            gap_risk = self._check_gap_risk()
            global_session = self._get_global_session()
        
        # Create new context
        new_context = MarketContext(
            regime=regime,
            volatility=volatility,
            trend_strength=trend_strength,
            volume_profile=volume_profile,
            liquidity=liquidity,
            correlation_structure=correlation_structure,
            seasonality_factor=seasonality_factor,
            time_of_day=time_of_day,
            day_of_week=day_of_week,
            economic_calendar=economic_calendar,
            timestamp=datetime.now(),
            segment=segment,
            price_location=price_location,
            support=support,
            resistance=resistance,
            trend_bias=trend_bias,
            rollover_risk=rollover_risk,
            gap_risk=gap_risk,
            global_session=global_session,
            event_risk=event_risk
        )
        
        # Store in history
        self.context_history.append(new_context)
        if len(self.context_history) > self.history_length:
            self.context_history = self.context_history[-self.history_length:]
        
        # Update current context
        self.current_context = new_context
        
        # Log context change
        if previous_context:
            changes = []
            if previous_context.regime != new_context.regime:
                changes.append(f"Regime: {previous_context.regime.value}→{new_context.regime.value}")
            if previous_context.price_location != new_context.price_location:
                changes.append(f"Price: {previous_context.price_location}→{new_context.price_location}")
            if previous_context.segment != new_context.segment:
                changes.append(f"Segment: {previous_context.segment.value}→{new_context.segment.value}")
            
            if changes:
                logger.info(f"Context updated: {', '.join(changes)}")
        
        return new_context
    
    def _check_rollover_risk(self) -> bool:
        """Check for commodity rollover risk"""
        # Check if we're near expiry
        day_of_month = datetime.now().day
        # Rollover risk in last 3 days of month
        return day_of_month >= 28
    
    def _check_gap_risk(self) -> bool:
        """Check for commodity gap risk"""
        # Higher gap risk on Monday or after holidays
        day_of_week = datetime.now().weekday()
        return day_of_week == 0  # Monday
    
    def _get_global_session(self) -> str:
        """Get current global trading session"""
        hour = datetime.now().hour
        
        if 0 <= hour < 8:
            return "ASIA"
        elif 8 <= hour < 16:
            return "EUROPE"
        elif 16 <= hour < 24:
            return "US"
        else:
            return "ASIA"
    
    def get_current_context(self) -> Dict[str, Any]:
        """Get current market context"""
        if self.current_context is None:
            self.update_context()
        
        return self._context_to_dict(self.current_context)
    
    def _collect_context_data(self,
                             market_data: Optional[Dict[str, Any]],
                             news_sentiment: Optional[Dict[str, Any]],
                             technical_indicators: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Collect context data from all sources"""
        context_data = {
            'market_data': market_data or {},
            'news_sentiment': news_sentiment or {},
            'technical_indicators': technical_indicators or {},
            'timestamp': datetime.now()
        }
        
        # Add default values if missing
        if not market_data:
            context_data['market_data'] = {
                'price_change_1h': 0.0,
                'price_change_1d': 0.0,
                'volume_ratio': 1.0,
                'bid_ask_spread': 0.001,
                'market_depth': 0.8
            }
        
        if not news_sentiment:
            context_data['news_sentiment'] = {
                'overall_sentiment': 0.0,
                'sentiment_trend': 'neutral',
                'news_volume': 0.5
            }
        
        if not technical_indicators:
            context_data['technical_indicators'] = {
                'rsi': 50.0,
                'macd': 0.0,
                'bollinger_position': 0.5,
                'atr': 0.02
            }
        
        return context_data
    
    def _detect_market_regime(self, context_data: Dict[str, Any]) -> MarketRegime:
        """Detect current market regime"""
        market_data = context_data['market_data']
        technical = context_data['technical_indicators']
        
        price_change_1d = market_data.get('price_change_1d', 0.0)
        volatility = self._calculate_volatility(context_data)
        trend_strength = abs(market_data.get('trend_strength', 0.0))
        rsi = technical.get('rsi', 50.0)
        
        # Rule-based regime detection
        if volatility > 0.3:
            return MarketRegime.VOLATILE
        
        if trend_strength > 0.7:
            if price_change_1d > 0.02:
                return MarketRegime.BULL
            elif price_change_1d < -0.02:
                return MarketRegime.BEAR
        
        if 30 < rsi < 70 and trend_strength < 0.3:
            return MarketRegime.RANGE_BOUND
        
        if (rsi > 70 and price_change_1d < 0) or (rsi < 30 and price_change_1d > 0):
            return MarketRegime.REVERSAL
        
        return MarketRegime.NORMAL
    
    def _calculate_volatility(self, context_data: Dict[str, Any]) -> float:
        """Calculate normalized volatility (0-1)"""
        market_data = context_data['market_data']
        technical = context_data['technical_indicators']
        
        volatilities = []
        
        # ATR-based volatility
        atr = technical.get('atr', 0.02)
        volatilities.append(min(atr * 10, 1.0))
        
        # Volume volatility
        volume_ratio = market_data.get('volume_ratio', 1.0)
        volume_vol = min(abs(volume_ratio - 1) * 2, 1.0)
        volatilities.append(volume_vol)
        
        # Average all volatility measures
        if volatilities:
            avg_volatility = np.mean(volatilities)
        else:
            avg_volatility = 0.2
        
        return float(np.clip(avg_volatility, 0, 1))
    
    def _calculate_trend_strength(self, context_data: Dict[str, Any]) -> float:
        """Calculate trend strength (-1 to 1)"""
        market_data = context_data['market_data']
        technical = context_data['technical_indicators']
        
        trend_indicators = []
        
        # Price change trend
        price_change_1h = market_data.get('price_change_1h', 0.0)
        price_change_1d = market_data.get('price_change_1d', 0.0)
        
        # Normalize price changes
        hour_trend = np.clip(price_change_1h / 0.01, -1, 1)
        day_trend = np.clip(price_change_1d / 0.02, -1, 1)
        
        trend_indicators.append(hour_trend * 0.3)
        trend_indicators.append(day_trend * 0.7)
        
        # MACD trend
        macd = technical.get('macd', 0.0)
        macd_trend = np.clip(macd / 0.001, -1, 1)
        trend_indicators.append(macd_trend * 0.5)
        
        # Average trend indicators
        if trend_indicators:
            trend_strength = np.mean(trend_indicators)
        else:
            trend_strength = 0.0
        
        return float(np.clip(trend_strength, -1, 1))
    
    def _determine_volume_profile(self, context_data: Dict[str, Any]) -> str:
        """Determine volume profile"""
        market_data = context_data['market_data']
        
        volume_ratio = market_data.get('volume_ratio', 1.0)
        
        if volume_ratio > 1.5:
            return "high"
        elif volume_ratio < 0.7:
            return "low"
        else:
            return "normal"
    
    def _assess_liquidity(self, context_data: Dict[str, Any]) -> float:
        """Assess market liquidity (0-1)"""
        market_data = context_data['market_data']
        
        liquidity_factors = []
        
        # Bid-ask spread
        bid_ask_spread = market_data.get('bid_ask_spread', 0.001)
        spread_factor = 1.0 - min(bid_ask_spread * 100, 1.0)
        liquidity_factors.append(spread_factor * 0.4)
        
        # Market depth
        market_depth = market_data.get('market_depth', 0.8)
        liquidity_factors.append(market_depth * 0.4)
        
        # Volume
        volume_ratio = market_data.get('volume_ratio', 1.0)
        volume_factor = min(volume_ratio, 2.0) / 2.0
        liquidity_factors.append(volume_factor * 0.2)
        
        if liquidity_factors:
            liquidity = np.mean(liquidity_factors)
        else:
            liquidity = 0.8
        
        return float(np.clip(liquidity, 0, 1))
    
    def _analyze_correlations(self, context_data: Dict[str, Any]) -> str:
        """Analyze market correlation structure"""
        volatility = self._calculate_volatility(context_data)
        regime = self._detect_market_regime(context_data)
        
        if regime == MarketRegime.VOLATILE:
            return "low"
        elif regime == MarketRegime.BULL or regime == MarketRegime.BEAR:
            return "high"
        else:
            return "normal"
    
    def _calculate_seasonality_factor(self) -> float:
        """Calculate seasonality factor (0-1)"""
        now = datetime.now()
        
        # Monthly seasonality
        month = now.month
        monthly_factors = {
            1: 0.7, 2: 0.6, 3: 0.5, 4: 0.6,
            5: 0.4, 6: 0.4, 7: 0.5, 8: 0.5,
            9: 0.6, 10: 0.3, 11: 0.7, 12: 0.8
        }
        monthly_factor = monthly_factors.get(month, 0.5)
        
        # Day of week effect
        day_of_week = now.weekday()
        day_factors = {0: 0.4, 1: 0.6, 2: 0.7, 3: 0.6, 4: 0.8, 5: 0.5, 6: 0.5}
        day_factor = day_factors.get(day_of_week, 0.5)
        
        # Time of day effect
        hour = now.hour
        if 9 <= hour < 12:
            time_factor = 0.7
        elif 12 <= hour < 15:
            time_factor = 0.6
        elif 15 <= hour < 17:
            time_factor = 0.8
        else:
            time_factor = 0.5
        
        # Combine factors
        seasonality = 0.4 * monthly_factor + 0.3 * day_factor + 0.3 * time_factor
        
        return float(np.clip(seasonality, 0, 1))
    
    def _get_time_of_day(self) -> str:
        """Get current time of day category"""
        hour = datetime.now().hour
        
        if hour < 9:
            return "pre_open"
        elif hour < 12:
            return "open"
        elif hour < 15:
            return "mid_day"
        elif hour < 17:
            return "close"
        else:
            return "after_hours"
    
    def _get_day_of_week(self) -> str:
        """Get current day of week"""
        days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
        return days[datetime.now().weekday()]
    
    def _get_economic_calendar(self) -> List[Dict[str, Any]]:
        """Get upcoming economic events"""
        return []
    
    def _context_to_dict(self, context: MarketContext) -> Dict[str, Any]:
        """Convert MarketContext to dictionary"""
        return {
            # Core context
            "regime": context.regime.value,
            "volatility": context.volatility,
            "trend_strength": context.trend_strength,
            "volume_profile": context.volume_profile,
            "liquidity": context.liquidity,
            "correlation_structure": context.correlation_structure,
            "seasonality_factor": context.seasonality_factor,
            "time_of_day": context.time_of_day,
            "day_of_week": context.day_of_week,
            "economic_events": len(context.economic_calendar),
            "timestamp": context.timestamp.isoformat(),
            
            # Segment
            "segment": context.segment.value,
            
            # TECHNICAL CONTEXT - PHASE-5 STEP-1
            "price_location": context.price_location,
            "support": context.support,
            "resistance": context.resistance,
            "trend_bias": context.trend_bias,
            
            # Commodity specific
            "rollover_risk": context.rollover_risk,
            "gap_risk": context.gap_risk,
            "global_session": context.global_session,
            "event_risk": context.event_risk,
            "liquidity_score": self._calculate_liquidity_score(context)
        }
    
    def _calculate_liquidity_score(self, context: MarketContext) -> int:
        """Calculate liquidity score (0-100)"""
        score = 0
        
        # Base liquidity
        if context.liquidity > 0.8:
            score += 40
        elif context.liquidity > 0.6:
            score += 30
        elif context.liquidity > 0.4:
            score += 20
        else:
            score += 10
        
        # Volume profile
        if context.volume_profile == "high":
            score += 30
        elif context.volume_profile == "normal":
            score += 20
        else:
            score += 10
        
        # Time of day
        if context.time_of_day in ["open", "mid_day"]:
            score += 20
        elif context.time_of_day == "close":
            score += 15
        else:
            score += 10
        
        # Segment adjustment
        if context.segment == InstrumentSegment.COMMODITY_FNO:
            if context.global_session == "US":
                score += 10
        
        return min(score, 100)
    
    def get_context_history(self, 
                           hours_back: int = 24,
                           as_dataframe: bool = False):
        """Get context history for specified period"""
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        
        recent_contexts = [
            ctx for ctx in self.context_history
            if ctx.timestamp >= cutoff_time
        ]
        
        if not recent_contexts:
            return [] if not as_dataframe else pd.DataFrame()
        
        if as_dataframe:
            data = []
            for ctx in recent_contexts:
                ctx_dict = self._context_to_dict(ctx)
                data.append(ctx_dict)
            
            df = pd.DataFrame(data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df.set_index('timestamp', inplace=True)
            return df
        else:
            return [self._context_to_dict(ctx) for ctx in recent_contexts]
    
    def get_regime_statistics(self, days_back: int = 30) -> Dict[str, Any]:
        """Get statistics on market regimes"""
        cutoff_time = datetime.now() - timedelta(days=days_back)
        
        recent_contexts = [
            ctx for ctx in self.context_history
            if ctx.timestamp >= cutoff_time
        ]
        
        if not recent_contexts:
            return {"status": f"No context data in last {days_back} days"}
        
        regime_counts = {}
        segment_counts = {}
        
        for ctx in recent_contexts:
            # Count regimes
            regime = ctx.regime.value
            if regime not in regime_counts:
                regime_counts[regime] = 0
            regime_counts[regime] += 1
            
            # Count segments
            segment = ctx.segment.value
            if segment not in segment_counts:
                segment_counts[segment] = 0
            segment_counts[segment] += 1
        
        total_count = sum(regime_counts.values())
        regime_percentages = {
            regime: count/total_count 
            for regime, count in regime_counts.items()
        }
        
        return {
            "time_period": f"Last {days_back} days",
            "total_context_updates": len(recent_contexts),
            "regime_distribution": regime_counts,
            "regime_percentages": regime_percentages,
            "segment_distribution": segment_counts,
            "most_common_regime": max(regime_counts.items(), key=lambda x: x[1])[0] if regime_counts else None,
            "most_common_segment": max(segment_counts.items(), key=lambda x: x[1])[0] if segment_counts else None
        }
    
    def get_segment_recommendations(self, segment: InstrumentSegment) -> Dict[str, Any]:
        """Get recommendations for specific segment"""
        if segment == InstrumentSegment.EQUITY_FNO:
            return {
                "optimal_times": ["09:15-11:30", "14:30-15:30"],
                "preferred_strategies": ["IRON_CONDOR", "VERTICAL_SPREADS"],
                "risk_factors": ["Event Risk", "Earnings", "News"],
                "liquidity_threshold": 70
            }
        elif segment == InstrumentSegment.COMMODITY_FNO:
            return {
                "optimal_times": ["19:00-23:00", "00:00-04:00"],  # US hours
                "preferred_strategies": ["FUTURES", "OPTION_STRADDLES"],
                "risk_factors": ["Rollover Risk", "Gap Risk", "Global Session"],
                "liquidity_threshold": 60
            }
        elif segment == InstrumentSegment.CURRENCY_FNO:
            return {
                "optimal_times": ["09:00-17:00"],
                "preferred_strategies": ["CARRY_TRADES", "BREAKOUTS"],
                "risk_factors": ["Central Bank News", "Economic Data"],
                "liquidity_threshold": 65
            }
        else:  # INDEX_FNO
            return {
                "optimal_times": ["09:15-15:30"],
                "preferred_strategies": ["INDEX_OPTIONS", "FUTURES"],
                "risk_factors": ["Market Sentiment", "Global Cues"],
                "liquidity_threshold": 75
            }
    
    def get_context_summary(self) -> Dict[str, Any]:
        """Get summary of current context"""
        if self.current_context is None:
            return {"status": "No current context"}
        
        context_dict = self._context_to_dict(self.current_context)
        
        # Add recommendations based on context
        recommendations = self._generate_context_recommendations()
        
        # Add segment recommendations
        segment_rec = self.get_segment_recommendations(self.current_context.segment)
        
        return {
            "current_context": context_dict,
            "recommendations": recommendations,
            "segment_recommendations": segment_rec,
            "history_size": len(self.context_history),
            "last_update": self.current_context.timestamp.isoformat()
        }
    
    def _generate_context_recommendations(self) -> Dict[str, Any]:
        """Generate trading recommendations based on context"""
        if self.current_context is None:
            return {}
        
        ctx = self.current_context
        recommendations = {}
        
        # Position sizing recommendations
        if ctx.regime == MarketRegime.VOLATILE:
            recommendations["position_sizing"] = "Reduce position size by 30-50%"
            recommendations["stop_loss"] = "Widen stop losses by 50%"
        elif ctx.regime == MarketRegime.BULL or ctx.regime == MarketRegime.BEAR:
            recommendations["position_sizing"] = "Normal position sizing"
            recommendations["stop_loss"] = "Standard stop losses"
        else:
            recommendations["position_sizing"] = "Conservative position sizing"
            recommendations["stop_loss"] = "Tight stop losses"
        
        # Technical context recommendations (PHASE-5 STEP-1)
        if ctx.price_location == "AT_SUPPORT":
            recommendations["technical_play"] = "Bullish reversal potential"
            recommendations["risk_reward"] = "Favorable at support"
            recommendations["preferred_structure"] = "BUY_CALL_OR_BULL_SPREAD"
        elif ctx.price_location == "AT_RESISTANCE":
            recommendations["technical_play"] = "Bearish reversal potential"
            recommendations["risk_reward"] = "Favorable at resistance"
            recommendations["preferred_structure"] = "SELL_CALL_OR_BEAR_SPREAD"
        elif ctx.price_location == "BREAKOUT_ZONE":
            recommendations["technical_play"] = "Momentum continuation"
            recommendations["risk_reward"] = "High risk, high reward"
            recommendations["preferred_structure"] = "DIRECTIONAL_OR_FUTURES"
        else:  # MID_RANGE
            recommendations["technical_play"] = "Range-bound trading"
            recommendations["risk_reward"] = "Moderate"
            recommendations["preferred_structure"] = "IRON_CONDOR"
        
        # Segment-specific recommendations
        if ctx.segment == InstrumentSegment.COMMODITY_FNO:
            if ctx.rollover_risk:
                recommendations["commodity_warning"] = "High rollover risk - avoid new positions"
            if ctx.gap_risk:
                recommendations["commodity_warning"] = "Gap risk present - use wider stops"
            if ctx.global_session == "US":
                recommendations["best_time"] = "US session active - good liquidity"
        
        return recommendations

# For backward compatibility
def analyze(self, data):
    """Analyze market data"""
    import numpy as np
    closes = np.array(data.get("close", [0]))
    if len(closes) < 2:
        return {"signal": "HOLD", "confidence": 50}
    slope = np.polyfit(range(len(closes)), closes, 1)[0]
    signal = "BUY" if slope > 0 else "SELL" if slope < 0 else "HOLD"
    confidence = min(100, abs(slope) * 100)
    return {"signal": signal, "confidence": round(confidence, 2)}

def predict(self, x):
    """Run prediction using LSTM model"""
    self.eval()
    import torch
    with torch.no_grad():
        return self.model(x)

def calculate_risk(self, capital, exposure):
    """Adaptive risk calculation"""
    import numpy as np
    base_risk = 0.02 * capital
    return round(base_risk * (1 + np.tanh(exposure / 100)), 2)