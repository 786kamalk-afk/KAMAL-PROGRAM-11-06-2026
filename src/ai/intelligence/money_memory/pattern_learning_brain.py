"""
PATTERN LEARNING BRAIN
🧩 AI KA OBSERVATION ENGINE
ROLE: Find repeating winning/losing patterns
"""
import pandas as pd
from collections import defaultdict
from typing import Dict, Any, List, Tuple
import numpy as np

class PatternLearningBrain:
    """AI observes and learns patterns"""
    
    def __init__(self, memory_store):
        self.memory = memory_store
        self.winning_patterns = []
        self.losing_patterns = []
        self.pattern_rules = defaultdict(list)
    
    def analyze_patterns(self):
        """Analyze all trades for patterns"""
        trades = self.memory.get_all_trades()
        
        if len(trades) < 10:
            print("🧩 PATTERN BRAIN: Need more data (min 10 trades)")
            return
        
        # Convert to DataFrame for analysis
        df = self._trades_to_dataframe(trades)
        
        # Find winning patterns
        self._find_winning_patterns(df)
        
        # Find losing patterns
        self._find_losing_patterns(df)
        
        # Find strategy-market correlations
        self._find_correlations(df)
        
        print(f"🧩 PATTERN BRAIN: Found {len(self.winning_patterns)} winning patterns")
        print(f"🧩 PATTERN BRAIN: Found {len(self.losing_patterns)} losing patterns")
    
    def _trades_to_dataframe(self, trades: List) -> pd.DataFrame:
        """Convert trades to DataFrame"""
        data = []
        for trade in trades:
            data.append({
                'trade_id': trade.trade_id,
                'timestamp': trade.timestamp,
                'segment': trade.segment,
                'market': trade.market,
                'strategy': trade.strategy,
                'direction': trade.direction,
                'result': trade.result,
                'pnl_percent': trade.pnl_percent,
                'edge_score': trade.edge_score,
                'time_regime': trade.time_regime,
                'market_mood': trade.market_mood,
                'volatility': trade.volatility,
                'hour': self._extract_hour(trade.timestamp),
                'day_of_week': self._extract_day(trade.timestamp)
            })
        
        return pd.DataFrame(data)
    
    def _extract_hour(self, timestamp: str) -> int:
        """Extract hour from timestamp"""
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            return dt.hour
        except:
            return 12  # Default
    
    def _extract_day(self, timestamp: str) -> str:
        """Extract day of week"""
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            return dt.strftime('%A')
        except:
            return 'Monday'
    
    def _find_winning_patterns(self, df: pd.DataFrame):
        """Find patterns in winning trades"""
        win_df = df[df['result'] == 'WIN'].copy()
        
        if len(win_df) < 5:
            return
        
        # Pattern 1: Strategy + Time Regime
        strategy_time = win_df.groupby(['strategy', 'time_regime']).agg({
            'pnl_percent': ['mean', 'count']
        }).round(2)
        
        for idx, row in strategy_time.iterrows():
            strategy, regime = idx
            avg_pnl = row[('pnl_percent', 'mean')]
            count = row[('pnl_percent', 'count')]
            
            if count >= 3 and avg_pnl > 1.0:
                pattern = {
                    'type': 'WINNING_STRATEGY_TIME',
                    'strategy': strategy,
                    'time_regime': regime,
                    'avg_pnl': avg_pnl,
                    'count': int(count),
                    'confidence': min(0.95, count / 10)
                }
                self.winning_patterns.append(pattern)
                self.pattern_rules[strategy].append(f"Works best in {regime}")
        
        # Pattern 2: Market + Hour
        # 🔥 FIX: Apply hour_group to win_df directly (it has the 'hour' column)
        try:
            if len(win_df) > 0 and 'hour' in win_df.columns:
                # Create hour_group from hour column
                win_df['hour_group'] = pd.cut(
                    win_df['hour'], 
                    bins=[0, 10, 15, 20, 24], 
                    labels=['MORNING', 'MIDDAY', 'EVENING', 'NIGHT'],
                    include_lowest=True
                )
            else:
                # Fallback if hour column doesn't exist
                win_df['hour_group'] = 'MIDDAY'
            
            market_hour = win_df.groupby(['market', 'hour_group']).agg({
                'pnl_percent': ['mean', 'count']
            }).round(2)
            
            for idx, row in market_hour.iterrows():
                # Handle both tuple and non-tuple indices
                if isinstance(idx, tuple):
                    market, hour_group = idx
                else:
                    market = idx
                    hour_group = 'MIDDAY'
                
                # Extract values safely
                if isinstance(row, pd.Series):
                    avg_pnl = row[('pnl_percent', 'mean')] if ('pnl_percent', 'mean') in row.index else row['pnl_percent']
                    count = row[('pnl_percent', 'count')] if ('pnl_percent', 'count') in row.index else 1
                else:
                    avg_pnl = row
                    count = 1
                
                if count >= 3 and avg_pnl > 0.5:
                    pattern = {
                        'type': 'WINNING_MARKET_TIME',
                        'market': market,
                        'hour_group': hour_group,
                        'avg_pnl': float(avg_pnl) if hasattr(avg_pnl, '__float__') else 0.0,
                        'count': int(count),
                        'confidence': min(0.9, count / 8)
                    }
                    self.winning_patterns.append(pattern)
        except Exception as e:
            print(f"   ⚠️ Pattern 2 analysis error: {e}")
    
    def _find_losing_patterns(self, df: pd.DataFrame):
        """Find patterns in losing trades"""
        loss_df = df[df['result'] == 'LOSS']
        
        if len(loss_df) < 3:
            return
        
        # Find common losing combinations
        losing_combos = loss_df.groupby(['strategy', 'time_regime']).size()
        
        for combo, count in losing_combos.items():
            strategy, regime = combo
            
            if count >= 2:
                pattern = {
                    'type': 'LOSING_PATTERN',
                    'strategy': strategy,
                    'time_regime': regime,
                    'loss_count': int(count),
                    'warning': f"Avoid {strategy} in {regime}"
                }
                self.losing_patterns.append(pattern)
                self.pattern_rules[strategy].append(f"⚠️ Avoid in {regime}")
        
        # 🔥 FIX: Also analyze losing patterns by hour
        try:
            if len(loss_df) > 0 and 'hour' in loss_df.columns:
                loss_df['hour_group'] = pd.cut(
                    loss_df['hour'], 
                    bins=[0, 10, 15, 20, 24], 
                    labels=['MORNING', 'MIDDAY', 'EVENING', 'NIGHT'],
                    include_lowest=True
                )
                
                losing_hours = loss_df.groupby(['market', 'hour_group']).size()
                
                for idx, count in losing_hours.items():
                    if isinstance(idx, tuple):
                        market, hour_group = idx
                    else:
                        market = idx
                        hour_group = 'MIDDAY'
                    
                    if count >= 2:
                        pattern = {
                            'type': 'LOSING_TIME_PATTERN',
                            'market': market,
                            'hour_group': hour_group,
                            'loss_count': int(count),
                            'warning': f"Avoid trading {market} during {hour_group}"
                        }
                        self.losing_patterns.append(pattern)
        except Exception as e:
            print(f"   ⚠️ Losing pattern time analysis error: {e}")
    
    def _find_correlations(self, df: pd.DataFrame):
        """Find strategy-market correlations"""
        # Strategy effectiveness by market
        strategy_market = df.groupby(['strategy', 'market']).agg({
            'result': lambda x: (x == 'WIN').mean(),
            'pnl_percent': 'mean'
        }).round(3)
        
        for idx, row in strategy_market.iterrows():
            strategy, market = idx
            win_rate = row['result']
            avg_pnl = row['pnl_percent']
            
            if win_rate >= 0.6:
                pattern = {
                    'type': 'STRONG_CORRELATION',
                    'strategy': strategy,
                    'market': market,
                    'win_rate': float(win_rate),
                    'avg_pnl': float(avg_pnl),
                    'recommendation': f"Use {strategy} in {market}"
                }
                self.winning_patterns.append(pattern)
    
    def get_recommendation(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Get pattern-based recommendation for current context"""
        strategy = context.get("strategy", "")
        market = context.get("market", "")
        time_regime = context.get("time_regime", "")
        hour = context.get("hour", 12)
        
        recommendation = {
            "should_trade": True,
            "confidence_boost": 0,
            "warning": "",
            "pattern_match": False
        }
        
        # Check winning patterns
        for pattern in self.winning_patterns:
            if pattern.get('type') == 'WINNING_STRATEGY_TIME':
                if (pattern.get('strategy') == strategy and 
                    pattern.get('time_regime') == time_regime):
                    
                    recommendation["confidence_boost"] += pattern.get('confidence', 0) * 0.1
                    recommendation["pattern_match"] = True
        
        # Check losing patterns
        for pattern in self.losing_patterns:
            if pattern.get('type') == 'LOSING_PATTERN':
                if (pattern.get('strategy') == strategy and 
                    pattern.get('time_regime') == time_regime):
                    
                    recommendation["warning"] = pattern.get('warning', "")
                    recommendation["should_trade"] = False
        
        # Check time-based losing patterns
        for pattern in self.losing_patterns:
            if pattern.get('type') == 'LOSING_TIME_PATTERN':
                if pattern.get('market') == market:
                    # Determine current hour group
                    if hour < 10:
                        current_group = 'MORNING'
                    elif hour < 15:
                        current_group = 'MIDDAY'
                    elif hour < 20:
                        current_group = 'EVENING'
                    else:
                        current_group = 'NIGHT'
                    
                    if pattern.get('hour_group') == current_group:
                        recommendation["warning"] = pattern.get('warning', "")
                        recommendation["confidence_boost"] -= 0.2
        
        return recommendation
    
    def get_pattern_summary(self) -> Dict[str, Any]:
        """Get summary of learned patterns"""
        return {
            "total_patterns": len(self.winning_patterns) + len(self.losing_patterns),
            "winning_patterns": len(self.winning_patterns),
            "losing_patterns": len(self.losing_patterns),
            "top_patterns": self.winning_patterns[:3] if self.winning_patterns else [],
            "warnings": [p.get('warning') for p in self.losing_patterns[:3] if p.get('warning')]
        }