"""
TIME SEGMENT MEMORY
⏰ TIME-BASED INTELLIGENCE
ROLE: Indian market vs US overlap, commodity evening momentum
"""
from typing import Dict, Any, List
from datetime import datetime, time
import pandas as pd

class TimeSegmentMemory:
    """AI learns time-based edge patterns"""
    
    def __init__(self, memory_store):
        self.memory = memory_store
        self.time_segments = self._define_time_segments()
        self.segment_performance = {}
        self._analyze_time_performance()
    
    def _define_time_segments(self) -> Dict[str, Dict]:
        """Define critical time segments for Indian markets"""
        return {
            # INDIAN MARKET HOURS
            "MARKET_OPEN": {
                "start": time(9, 15), "end": time(10, 30),
                "description": "Opening volatility, gap fills",
                "volatility": "HIGH",
                "recommended": ["BREAKOUT", "REVERSAL"],
                "avoid": ["IRON_CONDOR", "CALENDAR_SPREAD"]
            },
            "MID_DAY": {
                "start": time(10, 30), "end": time(14, 30),
                "description": "Consolidation, range bound",
                "volatility": "MEDIUM",
                "recommended": ["RANGE", "CREDIT_SPREAD"],
                "avoid": ["MOMENTUM", "BREAKOUT"]
            },
            "CLOSING_HOURS": {
                "start": time(14, 30), "end": time(15, 30),
                "description": "Position squaring, last hour moves",
                "volatility": "HIGH",
                "recommended": ["MOMENTUM", "SCALPING"],
                "avoid": ["SWING", "OVERNIGHT"]
            },
            
            # GLOBAL OVERLAP HOURS (CRITICAL - YOUR POINT!)
            "COMMODITY_EVENING": {
                "start": time(18, 0), "end": time(23, 30),
                "description": "US market opens, crude/gold volatility",
                "volatility": "VERY_HIGH",
                "recommended": ["IRON_CONDOR", "STRANGLE", "SWING"],
                "avoid": ["SCALPING", "DIRECTIONAL"],
                "edge_boost": 1.2  # 20% edge boost
            },
            "US_OPEN_IMPACT": {
                "start": time(19, 30), "end": time(22, 0),
                "description": "NYSE opens, global momentum",
                "volatility": "EXTREME",
                "recommended": ["VOLATILITY_PLAY", "BREAKOUT"],
                "avoid": ["LOW_RISK", "CREDIT_SPREAD"],
                "edge_boost": 1.3
            },
            "ASIAN_SESSION": {
                "start": time(5, 0), "end": time(9, 0),
                "description": "Asian markets, pre-open moves",
                "volatility": "LOW_MEDIUM",
                "recommended": ["PREMIUM_SELLING", "CALENDAR"],
                "avoid": ["DIRECTIONAL", "HIGH_RISK"]
            },
            
            # SEGMENT-SPECIFIC (YOUR CRITICAL LOGIC)
            "CRUDEOIL_PRIME": {
                "start": time(20, 0), "end": time(23, 0),
                "description": "Crude oil peak liquidity (US hours)",
                "market": "CRUDEOIL",
                "volatility": "EXTREME",
                "recommended": ["STRADDLE", "STRANGLE"],
                "edge_boost": 1.4
            },
            "GOLD_LONDON_SESSION": {
                "start": time(13, 30), "end": time(18, 0),
                "description": "London gold market active",
                "market": "GOLD",
                "volatility": "HIGH",
                "recommended": ["BREAKOUT", "MOMENTUM"]
            },
            "NIFTY_OPENING_GAP": {
                "start": time(9, 15), "end": time(9, 45),
                "description": "Nifty gap fill moves",
                "market": "NIFTY",
                "volatility": "HIGH",
                "recommended": ["GAP_FILL", "REVERSAL"]
            }
        }
    
    def _analyze_time_performance(self):
        """Analyze historical performance by time segment"""
        trades = self.memory.get_all_trades()
        
        if not trades:
            print("⏰ TIME MEMORY: No trade data yet")
            return
        
        # Initialize performance tracking
        for segment_name in self.time_segments.keys():
            self.segment_performance[segment_name] = {
                "total_trades": 0,
                "wins": 0,
                "losses": 0,
                "total_pnl": 0,
                "avg_pnl": 0,
                "win_rate": 0
            }
        
        # Analyze each trade
        for trade in trades:
            trade_time = self._parse_trade_time(trade.timestamp)
            trade_segments = self._get_segments_for_time(trade_time, trade.market)
            
            for segment in trade_segments:
                perf = self.segment_performance[segment]
                perf["total_trades"] += 1
                perf["total_pnl"] += trade.pnl_amount
                
                if trade.result == "WIN":
                    perf["wins"] += 1
                elif trade.result == "LOSS":
                    perf["losses"] += 1
        
        # Calculate final metrics
        for segment, perf in self.segment_performance.items():
            if perf["total_trades"] > 0:
                perf["avg_pnl"] = perf["total_pnl"] / perf["total_trades"]
                perf["win_rate"] = (perf["wins"] / perf["total_trades"] * 100) if perf["total_trades"] > 0 else 0
    
    def _parse_trade_time(self, timestamp: str) -> time:
        """Parse timestamp to time object"""
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            return dt.time()
        except:
            return time(12, 0)
    
    def _get_segments_for_time(self, trade_time: time, market: str = None) -> List[str]:
        """Get all applicable time segments for given time"""
        applicable_segments = []
        
        for segment_name, segment_def in self.time_segments.items():
            # Check if market-specific segment matches
            if "market" in segment_def:
                if market and segment_def["market"] == market:
                    if segment_def["start"] <= trade_time < segment_def["end"]:
                        applicable_segments.append(segment_name)
            # Check general time segment
            elif "start" in segment_def and "end" in segment_def:
                if segment_def["start"] <= trade_time < segment_def["end"]:
                    applicable_segments.append(segment_name)
        
        return applicable_segments
    
    def get_current_segment(self, current_time: time = None, market: str = None) -> Dict[str, Any]:
        """Get current time segment analysis"""
        if current_time is None:
            current_time = datetime.now().time()
        
        applicable_segments = self._get_segments_for_time(current_time, market)
        
        if not applicable_segments:
            return {
                "segment": "NEUTRAL_HOURS",
                "edge_multiplier": 1.0,
                "recommended_strategies": ["IRON_CONDOR", "CREDIT_SPREAD"],
                "warning": "Low liquidity hours"
            }
        
        # Get the most specific segment (market-specific first)
        market_segments = [s for s in applicable_segments if "market" in self.time_segments[s]]
        if market_segments:
            segment_name = market_segments[0]
        else:
            segment_name = applicable_segments[0]
        
        segment_def = self.time_segments[segment_name]
        perf = self.segment_performance.get(segment_name, {})
        
        # Calculate edge multiplier based on historical performance
        edge_multiplier = segment_def.get("edge_boost", 1.0)
        
        # Adjust based on historical win rate
        if perf.get("total_trades", 0) >= 5:
            win_rate = perf.get("win_rate", 50)
            if win_rate > 60:
                edge_multiplier *= 1.1
            elif win_rate < 40:
                edge_multiplier *= 0.9
        
        return {
            "segment": segment_name,
            "description": segment_def["description"],
            "volatility": segment_def["volatility"],
            "edge_multiplier": round(edge_multiplier, 2),
            "recommended_strategies": segment_def.get("recommended", []),
            "avoid_strategies": segment_def.get("avoid", []),
            "historical_performance": perf,
            "is_high_edge": edge_multiplier > 1.1
        }
    
    def get_segment_recommendation(self, strategy: str, market: str = None) -> Dict[str, Any]:
        """Get time-based recommendation for specific strategy"""
        current_segment = self.get_current_segment(market=market)
        
        recommendation = {
            "should_trade": True,
            "confidence_adjustment": 0,
            "reason": "",
            "optimal_times": []
        }
        
        # Check if strategy is recommended for current segment
        recommended = current_segment.get("recommended_strategies", [])
        avoid = current_segment.get("avoid_strategies", [])
        
        if strategy in avoid:
            recommendation["should_trade"] = False
            recommendation["reason"] = f"{strategy} not recommended in {current_segment['segment']}"
            recommendation["confidence_adjustment"] = -0.3
        elif strategy in recommended:
            recommendation["reason"] = f"{strategy} works well in {current_segment['segment']}"
            recommendation["confidence_adjustment"] = 0.2
        
        # Find optimal times for this strategy
        recommendation["optimal_times"] = self._find_optimal_times(strategy, market)
        
        return recommendation
    
    def _find_optimal_times(self, strategy: str, market: str = None) -> List[Dict]:
        """Find historically optimal time segments for strategy"""
        optimal_times = []
        
        for segment_name, segment_def in self.time_segments.items():
            # Skip if market doesn't match
            if market and "market" in segment_def and segment_def["market"] != market:
                continue
            
            # Check if strategy is recommended
            if strategy in segment_def.get("recommended", []):
                perf = self.segment_performance.get(segment_name, {})
                
                optimal_times.append({
                    "segment": segment_name,
                    "time_range": f"{segment_def['start'].strftime('%H:%M')} - {segment_def['end'].strftime('%H:%M')}",
                    "description": segment_def["description"],
                    "historical_win_rate": perf.get("win_rate", "N/A"),
                    "edge_boost": segment_def.get("edge_boost", 1.0)
                })
        
        return optimal_times
    
    def get_time_insights(self) -> Dict[str, Any]:
        """Get overall time-based insights"""
        high_edge_segments = []
        
        for segment_name, perf in self.segment_performance.items():
            if perf.get("total_trades", 0) >= 5 and perf.get("win_rate", 0) > 60:
                segment_def = self.time_segments.get(segment_name, {})
                high_edge_segments.append({
                    "segment": segment_name,
                    "win_rate": perf["win_rate"],
                    "avg_pnl": perf["avg_pnl"],
                    "description": segment_def.get("description", ""),
                    "time_range": f"{segment_def.get('start', '').strftime('%H:%M') if segment_def.get('start') else 'N/A'} - {segment_def.get('end', '').strftime('%H:%M') if segment_def.get('end') else 'N/A'}"
                })
        
        # Sort by win rate
        high_edge_segments.sort(key=lambda x: x["win_rate"], reverse=True)
        
        return {
            "total_segments_tracked": len(self.segment_performance),
            "high_edge_segments": high_edge_segments[:3],
            "commodity_edge_times": self._get_commodity_edge_times(),
            "index_edge_times": self._get_index_edge_times()
        }
    
    def _get_commodity_edge_times(self) -> List[Dict]:
        """Get commodity-specific edge times"""
        return [
            {
                "market": "CRUDEOIL",
                "prime_time": "20:00 - 23:00",
                "reason": "US trading hours, high liquidity",
                "recommended_strategy": "STRADDLE/STRANGLE"
            },
            {
                "market": "GOLD",
                "prime_time": "13:30 - 18:00",
                "reason": "London market overlap",
                "recommended_strategy": "BREAKOUT"
            }
        ]
    
    def _get_index_edge_times(self) -> List[Dict]:
        """Get index-specific edge times"""
        return [
            {
                "market": "NIFTY",
                "prime_time": "9:15 - 9:45",
                "reason": "Opening gap fills",
                "recommended_strategy": "GAP_FILL"
            },
            {
                "market": "BANKNIFTY",
                "prime_time": "14:30 - 15:30",
                "reason": "Closing volatility",
                "recommended_strategy": "MOMENTUM"
            }
        ]