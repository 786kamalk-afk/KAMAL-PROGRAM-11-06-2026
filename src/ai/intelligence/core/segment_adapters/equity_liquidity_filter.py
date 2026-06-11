"""
EQUITY LIQUIDITY FILTER & RISK ASSESSMENT
----------------------------------------
Indian Stock Options Liquidity Analysis
- Prevents trading in illiquid stocks
- Calculates safe lot sizes
- Assesses slippage risk
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import date, datetime
import numpy as np


@dataclass
class LiquidityMetrics:
    """Comprehensive liquidity metrics for equity options"""
    avg_daily_volume: float          # Average daily volume (shares)
    avg_daily_turnover: float        # Average daily turnover (₹ Cr)
    bid_ask_spread_pct: float        # Bid-ask spread as percentage
    depth_at_best: int               # Depth at best bid/ask
    volume_imbalance: float          # Buy vs sell volume ratio
    oi_concentration: float          # OI concentration ratio
    volatility_score: float          # 0-100, higher = more volatile
    liquidity_score: float           # 0-100, higher = more liquid
    risk_category: str               # LOW / MODERATE / HIGH / EXTREME
    safe_lot_multiple: int           # Safe lot size multiple
    max_position_size: float         # Maximum safe position size (₹)
    slippage_estimate_pct: float     # Estimated slippage percentage
    recommendation: str              # TRADE / AVOID / CAUTION


@dataclass
class EquityLiquidityResult:
    """Final liquidity assessment result"""
    symbol: str
    is_tradable: bool
    liquidity_metrics: LiquidityMetrics
    filters_passed: List[str]
    filters_failed: List[str]
    warnings: List[str]
    restrictions: Dict[str, any]
    timestamp: str


class EquityLiquidityFilter:
    """
    Indian Equity Options Liquidity Filter
    Filters out illiquid stocks and calculates safe trading parameters
    """
    
    # Minimum thresholds for trading
    MIN_DAILY_VOLUME = {
        'LARGE_CAP': 500000,      # 5 lakh shares
        'MID_CAP': 200000,        # 2 lakh shares  
        'SMALL_CAP': 100000       # 1 lakh shares
    }
    
    MIN_TURNOVER_CR = {
        'LARGE_CAP': 50.0,        # ₹50 Cr daily turnover
        'MID_CAP': 20.0,          # ₹20 Cr daily turnover
        'SMALL_CAP': 10.0         # ₹10 Cr daily turnover
    }
    
    MAX_BID_ASK_SPREAD = {
        'LIQUID': 0.02,           # 2% for liquid stocks
        'MODERATE': 0.05,         # 5% for moderate
        'ILLIQUID': 0.10          # 10% for illiquid (reject)
    }
    
    def __init__(self):
        self.market_cap_data = self._load_market_cap_data()
        
    def _load_market_cap_data(self) -> Dict:
        """Load market capitalization data (simplified)"""
        # In production, this would be from a database
        return {
            'RELIANCE': 'LARGE_CAP',
            'TCS': 'LARGE_CAP',
            'HDFCBANK': 'LARGE_CAP',
            'INFY': 'LARGE_CAP',
            'ICICIBANK': 'LARGE_CAP',
            'KOTAKBANK': 'LARGE_CAP',
            'SBIN': 'LARGE_CAP',
            'BHARTIARTL': 'LARGE_CAP',
            'ITC': 'LARGE_CAP',
            'LT': 'LARGE_CAP',
            # Add more stocks as needed
        }
    
    def analyze(self, 
                symbol: str,
                historical_data: List[Dict],
                current_market_data: Dict,
                option_chain: Dict,
                capital_available: float = 100000.0) -> EquityLiquidityResult:
        """
        Comprehensive liquidity analysis for equity options
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE')
            historical_data: List of daily OHLCV data
            current_market_data: Current bid/ask/depth
            option_chain: Options chain data
            capital_available: Available capital for position sizing
        """
        
        # Calculate all metrics
        metrics = self._calculate_metrics(symbol, historical_data, current_market_data, option_chain)
        
        # Apply filters
        filters_passed, filters_failed = self._apply_filters(symbol, metrics)
        
        # Determine if tradable
        is_tradable = len(filters_failed) == 0
        
        # Calculate safe trading parameters
        restrictions = self._calculate_restrictions(metrics, capital_available, is_tradable)
        
        # Generate warnings
        warnings = self._generate_warnings(metrics, filters_failed)
        
        return EquityLiquidityResult(
            symbol=symbol,
            is_tradable=is_tradable,
            liquidity_metrics=metrics,
            filters_passed=filters_passed,
            filters_failed=filters_failed,
            warnings=warnings,
            restrictions=restrictions,
            timestamp=datetime.now().isoformat()
        )
    
    def _calculate_metrics(self, symbol: str, 
                          historical_data: List[Dict],
                          current_market_data: Dict,
                          option_chain: Dict) -> LiquidityMetrics:
        """Calculate all liquidity metrics"""
        
        # Volume metrics
        volumes = [day['volume'] for day in historical_data[-30:] if 'volume' in day]
        avg_daily_volume = np.mean(volumes) if volumes else 0
        
        # Turnover metrics
        turnovers = [day['turnover'] for day in historical_data[-30:] if 'turnover' in day]
        avg_daily_turnover = np.mean(turnovers) if turnovers else 0
        
        # Bid-ask spread
        bid_price = current_market_data.get('bid_price', 0)
        ask_price = current_market_data.get('ask_price', 0)
        last_price = current_market_data.get('last_price', 1)
        
        if bid_price > 0 and ask_price > 0 and last_price > 0:
            bid_ask_spread_pct = (ask_price - bid_price) / last_price * 100
        else:
            bid_ask_spread_pct = 0.5  # Default conservative
        
        # Market depth
        depth_at_best = current_market_data.get('depth_at_best', 0)
        
        # Volume imbalance
        buy_volume = current_market_data.get('buy_volume', 0)
        sell_volume = current_market_data.get('sell_volume', 0)
        volume_imbalance = buy_volume / sell_volume if sell_volume > 0 else 1.0
        
        # OI concentration analysis from option chain
        oi_concentration = self._calculate_oi_concentration(option_chain)
        
        # Volatility score (0-100)
        volatility_score = self._calculate_volatility_score(historical_data)
        
        # Liquidity score (0-100)
        liquidity_score = self._calculate_liquidity_score(
            avg_daily_volume, avg_daily_turnover, bid_ask_spread_pct, depth_at_best
        )
        
        # Risk category
        risk_category = self._determine_risk_category(liquidity_score, volatility_score)
        
        # Safe lot multiple
        safe_lot_multiple = self._calculate_safe_lot_multiple(liquidity_score, risk_category)
        
        # Maximum position size
        max_position_size = self._calculate_max_position_size(
            avg_daily_turnover, risk_category, liquidity_score
        )
        
        # Slippage estimate
        slippage_estimate_pct = self._estimate_slippage(bid_ask_spread_pct, depth_at_best, risk_category)
        
        # Recommendation
        recommendation = self._generate_recommendation(liquidity_score, risk_category, len(filters_failed))
        
        return LiquidityMetrics(
            avg_daily_volume=avg_daily_volume,
            avg_daily_turnover=avg_daily_turnover,
            bid_ask_spread_pct=bid_ask_spread_pct,
            depth_at_best=depth_at_best,
            volume_imbalance=volume_imbalance,
            oi_concentration=oi_concentration,
            volatility_score=volatility_score,
            liquidity_score=liquidity_score,
            risk_category=risk_category,
            safe_lot_multiple=safe_lot_multiple,
            max_position_size=max_position_size,
            slippage_estimate_pct=slippage_estimate_pct,
            recommendation=recommendation
        )
    
    def _calculate_oi_concentration(self, option_chain: Dict) -> float:
        """Calculate OI concentration ratio"""
        strikes = option_chain.get('strikes', [])
        if not strikes:
            return 0.0
        
        total_oi = sum(strike.get('oi', 0) for strike in strikes)
        if total_oi == 0:
            return 0.0
        
        # Get top 3 strikes by OI
        top_strikes = sorted(strikes, key=lambda x: x.get('oi', 0), reverse=True)[:3]
        top_oi = sum(strike.get('oi', 0) for strike in top_strikes)
        
        return top_oi / total_oi
    
    def _calculate_volatility_score(self, historical_data: List[Dict]) -> float:
        """Calculate volatility score (0-100)"""
        if len(historical_data) < 20:
            return 50.0
        
        closes = [day['close'] for day in historical_data[-20:] if 'close' in day]
        if len(closes) < 10:
            return 50.0
        
        returns = np.diff(closes) / closes[:-1]
        volatility = np.std(returns) * np.sqrt(252)  # Annualized
        
        # Convert to 0-100 score
        # 0.2 = 20%, 0.5 = 50%, 0.8 = 80% volatility
        score = min(100.0, max(0.0, (volatility - 0.2) / 0.6 * 100))
        return score
    
    def _calculate_liquidity_score(self, volume: float, turnover: float, 
                                  spread_pct: float, depth: int) -> float:
        """Calculate composite liquidity score (0-100)"""
        scores = []
        
        # Volume score (max 40 points)
        volume_score = min(40, (volume / 1000000) * 4)  # 1M volume = 40 points
        scores.append(volume_score)
        
        # Turnover score (max 30 points)
        turnover_score = min(30, (turnover / 100) * 3)  # ₹100Cr = 30 points
        scores.append(turnover_score)
        
        # Spread score (max 20 points)
        spread_score = max(0, 20 - (spread_pct * 200))  # 0.1% spread = 20 points
        scores.append(spread_score)
        
        # Depth score (max 10 points)
        depth_score = min(10, depth / 10000)  # 10,000 depth = 10 points
        scores.append(depth_score)
        
        return sum(scores)
    
    def _determine_risk_category(self, liquidity_score: float, volatility_score: float) -> str:
        """Determine risk category based on scores"""
        if liquidity_score >= 70 and volatility_score <= 40:
            return "LOW"
        elif liquidity_score >= 50 and volatility_score <= 60:
            return "MODERATE"
        elif liquidity_score >= 30:
            return "HIGH"
        else:
            return "EXTREME"
    
    def _calculate_safe_lot_multiple(self, liquidity_score: float, risk_category: str) -> int:
        """Calculate safe lot size multiple"""
        if risk_category == "LOW":
            return 2  # Can trade 2x normal lot size
        elif risk_category == "MODERATE":
            return 1  # Normal lot size
        elif risk_category == "HIGH":
            return 1  # Normal lot size
        else:  # EXTREME
            return 0  # No trading
    
    def _calculate_max_position_size(self, avg_turnover: float, 
                                    risk_category: str, liquidity_score: float) -> float:
        """Calculate maximum safe position size"""
        # Base: 0.1% of daily turnover
        base_size = avg_turnover * 0.001
        
        # Adjust for risk
        if risk_category == "LOW":
            multiplier = 2.0
        elif risk_category == "MODERATE":
            multiplier = 1.0
        elif risk_category == "HIGH":
            multiplier = 0.5
        else:  # EXTREME
            multiplier = 0.1
        
        # Adjust for liquidity score
        liquidity_multiplier = liquidity_score / 100
        
        return base_size * multiplier * liquidity_multiplier
    
    def _estimate_slippage(self, spread_pct: float, depth: int, risk_category: str) -> float:
        """Estimate slippage percentage"""
        base_slippage = spread_pct / 2  # Half the spread
        
        # Adjust for depth
        depth_factor = max(0.5, min(2.0, 10000 / max(1, depth)))
        
        # Adjust for risk category
        risk_factor = {
            "LOW": 1.0,
            "MODERATE": 1.2,
            "HIGH": 1.5,
            "EXTREME": 2.0
        }.get(risk_category, 1.5)
        
        return base_slippage * depth_factor * risk_factor
    
    def _apply_filters(self, symbol: str, metrics: LiquidityMetrics) -> Tuple[List[str], List[str]]:
        """Apply all liquidity filters"""
        filters_passed = []
        filters_failed = []
        
        # Get market cap category
        market_cap = self.market_cap_data.get(symbol, 'MID_CAP')
        
        # 1. Minimum daily volume filter
        min_volume = self.MIN_DAILY_VOLUME.get(market_cap, 200000)
        if metrics.avg_daily_volume >= min_volume:
            filters_passed.append("MIN_VOLUME")
        else:
            filters_failed.append("MIN_VOLUME")
        
        # 2. Minimum turnover filter
        min_turnover = self.MIN_TURNOVER_CR.get(market_cap, 20.0)
        if metrics.avg_daily_turnover >= min_turnover:
            filters_passed.append("MIN_TURNOVER")
        else:
            filters_failed.append("MIN_TURNOVER")
        
        # 3. Bid-ask spread filter
        max_spread = self.MAX_BID_ASK_SPREAD.get('MODERATE', 0.05)
        if metrics.bid_ask_spread_pct <= max_spread:
            filters_passed.append("BID_ASK_SPREAD")
        else:
            filters_failed.append("BID_ASK_SPREAD")
        
        # 4. Market depth filter
        if metrics.depth_at_best >= 10000:
            filters_passed.append("MARKET_DEPTH")
        else:
            filters_failed.append("MARKET_DEPTH")
        
        # 5. OI concentration filter
        if metrics.oi_concentration <= 0.7:  # Not too concentrated
            filters_passed.append("OI_CONCENTRATION")
        else:
            filters_failed.append("OI_CONCENTRATION")
        
        # 6. Liquidity score filter
        if metrics.liquidity_score >= 40:
            filters_passed.append("LIQUIDITY_SCORE")
        else:
            filters_failed.append("LIQUIDITY_SCORE")
        
        return filters_passed, filters_failed
    
    def _generate_recommendation(self, liquidity_score: float, 
                                risk_category: str, failed_filters: int) -> str:
        """Generate trading recommendation"""
        if failed_filters > 2:
            return "AVOID"
        elif risk_category == "EXTREME":
            return "AVOID"
        elif risk_category == "HIGH" or liquidity_score < 50:
            return "CAUTION"
        else:
            return "TRADE"
    
    def _generate_warnings(self, metrics: LiquidityMetrics, filters_failed: List[str]) -> List[str]:
        """Generate warnings based on metrics"""
        warnings = []
        
        if metrics.bid_ask_spread_pct > 0.02:
            warnings.append(f"High bid-ask spread: {metrics.bid_ask_spread_pct:.2f}%")
        
        if metrics.depth_at_best < 5000:
            warnings.append(f"Low market depth: {metrics.depth_at_best:,}")
        
        if metrics.oi_concentration > 0.6:
            warnings.append(f"High OI concentration: {metrics.oi_concentration:.1%}")
        
        if metrics.volatility_score > 70:
            warnings.append(f"High volatility score: {metrics.volatility_score:.0f}")
        
        if metrics.liquidity_score < 50:
            warnings.append(f"Low liquidity score: {metrics.liquidity_score:.0f}")
        
        if "BID_ASK_SPREAD" in filters_failed:
            warnings.append("⚠️ Failed bid-ask spread filter")
        
        if "MARKET_DEPTH" in filters_failed:
            warnings.append("⚠️ Failed market depth filter")
        
        return warnings
    
    def _calculate_restrictions(self, metrics: LiquidityMetrics, 
                               capital_available: float, is_tradable: bool) -> Dict:
        """Calculate trading restrictions"""
        if not is_tradable:
            return {
                "allowed": False,
                "reason": "Failed liquidity filters",
                "max_lots": 0,
                "max_capital_pct": 0.0,
                "stop_loss_pct": 0.0
            }
        
        # Calculate maximum lots based on position size
        option_price = 100  # Assuming average option price
        max_lots = int(min(
            metrics.max_position_size / (option_price * metrics.safe_lot_multiple),
            capital_available * 0.1 / (option_price * metrics.safe_lot_multiple)  # Max 10% capital
        ))
        
        # Calculate stop loss based on risk
        stop_loss_pct = {
            "LOW": 2.0,
            "MODERATE": 3.0,
            "HIGH": 5.0,
            "EXTREME": 8.0
        }.get(metrics.risk_category, 5.0)
        
        return {
            "allowed": True,
            "max_lots": max_lots,
            "safe_lot_multiple": metrics.safe_lot_multiple,
            "max_capital_pct": 10.0 if metrics.risk_category == "LOW" else 5.0,
            "stop_loss_pct": stop_loss_pct,
            "slippage_adjustment_pct": metrics.slippage_estimate_pct,
            "recommended_strategies": self._get_recommended_strategies(metrics.risk_category)
        }
    
    def _get_recommended_strategies(self, risk_category: str) -> List[str]:
        """Get recommended option strategies based on risk category"""
        if risk_category == "LOW":
            return ["COVERED_CALL", "CASH_SECURED_PUT", "BULL_CALL_SPREAD"]
        elif risk_category == "MODERATE":
            return ["IRON_CONDOR", "CALENDAR_SPREAD", "STRANGLE"]
        elif risk_category == "HIGH":
            return ["VERTICAL_SPREAD", "DEFINED_RISK_STRATEGIES"]
        else:
            return ["AVOID_TRADING"]


# Quick test function
def test_equity_liquidity_filter():
    """Test the equity liquidity filter"""
    filter_engine = EquityLiquidityFilter()
    
    # Sample historical data
    historical_data = [
        {"date": "2024-01-01", "volume": 1500000, "turnover": 150.0, "close": 2500},
        {"date": "2024-01-02", "volume": 1800000, "turnover": 180.0, "close": 2550},
        # ... more data
    ]
    
    # Sample current market data
    current_market_data = {
        "bid_price": 2545.0,
        "ask_price": 2547.0,
        "last_price": 2546.0,
        "depth_at_best": 25000,
        "buy_volume": 800000,
        "sell_volume": 750000
    }
    
    # Sample option chain
    option_chain = {
        "strikes": [
            {"strike": 2500, "oi": 50000},
            {"strike": 2550, "oi": 75000},
            {"strike": 2600, "oi": 30000}
        ]
    }
    
    # Run analysis
    result = filter_engine.analyze(
        symbol="RELIANCE",
        historical_data=historical_data,
        current_market_data=current_market_data,
        option_chain=option_chain,
        capital_available=100000.0
    )
    
    print(f"Symbol: {result.symbol}")
    print(f"Tradable: {result.is_tradable}")
    print(f"Liquidity Score: {result.liquidity_metrics.liquidity_score:.0f}")
    print(f"Risk Category: {result.liquidity_metrics.risk_category}")
    print(f"Recommendation: {result.liquidity_metrics.recommendation}")
    print(f"Filters Passed: {len(result.filters_passed)}")
    print(f"Filters Failed: {len(result.filters_failed)}")
    print(f"Warnings: {result.warnings}")
    print(f"Restrictions: {result.restrictions}")
    
    return result


if __name__ == "__main__":
    # Run test
    test_result = test_equity_liquidity_filter()